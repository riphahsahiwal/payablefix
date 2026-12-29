"""Offline review of calibrated printed Urdu and English totals on synthetic scans."""

import argparse
import hashlib
import io
import json
import random
import re
from functools import lru_cache
from pathlib import Path

import pymupdf
from PIL import Image, ImageChops, ImageFilter, ImageOps

DIGITS = "۰۱۲۳۴۵۶۷۸۹٫٬"
# Cache only calibrated references, never page data. The label search can
# visit every supported family on a single scan.
FAMILIES = {True: ("serif", "sans-serif", "monospace"), False: ("serif", "monospace")}
TEMPLATE_COUNT = sum(len(families) for families in FAMILIES.values())


def fixture(
    value,
    scale=2,
    with_label=False,
    *,
    english=False,
    family="serif",
    heading="Total: ",
):
    """Render the same typeface as the mixed-language CI scan."""
    with pymupdf.open() as doc:
        page = doc.new_page(width=440, height=260)
        label = (heading if english else "کل رقم: ") if with_label else ""
        direction = "ltr" if english else "rtl"
        page.insert_htmlbox(
            pymupdf.Rect(22, 74, 412, 222),
            f'<div dir="{direction}" style="font-family:{family};font-size:24pt">'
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


@lru_cache(maxsize=TEMPLATE_COUNT)
def alphabet(english=False, family="serif"):
    symbols = "0123456789.," if english else DIGITS
    result = []
    for k in symbols:
        references = [
            feature(next(glyphs(fixture(k, scale, english=english, family=family))))
            for scale in (1.5, 2, 2.5)
        ]
        if k == ".":
            # Tiny dots rasterize differently at fractional positions. Calibrate
            # with a decimal at the end of a row, keeping the original rejection
            # threshold and still requiring two digits after it in the input.
            for prefix in ("000", "0,000"):
                page = fixture(prefix + ".", 1.5, True, english=True, family=family)
                for variant in (page, page.filter(ImageFilter.GaussianBlur(0.45))):
                    references.append(feature(list(glyphs(variant))[-1]))
        result.append((k, references))
    return result


def read_field(image, *, english=False, family="serif"):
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
    # Bounded by this field's 18 glyphs. Never share image data between reads.
    recognized = {}
    for glyph in glyphs(image):
        if (
            len(symbols) >= 18
            or min(glyph.size) < 3
            or glyph.width > glyph.height * 1.5
        ):
            return reject
        key = (glyph.size, glyph.tobytes())
        if key in recognized:
            symbols.append(recognized[key])
            continue
        candidate = feature(glyph)
        scores = []
        for symbol, references in alphabet(english, family):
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
        recognized[key] = symbol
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


@lru_cache(maxsize=TEMPLATE_COUNT)
def label_templates(english=False, family="serif"):
    templates = []
    for scale in (1.5, 2, 2.5):
        for title in (
            ("Total: ", "Grand Total: ", "Amount Due: ") if english else ("Total: ",)
        ):
            mask = ImageOps.invert(
                fixture("", scale, True, english=english, family=family, heading=title)
            )
            box = mask.getbbox()
            ratio = (box[2] - box[0]) / (box[3] - box[1])
            templates.append((ratio, mask.crop(box).resize((120, 42))))
    return templates


def find_amount(mask):
    """Match a complete label on the correct side. Never strip a sign or suffix."""
    left, _, right, height = mask.getbbox()
    columns = mask.getprojection()[0]
    for english in (False, True):
        for width in range(
            round(2.45 * height), round((12.5 if english else 3.62) * height)
        ):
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
            cropped = label.crop(label.getbbox())
            ratio = cropped.width / cropped.height
            label = cropped.resize((120, 42))
            # Choose a typeface from the label alone. Never shop for a
            # different answer by trying the amount with multiple alphabets.
            error, family = min(
                (
                    (sum(ImageChops.difference(label, ref).tobytes()), family)
                    for family in FAMILIES[english]
                    for reference_ratio, ref in label_templates(english, family)
                    if abs(reference_ratio - ratio) <= 0.12 * reference_ratio
                ),
                default=(255 * 120 * 42, ""),
            )
            if error < 0.085 * 255 * 120 * 42:
                bounds = (
                    (split, 0, right, height) if english else (left, 0, split, height)
                )
                yield ImageOps.invert(mask.crop(bounds)), english, bounds, family


def remove_page_rule(mask):
    """Ignore one continuous black outer frame only, with a clear inner margin."""
    box = mask.getbbox()
    if not box:
        return
    x, y, r, b = box
    if max(x, y, mask.width - r, mask.height - b) > 24 or min(r - x, b - y) < 240:
        return

    # Every border pixel must be solid and the complete inner ring blank.
    # Never crop the image or discard partial strokes and signs.
    def ring(offset):
        l, t, right, bottom = x + offset, y + offset, r - offset, b - offset
        sides = (
            (l, t, right, t + 1),
            (l, bottom - 1, right, bottom),
            (l, t, l + 1, bottom),
            (right - 1, t, right, bottom),
        )
        return [mask.crop(side).getextrema() for side in sides]

    width = 0
    while width < 3 and all(lo == 255 for lo, _ in ring(width)):
        width += 1
    if not width or any(hi for n in range(width, width + 5) for _, hi in ring(n)):
        return
    for strip in (
        (x, y, r, y + width),
        (x, b - width, r, b),
        (x, y, x + width, b),
        (r - width, y, r, b),
    ):
        mask.paste(0, strip)


def locate_rows(page):
    # One bounded lookup and projection. Rotate small bands instead of the full bitmap.
    dark, light = page.getextrema()
    if light - dark < 85:
        return
    # Choose one polarity from clean outer margins, before looking for totals.
    # Never try a second polarity to rescue an uncertain or competing candidate.
    width, height = page.size
    margins = (
        (0, 0, width, 1),
        (0, height - 1, width, height),
        (0, 0, 1, height),
        (width - 1, 0, width, height),
    )
    reverse = all(
        (page.crop(box).getextrema()[1] - dark) * 12 <= light - dark for box in margins
    )
    contrast = light - dark
    lut = []
    for i in range(256):
        ink = i - dark if reverse else light - i
        lut.append(
            round(255 * ink / contrast) if contrast < 12 * ink <= 12 * contrast else 0
        )
    mask = page.point(lut)
    remove_page_rule(mask)
    # Search projection bands on both axes. Map each amount back to the
    # untouched PNG in pixels, with an exclusive right and bottom edge.
    columns, rows = mask.getprojection()
    for vertical, projection in ((False, rows), (True, columns)):
        begin = None
        for end, ink in enumerate([*projection, 0]):
            if ink and begin is None:
                begin = end
            if ink or begin is None:
                continue
            if 24 <= end - begin <= 96:
                span = page.height if vertical else page.width
                box = (begin, 0, end, span) if vertical else (0, begin, span, end)
                strip = mask.crop(box)
                if vertical:
                    strip = strip.transpose(Image.Transpose.ROTATE_90)
                for flip in (False, True):
                    if flip:
                        strip = strip.transpose(Image.Transpose.ROTATE_180)
                    for region, english, (left, _, right, _), family in find_amount(
                        strip
                    ):
                        if flip:
                            left, right = span - right, span - left
                        pixels = (
                            [begin, left, end, right]
                            if vertical
                            else [left, begin, right, end]
                        )
                        yield (
                            region,
                            english,
                            pixels,
                            90 * int(vertical) + 180 * int(flip),
                            family,
                        )
            begin = None


def read_page(image):
    """Only calibrated synthetic print. Never choose between competing labels."""
    reject = {
        "candidate": None,
        "manual_review": True,
        "irregular_ink": True,
        "pixels": None,
        "rotate_ccw": None,
    }
    if image.mode != "L" or not (0 < image.width <= 2400 and 0 < image.height <= 3200):
        return reject
    regions = locate_rows(image)
    first = next(regions, None)
    if first is None or next(regions, None) is not None:
        return reject
    region, english, pixels, rotate, family = first
    return {
        **read_field(region, english=english, family=family),
        "pixels": pixels,
        "rotate_ccw": rotate,
    }


def _png_bytes(path):
    if path.is_symlink() or not path.is_file():
        raise ValueError
    with path.open("rb") as stream:
        data = stream.read(2_000_001)
    if len(data) > 2_000_000:
        raise ValueError
    return data


def _read_image(data, page):
    with Image.open(io.BytesIO(data), formats=("PNG",)) as image:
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


def read_png(path, *, page=False):
    return _read_image(_png_bytes(path), page)


def trace_png(path, edit=None):
    """Bind a synthetic reviewer decision to a single file and measured region."""
    data = _png_bytes(path)
    result = _read_image(data, True)
    result.update(
        parser="calibrated-total/6",
        page=1,
        source_sha256=hashlib.sha256(data).hexdigest(),
        status="hold",
    )
    if edit is not None:
        identifiers = {"source_sha256", "pixels", "parser"}
        if (
            result["pixels"] is None
            or type(edit) is not dict
            or set(edit) != identifiers | {"amount", "reviewer", "reason"}
            or any(edit[k] != result[k] for k in identifiers)
            or not all(type(n) is int for n in edit["pixels"])
            or not isinstance(edit["amount"], str)
            or not re.fullmatch(r"(?:0|[1-9][0-9]{0,8})[.][0-9]{2}", edit["amount"])
            or not isinstance(edit["reviewer"], str)
            or not re.fullmatch(r"R[1-9][0-9]?", edit["reviewer"])
            or edit["reason"] not in ("transcription", "unreadable", "confirmed")
            or (edit["reason"] == "confirmed")
            != (result["candidate"] == edit["amount"])
        ):
            raise ValueError
        result.update(
            status="review", correction={**edit, "pixels": list(edit["pixels"])}
        )
    encoded = json.dumps(result, sort_keys=True, separators=(",", ":")).encode()
    return {**result, "snapshot": hashlib.sha256(encoded).hexdigest()}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    options = parser.add_mutually_exclusive_group()
    options.add_argument("--crop", type=Path)
    options.add_argument("--page", type=Path)
    parser.add_argument("--correction", type=Path)
    args = parser.parse_args()
    if args.correction and not args.page:
        parser.error("A correction requires the original page.")
    if args.crop or args.page:
        try:
            edit = None
            if args.correction:
                from shadow_lab import load_packet

                edit = load_packet(args.correction)
            print(
                json.dumps(
                    trace_png(args.page, edit) if args.page else read_png(args.crop)
                )
            )
        except (
            OSError,
            ValueError,
            TypeError,
            RecursionError,
            Image.DecompressionBombError,
        ):
            raise SystemExit(
                "Check the synthetic field crop size and PNG format."
            ) from None
        raise SystemExit(0)
    # This rectangle is supplied by the synthetic reviewer, never inferred.
    cropped = fixture("۳٬۲۱۰٫۵۰", with_label=True).crop((520, 140, 680, 225))
    print(json.dumps({"crop": read_field(cropped), "evaluation": evaluate()}))
