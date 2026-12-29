"""Synthetic finance checks. These tests never contact a ledger."""

from copy import deepcopy

import pytest

from ap_invoice.domain.accounting import review, sample
from ap_invoice.domain.research import Invalid

DATE = "2026-12-21"


def run(**overrides):
    files = sample()
    for key, rows in overrides.items():
        files[key] = files[key].splitlines()[0] + "\n" + rows
    original = deepcopy(files)
    result = review(DATE, files)
    assert files == original
    return result


def test_billing():
    result = run()
    row = result["billing"][0]
    assert (row["Eligible units"], row["Before tax"]) == ("15", "3750.00")
    assert "D1" in row["Evidence"] and "I1" in row["Evidence"]
    assert result["summary"][0]["Currency"] == "PKR"


@pytest.mark.parametrize(
    "change", ["no,gross,D:60,R:5,B:40", "yes,net,D:55,R:5,B:40", "yes,gross,D:60,R:5,B:70"]
)
def test_billing_holds(change):
    row = run(sales="S,C,PKR,K,2026-12-31,250," + change)["billing"][0]
    assert row["Status"] == "Hold" and row["Before tax"] == "—"


def test_expired_and_net():
    rows = run(
        sales="S,C,PKR,K,2026-11-30,250,yes,gross,D:60,R:5,B:40\nT,C,PKR,K,2026-12-31,250,yes,net,D2:55,-,B2:40"
    )["billing"]
    assert rows[0]["Before tax"] == "—" and rows[1]["Before tax"] == "3750.00"


def test_examples():
    rows = run()
    a = {r["Invoice"]: r for r in rows["receivables"]}
    assert a["A"]["Open"] == "15000.00" and a["A"]["Age"] == "1–30"
    assert a["F"]["Status"] == "Hold" and "Damage" in a["F"]["Reason"]
    payments = {r["Transfer"]: r for r in rows["cash"]}
    assert payments["R2"]["Reason"] == "Ambiguous" and payments["R2"]["Proposed"] == "—"
    assert "D 7000.00" in payments["R3"]["Proposed"] and "E 5000.00" in payments["R3"]["Proposed"]
    assert payments["R5"]["Unapplied"] == "2000.00"
    assert payments["R4"]["Status"] == "Hold"


def test_balance_reconstruction():
    out = run(
        invoices="A,C,PKR,90,10,40,39,2026-12-21,-\nB,C,PKR,50,0,53,-,-,-", payments="T,C,PKR,40,A"
    )
    a, b = out["receivables"]
    assert a["Open"] == "40.00" and a["Status"] == "Hold"
    assert b["Open"] == "-3.00" and b["Status"] == "Hold"
    assert out["cash"][0]["Unapplied"] == "40.00"


@pytest.mark.parametrize(
    "days,bucket",
    [
        ("2026-12-21", "Current"),
        ("2026-11-21", "1–30"),
        ("2026-11-20", "31–60"),
        ("2026-10-21", "61–90"),
        ("2026-09-01", "91+"),
        ("-", "Unknown"),
    ],
)
def test_age(days, bucket):
    assert run(invoices=f"A,C,PKR,1,0,0,-,{days},-", payments="")["receivables"][0]["Age"] == bucket


def test_competition_and_ranking():
    rows = run(
        invoices="A,C,PKR,25,0,0,-,-,-\nB,C,PKR,50,0,0,-,-,-",
        payments="T,C,PKR,25,A\nU,C,PKR,10,A\nV,C,PKR,49,-",
    )["cash"]
    assert all(a["Proposed"] == "—" for a in rows)
    assert rows[-1]["Candidates"].startswith("B")
    assert (
        run(invoices="A,C,PKR,25,0,0,-,-,-", payments="T,C,PKR,10,A")["cash"][0]["Remaining"]
        == "A 15.00"
    )


@pytest.mark.parametrize("pay", ["T,D,PKR,1,A", "T,C,USD,1,A", "T,C,PKR,10,A+B", "T,C,PKR,10,A+A"])
def test_cash_scope(pay):
    assert (
        run(invoices="A,C,PKR,25,0,0,-,-,-\nB,C,PKR,12,0,0,-,-,-", payments=pay)["cash"][0][
            "Proposed"
        ]
        == "—"
    )


def test_bank():
    row = run()["settlements"][0]
    assert (row["Expected"], row["Residual"], row["Status"]) == ("93000.00", "500.00", "Hold")
    base = {"batches": "P,PKR,100,5,2,1,2,0"}
    a = run(**base, deposits="D,P,PKR,40\nE,P,PKR,50")["settlements"][0]
    assert a["Residual"] == "0.00" and a["Status"] == "Review"
    for rows in ["D,P,PKR,90\nE,P,PKR,90", "D,P,USD,90", "", "D,P,PKR,90\nE,P,PKR,1"]:
        assert run(**base, deposits=rows)["settlements"][0]["Status"] == "Hold"


def test_gl():
    data = run()
    assert data["journals"][0]["Status"] == "Review"
    assert all(a["Status"] == "Review" for a in data["balances"])
    assert len(data["mapping"][0]["Suggestions"].split(" | ")) == 3
    assert data["mapping"][-1]["Suggestions"] == "—"
    bad = run(entries="J,2026-11-01,PKR,UNKNOWN,5,0")
    assert bad["journals"][0]["Status"] == "Hold"
    assert any(x["Status"] == "Hold" for x in bad["balances"])


def test_text_and_currency():
    raw = "۱۲٬۳۴۵٫۶۷"
    data = run(amounts=f"X,رقم Invoice,PKR,{raw},-\nY,顧客,JPY,50,-\nZ,Invoice,KWD,1.235,10")
    x, y, z = data["language"]
    assert x["Original"] == raw and x["Normalized"] == "12345.67"
    assert y["Normalized"] == "50" and y["PKR equivalent"] == "—"
    assert z["Normalized"] == "1.235" and z["PKR equivalent"] == "12.35"


@pytest.mark.parametrize(
    "row",
    [
        "X,x,JPY,1.2,-",
        "X,x,USD,9e3,2",
        "X,x,USD,۱۲٫۳۴۵,2",
        "X,x,PKR,-4,-",
        "X,x,ZZZ,00,-",
        "X,x,USD,1,0",
        "X,x,USD,2٬5,-",
        "X,x,PKR,1,2",
    ],
)
def test_bad_numbers(row):
    with pytest.raises(Invalid):
        run(amounts=row)


def test_format():
    for files in [{}, dict(sample(), bad=""), dict(sample(), sales="private")]:
        with pytest.raises(Invalid) as exc:
            review(DATE, files)
        assert "private" not in str(exc.value)
    for rows in [
        "A,C,PKR,5,0,0,-,-,-\nA,C,PKR,5,0,0,-,-,-",
        "A,C,PKR,1,0,0,-,bad,-",
        "A,C,PKR,2,0,0,-,-,\u202eabc",
    ]:
        with pytest.raises(Invalid):
            run(invoices=rows)
    with pytest.raises(Invalid):
        run(sales="S,C,PKR,K,2026-12-31,250,yes,gross,D:60+D:60,-,-")


def test_scan_holds_and_review():
    init = "X,PKR,۱٬۲۳٬۴۵۶٫۵۰,78,D1,1,1:2:50:60,ocr/2,-,-"
    a = run(scans=init)["scans"][0]
    assert a["Status"] == "Hold" and a["Normalized"] == "—"
    b = run(scans=init.replace(",-,-", ",۱۲۳۴۵۶٫۵۰,AP1"))["scans"][0]
    assert b["Normalized"] == "123456.50" and b["Original"] == a["Original"]
    assert run(scans=init.replace(",78,", ",98,"))["scans"][0]["Normalized"] == "123456.50"
    assert run(scans=init.replace("۱٬۲۳٬۴۵۶٫۵۰,78", "O.2,99"))["scans"][0]["Status"] == "Hold"
    for change in [
        init.replace("1:2:50:60", "2:4:1:4"),
        init.replace("78", "101"),
        init.replace(",-,-", ",23,-"),
    ]:
        with pytest.raises(Invalid):
            run(scans=change)


def test_unassigned_bank_currency_and_cap():
    rows = run(deposits="\n".join(f"X{i},P1,PKR,1" for i in range(11)) + "\nY,Lost,USD,1")[
        "settlements"
    ]
    assert [r["Status"] for r in rows] == ["Hold", "Hold"]
    assert rows[0]["Reason"] == "Too many candidates"


def test_precision_per_currency():
    out = run(invoices="A,C,PKR,11,0,1,-,2026-12-01,-\nB,C,JPY,99,0,0,-,-,-", payments="")
    by = {r["Currency"]: r for r in out["summary"]}
    assert by["PKR"]["Outstanding"] == "10.00"
    assert by["JPY"]["Outstanding"] == "99" and by["JPY"]["Overdue"] == "0"


def test_ambiguous_cutoff_and_inactive_chart():
    result = run(
        examples="\n".join(f"E{i},{a},service" for i, a in enumerate(("101", "201", "301", "302")))
    )
    assert result["mapping"][0]["Suggestions"] == "—"
    result = run(entries="J,2026-12-10,PKR,101,100,0\nJ,2026-12-10,USD,201,0,100")
    assert result["journals"][0]["Difference"] == "—"
    assert result["journals"][0]["Status"] == "Hold"


def test_regrouping_and_company_limits():
    with pytest.raises(Invalid):
        run(payments="\n".join(f"R{i},C,PKR,1,-" for i in range(201)))
    with pytest.raises(Invalid):
        run(amounts="A,X,PKR,۱٬۲۳٬۴۵,-")
    with pytest.raises(Invalid):
        run(entries="J,2026-12-10,PKR,101,-1,0")
    assert run(amounts="A,X,PKR,١٢٣٫٤٥,-")["language"][0]["Normalized"] == "123.45"


def test_explicit_partial_split_and_outstanding():
    row = run(payments="T,C3,PKR,4500,D:3500+E:1000")["cash"][0]
    assert row["Proposed"] == "D 3500.00, E 1000.00"
    assert row["Remaining"] == "D 3500.00, E 4000.00"
    assert row["Unapplied"] == "0.00"
    conflict = run(payments="T,C3,PKR,4500,D:3500+E:1000\nU,C3,PKR,1000,D")["cash"]
    assert all(r["Status"] == "Hold" and r["Proposed"] == "—" for r in conflict)


@pytest.mark.parametrize(
    "refs",
    [
        "D:4500+E:0",
        "D:3500+E:999",
        "D:1+E:5000",
        "D:3500+E",
        "D:3000+D:1500",
        "D:3200+F:1300",
        "D:1.111+E:4498.889",
    ],
)
def test_unclear_partial_split_is_never_applied(refs):
    row = run(payments="T,C3,PKR,4500," + refs)["cash"][0]
    assert row["Unapplied"] == "4500.00" and row["Status"] == "Hold"


def test_zero_bill_and_self_offset():
    assert run(sales="S,C,JPY,K,2026-12-31,0.1,yes,gross,D:2,-,-")["billing"][0]["Status"] == "Hold"
    assert run(sales="S,C,PKR,K,2026-12-31,1,yes,gross,D:2,-,B:2")["billing"][0]["Status"] == "Hold"
    assert (
        run(entries="J,2026-12-01,PKR,101,10,0\nJ,2026-12-01,PKR,101,0,10")["journals"][0]["Status"]
        == "Hold"
    )


def test_one_bank_deposit_is_not_a_unique_candidate_for_two_batches():
    result = run(batches="B1,PKR,100,0,0,0,0,0\nB2,PKR,110,10,0,0,0,0", deposits="D,OTHER,PKR,100")[
        "settlements"
    ]
    assert all(r["Possible orphan"] == "Multiple" and r["Status"] == "Hold" for r in result[:2])


def test_repeated_cash_instructions_are_normalized_before_comparison():
    cash = run(payments="T,C3,PKR,4500,D:3500+E:1000\nU,C3,PKR,4500,E:۱۰۰۰٫۰۰+D:3500.00")
    assert len([r for r in cash["signals"] if r["Reason"] == "Repeated payment instructions"]) == 2


def test_split_precision_benchmark():
    from decimal import Decimal

    for scale, currency in [(0, "JPY"), (2, "PKR"), (3, "KWD")]:
        unit = Decimal(1).scaleb(-scale)
        for i in range(1, 31):
            first, second = unit * i, unit * (100 - i)
            result = run(
                invoices=f"M,C,{currency},100,0,0,-,2026-12-01,-\nN,C,{currency},100,0,0,-,2026-12-01,-",
                payments=f"P,C,{currency},{first + second},N:{second}+M:{first}",
            )
            row = result["cash"][0]
            assert row["Status"] == "Review" and Decimal(row["Unapplied"]) == 0
            assert row["Proposed"] == f"N {second}, M {first}"
            assert all(Decimal(r["Open"]) == 100 for r in result["receivables"])


def test_reconciliation_preserves_distinct_customer_credits_and_partial_cash():
    results = run(
        invoices="A,C,PKR,100,30,5,-,2026-11-01,-\nB,K,PKR,30,37,0,-,2026-12-01,-\nU,K,USD,5,0,0,5,2026-12-31,-",
        payments="T,C,PKR,70,A\nF,C,PKR,3,Unknown\nUSD1,K,USD,2,U",
    )
    rows = {r["Currency"]: r for r in results["reconciliation"]}
    assert set(rows) == {"PKR", "USD"}
    r = rows["PKR"]
    assert [r[k] for k in ("Gross", "Credits", "Settled", "Outstanding", "Excess credit")] == [
        "130.00",
        "67.00",
        "5.00",
        "65.00",
        "7.00",
    ]
    assert [
        r[k] for k in ("Incoming", "Proposed", "Unapplied", "AR difference", "Cash difference")
    ] == ["73.00", "65.00", "8.00", "0.00", "0.00"]
    assert r["Status"] == "Hold" and rows["USD"]["Status"] == "Review"
    assert rows["USD"]["Outstanding"] == "5.00" and rows["USD"]["Proposed"] == "2.00"
    assert results["summary"][0]["Outstanding"] == "65.00"


def test_reconciliation_detects_report_drift():
    from ap_invoice.domain.accounting import parse, reconcile

    data = parse(sample())
    reports = run()
    reports["cash"][0]["Unapplied"] = "0.00"
    reports["receivables"][0]["Open"] = "14999.98"
    row = reconcile(data, reports)[0]
    assert row["Status"] == "Hold"
    assert row["AR difference"] == "0.02" and row["Cash difference"] == "12000.00"


def test_one_box_must_not_give_conflicting_review_amounts():
    rows = run(
        scans="S1,PKR,100,95,IMG1,1,1:2:10:20,reader/1,-,-\nS2,PKR,200,95,IMG1,1,01:02:10:20,reader/2,200,Reviewer\nS3,PKR,100,95,IMG1,2,1:2:10:20,reader/1,-,-"
    )["scans"]
    assert all(row["Status"] == "Hold" and row["Normalized"] == "—" for row in rows[:2])
    assert rows[2]["Normalized"] == "100.00"
    assert rows[1]["Reviewer"] == "Reviewer" and rows[1]["Original"] == "200"


def test_reconciliation_round_trips_exports():
    from io import BytesIO
    from xml.etree import ElementTree
    from zipfile import ZipFile

    import pymupdf

    from ap_invoice.services.report_files import export

    results = run()
    rows = results["reconciliation"]
    with ZipFile(BytesIO(export("xlsx", "reconciliation", DATE, results))) as book:
        sheet = ElementTree.fromstring(book.read("xl/worksheets/sheet1.xml"))
        values = [[v.text for v in row.findall(".//{*}t")] for row in sheet.findall(".//{*}row")]
        assert values[1:] == [list(rows[0]), *[list(row.values()) for row in rows]]
        assert not sheet.findall(".//{*}f")
    with pymupdf.open(stream=export("pdf", "reconciliation", DATE, results), filetype="pdf") as pdf:
        text = " ".join(p.get_text() for p in pdf)
        for key in ("Incoming", "Proposed", "Outstanding"):
            assert key in text and rows[0][key] in text


def test_settlement_candidates_scale_and_do_not_guess():
    from ap_invoice.domain.accounting import settlements

    batches = [
        {
            "batch": str(i),
            "currency": "JPY",
            "collected": "55",
            "refunds": "0",
            "fees": "0",
            "withheld": "0",
            "reserve": "0",
            "tax": "0",
        }
        for i in range(20)
    ]
    bank = [
        {"batch": str(i), "deposit": f"D{i}-{k}", "currency": "JPY", "amount": str(k)}
        for i in range(20)
        for k in range(1, 11)
    ]
    assert all(r["Status"] == "Review" and r["Residual"] == "0" for r in settlements(batches, bank))
    batches[0]["collected"] = "10"
    assert settlements(batches, bank)[0]["Reason"] == "Ambiguous combinations"


def test_reconciliation_tracks_net_deposits_and_keeps_orphans_on_hold():
    result = run(
        batches="X,JPY,100,4,2,3,1,0", deposits="D,X,JPY,80\nE,UNKNOWN,JPY,10\nF,Y,AED,3.25"
    )
    by_currency = {r["Currency"]: r for r in result["reconciliation"]}
    assert by_currency["JPY"]["Net settlements"] == "90"
    assert by_currency["JPY"]["Bank deposits"] == "90"
    assert by_currency["JPY"]["Bank difference"] == "0"
    assert by_currency["JPY"]["Status"] == "Hold"
    assert by_currency["AED"]["Bank difference"] == "-3.25"
    assert by_currency["AED"]["Status"] == "Hold"


def test_reconciliation_never_nets_unbalanced_ledger_accounts():
    result = run(accounts="AC,A,USD,0,10,yes\nBC,B,USD,10,0,yes")
    row = next(r for r in result["reconciliation"] if r["Currency"] == "USD")
    assert row["Ledger holds"] == "2" and row["Status"] == "Hold"


def test_hold_when_an_invalid_journal_uses_only_unknown_accounts():
    result = run(entries="X,2026-12-05,USD,UNKNOWN,10,0\nX,2026-12-05,USD,OTHER,0,10")
    assert result["journals"][0]["Status"] == "Hold"
    row = next(r for r in result["reconciliation"] if r["Currency"] == "USD")
    assert row["Journal holds"] == "1" and row["Status"] == "Hold"


def test_deductions_exhausting_batch_are_not_a_missing_deposit():
    reports = run(batches="B9,PKR,100,0,100,0,0,0")
    row = next(row for row in reports["settlements"] if row["Batch"] == "B9")
    assert row["Reason"] == "Verify gross and deductions"
    assert row["Status"] == "Hold"


def test_mapping_prepares_each_example_once_per_review(monkeypatch):
    from ap_invoice.domain import accounting

    calls = []
    original = accounting.tokens

    def measured(memo):
        calls.append(memo)
        return original(memo)

    monkeypatch.setattr(accounting, "tokens", measured)
    result = run(examples="E1,101,service income", requests="R1,PKR,service\nR2,PKR,service")
    assert calls.count("service income") == 1
    assert all(r["Status"] == "Hold" for r in result["mapping"])


def test_opposite_currency_deposits_cannot_cancel_each_others_holds():
    reports = run(
        batches="BP,PKR,100,0,0,0,0,0\nBU,USD,200,0,0,0,0,0",
        deposits="D1,BP,USD,200\nD2,BU,PKR,100",
    )
    for row in reports["settlements"]:
        assert row["Reason"] == "Currency mismatch"
        assert row["Unlinked"] in {"D1", "D2"}
    for row in reports["reconciliation"]:
        if row["Currency"] in {"PKR", "USD"}:
            assert row["Unresolved deposits"] == "1" and row["Status"] == "Hold"


def test_reconciliation_counts_original_deposits_even_beyond_display_limit():
    reports = run(deposits="\n".join(f"D{i},P1,PKR,1" for i in range(12)))
    assert reports["reconciliation"][0]["Unresolved deposits"] == "12"
    clean = run(deposits="D1,P1,PKR,93000")
    assert clean["reconciliation"][0]["Unresolved deposits"] == "0"
