"""Offline review of calibrated printed Urdu and English totals on synthetic scans."""

import argparse
import json
import random
import re
from functools import lru_cache
from pathlib import Path

import pymupdf
from PIL import Image, ImageChops, ImageOps

DIGITS = "۰۱۲۳۴۵۶۷۸۹٫٬"


def fixture(value, scale=2, with_label=False, *, english=False):
    """Render the same typeface as the mixed-language CI scan."""
    with pymupdf.open() as doc:
        page = doc.new_page(width=440, height=260)
        label = ("Total: " if english else "کل رقم: ") if with_label else ""
        direction = "ltr" if english else "rtl"
        page.insert_htmlbox(
            pymupdf.Rect(22, 74, 412, 222),
            f'<div dir="{direction}" style="font-size:24pt">'
            + label
            + value
            + "</div>",
        )
        pix = page.get_pixmap(
            matrix=pymupdf.Matrix(scale, scale), colorspace=pymupdf.csGRAY
        )
        return Image.frombytes("L", (pix.width, pix.height), pix.samples)


def glyphs(image, *, fast=True):
    mask = image.convert("L").point(lambda x: 255 if x < 155 else 0)
    # Projection alone merges neighbouring digits whose x ranges overlap.
    # Keep the traversal bounded even for a noisy crop.
    if mask.histogram()[255] > 15000:
        return
    box = mask.getbbox()
    if not box:
        return
    mask = mask.crop(box)
    if fast and mask.width * mask.height <= 180000:
        try:
            import cv2
            import numpy as np
        except ImportError:
            pass
        else:
            # Input is already capped. CV_16U is sufficient for at most 15,000 pixels.
            count, labels, bounds, _ = cv2.connectedComponentsWithStats(
                np.asarray(mask), connectivity=8, ltype=cv2.CV_16U
            )
            if count > 19:
                return
            for idx in sorted(
                range(1, count), key=lambda i: (bounds[i, 0], bounds[i, 1])
            ):
                x, y, w, h = map(int, bounds[idx, :4])
                yield Image.fromarray(
                    (labels[y : y + h, x : x + w] == idx).astype("uint8") * 255
                )
            return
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


@lru_cache(maxsize=2)
def alphabet(english=False):
    return [
        (
            k,
            [
                feature(next(glyphs(fixture(k, scale, english=english))))
                for scale in (1.5, 2, 2.5)
            ],
        )
        for k in ("0123456789.," if english else DIGITS)
    ]


def read_field(image, *, english=False):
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
        for symbol, references in alphabet(english):
            errors = []
            for reference in references:
                errors.append(
                    sum(ImageChops.difference(candidate, reference).tobytes())
                    / (255 * 1024)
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


@lru_cache(maxsize=2)
def label_templates(english=False):
    templates = []
    for scale in (1.5, 2, 2.5):
        mask = ImageOps.invert(fixture("", scale, True, english=english))
        templates.append(mask.crop(mask.getbbox()).resize((120, 42)))
    return templates


def find_amount(mask):
    """Match a complete label on the correct side. Never strip a sign or suffix."""
    left, _, right, height = mask.getbbox()
    columns = mask.getprojection()[0]
    for english in (False, True):
        for width in range(round(2.45 * height), round(3.62 * height)):
            split = left + width if english else right - width
            if not left < split < right:
                continue
            if not (
                columns[split - 1] and not columns[split]
                if english
                else columns[split] and not columns[split - 1]
            ):
                continue
            label = mask.crop(
                (left, 0, split, height) if english else (split, 0, right, height)
            )
            label = label.crop(label.getbbox()).resize((120, 42))
            for ref in label_templates(english):
                delta = ImageChops.difference(label, ref).histogram()
                if sum(i * n for i, n in enumerate(delta)) < 0.085 * 255 * 120 * 42:
                    bounds = (
                        (split, 0, right, height)
                        if english
                        else (left, 0, split, height)
                    )
                    yield ImageOps.invert(mask.crop(bounds)), english
                    break


def locate_rows(page):
    # One bounded lookup and projection. Rotate small bands instead of the full bitmap.
    dark, light = page.getextrema()
    if light - dark < 85:
        return
    lut = [
        round(255 * (light - i) / (light - dark))
        if dark <= i <= light and (light - i) * 12 > light - dark
        else 0
        for i in range(256)
    ]
    mask = page.point(lut)
    top = None
    for y, ink in enumerate([*mask.getprojection()[1], 0]):
        if ink:
            if top is None:
                top = y
        elif top is not None:
            if 24 <= y - top <= 96:
                line = mask.crop((0, top, page.width, y))
                yield from find_amount(line)
                yield from find_amount(line.transpose(Image.Transpose.ROTATE_180))
            top = None


def read_page(image):
    """Only calibrated synthetic print. Never choose between competing labels."""
    reject = {"candidate": None, "manual_review": True, "irregular_ink": True}
    if image.mode != "L" or not (0 < image.width <= 2400 and 0 < image.height <= 3200):
        return reject
    regions = locate_rows(image)
    first = next(regions, None)
    if first is None or next(regions, None) is not None:
        return reject
    region, english = first
    return read_field(region, english=english)


def read_png(path, *, page=False):
    if path.is_symlink() or not path.is_file() or path.stat().st_size > 2000000:
        raise ValueError
    with Image.open(path, formats=("PNG",)) as image:
        if (
            image.width > (2400 if page else 1600)
            or image.height > (3200 if page else 600)
            or image.n_frames != 1
            or image.mode not in ("L", "RGB")
            or "transparency" in image.info
        ):
            raise ValueError
        reader = read_page if page else read_field
        return reader(image.convert("L"))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    options = parser.add_mutually_exclusive_group()
    options.add_argument("--crop", type=Path)
    options.add_argument("--page", type=Path)
    args = parser.parse_args()
    if args.crop or args.page:
        try:
            print(json.dumps(read_png(args.crop or args.page, page=bool(args.page))))
        except (OSError, ValueError, Image.DecompressionBombError):
            raise SystemExit(
                "Check the synthetic field crop size and PNG format."
            ) from None
        raise SystemExit(0)
    # This rectangle is supplied by the synthetic reviewer, never inferred.
    cropped = fixture("۳٬۲۱۰٫۵۰", with_label=True).crop((520, 140, 680, 225))
    print(json.dumps({"crop": read_field(cropped), "evaluation": evaluate()}))
