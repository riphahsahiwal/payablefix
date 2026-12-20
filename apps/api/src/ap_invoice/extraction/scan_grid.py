"""Bounded second reading of an incomplete OCR table with visible pipe separators."""

import re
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

_DOTTED_TOTAL = re.compile(r"Total\s*:\s*\.([0-9]{1,12}\.[0-9]{2})", re.ASCII | re.IGNORECASE)


def _spans(profile: bytes) -> list[tuple[int, int]]:
    spans = []
    start = 0
    for ink, run in groupby(profile, key=bool):
        end = start + sum(1 for _ in run)
        if ink:
            spans.append((start, end))
        start = end
    return spans


def tax_evidence(
    source: Path, text: str, quad: list[list[float]], score: float, recognize: Reader
) -> dict[str, Any] | None:
    """Read a tax amount when a digit may have displaced a percent sign.

    Two wider views must show the percent sign and agree with every
    amount digit. Never recover a rate or change the original transcript.
    """
    match = re.fullmatch(
        r"Tax\s*\(([0-9]{2})[0-9]\)\s*:\s*([0-9]{1,12}\.[0-9]{2})",
        text,
        re.ASCII | re.IGNORECASE,
    )
    if not match or not 0.8 <= score <= 1:
        return None
    rate, amount = match.groups()
    xs, ys = [int(p[0]) for p in quad], [int(p[1]) for p in quad]
    left, top, right, bottom = min(xs), min(ys), max(xs), max(ys)
    if not (12 <= bottom - top <= 100 and 40 <= right - left <= 2000):
        return None
    with Image.open(source) as page:
        if min(left, page.width - right) < 14 or min(top, page.height - bottom) < 8:
            return None
        band = page.crop((left, top, right, bottom)).convert("L")
        profile = band.point(lambda v: 255 if v < 145 else 0).resize(
            (band.width, 1), Image.Resampling.BOX
        )
        spans = _spans(profile.tobytes())
        # Nine label glyphs, including the colon, then the complete amount.
        if len(spans) != 9 + len(amount) or spans[9][0] - spans[8][1] < 5:
            return None
        crops = [
            page.crop((left - dx, top - dy, right + dx, bottom + dy)).convert("L")
            for dx, dy in ((8, 8), (12, 6), (14, 5))
        ]
    votes = recognize(crops)
    label = re.compile(rf"Tax\s*\({rate}%\)\s*:\s*{re.escape(amount)}", re.ASCII | re.IGNORECASE)
    if len(votes) != len(crops):
        return None
    confirmed = 0
    for value, confidence in votes:
        if not 0 <= confidence <= 1:
            return None
        if label.fullmatch(value):
            confirmed += int(confidence >= 0.91)
        elif value.replace(" ", "").casefold() != text.replace(" ", "").casefold():
            return None
    if confirmed < 2:
        return None
    return {
        "text": amount,
        "source_tax": text,
        "score": 0.5,
        "x0": left + spans[9][0],
        "x1": left + spans[-1][1],
        "y0": top,
        "y1": bottom,
    }


def total_evidence(
    source: Path, text: str, quad: list[list[float]], score: float, recognize: Reader
) -> dict[str, Any] | None:
    """Confirm an extra speck after 'Total:' using two isolated readings.

    Accept only an intact decimal with a separate glyph for every character.
    Never infer a missing digit, sign or decimal position from the other fields.
    """
    match = _DOTTED_TOTAL.fullmatch(text)
    if not match or not 0.5 <= score < 1:
        return None
    amount = match[1]
    xs, ys = [int(p[0]) for p in quad], [int(p[1]) for p in quad]
    left, top, right, bottom = min(xs), min(ys), max(xs), max(ys)
    height = bottom - top
    if not (12 <= height <= 100 and 40 <= right - left <= 2000):
        return None
    with Image.open(source) as page:
        if left < 0 or top < 2 or bottom + 2 > page.height or right + 4 > page.width:
            return None
        band = page.crop((left, top, right, bottom)).convert("L")
        profile = band.point(lambda v: 255 if v < 135 else 0).resize(
            (band.width, 1), Image.Resampling.BOX
        )
        spans = _spans(profile.tobytes())
        # Require five letters and the colon, followed by a clear gutter.
        if len(spans) != 6 + len(amount) or spans[6][0] - spans[5][1] < max(8, height / 3):
            return None
        x = left + spans[6][0]
        crops = [
            page.crop((x - dx, top - dy, right + dx, bottom + dy)).convert("L")
            for dx, dy in ((2, 1), (4, 2))
        ]
    votes = recognize(crops)
    if len(votes) != 2 or not all(
        value == amount and 0.99 <= confidence <= 1 and confidence > score
        for value, confidence in votes
    ):
        return None
    return {
        "text": amount,
        "source_total": text,
        "score": 0.5,
        "x0": x,
        "x1": left + spans[-1][1],
        "y0": top,
        "y1": bottom,
    }


def number_evidence(
    source: Path, text: str, quad: list[list[float]], score: float, recognize: Reader
) -> dict[str, Any] | None:
    """Read a mixed-case identifier separately from an adjoining label.

    Never force uppercase or alter digits. Keep the initial text available to
    reviewers and require a clearly separated crop with two stronger readings.
    """
    match = re.fullmatch(
        r"Invoice\s*(?:Number|No\.?)\s*:\s*([A-Za-z0-9/-]{3,32})", text, re.IGNORECASE | re.ASCII
    )
    if not match or not 0.5 <= score < 1:
        return None
    value = match[1]
    if value.isupper() or value.islower() or not any(c.isdigit() for c in value):
        return None
    xs, ys = [int(p[0]) for p in quad], [int(p[1]) for p in quad]
    left, top, right, bottom = min(xs), min(ys), max(xs), max(ys)
    if not (12 <= bottom - top <= 100 and 40 <= right - left <= 2000):
        return None
    with Image.open(source) as page:
        if (
            page.width * page.height > 24_000_000
            or top < 2
            or left < 0
            or right + 3 > page.width
            or bottom + 2 > page.height
        ):
            return None
        band = page.crop((left, top, right, bottom)).convert("L")
        profile = band.point(lambda v: 255 if v < 135 else 0).resize(
            (band.width, 1), Image.Resampling.BOX
        )
        spans = _spans(profile.tobytes())
        if len(spans) <= len(value):
            return None
        start = spans[-len(value)][0]
        if start - spans[-len(value) - 1][1] < max(6, (bottom - top) / 4):
            return None
        x = left + start
        # Keep the three-pixel side gutters when varying vertical context.
        # Narrowing both sides can clip skewed end glyphs after resizing.
        crops = [page.crop((x - 3, top - dy, right + 3, bottom + dy)).convert("L") for dy in (1, 2)]
    votes = recognize(crops)
    if len(votes) != 2 or not all(0.99 <= s <= 1 and s > score for _, s in votes):
        return None
    candidate = votes[0][0]
    if not (
        candidate == votes[1][0]
        and candidate.isascii()
        and candidate.lower() == value.lower()
        and sum(a != b for a, b in zip(value, candidate, strict=True)) == 1
    ):
        return None
    return {
        "text": candidate,
        "source_number": value,
        "score": 0.5,
        "x0": x,
        "x1": left + spans[-1][1],
        "y0": top,
        "y1": bottom,
    }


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


_HEADER = "sku|description|qty|unitprice|amount|tax%"


def _continued_header(previous: str, page_number: int) -> str:
    """Only carry an open table to the page explicitly named in its footer."""
    lines = [line.strip() for line in previous.splitlines() if line.strip()]
    if page_number < 2 or len(lines) < 3:
        return ""
    compact = ["".join(line.lower().split()) for line in lines]
    if compact[-1] != f"continuedonpage{page_number}":
        return ""
    headers = [i for i, v in enumerate(compact) if v == _HEADER]
    if len(headers) != 1:
        return ""
    index = headers[0]
    data = lines[index + 1 : -1]
    if not data or any(":" in line or line.count("|") != 5 for line in data):
        return ""
    if len(parse_invoice_text([previous], method="ocr").lines) != len(data):
        return ""
    return lines[index]


def recover_grid(
    source: Path,
    blocks: list[Block],
    recognize: Reader,
    join_rows: Callable[[list[str]], list[str]] | None = None,
    *,
    previous_page: str = "",
    page_number: int = 1,
) -> list[Block]:
    """Replace only a complete confirmed grid, preserving existing valid rows in order."""
    with Image.open(source) as image:
        if image.width * image.height > 24_000_000:
            return blocks
        gray = image.convert("L")
    rows = _boxes(gray)
    if len(rows) < 2:
        return blocks
    header = _continued_header(previous_page, page_number)
    if header and any("".join(t.lower().split()) == _HEADER for t, _ in blocks):
        header = ""
    expected = len(rows) if header else len(rows) - 1
    if expected > 24:
        return blocks

    def pages(parts: list[Block]) -> list[str]:
        text = ["\n".join(t for t, _ in parts)]
        # Use the printed header solely for before/after validation. Never
        # insert text or boxes from a different page in the OCR output.
        if header:
            text.insert(0, header)
        return join_rows(text) if join_rows else text

    old = parse_invoice_text(pages(blocks), method="ocr").lines
    if len(old) >= expected:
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
    if header and before:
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
        if i == 0 and not header:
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
    if len(parsed) != expected:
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
