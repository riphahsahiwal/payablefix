"""Header fields in adjacent columns must retain independent evidence."""

from ap_invoice.extraction.ocr import _parse_ocr_pages, _tesseract_words_to_text


def words(content):
    return [
        {"text": text, "x0": x, "x1": x + len(text) * 8, "y0": 20, "y1": 37, "score": 0.91}
        for text, x in content
    ]


def test_separate_labelled_vendor_and_date_columns():
    boxes = words(
        [
            ("Vendor:", 5),
            ("North", 80),
            ("Steel", 130),
            ("Invoice", 350),
            ("Date:", 420),
            ("2026-03-05", 480),
        ]
    )
    page = _tesseract_words_to_text(list(reversed(boxes)))
    parsed = _parse_ocr_pages([page], [boxes])
    assert parsed.vendor_name == "North Steel"
    assert str(parsed.invoice_date) == "2026-03-05"
    assert parsed.field_bbox["vendor_name"]["x1"] < parsed.field_bbox["invoice_date"]["x0"]
    assert parsed.field_confidence["vendor_name"] <= 0.91


def test_keep_wide_spaces_in_names_and_rows():
    for row in [
        [("Vendor:", 5), ("Safe", 80), ("Trading", 300), ("Ltd", 410)],
        [("A", 5), ("|", 50), ("PO", 350), ("Number:", 390), ("item", 470)],
        [("Vendor:", 5), ("Any", 80), ("Invoice", 110), ("Date:", 171), ("Co", 220)],
    ]:
        assert _tesseract_words_to_text(words(row)) == " ".join(t for t, _ in row)


def test_split_total_keeps_printed_digits_bbox_and_low_confidence():
    boxes = words([("Total:", 5), ("1234", 70), ("567.89", 109)])
    boxes[-1]["score"] = 0.31
    page = _tesseract_words_to_text(boxes)
    parsed = _parse_ocr_pages([page], [boxes])
    assert str(parsed.total) == "1234567.8900"
    assert parsed.field_confidence["total"] <= 0.31
    assert parsed.field_bbox["total"]["x0"] == 70
    assert parsed.field_bbox["total"]["x1"] == 157


def test_never_join_unrelated_columns_or_incomplete_decimal_totals():
    for parts in [
        [("Total:", 5), ("1234", 70), ("567.89", 250)],
        [("Total:", 5), ("1234", 70), ("56.89", 108)],
        [("Amount", 5), ("1234", 70), ("567.89", 108)],
        [("Total:", 5), ("12.4", 70), ("567.89", 108)],
    ]:
        assert _tesseract_words_to_text(words(parts)) == " ".join(t for t, _ in parts)
