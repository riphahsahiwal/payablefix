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

from pathlib import Path
from typing import Any

from ap_invoice.config import settings
from ap_invoice.extraction._parse import parse_invoice_text
from ap_invoice.extraction.errors import ExtractionError
from ap_invoice.extraction.schemas import InvoiceExtraction

# PaddleOCR detection quads are [[x, y], ...] in image pixels; rendered
# PDF pages are rasterised at this DPI so bboxes are in the same
# coordinate space the parser expects (points at 72 DPI would need
# rescaling — we keep image pixels and note the space in field_bbox).
RENDER_DPI = 200

_PADDLE_OCR = None  # lazy singleton: model load is slow (~seconds)
_RAPID_OCR = None  # lazy singleton


def _render_page_images(path: Path, tmpdir: Path) -> list[Path]:
    """Rasterise a PDF (one PNG per page) or return [path] for images."""
    import pymupdf

    if path.suffix.lower() == ".pdf":
        images: list[Path] = []
        with pymupdf.open(path) as doc:  # type: ignore[no-untyped-call]
            for i, page in enumerate(doc):
                img = tmpdir / f"p{i + 1}.png"
                page.get_pixmap(dpi=RENDER_DPI).save(img)
                images.append(img)
        return images
    return [path]


def _rapidocr_pages(path: Path) -> tuple[list[str], list[list[dict[str, Any]]]]:
    """Run RapidOCR (PP-OCR models via ONNX Runtime) over a PDF/image."""
    try:
        from rapidocr_onnxruntime import RapidOCR  # type: ignore[import-untyped]
    except ImportError as exc:
        raise ExtractionError(
            "OCR engine 'rapidocr' is configured but the "
            "rapidocr-onnxruntime package is not installed"
        ) from exc

    global _RAPID_OCR
    if _RAPID_OCR is None:
        _RAPID_OCR = RapidOCR()
    ocr = _RAPID_OCR

    import tempfile

    with tempfile.TemporaryDirectory(prefix="ap-ocr-") as tmp:
        page_images = _render_page_images(path, Path(tmp))
        pages: list[str] = []
        words_by_page: list[list[dict[str, Any]]] = []
        for img in page_images:
            result, _elapse = ocr(str(img))
            texts: list[str] = []
            words: list[dict[str, Any]] = []
            for box, line_text, score in result or []:
                line_text = _normalize_ocr_text(str(line_text))
                texts.append(line_text)
                quad = [[float(x), float(y)] for x, y in box]
                words.extend(_split_line_to_words(line_text, quad, float(score)))
            pages.append("\n".join(texts))
            words_by_page.append(words)
        return pages, words_by_page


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
                bare_token_split = (
                    line.strip()
                    and "|" not in line
                    and ":" not in line
                    and line.strip().upper() != "SKU"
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
        out.append("\n".join(lines))
    return out


def _split_line_to_words(
    text: str, quad: list[list[float]], score: float
) -> list[dict[str, Any]]:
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


def _paddleocr_pages(path: Path) -> tuple[list[str], list[list[dict[str, Any]]]]:
    """Run local PaddleOCR (PP-OCRv5) over a PDF or image file.

    PDFs are rasterised page-by-page with PyMuPDF first: that keeps
    per-page control and works the same for PDFs and images. Raises
    ExtractionError when the ``paddleocr`` package is not installed.
    """
    try:
        from paddleocr import PaddleOCR  # type: ignore[import-untyped]
    except ImportError as exc:
        raise ExtractionError(
            "OCR engine 'paddleocr' is configured but the paddleocr "
            "package is not installed"
        ) from exc
    global _PADDLE_OCR
    if _PADDLE_OCR is None:
        _PADDLE_OCR = PaddleOCR()
    ocr = _PADDLE_OCR

    import tempfile

    with tempfile.TemporaryDirectory(prefix="ap-ocr-") as tmp:
        page_images = _render_page_images(path, Path(tmp))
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


def ocr_pages(path: Path | str) -> tuple[list[str], list[list[dict[str, Any]]]]:
    """OCR a PDF or image file into (page texts, words per page).

    Dispatches on ``settings.ocr_engine``. Raises ExtractionError when
    OCR is disabled (``text_layer``) or the configured engine is not
    available.
    """
    engine = settings.ocr_engine.strip().lower()
    if engine in ("", "text_layer", "none"):
        raise ExtractionError(
            "no readable text in document and OCR is not enabled "
            "(set OCR_ENGINE=rapidocr)"
        )
    if engine == "paddleocr":
        return _paddleocr_pages(Path(path))
    if engine == "rapidocr":
        return _rapidocr_pages(Path(path))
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
        index.setdefault(norm_token(str(w["text"])), []).append(
            float(w.get("score", 0.0))
        )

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
        extraction.field_confidence[field] = round(
            extraction.field_confidence[field] * mean, 4
        )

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
    for i, line in enumerate(extraction.lines or []):
        for field in ("sku", "description", "qty", "unit_price", "amount"):
            cap(f"lines.{i}.{field}", getattr(line, field, None))
    return extraction


def extract_invoice_ocr(path: Path | str) -> InvoiceExtraction:
    """Extract structured fields from a scanned PDF or image via OCR.

    Raises ExtractionError when OCR is disabled/unavailable, the document
    has no recognisable text, or no invoice fields are found.
    """
    from ap_invoice.extraction._parse import assert_invoice_like

    pdf_path = Path(path)
    if not pdf_path.exists():
        raise FileNotFoundError(f"invoice file not found: {pdf_path}")
    pages, words_by_page = ocr_pages(pdf_path)
    if not any(page.strip() for page in pages):
        raise ExtractionError("OCR found no readable text in the document")
    pages = _join_split_rows(pages)
    extraction = parse_invoice_text(pages, words_by_page, method="ocr")
    apply_ocr_confidence(extraction, words_by_page)
    assert_invoice_like(extraction)
    return extraction
