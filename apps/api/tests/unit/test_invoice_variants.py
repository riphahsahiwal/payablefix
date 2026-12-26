"""Additional synthetic supplier layouts, money boundaries and load handling."""

from datetime import date
from decimal import Decimal
from pathlib import Path

import pytest

from ap_invoice.extraction import ocr
from ap_invoice.extraction._parse import parse_invoice_text
from ap_invoice.extraction.errors import ExtractionError


@pytest.mark.parametrize("method", ["ocr", "text_layer"])
@pytest.mark.parametrize("label", ["Total Amount", "Invoice Total", "Grand Total"])
def test_supplier_summary_with_due_date_first(method, label):
    text = (
        "Supplier: River Test Ltd\nInvoice No: AB-874\nDue Date: 2027-01-31\n"
        "Invoice Date: 20/12/2026\nCurrency: PKR\n"
        "Sub Total: 1,000.00\nTax (18%): 180.00\n"
        f"{label}: PKR 1,180.00"
    )
    record = parse_invoice_text([text], method=method)
    assert record.invoice_date == date(2026, 12, 20)
    assert record.total == Decimal("1180.00")
    assert record.subtotal == Decimal(1000)
    assert record.raw_text == text


@pytest.mark.parametrize("bad", ["12.34567", "1,18.00", "1.2.3", "12O.30", "123 456", "123."])
def test_damaged_printed_amount_cannot_produce_a_prefix(bad):
    result = parse_invoice_text([f"Total: {bad}"], method="ocr")
    assert result.total is None
    assert result.field_confidence["total"] == 0


def test_due_date_alone_does_not_become_issue_date():
    assert parse_invoice_text(["Payment Due Date: 2026-12-20"]).invoice_date is None


def test_repeated_tax_amounts_use_decimal_comparison():
    assert not parse_invoice_text(["Tax (18%): 1,800.00\nTax (18.0%): 1800.0"]).multi_tax
    assert parse_invoice_text(["Tax (18%): 1,800.00\nTax (18.0%): 1800.01"]).multi_tax


def test_busy_worker_returns_manual_review_without_a_second_model(monkeypatch):
    monkeypatch.setattr(ocr, "_RAPID_WAIT_SECONDS", 0, raising=False)
    monkeypatch.setattr(ocr, "_read_rapid_pages", lambda *_: pytest.fail("ran while busy"))
    # A real held lock, with a finite test timeout even on the old implementation.
    from threading import Timer

    with pytest.raises(ExtractionError, match="busy"):
        ocr._RAPID_LOCK.acquire()
        timer = Timer(0.3, ocr._RAPID_LOCK.release)
        timer.start()
        try:
            ocr._rapidocr_pages(Path("synthetic.png"))
        finally:
            timer.join()


def test_rendered_alternate_layout(tmp_path, monkeypatch):
    pytest.importorskip("rapidocr_onnxruntime")
    import pymupdf

    monkeypatch.setattr("ap_invoice.config.settings.ocr_engine", "rapidocr")
    source = tmp_path / "supplier.png"
    with pymupdf.open() as doc:
        page = doc.new_page(width=440, height=390)
        for i, line in enumerate(
            [
                "Supplier: North Test Ltd",
                "Invoice No: AB-874",
                "Due Date: 2027-01-31",
                "Invoice Date: 2026-12-20",
                "Currency: PKR",
                "Sub Total: 1000.00",
                "Tax (18%): 180.00",
                "Invoice Total: PKR 1180.00",
            ]
        ):
            page.insert_text((38, 45 + i * 41), line, fontsize=16)
        page.get_pixmap(dpi=200).save(source)
    result = ocr.extract_invoice_ocr(source)
    assert result.invoice_date == date(2026, 12, 20)
    assert result.total == Decimal(1180)
    assert result.field_confidence["total"] <= 0.5


def test_conflicting_totals_and_distinct_tax_labels_require_review():
    record = parse_invoice_text(["Total: 100.00\nInvoice Total: PKR 200.00"])
    assert record.total is None and record.field_confidence["total"] == 0
    assert parse_invoice_text(["Tax (18%): 18.00\nGST (18%): 18.00"]).multi_tax


def test_pkr_amount_after_digits_is_a_suggestion():
    record = parse_invoice_text(["Invoice Total: 1,180.00 PKR"])
    assert record.total == Decimal(1180) and record.field_confidence["total"] <= 0.5
