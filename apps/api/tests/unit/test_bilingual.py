from decimal import Decimal

import pytest

from ap_invoice.extraction.ocr import _parse_ocr_pages


def test_mixed_labels_are_review_only():
    raw = "انوائس نمبر: INV-۱۲۳\nتاریخ: ۲۰۲۶-۱۲-۲۱\nکرنسی: PKR\nٹیکس: ۱۳٫۲۵\nکل رقم: ۱٬۲۳۴٫۵۰"
    result = _parse_ocr_pages([raw], [[]])
    assert result.total == Decimal("1234.50") and result.tax_total == Decimal("13.25")
    assert str(result.invoice_date) == "2026-12-21"
    assert result.invoice_number == "INV-123" and result.currency == "PKR"
    assert all(
        result.field_confidence[k] <= 0.5
        for k in ("invoice_number", "total", "tax_total", "currency", "invoice_date")
    )


@pytest.mark.parametrize("value", ["۱٬۲۳٫۵۰", "۱۲O", "۱۵۰ روپے", "۱۵۶٫۲۵٫۰۰"])
def test_damaged_tokens_do_not_become_totals(value):
    assert _parse_ocr_pages(["کل رقم: " + value], [[]]).total is None


def test_latin_and_arabic_digits():
    r = _parse_ocr_pages(["Vendor: A Trading\nTotal: ١٢٣٫٤٥"], [[]])
    assert r.total == Decimal("123.45") and r.field_confidence["total"] <= 0.5
    assert r.vendor_name == "A Trading"


def test_unrelated_urdu_is_not_total():
    assert _parse_ocr_pages(["باقی کل رقم: ۱۰۰"], [[]]).total is None


@pytest.mark.parametrize(
    "line",
    [
        "کل رقم：\n۱٬۲۳۴٫۵۰",
        "۱٬۲۳۴٫۵۰ | کل رقم",
        "Grand Total | ۱٬۲۳۴٫۵۰",
        "Invoice Total:\n1,234.50",
    ],
)
def test_full_sheet_total_separators(line):
    result = _parse_ocr_pages(["Invoice Number: AA-2\n" + line], [[]])
    assert result.total == Decimal("1234.50") and result.field_confidence["total"] <= 0.5


def test_competing_split_labels_never_choose_a_total():
    assert _parse_ocr_pages(["Grand Total: 100.00\nکل رقم:\n۲۰۰٫۰۰"], [[]]).total is None
