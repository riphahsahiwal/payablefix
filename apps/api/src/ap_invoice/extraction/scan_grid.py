"""Bounded second reading of an incomplete OCR table with visible pipe separators."""

from collections.abc import Callable
from decimal import Decimal
from itertools import groupby, pairwise
from pathlib import Path
from typing import Any

from PIL import Image

from ap_invoice.extraction._parse import parse_invoice_text
from ap_invoice.extraction.scan_rows import _CASH, _QTY, _RATE

type Block = tuple[str, list[dict[str, Any]]]
type Box = tuple[int, int, int, int]
type Reader = Callable[[list[Image.Image]], list[tuple[str, float]]]


def _spans(profile: bytes) -> list[tuple[int, int]]:
    spans = []
    start = 0
    for ink, run in groupby(profile, key=bool):
        end = start + sum(1 for _ in run)
        if ink:
            spans.append((start, end))
        start = end
    return spans


def _boxes(gray: Image.Image) -> list[list[Box]]:
    # Require five separate full-height vertical strokes on every row,
    # including the header. Reject clipped, oversized or ambiguous cells.
    mask = gray.point(lambda value: 255 if value < 135 else 0)
    rows: list[list[Box]] = []
    horizontal = mask.resize((1, mask.height), Image.Resampling.BOX).tobytes()
    for top, bottom in _spans(horizontal):
        h = bottom - top
        if not 12 < h < 100:
            continue
        band = mask.crop((0, top, mask.width, bottom))
        profile = band.resize((band.width, 1), Image.Resampling.BOX).tobytes()
        runs = _spans(profile)
        bars = [(x, y) for x, y in runs if y - x < 0.18 * h and max(profile[x:y]) >= 222]
        if len(bars) != 5:
            continue
        padding = max(2, h // 10)
        cuts = [(0, runs[0][0] - 2 * padding), *bars, (runs[-1][1] + 2 * padding, 0)]
        row = []
        for (_, start), (end, _) in pairwise(cuts):
            x0, x1 = start + padding, end - padding
            if (
                x0 < 0
                or x1 > gray.width
                or top < 2
                or bottom + 2 > gray.height
                or not h // 3 <= x1 - x0 <= 24 * h
                or not any(profile[x0:x1])
            ):
                return []
            row.append((x0, top - 2, x1, bottom + 2))
        if rows and (
            len(rows) >= 25 or top - rows[-1][0][3] > 3 * h or abs(row[0][0] - rows[0][0][0]) > h
        ):
            return []
        rows.append(row)
    return rows


def valid_cells(tokens: list[str]) -> bool:
    sku, desc, qty, unit, amount, rate = tokens
    return bool(
        sku
        and len(sku.split()) == 1
        and desc
        and _QTY.fullmatch(qty)
        and _CASH.fullmatch(unit)
        and _CASH.fullmatch(amount)
        and _RATE.fullmatch(rate)
        and Decimal(rate[:-1]) <= 100
        and Decimal(qty) * Decimal(unit) == Decimal(amount)
    )


def recover_grid(
    source: Path,
    blocks: list[Block],
    recognize: Reader,
    join_rows: Callable[[list[str]], list[str]] | None = None,
) -> list[Block]:
    """Replace only a complete confirmed grid, preserving existing valid rows in order."""
    with Image.open(source) as image:
        if image.width * image.height > 24_000_000:
            return blocks
        gray = image.convert("L")
    rows = _boxes(gray)
    if len(rows) < 2:
        return blocks

    def pages(parts: list[Block]) -> list[str]:
        text = ["\n".join(t for t, _ in parts)]
        return join_rows(text) if join_rows else text

    old = parse_invoice_text(pages(blocks), method="ocr").lines
    if len(old) >= len(rows) - 1:
        return blocks
    top, bottom = rows[0][0][1], rows[-1][0][3]
    before, after = [], []
    for block in blocks:
        text, words = block
        if not words:
            return blocks
        y = (words[0]["y0"] + words[0]["y1"]) / 2
        if y < top:
            before.append(block)
        elif y > bottom:
            after.append(block)
        elif ":" in text and "|" not in text:
            return blocks
    boxes = [box for row in rows for box in row]
    if sum((r - l) * (b - t) for l, t, r, b in boxes) > 3_000_000:
        return blocks
    results = recognize([gray.crop(box) for box in boxes])
    if len(results) != len(boxes):
        return blocks
    rebuilt: list[Block] = []
    for i, row in enumerate(rows):
        cells = results[i * 6 : i * 6 + 6]
        tokens = [text.strip() for text, _ in cells]
        if any(not v or "|" in v or ":" in v or len(v.splitlines()) != 1 for v in tokens):
            return blocks
        if any(not 0.50 <= score <= 1.0 for _, score in cells):
            return blocks
        if i == 0:
            names = ["".join(v.lower().split()) for v in tokens]
            if names[0] != "sku" or names[2:] != ["qty", "unitprice", "amount", "tax%"]:
                return blocks
        elif not valid_cells(tokens):
            return blocks
        words = [
            {
                "text": v,
                "score": float(score),
                "x0": l,
                "y0": t,
                "x1": r,
                "y1": b,
                "cell_read": True,
            }
            for v, (_, score), (l, t, r, b) in zip(tokens, cells, row, strict=True)
        ]
        rebuilt.append((" | ".join(tokens), words))
    candidate = before + rebuilt + after
    parsed = parse_invoice_text(pages(candidate), method="ocr").lines
    if len(parsed) != len(rows) - 1:
        return blocks
    # Respect row multiplicity, including legitimate repeats of the same SKU.
    remaining = iter(parsed)
    for prior in old:
        if not any(
            (prior.sku, prior.qty, prior.unit_price, prior.amount)
            == (line.sku, line.qty, line.unit_price, line.amount)
            and (prior.tax_rate is None or prior.tax_rate == line.tax_rate)
            for line in remaining
        ):
            return blocks
    return candidate
