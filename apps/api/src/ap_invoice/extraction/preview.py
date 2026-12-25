"""Bounded raster previews. Never serve active document content inline."""

from io import BytesIO
from typing import Any

import pymupdf
from PIL import Image, ImageDraw

from ap_invoice.extraction.ocr import RENDER_DPI


def render_preview(data: bytes, box: dict[str, Any], ocr: bool, rotated: bool) -> bytes:
    page = int(box["page"])
    if page < 0:
        raise ValueError("Invalid page")
    if data.startswith(b"%PDF"):
        with pymupdf.open(stream=data, filetype="pdf") as doc:  # type: ignore[no-untyped-call]
            if page >= len(doc):
                raise ValueError("Invalid page")
            source = doc[page]
            if max(source.rect.width, source.rect.height) > 1600:
                raise ValueError("Oversize page")
            pix = source.get_pixmap(dpi=144, alpha=False)
            image = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
        scale = 144 / (RENDER_DPI if ocr else 72)
    else:
        with Image.open(BytesIO(data), formats=["JPEG", "PNG"]) as original:
            if page or original.width * original.height > 12_000_000:
                raise ValueError("Invalid image dimensions")
            width = original.width
            original.thumbnail((2000, 2000))
            image = original.convert("RGB")
            scale = image.width / width
    if rotated:
        image = image.transpose(Image.Transpose.ROTATE_180)
    x0, y0, x1, y1 = (float(box[k]) * scale for k in ("x0", "y0", "x1", "y1"))
    if not (0 <= x0 < x1 <= image.width + 1 and 0 <= y0 < y1 <= image.height + 1):
        raise ValueError("Invalid source coordinates")
    ImageDraw.Draw(image, "RGBA").rectangle(
        (x0 - 5, y0 - 5, x1 + 5, y1 + 5),
        fill=(255, 206, 32, 65),
        outline=(180, 78, 0, 255),
        width=3,
    )
    buf = BytesIO()
    image.save(buf, format="PNG")
    return buf.getvalue()
