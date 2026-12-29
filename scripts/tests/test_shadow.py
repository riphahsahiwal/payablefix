"""Synthetic shadow checks. No network or database."""

import pytest
from ap_invoice.domain.research import evaluate, parse_export
from shadow import Replay, compare, ranking, sample, scan, study


def test_parity_replay_and_cancel():
    events, files = sample(15)
    reader = Replay("DEMO")
    reader.page(events[:13])
    checkpoint = reader.checkpoint()
    with pytest.raises(ValueError):
        reader.results()
    other = Replay.restore("DEMO", checkpoint)
    other.page(events[12:], final=True)
    assert other.results() == {
        k: evaluate(v) for k, v in parse_export(files, True).items()
    }
    before = other.checkpoint()
    other.page(events, final=True)
    assert other.checkpoint() == before
    receipt = next(e for e in events if e["kind"] == "receipts")
    cancel = dict(receipt, status=2, seq=len(events) + 1)
    other.page([cancel], final=True)
    assert "QUANTITY" in other.results()["C1"]["flags"]
    other.page(
        [
            dict(
                receipt,
                seq=len(events) + 2,
                name="new",
                amends=receipt["name"],
                row={**receipt["row"], "event": "Replacement"},
            )
        ],
        final=True,
    )
    assert "QUANTITY" not in other.results()["C1"]["flags"]
    with pytest.raises(ValueError):
        Replay.restore("OTHER", checkpoint)


@pytest.mark.parametrize(
    "change",
    [
        {"company": "BAD"},
        {"seq": 4},
        {"status": 0},
        {"kind": "payments"},
        {"amends": "missing"},
        {"row": {}},
        {"status": True},
    ],
)
def test_fail_closed(change):
    events, _ = sample(1)
    r = Replay("DEMO")
    before = r.checkpoint()
    with pytest.raises(ValueError):
        r.page([events[0], dict(events[1], **change)], final=True)
    assert r.checkpoint() == before


def test_conflict_and_corruption():
    events, _ = sample(1)
    r = Replay("DEMO")
    r.page(events, final=True)
    with pytest.raises(ValueError):
        r.page([dict(events[0], name="bad")])
    cp = r.checkpoint()
    cp["events"][0]["name"] = "bad"
    with pytest.raises(ValueError):
        Replay.restore("DEMO", cp)
    assert r.results()


def test_scan():
    row = {
        "page": 1,
        "box": [1, 1, 30, 40],
        "parser": "test/1",
        "value": "20",
        "confidence": 60,
    }
    with pytest.raises(ValueError):
        scan({"qty": row}, ["qty"], {})
    checked = scan(
        {"qty": row},
        ["qty"],
        {"qty": {"value": "21", "reviewer": "R1", "reason": "blur"}},
    )
    assert checked["qty"]["original"]["value"] == "20"
    assert checked["qty"]["value"] == "21"
    for bad in [
        {"box": [1, 3, 0, 2]},
        {"parser": ""},
        {"page": 0},
        {"confidence": 101},
    ]:
        with pytest.raises(ValueError):
            scan({"qty": dict(row, **bad)}, ["qty"], {})
    with pytest.raises(ValueError):
        scan({}, ["qty"], {})


def batch():
    return [
        {
            "batch": b,
            "case": f"B{b}C{i}",
            "reviewer": f"R{b}",
            "arm": arm,
            "seconds": t,
            "delay": 7,
            "outcome": "correct",
            "unsafe": False,
        }
        for b in (1, 2)
        for i, (arm, t) in enumerate([("manual", 100), ("assisted", 70)])
    ]


def test_study():
    rows = batch()
    report = study(rows, [True] * 4 + [False], "interested")
    assert report["rehearsal_pass"] and report["decision"] == "synthetic_only"
    assert report["batches"][0]["assisted"]["delay"] == 7
    assert not study(rows[:2], [], None)["rehearsal_pass"]
    assert not study(rows, [True] * 3 + [False] * 2, "interested")["rehearsal_pass"]
    assert not study(rows, [True] * 5, None)["rehearsal_pass"]


@pytest.mark.parametrize(
    "change",
    [
        {"unsafe": True},
        {"outcome": "incorrect_clearance"},
        {"outcome": "unresolved"},
        {"outcome": "timeout"},
        {"outcome": "incorrect"},
        {"seconds": 71},
    ],
)
def test_safety(change):
    rows = batch()
    rows[1].update(change)
    assert not study(rows, [True] * 5, "interested")["rehearsal_pass"]


def test_washout():
    rows = batch()
    for change in [
        {"case": rows[0]["case"]},
        {"reviewer": "R1"},
        {"seconds": 0},
        {"delay": -1},
        {"unsafe": "no"},
    ]:
        with pytest.raises(ValueError):
            study(rows[:-1] + [dict(rows[-1], **change)], [], None)


def test_rank():
    rows = [
        {
            "query": "Q" + vendor,
            "vendor": vendor,
            "description": "nut",
            "qty": "2",
            "rate": "40",
            "line": line,
            "po_desc": "nut",
            "po_qty": "2",
            "po_rate": "40",
        }
        for line in ("L1", "L2")
        for vendor in ("A", "B")
    ]
    labels = {"QA": "L1", "QB": "L2"}
    result = ranking(rows, labels, {"B"})
    assert result["fixed"]["ties"] == 1
    assert result["evidence"]["cases"]["QB"]["reason"] == "ambiguous"
    unique = [dict(row, po_desc="bolt") if row["line"] == "L1" else row for row in rows]
    check = ranking(unique, labels, {"B"})["evidence"]
    assert check["suggested"] == check["correct"] == 1 and check["held"] == 0
    assert check["cases"]["QB"]["suggestion"] == "L2"
    changed = [dict(row, po_qty="3") if row["line"] == "L2" else row for row in unique]
    held = ranking(changed, labels, {"B"})["evidence"]
    assert held["held"] == 1 and held["cases"]["QB"]["suggestion"] is None
    assert held["cases"]["QB"]["reason"] == "insufficient"

    for key in ("description", "fixed", "learned"):
        assert result[key]["correct"] == 0
        assert result[key]["cases"]["QB"]["choice"] is None
        assert sorted(result[key]["cases"]["QB"]["leaders"]) == ["L1", "L2"]
        assert result[key]["cases"]["QB"]["margin"] == 0
        assert result[key]["wrong_unique"] == 0
    assert ranking(list(reversed(rows)), labels, {"B"})["fixed"] == result["fixed"]
    for split in (
        {"QA": "Bill  01", "QB": " bill 01 "},
        {"QA": "x", "QB": "  "},
        {"QA": "x"},
    ):
        with pytest.raises(ValueError):
            ranking(rows, labels, {"B"}, split)
    aliases = [dict(row, vendor="b") if row["vendor"] == "A" else row for row in rows]
    with pytest.raises(ValueError):
        ranking(aliases, labels, {"B"})
    for bad in [{"label": "L1"}, {"line": "L2"}, {"vendor": "B"}]:
        with pytest.raises(ValueError):
            ranking([dict(rows[0], **bad), *rows[1:]], labels, {"B"})


def test_omissions_and_error():
    truth = [
        {"case": "C", "flags": "QUANTITY", "quantity_gap": "10", "price_delta": "0"}
    ]
    assert compare(truth, {})["missing"] == ["C"]
    report = compare(
        truth, {"C": {"flags": [], "quantity_gap": "20", "price_delta": "0"}}
    )
    assert report["errors"]["C"]["quantity_gap"] == "10"
    assert report["recall"]["QUANTITY"] == [0, 1]


def test_erp_mapping():
    from shadow import demo_pages, erp_events

    pages = demo_pages(15)
    engine = Replay("DEMO")
    for i, page in enumerate(pages):
        engine.page(erp_events(page, "DEMO"), final=i == len(pages) - 1)
        engine = Replay.restore("DEMO", engine.checkpoint())
    expected = parse_export(sample(15)[1], True)
    assert engine.results() == {k: evaluate(v) for k, v in expected.items()}
    for override in [
        {"company": "other"},
        {"docstatus": 0},
        {"permissions": ["read", "write"]},
        {"doctype": "Payment Entry"},
        {"currency": "USD"},
        {"supplier": "other"},
        {"update_stock": 1},
    ]:
        with pytest.raises(ValueError):
            erp_events([dict(pages[0][0], **override)], "DEMO")


def test_scan_gate_and_disjoint_families():
    from shadow import checked_case

    _, files = sample(1)
    src = parse_export(files, True)["C1"]
    fields = {
        k: {
            "page": 1,
            "box": [1, 2, 3, 4],
            "parser": "test/1",
            "value": v,
            "confidence": 95,
        }
        for k, v in src["invoices"][0].items()
        if k != "credit"
    }
    fields["qty"]["confidence"] = 45
    with pytest.raises(ValueError):
        checked_case(src, fields, {})
    res = checked_case(
        src, fields, {"qty": {"value": "10", "reviewer": "R1", "reason": "read"}}
    )
    assert not res["result"]["payment_authorized"]
    fields["qty"]["confidence"] = 95
    fields["qty"]["value"] = "9"
    with pytest.raises(ValueError):
        checked_case(src, fields, {})
    rows = [
        {
            "query": "Q" + vendor,
            "vendor": vendor,
            "description": "nut",
            "qty": "2",
            "rate": "40",
            "line": line,
            "po_desc": "nut",
            "po_qty": "2",
            "po_rate": "40",
        }
        for line in ("L1", "L2")
        for vendor in ("A", "B")
    ]
    with pytest.raises(ValueError):
        ranking(rows, {"QA": "L1", "QB": "L2"}, {"B"}, {"QA": "same", "QB": "same"})


def test_lab():
    from shadow_lab import benchmark, rehearse

    result = benchmark()
    assert (
        result["cases"] == 1000
        and result["queue_rows"] == 50
        and result["lines"] == 100
    )
    assert rehearse()["rehearsal_pass"]


def test_truncated_export_and_provenance():
    from shadow import demo_pages
    from shadow_lab import ingest, scan_report

    pages = demo_pages(15)
    assert ingest({"pages": pages, "count": 45, "complete": True})["cases"] == 15
    for bad in [
        {"pages": pages[:-1], "count": 45, "complete": True},
        {"pages": pages, "count": 45, "complete": False},
    ]:
        with pytest.raises(ValueError):
            ingest(bad)
    _, files = sample(1)
    fields = {
        k: {
            "page": 1,
            "box": [1, 2, 3, 4],
            "parser": "test/1",
            "value": v,
            "confidence": 95,
        }
        for k, v in parse_export(files, True)["C1"]["invoices"][0].items()
        if v
    }
    summary = scan_report({"files": files, "fields": fields, "edits": {}})
    assert summary["reviewed"] == 0 and "fields" not in summary


def test_varied_erp_parity_and_interruption():
    from shadow import demo_pages, erp_events

    pages = demo_pages(15)
    events = [r for page in pages for r in page]
    _, csv_files = sample(15)
    for n in range(1, 16):
        invoice = events[(n - 1) * 3 + 1]
        receipt = events[(n - 1) * 3 + 2]
        invoice["rate"] = str(15 + n % 3)
        receipt["qty"] = str(10 - n % 5)
        csv_files["invoices"] = csv_files["invoices"].replace(
            f"PO{n}-1,EA,PKR,10,15,", f"PO{n}-1,EA,PKR,10,{15 + n % 3},"
        )
        csv_files["receipts"] = csv_files["receipts"].replace(
            f"G{n},PO{n}-1,EA,10", f"G{n},PO{n}-1,EA,{10 - n % 5}"
        )
    engine = Replay("DEMO")
    engine.page(erp_events(pages[0], "DEMO"))
    cp = engine.checkpoint()
    with pytest.raises(ValueError):
        engine.page(erp_events(pages[2], "DEMO"), final=True)
    assert engine.checkpoint() == cp
    engine = Replay.restore("DEMO", cp)
    for i, page in enumerate(pages):
        engine.page(erp_events(page, "DEMO"), final=i == 2)
    truth = {k: evaluate(v) for k, v in parse_export(csv_files, True).items()}
    assert engine.results() == truth
    assert truth["C1"]["flags"] == ["PRICE", "QUANTITY"]
    rev = dict(events[2], seq=46, docstatus=2)
    engine.page(erp_events([rev], "DEMO"), final=True)
    assert engine.results()["C1"]["quantity_gap"] == "160.00"


@pytest.mark.parametrize(
    "bad",
    [
        {"qty": "-1"},
        {"rate": "Infinity"},
        {"po_qty": "NaN"},
        {"po_rate": "1e20"},
        {"line": "  "},
        {"po_qty": "0"},
    ],
)
def test_ranking_rejects_invalid_purchase_evidence(bad):
    rows = [
        dict(
            query=v,
            vendor=v,
            description="nut",
            qty="1",
            rate="22",
            po_desc="nut",
            po_qty="1",
            po_rate="22",
            line=k,
        )
        for v in ["A", "B"]
        for k in ["1", "2"]
    ]
    for row in rows[:2]:
        row.update(bad)
    with pytest.raises(ValueError):
        ranking(rows, {"A": "1", "B": "2"}, {"B"})


def test_offline_profile_covers_complete_review_and_reports_real_peak():
    import review_profile as bench

    result = bench.profile(2)
    assert result["synthetic"] and result["warm_runs"] == 2
    assert result["peak_process_bytes"] > 0
    assert result["peak_process_bytes"] >= result["cold_peak_bytes"]
    assert result["peak_process_bytes"] >= result["warm_peak_bytes"]
    assert (
        result["cold_ms"] > 0 and 0 < result["warm_median_ms"] <= result["warm_p95_ms"]
    )
    assert result["review"] == {
        "cases": 100,
        "sales": 200,
        "scans": 1,
        "verified_exports": 2,
    }
    assert result["financial_actions"] is False
    for invalid in [True, 0, -1, 101, 1.2]:
        with pytest.raises(ValueError):
            bench.profile(invalid)
