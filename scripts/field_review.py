"""Offline test of calibrated Persian digits on an operator-selected amount crop."""

import argparse
import json
import random
import re
from functools import lru_cache
from pathlib import Path

import pymupdf
from PIL import Image, ImageChops, ImageOps

DIGITS = "۰۱۲۳۴۵۶۷۸۹٫٬"


def fixture(value, scale=2, with_label=False):
    """Render the same typeface as the mixed-language CI scan."""
    with pymupdf.open() as doc:
        page = doc.new_page(width=440, height=260)
        label = "کل رقم: " if with_label else ""
        page.insert_htmlbox(
            pymupdf.Rect(22, 74, 412, 222),
            '<div dir="rtl" style="font-size:24pt">' + label + value + "</div>",
        )
        pix = page.get_pixmap(
            matrix=pymupdf.Matrix(scale, scale), colorspace=pymupdf.csGRAY
        )
        return Image.frombytes("L", (pix.width, pix.height), pix.samples)


def glyphs(image):
    mask = image.convert("L").point(lambda x: 255 if x < 155 else 0)
    # Projection alone merges neighbouring digits whose x ranges overlap.
    # Keep the traversal bounded even for a noisy crop.
    if mask.histogram()[255] > 15000:
        return
    box = mask.getbbox()
    if not box:
        return
    mask = mask.crop(box)
    pixels = mask.load()
    pieces = []
    for x in range(mask.width):
        for y in range(mask.height):
            if not pixels[x, y]:
                continue
            if len(pieces) >= 18:
                return
            todo = [(x, y)]
            pixels[x, y] = 0
            component = []
            while todo:
                px, py = todo.pop()
                component.append((px, py))
                for dx in (-1, 0, 1):
                    for dy in (-1, 0, 1):
                        nx, ny = px + dx, py + dy
                        if (
                            0 <= nx < mask.width
                            and 0 <= ny < mask.height
                            and pixels[nx, ny]
                        ):
                            pixels[nx, ny] = 0
                            todo.append((nx, ny))
            top = min(p[1] for p in component)
            glyph = Image.new(
                "L",
                (
                    max(p[0] for p in component) - x + 1,
                    max(p[1] for p in component) - top + 1,
                ),
            )
            for px, py in component:
                glyph.putpixel((px - x, py - top), 255)
            pieces.append(glyph)
    yield from pieces


def feature(glyph):
    return ImageOps.pad(glyph, (32, 32), method=Image.Resampling.BILINEAR)


@lru_cache(maxsize=1)
def alphabet():
    return [
        (k, [feature(next(glyphs(fixture(k, scale)))) for scale in (1.5, 2, 2.5)])
        for k in DIGITS
    ]


def read_field(image):
    """Reject joined strokes, uncertain shapes, poor contrast and ambiguous grouping."""
    reject = {"manual_review": True, "candidate": None, "irregular_ink": True}
    if (
        image.mode != "L"
        or image.width > 1600
        or image.height > 600
        or image.getextrema()[0] > 100
    ):
        return reject
    symbols = []
    for glyph in glyphs(image):
        if (
            len(symbols) >= 18
            or min(glyph.size) < 3
            or glyph.width > glyph.height * 1.5
        ):
            return reject
        candidate = feature(glyph)
        scores = []
        for symbol, references in alphabet():
            errors = []
            for reference in references:
                histogram = ImageChops.difference(candidate, reference).histogram()
                errors.append(
                    sum(i * n for i, n in enumerate(histogram)) / (255 * 1024)
                )
            scores.append((min(errors), symbol))
        scores.sort()
        best, symbol = scores[0]
        if best > 0.14 or scores[1][0] - best < 0.018:
            return reject
        symbols.append(symbol)
    text = "".join(symbols).translate(str.maketrans(DIGITS, "0123456789.,"))
    if not re.fullmatch(r"(?:[0-9]{1,9}|[0-9]{1,3}(?:,[0-9]{3}){1,2})\.[0-9]{2}", text):
        return reject
    return {
        "manual_review": True,
        "candidate": text.replace(",", ""),
        "irregular_ink": False,
    }


def evaluate():
    rng = random.Random(371)
    result = {"cases": 0, "exact": 0, "abstained": 0, "wrong": 0}
    for scale in (1.5, 2, 2.5):
        for _ in range(40):
            expected = f"{rng.randrange(1000, 9999):,}.{rng.randrange(100):02}"
            page = fixture(
                expected.translate(str.maketrans("0123456789.,", DIGITS)), scale
            )
            box = ImageOps.invert(page).getbbox()
            answer = read_field(page.crop(box))["candidate"]
            result["cases"] += 1
            key = (
                "abstained"
                if answer is None
                else "exact"
                if answer == expected.replace(",", "")
                else "wrong"
            )
            result[key] += 1
    return result


def read_png(path):
    if path.is_symlink() or not path.is_file() or path.stat().st_size > 2000000:
        raise ValueError
    with Image.open(path, formats=("PNG",)) as image:
        if (
            image.width > 1600
            or image.height > 600
            or image.n_frames != 1
            or image.mode not in ("L", "RGB")
            or "transparency" in image.info
        ):
            raise ValueError
        return read_field(image.convert("L"))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--crop", type=Path)
    args = parser.parse_args()
    if args.crop:
        try:
            print(json.dumps(read_png(args.crop)))
        except (OSError, ValueError, Image.DecompressionBombError):
            raise SystemExit(
                "Check the synthetic field crop size and PNG format."
            ) from None
        raise SystemExit(0)
    # This rectangle is supplied by the synthetic reviewer, never inferred.
    cropped = fixture("۳٬۲۱۰٫۵۰", with_label=True).crop((520, 140, 680, 225))
    print(json.dumps({"crop": read_field(cropped), "evaluation": evaluate()}))
