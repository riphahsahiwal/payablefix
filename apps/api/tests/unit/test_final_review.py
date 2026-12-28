from decimal import Decimal

import pytest

from ap_invoice.domain.accounting import review, sample
from ap_invoice.extraction.ocr import _parse_ocr_pages


@pytest.mark.parametrize("text", ["کل رقم\n۳٬۲۱۰٫۵۰", "۳٬۲۱۰٫۵۰ :کل رقم", "کل رقم | ۳٬۲۱۰٫۵۰"])
def test_amount_layout(text):
    r = _parse_ocr_pages([text], [[]])
    assert r.total == Decimal("3210.50") and r.field_confidence["total"] <= 0.5


@pytest.mark.parametrize(
    "text", ["کل رقم\n\n۳۲۱۰", "کل رقم\nABC ۳۲۱۰", "کل رقم | ۱۰۰ | ۲۰۰", "۳٬۲۱۰٫۵۰ :کل رقم مزید"]
)
def test_reject_ambiguous_layout(text):
    assert _parse_ocr_pages([text], [[]]).total is None


def test_exposure_and_duplicate_journal():
    f = sample()
    f["invoices"] = (
        "invoice,customer,currency,gross,credits,settled,outstanding,due,dispute\nI1,C1,PKR,30,0,0,-,2026-11-30,-\nI2,C2,PKR,10,0,0,-,-,Review\nI3,C1,USD,20,0,0,-,2026-12-30,-"
    )
    f["entries"] += "\nJ2,2026-12-10,PKR,201,0,100.00\nJ2,2026-12-10,PKR,101,100,0"
    reports = review("2026-12-21", f)
    a, b = reports["exposure"]
    assert (a["Currency"], a["Open"], a["Overdue %"], a["Largest share %"], a["Unknown due"]) == (
        "PKR",
        "40.00",
        "75.00",
        "75.00",
        "10.00",
    )
    assert b["Currency"] == "USD" and b["Overdue %"] == "0.00"
    assert {
        r["Reference"] for r in reports["signals"] if r["Reason"] == "Repeated journal pattern"
    } == {"J1", "J2"}


def test_empty_credit_only_exposure():
    f = sample()
    f["invoices"] = f["invoices"].splitlines()[0] + "\nX,C,PKR,10,20,0,-,-,-"
    assert review("2026-12-21", f)["exposure"] == []


def test_repeated_claims_at_limit():
    files = sample()
    files["payments"] = (
        files["payments"].splitlines()[0] + "\n" + "\n".join(f"P{i},C,PKR,55,-" for i in range(200))
    )
    files["invoices"] = (
        files["invoices"].splitlines()[0]
        + "\n"
        + "\n".join(f"A{i},C,PKR,{i + 1},0,0,-,-,-" for i in range(10))
    )
    rows = review("2026-12-21", files)["cash"]
    assert len(rows) == 200 and all(
        row["Reason"] == "Competing transfers" and row["Unapplied"] == "55.00" for row in rows
    )


def test_request_local_split_cache_respects_currency_customer_and_explicit_ref():
    files = sample()
    files["invoices"] = (
        "invoice,customer,currency,gross,credits,settled,outstanding,due,dispute\nA,C,PKR,10,0,0,-,-,-\nB,C,USD,10,0,0,-,-,-\nD,D,PKR,10,0,0,-,-,-"
    )
    files["payments"] = (
        "transfer,customer,currency,amount,references\nX,C,PKR,10,-\nY,C,USD,10,-\nZ,D,PKR,10,-\nW,C,PKR,10,B"
    )
    rows = review("2026-12-21", files)["cash"]
    assert [r["Proposed"] for r in rows] == ["A 10.00", "B 10.00", "D 10.00", "—"]


def test_repeated_payment_references_prevent_double_allocation():
    f = sample()
    f["payments"] = (
        "transfer,customer,currency,amount,references\nT1,C1,PKR,7500,A\nT2,C1,PKR,7500,A\nT3,C1,USD,7500,A"
    )
    signals = review("2026-12-21", f)["signals"]
    assert {r["Reference"] for r in signals if r["Reason"] == "Repeated payment instructions"} == {
        "T1",
        "T2",
    }


def test_equal_reversals_are_flagged():
    f = sample()
    f["entries"] += "\nJ2,2026-12-11,PKR,201,100,0\nJ2,2026-12-11,PKR,101,0,100"
    rows = review("2026-12-21", f)["signals"]
    assert {r["Reference"] for r in rows if r["Reason"] == "Possible journal reversal"} == {
        "J1",
        "J2",
    }
