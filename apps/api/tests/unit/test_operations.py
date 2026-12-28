from concurrent.futures import ThreadPoolExecutor
from decimal import Decimal

from ap_invoice.domain.accounting import review, sample
from ap_invoice.extraction.ocr import _parse_ocr_pages

DATE = "2026-12-21"


def test_urdu_direction_marks_and_conflicts():
    r = _parse_ocr_pages(["\u200fمجموعی رقم： ۳٬۲۱۰٫۵۰\u200e"], [[]])
    assert r.total == Decimal("3210.50") and r.field_confidence["total"] <= 0.5
    assert _parse_ocr_pages(["کل رقم: ۱۰۰\nمیزان: ۲۰۰"], [[]]).total is None
    assert _parse_ocr_pages(["کل رقم: ۱\u202e۲۳"], [[]]).total is None


def test_unreferenced_split_and_competition():
    f = sample()
    f["payments"] = f["payments"].splitlines()[0] + "\nT,C3,PKR,12000,-"
    assert review(DATE, f)["cash"][0]["Proposed"] == "D 7000.00, E 5000.00"
    f["payments"] += "\nU,C3,PKR,7000,D"
    assert all(r["Reason"] == "Competing transfers" for r in review(DATE, f)["cash"])
    f["invoices"] += "\nH,C3,PKR,12000,0,0,-,2026-12-31,-"
    assert review(DATE, f)["cash"][0]["Reason"] == "Ambiguous"


def test_currency_aging_and_duplicate_signals():
    f = sample()
    f["invoices"] += "\nY,C2,USD,12000,0,0,-,2026-11-01,-"
    r = review(DATE, f)
    by_customer = {(x["Customer"], x["Currency"]): x for x in r["aging"]}
    assert by_customer["C2", "PKR"]["31–60"] == "24000.00"
    assert by_customer["C2", "USD"]["31–60"] == "12000.00"
    assert by_customer["C4", "PKR"]["On hold"] == "10000.00"
    assert {
        x["Reference"] for x in r["signals"] if x["Reason"] == "Repeated amount and due date"
    } == {"B", "C"}
    assert any(x["Reference"] == "R2" and x["Status"] == "Hold" for x in r["signals"])


def test_parallel_snapshots_do_not_mix():
    def run(i: int) -> str:
        files = sample()
        files["sales"] = files["sales"].replace("D1:60", f"D1:{60 + i}")
        return review(DATE, files)["billing"][0]["Before tax"]

    with ThreadPoolExecutor(4) as pool:
        assert list(pool.map(run, range(32))) == [f"{3750 + 250 * i}.00" for i in range(32)]


def test_orphan_bank_candidates_never_clear_holds():
    files = sample()
    files["deposits"] = "deposit,batch,currency,amount\nQ,Z,PKR,100\nW,X,USD,100"
    files["batches"] = (
        "batch,currency,collected,refunds,fees,withheld,reserve,tax\nB,PKR,125,0,25,0,0,0"
    )
    rows = review(DATE, files)["settlements"]
    assert rows[0]["Possible orphan"] == "Q"
    assert all(r["Status"] == "Hold" for r in rows)
    files["deposits"] += "\nP,Y,PKR,100"
    assert review(DATE, files)["settlements"][0]["Possible orphan"] == "Multiple"


def test_bound_split():
    f = sample()
    f["payments"] = "transfer,customer,currency,amount,references\nT,C,PKR,100,-"
    f["invoices"] = (
        f["invoices"].splitlines()[0]
        + "\n"
        + "\n".join(f"A{i},C,PKR,10,0,0,-,-,-" for i in range(11))
    )
    assert review(DATE, f)["cash"][0]["Reason"] == "Too many candidates"
