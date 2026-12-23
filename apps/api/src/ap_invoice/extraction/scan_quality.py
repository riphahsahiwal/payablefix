"""Bounded preprocessing for OCR. Preserve the original file and evidence geometry."""

import math
from pathlib import Path
from typing import Any

from PIL import Image, ImageFilter


def correction_angle(gray: Image.Image) -> float:
    """Choose a small correction only if it improves horizontal text alignment."""
    thumb = gray.copy()
    thumb.thumbnail((820, 820))
    levels = [i for i, n in enumerate(thumb.histogram()) if n]
    lo, hi = levels[0], levels[-1]
    if hi - lo < 32 or min(thumb.size) < 150:
        return 0.0
    ink = thumb.point(lambda v: 255 if v < hi - (hi - lo) * 0.32 else 0)
    density = ink.histogram()[255] / (ink.width * ink.height)
    if not 0.002 < density < 0.26:
        return 0.0

    def score(degrees: float) -> int:
        aligned = ink.rotate(degrees, fillcolor=0) if degrees else ink
        # Horizontal projection. Crisp rows are separated by whitespace.
        rows = aligned.resize((1, aligned.height), Image.Resampling.BOX).tobytes()
        return sum(v * v for v in rows)

    baseline = score(0)
    coarse = max(range(-6, 7), key=score)
    best = max((coarse + i / 4 for i in range(-3, 4)), key=score)
    if abs(best) < 0.5 or abs(best) > 6 or score(best) < baseline * 1.18:
        return 0.0
    return best


def prepare_scan(source: Path, target: Path) -> tuple[Path, float, tuple[int, int]]:
    """Deskew and strengthen faded text on a temporary copy only."""
    with Image.open(source) as image:
        if image.width * image.height > 24_000_000:
            return source, 0.0, image.size
        gray = image.convert("L")
    angle = correction_angle(gray)
    hist = gray.histogram()
    # Ignore sparse speckles when assessing contrast. Ordinary scans are
    # untouched, including colour and original compression.
    cutoff = max(1, gray.width * gray.height // 1000)
    count = 0
    black = 0
    for level, pixels in enumerate(hist):
        count += pixels
        if count >= cutoff:
            black = level
            break
    white = 255
    count = 0
    for level in range(255, -1, -1):
        count += hist[level]
        if count >= cutoff:
            white = level
            break
    faded = black > 60 and white - black >= 24
    if not faded and not angle:
        return source, 0.0, gray.size
    if angle:
        gray = gray.rotate(angle, resample=Image.Resampling.BICUBIC, fillcolor=255)
    if faded:
        # Stretch only the measured range. An isolated dark speck must
        # not leave all text washed out. Leave uniform paper unchanged.
        levels = [max(0, min(255, (v - black) * 255 // (white - black))) for v in range(256)]
        gray = gray.point(levels)
        gray = gray.filter(ImageFilter.UnsharpMask(radius=2, percent=175, threshold=3))
    gray.save(target, format="PNG")
    return target, angle, gray.size


def faint_body(source: Path, words: list[dict[str, Any]]) -> bool:
    """Recognize a readable upright title above several almost-white rows."""
    if not words or words[0]["y0"] < 0 or words[0]["score"] < 0.85:
        return False
    title = "".join(w["text"] for w in words if w["y0"] == words[0]["y0"]).casefold()
    if title not in ("invoice", "taxinvoice"):
        return False
    with Image.open(source) as image:
        y = math.ceil(words[0]["y1"]) + 6
        if y > image.height // 3 or image.width * image.height > 6_000_000:
            return False
        body = image.crop((0, y, image.width, image.height)).convert("L")
        if any(body.histogram()[:205]):
            return False
        rows = body.point(lambda v: 255 if v < 248 else 0).resize(
            (1, body.height), Image.Resampling.BOX
        )
        # Require separated bands. A blank sheet or uniform grey paper
        # cannot distinguish a faded document from an empty cover.
        return sum(bool(row) for row in rows.tobytes().split(b"\x00")) >= 4


def restore_boxes(words: list[dict[str, Any]], angle: float, size: tuple[int, int]) -> None:
    """Map OCR coordinates back to the same page used for highlights."""
    if not angle:
        return
    cx, cy = size[0] / 2, size[1] / 2
    c, s = math.cos(math.radians(angle)), math.sin(math.radians(angle))
    for word in words:
        corners = [(word[x] - cx, word[y] - cy) for x in ("x0", "x1") for y in ("y0", "y1")]
        xs = [cx + c * x - s * y for x, y in corners]
        ys = [cy + s * x + c * y for x, y in corners]
        word.update(
            x0=max(0, min(xs)),
            x1=min(size[0], max(xs)),
            y0=max(0, min(ys)),
            y1=min(size[1], max(ys)),
        )
