"""Read only visible six-column rows. No inferred amounts or silent clearance."""

from pathlib import Path

import pytest
from PIL import Image, ImageDraw

from ap_invoice.extraction.ocr import _parse_ocr_pages
from ap_invoice.extraction.scan_grid import recover_grid

HEADER = ["SKU", "Description", "Qty", "Unit Price", "Amount", "Tax%"]
ROW = ["ABC-1", "Bolts", "2", "30.00", "60.00", "15%"]


def page(tmp_path: Path, bars=5):
    img = Image.new("L", (690, 185), 255)
    d = ImageDraw.Draw(img)
    for y in (20, 65, 110):
        for i in range(6):
            d.rectangle((20 + 110 * i, y + 6, 74 + 110 * i, y + 24), fill=0)
        for i in range(bars):
            d.rectangle((98 + 110 * i, y, 99 + 110 * i, y + 29), fill=0)
    path = tmp_path / "test.png"
    img.save(path)
    return path


def block(text, y):
    return (text, [{"text": text, "x0": 20, "x1": 500, "y0": y, "y1": y + 30, "score": 0.99}])


def reader(tokens):
    def recognize(crops):
        assert len(crops) == 18
        return [(text, 0.95) for text in tokens]

    return recognize


def original():
    return [
        block("Vendor: North", -18),
        block(" | ".join(HEADER), 20),
        block("ABC-1 unreadable row", 65),
        block(" | ".join(ROW), 110),
        block("Total: 138.00", 155),
    ]


def test_complete_grid_recovers_a_dropped_row_without_losing_provenance(tmp_path):
    blocks = original()
    output = recover_grid(page(tmp_path), blocks, reader(HEADER + ROW + ROW))
    assert output[0] == blocks[0] and output[-1] == blocks[-1]
    parsed = _parse_ocr_pages(
        ["\n".join(t for t, _ in output)], [[w for _, ws in output for w in ws]]
    )
    assert len(parsed.lines) == 2
    assert parsed.lines[0].bbox["y0"] < parsed.lines[1].bbox["y0"]
    assert parsed.field_confidence["lines.1.amount"] < 0.70
    assert parsed.field_confidence["lines.2.unit_price"] < 0.70
    assert parsed.total == 138


@pytest.mark.parametrize(
    "index,value",
    [
        (0, "Ref"),
        (2, "Prices"),
        (8, "3"),
        (9, "30.0O"),
        (10, "61.00"),
        (11, "115%"),
        (13, ""),
        (14, "-"),
        (16, "60|00"),
    ],
)
def test_no_repairs_on_invalid_or_inconsistent_rows(tmp_path, index, value):
    tokens = HEADER + ROW + ROW
    tokens[index] = value
    old = original()
    assert recover_grid(page(tmp_path), old, reader(tokens)) == old


def test_no_conflicting_or_duplicate_replacement(tmp_path):
    old = original()
    other = ["Z99", "Cable", "3", "2.00", "6.00", "15%"]
    assert recover_grid(page(tmp_path), old, reader(HEADER + other + other)) == old
    old[2] = old[3]
    assert recover_grid(page(tmp_path), old, lambda _: pytest.fail("complete")) == old


def test_ambiguous_geometry_and_low_confidence(tmp_path):
    old = original()
    for bars in (0, 4):
        assert recover_grid(page(tmp_path, bars), old, lambda _: pytest.fail("no grid")) == old
    assert (
        recover_grid(page(tmp_path), old, lambda _: [(x, 0.1) for x in HEADER + ROW + ROW]) == old
    )
    assert recover_grid(page(tmp_path), old, lambda _: []) == old


def test_reassembled_rows_are_also_protected(tmp_path):
    from ap_invoice.extraction.ocr import _join_split_rows

    old = original()
    old[2:3] = [block("Z-9", 65), block("Wire | 4 | 1.00 | 4.00 | 15%", 65)]
    assert recover_grid(page(tmp_path), old, reader(HEADER + ROW + ROW), _join_split_rows) == old


def continued_page():
    return [
        block(" | ".join(ROW), 20),
        block(" | ".join(ROW), 110),
        block("Total: 276.00", 155),
    ]


FIRST = "\n".join([" | ".join(HEADER), " | ".join(ROW), "Continued on page 2"])


def test_continuation_without_repeated_header_keeps_original_page_and_line_evidence(tmp_path):
    blocks = continued_page()
    recovered = recover_grid(
        page(tmp_path), blocks, reader(ROW * 3), previous_page=FIRST, page_number=2
    )
    assert len(recovered) == 4
    assert recovered[-1] == blocks[-1]
    assert all("SKU" not in text for text, _ in recovered)
    pages = [FIRST, "\n".join(text for text, _ in recovered)]
    result = _parse_ocr_pages(pages, [[], [word for _, ws in recovered for word in ws]])
    assert len(result.lines) == 4
    assert result.lines[2].bbox["page"] == 1
    assert result.field_confidence["lines.3.amount"] <= 0.5


@pytest.mark.parametrize(
    "prior",
    [
        FIRST.replace("page 2", "page 3"),
        FIRST.replace("Continued on page 2", ""),
        FIRST.replace("Qty", "Discount"),
        FIRST.replace("Continued", "Subtotal: 60.00\nContinued"),
        FIRST.replace(" | ".join(ROW), ""),
        FIRST + "\nNew invoice",
        "",
    ],
)
def test_no_headerless_repair_without_a_confirmed_open_table(tmp_path, prior):
    old = continued_page()
    assert (
        recover_grid(page(tmp_path), old, reader(ROW * 3), previous_page=prior, page_number=2)
        == old
    )


def test_continuation_never_loses_a_prior_row_or_joins_a_different_invoice(tmp_path):
    blocks = continued_page()
    path = page(tmp_path)
    other = ["Z99", "Cable", "3", "2.00", "6.00", "15%"]
    context = {"previous_page": FIRST, "page_number": 2}
    assert recover_grid(path, blocks, reader(other * 3), **context) == blocks
    blocks.insert(0, block("Invoice Number: NEW-123", -18))
    assert recover_grid(path, blocks, reader(ROW * 3), **context) == blocks


def test_repeated_header_still_uses_the_current_page(tmp_path):
    blocks = original()[1:]
    output = recover_grid(
        page(tmp_path), blocks, reader(HEADER + ROW + ROW), previous_page=FIRST, page_number=2
    )
    assert output[1][1][0].get("cell_read") is True
