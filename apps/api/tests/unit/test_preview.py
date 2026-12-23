"""Verify evidence bounds and orientation without any customer files."""

from io import BytesIO

import pytest
from PIL import Image
from reportlab.pdfgen.canvas import Canvas

from ap_invoice.extraction.preview import render_preview

BOX = {"page": 0, "x0": 10, "x1": 22, "y0": 10, "y1": 22}


def image_bytes() -> bytes:
    source = Image.new("RGB", (50, 60), "white")
    source.putpixel((0, 0), (10, 11, 12))
    output = BytesIO()
    source.save(output, format="PNG")
    return output.getvalue()


def test_ocr_orientation_and_missing_page():
    content = image_bytes()
    with Image.open(BytesIO(render_preview(content, BOX, True, True))) as result:
        assert result.getpixel((49, 59)) == (10, 11, 12)
        assert result.getpixel((5, 5)) == (180, 78, 0)
    for change in ({"page": -1}, {"page": 1}, {"x0": 25}, {"x1": 900}, {"y0": -10}):
        with pytest.raises(ValueError):
            render_preview(content, {**BOX, **change}, True, False)


def test_text_preview_uses_requested_page_and_pdf_points():
    output = BytesIO()
    doc = Canvas(output, pagesize=(150, 200))
    doc.showPage()
    doc.setPageSize((200, 220))
    doc.drawString(50, 30, "Synthetic")
    doc.showPage()
    doc.save()
    content = output.getvalue()
    with Image.open(BytesIO(render_preview(content, {**BOX, "page": 1}, False, False))) as result:
        assert result.size == (400, 440)
        assert result.getpixel((15, 15)) == (180, 78, 0)
    with pytest.raises(ValueError):
        render_preview(content, {**BOX, "page": 2}, False, False)


def test_oversized_page_refused_before_rasterizing():
    output = BytesIO()
    doc = Canvas(output, pagesize=(5000, 5000))
    doc.showPage()
    doc.save()
    with pytest.raises(ValueError, match="Oversize"):
        render_preview(output.getvalue(), BOX, False, False)
