"""OCR extraction for scanned PDFs and image invoices.

Engine-agnostic interface: every engine returns ``(pages, words)`` in
the same shape the text-layer extractors produce — one text string per
page plus word dicts with ``text``/``x0``/``y0``/``x1``/``y1``/``score``
— so the deterministic parser (``_parse.parse_invoice_text``) and the
matching rules run unchanged on OCR output, with ``method="ocr"``.

Engines (``OCR_ENGINE``):
- ``rapidocr`` (default): RapidOCR — the PP-OCR models run locally via
  ONNX Runtime. Light, no PaddlePaddle needed. Verified working
  2026-11-15 on this VM.
- ``tesseract``: Tesseract 5 (LSTM) via the system ``tesseract`` binary
  (``tesseract-ocr`` package, no Python dependency). Measured 2026-11-15
  on the same 9 frozen scans as RapidOCR: lines 16/16 vs 15/16, fields
  27/36 both, ~2.6 s/page vs ~10.2 s/page, peak RSS 148 MB vs 652-693 MB.
  Historical measurements predate the strip detector. Both engines
  have only been evaluated on synthetic scans. Neither has been
  qualified alongside the hosted API worker.
- ``paddleocr``: the real PaddleOCR package (PP-OCRv5 via PaddleX).
  Installed but NOT runnable on this VM: PaddlePaddle 3.3.1 fails at
  inference with ``NotImplementedError ... onednn ... PIR`` (tried
  ``FLAGS_use_onednn=0`` and ``FLAGS_enable_pir_api=0`` — no effect).
  Kept as a supported engine value for environments where PaddlePaddle
  works; on this VM it raises a clear error. Do not claim it works here.
- ``text_layer``: no OCR (scanned docs go to manual entry, as in MVP).

Confidence rule (the financial-safety core of this module): OCR
recognition scores CAP field confidence. A field parsed from words the
engine was unsure about gets ``confidence = parse_confidence *
mean_word_score``; below the matching threshold (0.70) that raises
``LOW_CONFIDENCE_FIELD`` and forces human review. Uncertain OCR can
never produce a confident auto-match.
"""

from __future__ import annotations

import re
import sys
from math import ceil
from pathlib import Path
from threading import Lock
from typing import Any

from ap_invoice.config import settings
from ap_invoice.extraction._parse import _money, parse_invoice_text
from ap_invoice.extraction.errors import ExtractionError
from ap_invoice.extraction.scan_grid import (
    Block,
    number_evidence,
    recover_grid,
    tax_evidence,
    total_evidence,
)
from ap_invoice.extraction.scan_quality import faint_body, prepare_scan, restore_boxes
from ap_invoice.extraction.scan_rows import recover_separators
from ap_invoice.extraction.scan_sku import confirm_skus, read_code
from ap_invoice.extraction.schemas import InvoiceExtraction

# PaddleOCR detection quads are [[x, y], ...] in image pixels; rendered
# PDF pages are rasterised at this DPI so bboxes are in the same
# coordinate space the parser expects (points at 72 DPI would need
# rescaling — we keep image pixels and note the space in field_bbox).
#
# 300 DPI was tried as an experiment (2026-11-18, candidate a) and
# REVERTED: the RW eval got worse, not better — line accuracy 0.9709
# -> 0.9223, one invoice number misread (field number F1 0.9898),
# clean-wrongly-flagged 0.3462 -> 0.4231, reason_checks_pass false.
# Finer renders do not fix RapidOCR's "O"/"0" confusions; they add
# noise. See docs/evaluation/FINAL.md.
RENDER_DPI = 200

# Longest one tesseract invocation may run (seconds, per page image).
# A hung binary fails the page into the manual-entry path instead of
# blocking the upload request forever (see _tesseract_pages). The
# bound is deliberately generous: a working run takes seconds per
# page, but on a loaded machine it can take much longer, and the
# bound exists to kill a hung process, not to enforce a speed limit.
_TESSERACT_TIMEOUT_SECONDS = 300

# A line holding nothing but a tax rate, optionally preceded by stray
# OCR characters where the pipe was misread ("|18%", "18%", ")|18%",
# "」18%" — the CJK bracket OCR read for "|" on ocr-errors-053).
# The leading characters are any non-alphanumerics, so new misreads
# of the pipe are covered without enumerating glyphs.
_ORPHAN_TAX = re.compile(r"^[^\da-zA-Z]{0,2}\d+(?:\.\d+)?\s*%\s*$")

_PADDLE_OCR = None  # lazy singleton: model load is slow (~seconds)
_RAPID_OCR: Any = None
_RAPID_LOCK = Lock()
_RAPID_WAIT_SECONDS = 5


def _check_rapid_size(width: int, height: int) -> None:
    # Bound full-page allocations before either rasterisation or image decode.
    # RapidOCR also upscales the shorter side of a very narrow page.
    if (
        min(width, height) <= 0
        or width * height > 9_000_000
        or max(width, height) > 3 * min(width, height)
    ):
        raise ExtractionError("Scan dimensions exceed the OCR limit. Use manual entry.")


def _bound_rapid_detector(detector: Any) -> None:
    """Keep resized pages in bytes until a strip enters the pinned 1.4.4 detector."""
    import numpy as np

    get_preprocess, infer = detector.get_preprocess, detector.infer
    # RapidOCR normalizes each channel independently with a fixed mean and
    # deviation. Use its own arithmetic on every possible byte once. This
    # avoids page-sized float64 intermediates and a full float32 input copy.
    levels = np.arange(256, dtype=np.uint8).reshape(1, 256, 1).repeat(3, axis=2)
    table = get_preprocess(256).normalize(levels)[0].astype(np.float32).T.copy()

    def preprocess(max_wh: int) -> Any:
        op = get_preprocess(max_wh)

        def pack(image: Any) -> Any:
            resized = op.resize(image)
            if resized is None:
                return None
            return np.expand_dims(op.permute(resized), axis=0)

        return pack

    detector.get_preprocess = preprocess
    detector.infer = lambda image: _detect_strips(infer, image, table=table)


def _normalize_band(band: Any, table: Any) -> Any:
    """Expand a single interleaved byte strip directly into the model's planes."""
    import cv2
    import numpy as np

    result = np.empty(band.shape, dtype=np.float32)
    # Use the existing channel view for planar input. For a strided
    # interleaved source, retain at most one temporary plane per lookup.
    for channel in range(3):
        cv2.LUT(np.ascontiguousarray(band[0, channel]), table[channel], dst=result[0, channel])
    return result


def _release_rapid_scratch() -> None:
    """Return freed native scratch pages before the next large inference.

    ONNX Runtime has its CPU arena disabled, but glibc may retain the space
    released by the PDF renderer, image decoder and previous inference.
    Other allocators and non-Linux platforms need no glibc call.
    """
    if sys.platform != "linux":
        return
    import ctypes

    trim = getattr(ctypes.CDLL(None), "malloc_trim", None)
    if trim is not None:
        trim.argtypes = [ctypes.c_size_t]
        trim.restype = ctypes.c_int
        trim(0)


def _detect_strips(infer: Any, image: Any, *, table: Any = None) -> list[Any]:
    """Run the pinned PP-OCR detector on overlapping bands of its NCHW tensor.

    Keep the detector stride (32 px) and full recognition resolution. Discard
    redundant context before RapidOCR finds contours on the single score map.
    Cutting the final boxes instead would duplicate or truncate invoice rows.
    """
    import numpy as np

    if table is not None and (
        image.dtype != np.uint8
        or image.ndim != 4
        or image.shape[:2] != (1, 3)
        or table.shape != (3, 256)
        or table.dtype != np.float32
    ):
        raise ExtractionError("Unexpected OCR detector pixels. Use manual entry.")
    white_is_one = table is not None and bool((table[:, 255] == 1.0).all())
    # Keep more consecutive table rows together with one stride of overlap
    # on either edge, still limiting each inference to 448 rows.
    rows, context = 384, 32
    height, width = image.shape[2:]
    scores = np.empty((1, 1, height, width), dtype=np.float32)
    step = height if height <= rows + 2 * context else rows
    for start in range(0, height, step):
        end = min(start + step, height)
        top = max(0, start - context)
        bottom = min(height, end + context)
        band = image[:, :, top:bottom, :]
        # Include the overlap. Even one faint pixel keeps the model pass.
        blank = (
            white_is_one and band.min() == 255
            if table is not None
            else band.min() == 1.0 and band.max() == 1.0
        )
        if blank:
            scores[:, :, start:end] = 0
            continue
        if table is not None:
            _release_rapid_scratch()
            band = _normalize_band(band, table)
        outputs = infer(np.ascontiguousarray(band))
        if len(outputs) != 1 or outputs[0].shape != (1, 1, bottom - top, width):
            raise ExtractionError("Unexpected OCR detector geometry. Use manual entry.")
        scores[:, :, start:end] = outputs[0][:, :, start - top : end - top]
        # Assignment to outputs in the next iteration keeps the previous
        # tensor alive during that inference unless we release it here.
        del outputs, band
    return [scores]


def _render_page_images(
    path: Path, tmpdir: Path, rotate_180: bool = False, *, rapid: bool = False
) -> list[Path]:
    """Rasterise a PDF (one PNG per page) or return [path] for images.

    With ``rotate_180`` the renders are turned upside-down-corrected:
    an upside-down scan's first OCR pass reads nothing usable, and the
    retry re-renders the same pages rotated 180 degrees.
    """
    import io

    import pymupdf
    from PIL import Image

    def _maybe_rotate(png_bytes: bytes, out: Path) -> Path:
        if not rotate_180:
            out.write_bytes(png_bytes)
            return out
        with Image.open(io.BytesIO(png_bytes)) as im:
            im.rotate(180).save(out)
        return out

    if path.suffix.lower() == ".pdf":
        images: list[Path] = []
        with pymupdf.open(path) as doc:  # type: ignore[no-untyped-call]
            for i, page in enumerate(doc):
                img = tmpdir / f"p{i + 1}.png"
                if rapid:
                    _check_rapid_size(
                        ceil(page.rect.width * RENDER_DPI / 72),
                        ceil(page.rect.height * RENDER_DPI / 72),
                    )
                try:
                    pix = page.get_pixmap(dpi=RENDER_DPI)
                    _maybe_rotate(pix.tobytes("png"), img)
                    del pix
                finally:
                    if rapid:
                        # Release cached decoded PDF images between pages and invoices.
                        pymupdf.TOOLS.store_shrink(100)  # type: ignore[no-untyped-call]
                images.append(img)
        return images
    if rapid:
        with Image.open(path) as source:
            _check_rapid_size(*source.size)
    if rotate_180:
        out = tmpdir / f"rotated{path.suffix.lower()}"
        with Image.open(path) as im:
            im.rotate(180).save(out)
        return [out]
    return [path]


def _rapidocr_pages(
    path: Path, rotate_180: bool = False
) -> tuple[list[str], list[list[dict[str, Any]]]]:
    """Only one model load, page render and inference at a time per process."""
    if not _RAPID_LOCK.acquire(timeout=_RAPID_WAIT_SECONDS):
        raise ExtractionError("Scan reader is busy. Retry later or use manual entry.")
    try:
        return _read_rapid_pages(path, rotate_180)
    finally:
        _RAPID_LOCK.release()


def _rapid_engine() -> Any:
    from importlib import import_module

    global _RAPID_OCR
    if _RAPID_OCR is not None:
        return _RAPID_OCR
    try:
        rapid = import_module("rapidocr_onnxruntime")
    except ImportError as exc:
        raise ExtractionError(
            "OCR engine 'rapidocr' is configured but the "
            "rapidocr-onnxruntime package is not installed"
        ) from exc

    engine = rapid.RapidOCR(intra_op_num_threads=2, inter_op_num_threads=1)
    _bound_rapid_detector(engine.text_det)
    _RAPID_OCR = engine
    return _RAPID_OCR


def _read_rapid_pages(path: Path, rotate_180: bool) -> tuple[list[str], list[list[dict[str, Any]]]]:

    def recognize_cells(cells: list[Any]) -> list[tuple[str, float]]:
        # RapidOCR already provides a batched recognizer. Reuse its loaded
        # model on grayscale cells without another detection pass.
        import numpy as np

        results, _ = ocr.text_rec([np.asarray(cell.convert("RGB")) for cell in cells])
        return [(_normalize_ocr_text(str(row[0])), float(row[1])) for row in results]

    import tempfile

    with tempfile.TemporaryDirectory(prefix="ap-ocr-") as tmp:
        page_images = _render_page_images(path, Path(tmp), rotate_180, rapid=True)
        ocr = _rapid_engine()
        pages: list[str] = []
        words_by_page: list[list[dict[str, Any]]] = []
        checked_number = False
        checked_total = False
        checked_tax = False
        for source in page_images:
            img, angle, size = prepare_scan(source, Path(tmp) / "aligned.png")
            _release_rapid_scratch()
            result, _elapse = ocr(str(img))
            blocks: list[Block] = []
            for box, line_text, score in result or []:
                line_text = _normalize_ocr_text(str(line_text))
                quad = [[float(x), float(y)] for x, y in box]
                blocks.append((line_text, _split_line_to_words(line_text, quad, float(score))))
                if (
                    not checked_tax
                    and hasattr(ocr, "text_rec")
                    and re.match(r"Tax\s*\([0-9]{3}\)", line_text, re.IGNORECASE)
                ):
                    checked_tax = True
                    token = tax_evidence(img, line_text, quad, float(score), recognize_cells)
                    if token:
                        blocks[-1][1].append(token)
                if (
                    not checked_number
                    and hasattr(ocr, "text_rec")
                    and re.match(r"Invoice\s*(?:Number|No\.?)\s*:", line_text, re.IGNORECASE)
                ):
                    checked_number = True
                    token = number_evidence(img, line_text, quad, float(score), recognize_cells)
                    if token:
                        blocks[-1][1].append(token)
                if (
                    not checked_total
                    and hasattr(ocr, "text_rec")
                    and re.match(r"Total\s*:\s*\.", line_text, re.IGNORECASE)
                ):
                    checked_total = True
                    token = total_evidence(img, line_text, quad, float(score), recognize_cells)
                    if token:
                        blocks[-1][1].append(token)
            if blocks and hasattr(ocr, "text_rec"):
                blocks = recover_grid(
                    img,
                    blocks,
                    recognize_cells,
                    _join_split_rows,
                    previous_page=pages[-1] if pages else "",
                    page_number=len(pages) + 1,
                )
            words = [word for _, items in blocks for word in items]
            if (
                not rotate_180
                and len(page_images) == 1
                and not angle
                and sum(ch.isdigit() for w in words for ch in w["text"]) <= 2
                and faint_body(source, words)
            ):
                words[0]["faint_body"] = True
            pages.append("\n".join(text for text, _ in blocks))
            restore_boxes(words, angle, size)
            words_by_page.append(words)
        return pages, words_by_page


def _tesseract_words_to_text(words: list[dict[str, Any]]) -> str:
    """Rebuild page text from Tesseract word boxes.

    Words are clustered into lines by vertical centre (15 px at 200 DPI
    separates lines) and ordered left-to-right within a line.
    """
    if not words:
        return ""
    ordered = sorted(words, key=lambda w: (w["y0"], w["x0"]))
    lines: list[list[dict[str, Any]]] = []
    for word in ordered:
        y_center = (word["y0"] + word["y1"]) / 2
        if lines:
            last = lines[-1]
            last_y = sum((w["y0"] + w["y1"]) / 2 for w in last) / len(last)
            if abs(y_center - last_y) < 15:
                last.append(word)
                continue
        lines.append([word])
    result = []
    ordered_words = []
    for line in lines:
        row = sorted(line, key=lambda w: w["x0"])
        row = _printed_total(row)
        ordered_words.extend(row)
        result.append(_column_text(row))
    # Keep bbox lookup in the same reading order as the reconstructed text.
    words[:] = ordered_words
    return "\n".join(result)


def _printed_total(row: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Join an isolated thousands group on one baseline. Always require review."""
    if len(row) not in (3, 4):
        return row
    label = " ".join(str(w["text"]) for w in row[:-2])
    left, right = row[-2:]
    if not (
        re.fullmatch(r"(?:Grand\s+)?Total\s*:", label, re.IGNORECASE)
        and re.fullmatch(r"-?[0-9]{1,9}", left["text"])
        and re.fullmatch(r"[0-9]{3}\.[0-9]{2}", right["text"])
    ):
        return row
    height = min(left["y1"] - left["y0"], right["y1"] - right["y0"])
    if (
        height <= 0
        or not 0 <= right["x0"] - left["x1"] <= height / 2
        or abs(left["y1"] - right["y1"]) > height / 4
    ):
        return row
    return [
        *row[:-2],
        {
            "text": left["text"] + right["text"],
            "x0": left["x0"],
            "x1": right["x1"],
            "y0": min(left["y0"], right["y0"]),
            "y1": max(left["y1"], right["y1"]),
            "score": min(0.5, left.get("score", 0), right.get("score", 0)),
            "split_total": True,
        },
    ]


_PARTY = re.compile(r"^(?:Vendor|Supplier|Seller|From)\s*:\s*\S", re.IGNORECASE)
_NEXT_FIELD = re.compile(
    r"^(?:(?:Invoice\s+)?Date\s*:\s*(?:\d{4}-\d{2}-\d{2}|\d{2}/\d{2}/\d{4})"
    r"|(?:Invoice|PO)\s+(?:No\.?|Number)\s*:\s*\S+|Currency\s*:\s*[A-Z]{3})$",
    re.IGNORECASE,
)


def _column_text(line: list[dict[str, Any]]) -> str:
    """Separate horizontally aligned fields only at a clear printed gutter."""
    tokens = [str(word["text"]) for word in line]
    text = " ".join(tokens)
    if "|" in text or not _PARTY.match(text):
        return text
    for i in range(1, len(line)):
        left, right = line[i - 1], line[i]
        height = max(1, left["y1"] - left["y0"], right["y1"] - right["y0"])
        if right["x0"] - left["x1"] < 2 * height:
            continue
        party, field = " ".join(tokens[:i]), " ".join(tokens[i:])
        if _PARTY.match(party) and _NEXT_FIELD.fullmatch(field):
            return party + "\n" + field
    return text


def _tesseract_pages(
    path: Path, rotate_180: bool = False
) -> tuple[list[str], list[list[dict[str, Any]]]]:
    """Run Tesseract (system binary) over a PDF/image.

    ``tesseract <png> stdout --psm 6 tsv`` yields word boxes with a
    0-100 confidence; boxes are converted to the same per-word dict
    shape RapidOCR returns, so parsing and confidence capping are
    identical across engines. Raises ExtractionError when the binary
    is missing. Each page image gets a bounded run time
    (``_TESSERACT_TIMEOUT_SECONDS``) so a hung binary cannot block
    the upload request forever.
    """
    import csv
    import io
    import shutil
    import subprocess
    import tempfile

    if shutil.which("tesseract") is None:
        raise ExtractionError(
            "OCR engine 'tesseract' is configured but the tesseract "
            "binary is not installed (apt install tesseract-ocr)"
        )
    texts: list[str] = []
    words_by_page: list[list[dict[str, Any]]] = []
    # Shared document budget, including both scales. Never multiply by pages.
    reads_left = 16

    with tempfile.TemporaryDirectory(prefix="ap-tess-") as tmp:
        for image in _render_page_images(path, Path(tmp), rotate_180):
            image, angle, size = prepare_scan(image, Path(tmp) / "aligned.png")
            try:
                proc = subprocess.run(
                    [
                        "tesseract",
                        str(image),
                        "stdout",
                        "--psm",
                        str(settings.tesseract_psm),
                        "tsv",
                    ],
                    capture_output=True,
                    text=True,
                    check=True,
                    timeout=_TESSERACT_TIMEOUT_SECONDS,
                )
            except subprocess.TimeoutExpired as exc:
                raise ExtractionError(
                    f"tesseract timed out after {_TESSERACT_TIMEOUT_SECONDS}s"
                    f" on {image.name}; the file needs manual entry"
                ) from exc
            words: list[dict[str, Any]] = []
            reader = csv.DictReader(io.StringIO(proc.stdout), delimiter="\t")
            for row in reader:
                text = (row.get("text") or "").strip()
                if not text or int(row.get("level", "0")) != 5:
                    continue
                try:
                    conf = float(row["conf"]) / 100.0
                except (KeyError, ValueError):
                    conf = 0.0
                words.append(
                    {
                        "text": _normalize_ocr_text(text),
                        "source_row": (
                            row.get("block_num"),
                            row.get("par_num"),
                            row.get("line_num"),
                        ),
                        "x0": float(row["left"]),
                        "y0": float(row["top"]),
                        "x1": float(row["left"]) + float(row["width"]),
                        "y1": float(row["top"]) + float(row["height"]),
                        "score": max(0.0, min(1.0, conf)),
                    }
                )
            reads_left = confirm_skus(image, words, read_code, reads_left)
            texts.append(_tesseract_words_to_text(words))
            restore_boxes(words, angle, size)
            words_by_page.append(words)
    return texts, words_by_page


def _normalize_ocr_text(text: str) -> str:
    """NFKC-normalise recognised text.

    OCR commonly returns full-width punctuation/digits (``）`` for ``)``,
    ``１２３`` for ``123``). NFKC maps those to their ASCII equivalents
    before parsing, so a mis-shaped glyph does not change the value.
    This is character-shape normalisation only — it never alters,
    guesses, or drops content.
    """
    import unicodedata

    text = unicodedata.normalize("NFKC", text)
    # CJK vertical stroke read as a table separator (NFKC leaves it).
    return text.replace("\u4e28", "|")


def _join_split_rows(pages: list[str]) -> list[str]:
    """Re-join OCR line-segmentation splits in table rows.

    OCR often detects a row's first cell (e.g. the SKU) as its own line,
    leaving the rest of the row on the next line. Merge such a pair so
    the row parser sees one row. Two shapes are handled:

    - bare token first line: no "|" and no ":", next line has >= 2 "|".
      EXCEPT a bare line that is exactly "SKU": that is the table
      header's orphaned first cell (ocr-errors-052), and merging it
      with the first data row corrupts the row into a header-looking
      line the parser then skips. Left alone, the lone "SKU" is
      skipped as the header and the data row parses normally.
    - trailing-pipe first line: the row is cut mid-cell (e.g.
      ``MS-PLT MS Plate10mm|71|8500.00|`` with the amount + tax% on
      the next line ``603500.00 |18%`` — seen on scan-012, where the
      lost row produced spurious TOTAL_MISMATCH + TAX_MISMATCH).
      A complete row never ends with "|", so the fragment is
      unambiguous; the next line must not be a label (no ":") and
      must start with a digit or contain "|" (a numeric continuation).
    - orphan tax% line: the row is complete except its rate, which
      lands alone on the next line (``|18%``, ``18%``, or ``)|18%``
      where OCR read the pipe as a parenthesis — seen on
      ocr-errors-056/058, where both rows of both invoices were
      dropped, so no price finding could fire). The orphan joins the
      row above it; the row above must look like a row fragment
      (contains "|", no label ":", does not already end with "%").

    A row can split across three or more lines (SKU / description /
    numbers), so the pass repeats to a fixpoint — each merge shortens
    the page, so it always terminates. Word boxes are untouched —
    bbox lookup works on the original words.
    """
    out: list[str] = []
    for page in pages:
        lines = page.splitlines()
        while True:
            merged: list[str] = []
            changed = False
            i = 0
            while i < len(lines):
                line = lines[i]
                nxt = lines[i + 1] if i + 1 < len(lines) else ""
                orphan_tax = (
                    bool(merged)
                    and _ORPHAN_TAX.match(line.strip()) is not None
                    and "|" in merged[-1]
                    and ":" not in merged[-1]
                    and not merged[-1].rstrip().endswith("%")
                )
                if orphan_tax:
                    # Append the bare rate ("18%"): strip the stray
                    # leading characters OCR read for the pipe, so no
                    # glyph lands in an amount cell.
                    merged[-1] = merged[-1] + " " + re.sub(r"^[^\da-zA-Z]+", "", line.strip())
                    changed = True
                    i += 1
                    continue
                bare_token_split = (
                    line.strip()
                    and "|" not in line
                    and ":" not in line
                    and line.strip().upper() != "SKU"
                    # A rate fragment ("」18%") is not a SKU: without
                    # this guard the bare-token rule merged it with the
                    # next row, fabricating sku "」18%" and spurious
                    # TAX/TOTAL mismatches (ocr-errors-053).
                    and _ORPHAN_TAX.match(line.strip()) is None
                    and nxt.count("|") >= 2
                )
                trailing_pipe_split = (
                    line.rstrip().endswith("|")
                    and nxt.strip()
                    and ":" not in nxt
                    and (nxt.lstrip()[:1].isdigit() or "|" in nxt)
                )
                if bare_token_split or trailing_pipe_split:
                    merged.append(line + " " + nxt)
                    changed = True
                    i += 2
                else:
                    merged.append(line)
                    i += 1
            lines = merged
            if not changed:
                break
        out.append("\n".join(recover_separators(row) for row in lines))
    return out


def _split_line_to_words(text: str, quad: list[list[float]], score: float) -> list[dict[str, Any]]:
    """Split one recognised line into word entries.

    PaddleOCR returns one box per text line/segment, but the parser's
    bbox lookup is token-wise, so each word gets its own entry. The
    line box is divided horizontally in proportion to character length
    (a standard approximation; the score is inherited from the line).
    """
    words = text.split()
    if not words:
        return []
    xs = [p[0] for p in quad]
    ys = [p[1] for p in quad]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    total = sum(len(w) for w in words)
    out: list[dict[str, Any]] = []
    cursor = x0
    width = max(x1 - x0, 1.0)
    for word in words:
        share = width * (len(word) / total) if total else width / len(words)
        out.append(
            {
                "text": word,
                "x0": round(cursor, 2),
                "y0": round(y0, 2),
                "x1": round(cursor + share, 2),
                "y1": round(y1, 2),
                "score": float(score),
            }
        )
        cursor += share
    return out


def _paddleocr_pages(
    path: Path, rotate_180: bool = False
) -> tuple[list[str], list[list[dict[str, Any]]]]:
    """Run local PaddleOCR (PP-OCRv5) over a PDF or image file.

    PDFs are rasterised page-by-page with PyMuPDF first: that keeps
    per-page control and works the same for PDFs and images. Raises
    ExtractionError when the ``paddleocr`` package is not installed.
    """
    try:
        # Bare ignore on purpose: paddleocr is an optional, lazily
        # imported engine — absent from the lock-managed venv (error
        # import-not-found) but present-but-untyped when installed for
        # OCR comparisons (error import-untyped). Either code alone
        # fails lint in the other environment.
        from paddleocr import PaddleOCR  # type: ignore
    except ImportError as exc:
        raise ExtractionError(
            "OCR engine 'paddleocr' is configured but the paddleocr package is not installed"
        ) from exc
    global _PADDLE_OCR
    if _PADDLE_OCR is None:
        _PADDLE_OCR = PaddleOCR()
    ocr = _PADDLE_OCR

    import tempfile

    with tempfile.TemporaryDirectory(prefix="ap-ocr-") as tmp:
        page_images = _render_page_images(path, Path(tmp), rotate_180)
        pages: list[str] = []
        words_by_page: list[list[dict[str, Any]]] = []
        for img in page_images:
            results = ocr.predict(str(img))
            texts: list[str] = []
            words: list[dict[str, Any]] = []
            for res in results or []:
                rec_texts = res.get("rec_texts") or []
                rec_scores = res.get("rec_scores") or []
                rec_polys = res.get("rec_polys") or res.get("dt_polys") or []
                for j, line_text in enumerate(rec_texts):
                    line_text = _normalize_ocr_text(str(line_text))
                    texts.append(line_text)
                    score = float(rec_scores[j]) if j < len(rec_scores) else 0.0
                    quad = (
                        [[float(x), float(y)] for x, y in rec_polys[j]]
                        if j < len(rec_polys)
                        else [[0.0, 0.0], [1.0, 0.0], [1.0, 1.0], [0.0, 1.0]]
                    )
                    words.extend(_split_line_to_words(line_text, quad, score))
            pages.append("\n".join(texts))
            words_by_page.append(words)
        return pages, words_by_page


def ocr_pages(
    path: Path | str, rotate_180: bool = False
) -> tuple[list[str], list[list[dict[str, Any]]]]:
    """OCR a PDF or image file into (page texts, words per page).

    Dispatches on ``settings.ocr_engine``. Raises ExtractionError when
    OCR is disabled (``text_layer``) or the configured engine is not
    available. With ``rotate_180`` the renders are rotated before
    recognition (the upside-down-scan retry).
    """
    engine = settings.ocr_engine.strip().lower()
    if engine in ("", "text_layer", "none"):
        raise ExtractionError(
            "no readable text in document and OCR is not enabled "
            "(set OCR_ENGINE=rapidocr or OCR_ENGINE=tesseract)"
        )
    if engine == "paddleocr":
        return _paddleocr_pages(Path(path), rotate_180)
    if engine == "rapidocr":
        return _rapidocr_pages(Path(path), rotate_180)
    if engine == "tesseract":
        return _tesseract_pages(Path(path), rotate_180)
    raise ExtractionError(f"OCR engine '{engine}' is not supported")


def apply_ocr_confidence(
    extraction: InvoiceExtraction, words_by_page: list[list[dict[str, Any]]]
) -> InvoiceExtraction:
    """Cap each field's confidence by the OCR score of its source words.

    For every field with a value, the words matching the value's tokens
    contribute their mean recognition score; the field confidence
    becomes ``parse_confidence * mean_score``. Fields whose value cannot
    be found among the OCR words keep their parse confidence (the parser
    already scored them 0.5 GUESSED at best without a label match).
    """
    all_words = [w for page in words_by_page for w in page]
    if not all_words:
        return extraction

    def norm_token(text: str) -> str:
        """Normalise a token for lookup.

        Money values are quantised to 4dp by the parser
        (``Decimal('11800.0000')``) while OCR words keep the printed form
        (``11800.00``); normalising both through Decimal makes them match.
        Non-numeric tokens pass through lowercased.
        """
        cleaned = text.replace(",", "").lower()
        try:
            from decimal import Decimal, InvalidOperation

            return format(Decimal(cleaned).normalize(), "f")
        except (InvalidOperation, ValueError):
            return cleaned

    index: dict[str, list[float]] = {}
    for w in all_words:
        index.setdefault(norm_token(str(w["text"])), []).append(float(w.get("score", 0.0)))

    def mean_score_for(value: object) -> float | None:
        if value is None:
            return None
        tokens = [norm_token(t) for t in str(value).split()]
        scores = [s for t in tokens for s in index.get(t, [])]
        if not scores:
            return None
        return sum(scores) / len(scores)

    def cap(field: str, value: object) -> None:
        mean = mean_score_for(value)
        if mean is None or field not in extraction.field_confidence:
            return
        extraction.field_confidence[field] = round(extraction.field_confidence[field] * mean, 4)

    for field in (
        "vendor_name",
        "invoice_number",
        "po_number",
        "invoice_date",
        "currency",
        "subtotal",
        "tax_total",
        "total",
    ):
        cap(field, getattr(extraction, field, None))
    for line in extraction.lines or []:
        for field in ("sku", "description", "qty", "unit_price", "amount"):
            cap(f"lines.{line.line_no}.{field}", getattr(line, field, None))
    if any(word.get("cell_read") for word in all_words):
        # A second reading is evidence for an operator. Even very confident
        # glyphs cannot automatically clear a previously incomplete table.
        for key, value in extraction.field_confidence.items():
            if key.startswith("lines."):
                extraction.field_confidence[key] = min(value, 0.5)
    for page_no, page in enumerate(words_by_page):
        for word in page:
            if "source_tax" in word and extraction.tax_total is None:
                labels = [
                    line.strip()
                    for line in extraction.raw_text.splitlines()
                    if re.match(
                        r"^\s*(?:Tax|GST|Sales\s+Tax|WHT|Withholding)\b", line, re.IGNORECASE
                    )
                    and not re.fullmatch(r"\s*Tax\s+Invoice\s*", line, re.IGNORECASE)
                ]
                if labels == [word["source_tax"]]:
                    extraction.tax_total = _money(word["text"])
                    extraction.field_confidence["tax_total"] = 0.5
                    extraction.field_bbox["tax_total"] = {
                        "page": page_no,
                        **{key: word[key] for key in ("x0", "x1", "y0", "y1")},
                    }
            if "source_total" in word and extraction.total is None:
                totals = [
                    line.strip()
                    for line in extraction.raw_text.splitlines()
                    if re.match(r"^\s*(?:Grand\s*)?Tota[l1]\b", line, re.IGNORECASE)
                ]
                if totals == [word["source_total"]]:
                    extraction.total = _money(word["text"])
                    extraction.field_confidence["total"] = 0.5
                    extraction.field_bbox["total"] = {
                        "page": page_no,
                        **{key: word[key] for key in ("x0", "x1", "y0", "y1")},
                    }
            if "source_number" in word and word["source_number"] == extraction.invoice_number:
                extraction.invoice_number = word["text"]
                extraction.field_bbox["invoice_number"] = {
                    "page": page_no,
                    **{key: word[key] for key in ("x0", "x1", "y0", "y1")},
                }
                extraction.field_confidence["invoice_number"] = min(
                    extraction.field_confidence.get("invoice_number", 0.0), 0.5
                )
    for word in all_words:
        if word.get("split_total") and "total" in extraction.field_confidence:
            extraction.field_confidence["total"] = min(
                extraction.field_confidence["total"], float(word["score"])
            )
    return extraction


_URDU_LABELS = {
    "انوائس نمبر": "Invoice Number",
    "بل نمبر": "Invoice Number",
    "تاریخ": "Date",
    "انوائس کی تاریخ": "Invoice Date",
    "کرنسی": "Currency",
    "ٹیکس": "Tax",
    "کل رقم": "Total",
    "میزان": "Total",
    "مجموعی رقم": "Total",
    "سپلائر": "Vendor",
    "آرڈر نمبر": "PO Number",
}
_DIGITS = str.maketrans("۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩٫٬", "01234567890123456789.,")
_LOCAL_TEXT = re.compile(r"[\u0600-\u06ff]")


def _is_total(text: str) -> bool:
    label = " ".join(text.split())
    return _URDU_LABELS.get(label) == "Total" or label.casefold() in {
        "total",
        "invoice total",
        "grand total",
    }


def _bilingual_copy(pages: list[str]) -> tuple[list[str], bool]:
    """Translate only whole field labels. Keep the original OCR word boxes intact."""
    output = []
    for page in pages:
        if (
            not _LOCAL_TEXT.search(page)
            and "|" not in page
            and not re.search(r"(?im)^ *(?:(?:grand|invoice) +)?total *[:：]? *\r?\n", page)
        ):
            output.append(page)
            continue
        lines: list[str] = []
        pending = ""
        for original in page.split("\n"):
            original = original.strip("\u200e\u200f\u061c").replace("：", ":")
            stripped = original.strip()
            if pending and re.fullmatch(r"[۰-۹٠-٩0-9.,٫٬]{1,24}", stripped):
                lines[-1] = "Total:" + stripped.translate(_DIGITS)
                pending = ""
                continue
            pending = stripped if _is_total(stripped.removesuffix(":")) else ""
            key, sep, value = original.partition(":")
            if not sep and original.count("|") == 1:
                left, _, right = original.partition("|")
                if _is_total(right) and not _is_total(left):
                    left, right = right, left
                if _is_total(left) and re.fullmatch(r"[۰-۹٠-٩0-9.,٫٬]{1,24}", right.strip()):
                    original = "Total:" + right.strip()
            if (
                sep
                and _URDU_LABELS.get(value.strip()) == "Total"
                and re.fullmatch(r"[۰-۹٠-٩0-9.,٫٬]{1,24}", key.strip())
            ):
                key, value = value, key
            label = " ".join(key.split())
            if sep and label in _URDU_LABELS:
                original = _URDU_LABELS[label] + ":" + value
            lines.append(original.translate(_DIGITS))
        output.append("\n".join(lines))
    return output, output != pages


def _parse_ocr_pages(
    pages: list[str], words_by_page: list[list[dict[str, Any]]]
) -> InvoiceExtraction:
    """Join split rows, parse, and cap confidence for one OCR pass."""
    pages, translated = _bilingual_copy(pages)
    pages = _join_split_rows(pages)
    extraction = parse_invoice_text(pages, words_by_page, method="ocr")
    apply_ocr_confidence(extraction, words_by_page)
    if translated:
        totals = {
            line.partition(":")[2].strip()
            for page in pages
            for line in page.splitlines()
            if line.partition(":")[0].strip().casefold()
            in {"total", "grand total", "invoice total"}
            and ":" in line
        }
        if len(totals) > 1 or any(re.search(r"[\u202a-\u202e\u2066-\u2069]", v) for v in totals):
            extraction.total = None
            extraction.field_confidence["total"] = 0.0
        for field, confidence in extraction.field_confidence.items():
            extraction.field_confidence[field] = min(confidence, 0.5)
    return extraction


def _ocr_pass(pdf_path: Path, rotate_180: bool) -> InvoiceExtraction:
    """One OCR pass: recognise, join split rows, parse, cap confidence."""
    pages, words_by_page = ocr_pages(pdf_path, rotate_180=rotate_180)
    if not any(page.strip() for page in pages):
        raise ExtractionError(
            "OCR found no readable text in the document. "
            "Please rescan the original at 200 DPI or higher."
        )
    result = _parse_ocr_pages(pages, words_by_page)
    if (
        any(word.get("faint_body") for page in words_by_page for word in page)
        and not result.lines
        and result.invoice_number is None
        and result.total is None
        and result.vendor_name is None
    ):
        raise ExtractionError(
            "Faint invoice body. Please rescan the original at 200 DPI or higher."
        )
    result.rotated_180 = rotate_180
    return result


def extract_invoice_ocr(path: Path | str) -> InvoiceExtraction:
    """Extract structured fields from a scanned PDF or image via OCR.

    When the first pass finds no invoice fields, the renders are
    rotated 180 degrees and OCR runs once more — an upside-down scan
    (photo, or a PDF whose rotation metadata the render already
    applied) reads as garbage upright, but reads cleanly rotated.
    The same retry runs when the first pass reads the header fields
    but no line items: upside-down OCR returns lines bottom-to-top,
    so the table header comes after its rows and the table never
    opens — the retry is kept only if it parses lines, so an upright
    document is never replaced by its rotated misread. The retry
    never invents fields: its parse must still pass
    ``assert_invoice_like``. Engine errors and empty OCR output do
    not trigger a retry.

    Raises ExtractionError when OCR is disabled/unavailable, the document
    has no recognisable text, or no invoice fields are found.
    """
    from ap_invoice.extraction._parse import assert_invoice_like

    pdf_path = Path(path)
    if not pdf_path.exists():
        raise FileNotFoundError(f"invoice file not found: {pdf_path}")
    extraction = _ocr_pass(pdf_path, rotate_180=False)
    try:
        assert_invoice_like(extraction)
    except ExtractionError:
        # A failed engine call must keep its original error. Only a completed
        # orientation retry with no core fields warrants this guidance.
        retry = _ocr_pass(pdf_path, rotate_180=True)
        try:
            assert_invoice_like(retry)
        except ExtractionError as exc:
            raise ExtractionError(
                "No invoice fields were readable in either orientation. "
                "Please rescan the original at 200 DPI or higher."
            ) from exc
        return retry
    if not extraction.lines:
        try:
            retry = _ocr_pass(pdf_path, rotate_180=True)
            assert_invoice_like(retry)
        except ExtractionError:
            return extraction
        if retry.lines:
            return retry
    return extraction
