"""Research is a separate read-only calculation. The invoice matcher is unchanged."""

import importlib
import importlib.util

import pytest


def fixture():
    return {
        "orders": "line,vendor,unit,currency,qty,rate,used\nA-1,S1,EA,PKR,100,1000,0",
        "invoices": "case,document,vendor,number,line,unit,currency,qty,rate,credit\nC009,B9,S1,009,A-1,EA,PKR,100,1000,",
        "receipts": "event,line,unit,qty\nR1,A-1,EA,80",
        "history": "document,vendor,number\nB8,S1,009",
    }


@pytest.fixture
def rules():
    module = "ap_invoice.domain.research"
    assert importlib.util.find_spec(module), "Missing isolated evidence calculator"
    return importlib.import_module(module)


def test_c009_preserves_independent_hold_and_replays_once(rules):
    start = rules.parse_export(fixture(), True)["C009"]
    before = rules.evaluate(start)
    assert before["flags"] == ["DUPLICATE", "QUANTITY"] and before["quantity_gap"] == "20000.00"
    delta = "event,line,unit,qty\nR2,A-1,EA,20"
    later = rules.append_receipts(start, delta)
    assert later == rules.append_receipts(later, delta)
    result = rules.evaluate(later)
    assert result["quantity_gap"] == "0.00" and result["flags"] == ["DUPLICATE"]
    assert result["lines"][0]["received"] == "100" and result["payment_authorized"] is False
    assert rules.evaluate(start) == before
    with pytest.raises(rules.Invalid):
        rules.append_receipts(later, delta.replace("20", "19"))


def test_partial_price_and_split_allocation(rules):
    f = fixture()
    f["invoices"] = f["invoices"].replace("1000,", "1050,")
    f["receipts"] = "event,line,unit,qty\nR2,A-1,EA,45\nR1,A-1,EA,35"
    source = rules.parse_export(f, True)["C009"]
    result = rules.evaluate(source)
    assert result["price_delta"] == "4000.00" and result["quantity_gap"] == "21000.00"
    f["receipts"] = "qty,line,unit,event\n35,A-1,EA,R1\n45,A-1,EA,R2\n35,A-1,EA,R1"
    assert source == rules.parse_export(f, True)["C009"]
    f["receipts"] += "\n-5,A-1,EA,R3"
    f["allocations"] = "allocation,event,qty\nP1,R1,10"
    result = rules.evaluate(rules.parse_export(f, True)["C009"])
    assert result["lines"][0]["covered"] == "65"
    f["allocations"] += "\nP2,R1,30"
    assert "RECEIPT_REVIEW" in rules.evaluate(rules.parse_export(f, True)["C009"])["flags"]


def test_multiline_credits_and_ambiguous_units(rules):
    f = fixture()
    f["orders"] += "\nA-2,S1,EA,PKR,5,100,0"
    f["invoices"] += "\nC009,B9,S1,009,A-2,BOX,PKR,5,95,CN1"
    case = rules.evaluate(rules.parse_export(f, True)["C009"])
    assert case["quantity_gap"] is None and case["price_delta"] is None
    assert case["flags"] == ["DUPLICATE", "OPEN_CREDIT", "QUANTITY", "UNIT"]
    assert len(case["lines"]) == 2
    f["invoices"] = f["invoices"].replace("BOX", "EA")
    f["receipts"] += "\nR3,A-2,EA,5"
    case = rules.evaluate(rules.parse_export(f, True)["C009"])
    assert case["price_delta"] == "-25.00" and case["quantity_gap"] == "20000.00"


def test_incomplete_versus_confirmed_absence_and_excess(rules):
    f = fixture()
    f["receipts"] = "event,line,unit,qty"
    assert rules.evaluate(rules.parse_export(f, True)["C009"])["quantity_gap"] == "100000.00"
    result = rules.evaluate(rules.parse_export(f, False)["C009"])
    assert result["quantity_gap"] is None and "INCOMPLETE" in result["flags"]
    f["receipts"] += "\nR1,A-1,EA,101"
    result = rules.evaluate(rules.parse_export(f, True)["C009"])
    assert "RECEIPT_REVIEW" in result["flags"] and result["quantity_gap"] is None


@pytest.mark.parametrize(
    "bad", ["NaN", "Infinity", "1e4", "-1", "0", "1.00001", "1000000000", " 2", "=1+2", ""]
)
def test_invalid_export_is_rejected(rules, bad):
    f = fixture()
    f["orders"] = f["orders"].replace("1000", bad)
    with pytest.raises(rules.Invalid):
        rules.parse_export(f, True)


@pytest.mark.parametrize(
    ("name", "value"),
    [
        ("orders", "bogus"),
        ("history", "document,vendor,number\nB9,S1,010"),
        ("history", "document,vendor,number\nZ,S1,\x00"),
        ("history", 'document,vendor,number\n"broken'),
        ("receipts", "event,line,unit,qty\n" + "x" * 200_000),
        ("invoices", "case,document,vendor,number,line,unit,currency,qty,rate,credit"),
        ("allocations", "allocation,event,qty\nX,R2,1"),
    ],
)
def test_invalid_file_boundaries(rules, name, value):
    with pytest.raises(rules.Invalid):
        rules.parse_export({**fixture(), name: value}, True)


def test_link_integrity_and_duplicate_scope(rules):
    f = fixture()
    for field, before, after in [
        ("orders", "PKR", "USD"),
        ("orders", "S1", "S2"),
        ("orders", ",0", ",5"),
    ]:
        bad = {
            **f,
            field: f[field].replace(before, after),
            "allocations": "allocation,event,qty\nK,R1,1",
        }
        with pytest.raises(rules.Invalid):
            rules.parse_export(bad, True)
    with pytest.raises(rules.Invalid):
        rules.parse_export({"orders": f["orders"]}, True)
    f["history"] = "document,vendor,number\nB9,S1,009\nB0,S2,009"
    src = rules.parse_export(f, True)["C009"]
    assert not src["history"]
    with pytest.raises(rules.Invalid):
        rules.append_receipts(src, "event,line,unit,qty")
    with pytest.raises(rules.Invalid):
        rules.append_receipts(
            src, "event,line,unit,qty\n" + "\n".join(f"GRN{n},A-1,EA,1" for n in range(1000))
        )
    f["orders"] += "\nB-2,S1,EA,PKR,1,1,0"
    with pytest.raises(rules.Invalid):
        rules.parse_export(f, True)
    for pair in ["C010,B9", "C009,B9", "C009,B10"]:
        with pytest.raises(rules.Invalid):
            rules.parse_export(
                {**f, "invoices": f["invoices"] + f"\n{pair},S1,009,B-2,EA,PKR,1,1,"}, True
            )
    f["invoices"] += "\nC010,B10,S1,009,B-2,EA,PKR,1,1,"
    sources = rules.parse_export(f, True)
    for source in sources.values():
        assert len(source["history"]) == 1
        assert "DUPLICATE" in rules.evaluate(source)["flags"]


def test_rounds_each_line_and_keeps_price_direction(rules):
    f = fixture()
    f["orders"] = "line,vendor,unit,currency,qty,rate,used\nA-1,S1,EA,PKR,2,1.01,0"
    f["invoices"] = (
        "case,document,vendor,number,line,unit,currency,qty,rate,credit\nC009,B9,S1,009,A-1,EA,PKR,2,1.005,"
    )
    f["receipts"] = "event,line,unit,qty\nA,A-1,EA,1"
    result = rules.evaluate(rules.parse_export(f, True)["C009"])
    assert result["quantity_gap"] == "1.01"
    assert result["price_delta"] == "-0.01"
    assert result["flags"] == ["DUPLICATE", "PRICE", "QUANTITY"]


@pytest.mark.parametrize(
    ("file", "row"),
    [
        ("invoices", "X,B9,S1,009,A-1,EA,PKR,3,1,"),
        ("invoices", "C009,B9,S1,009,A-1,EA,PKR,3,1,"),
        ("receipts", "R1,A-1,EA,90"),
        ("receipts", "E,X,EA,10"),
        ("orders", "A-1,S1,EA,PKR,1,1,0"),
        ("history", "B8,S1,999"),
        ("history", "=FOO,S1,009"),
        ("receipts", "R1,A-1,EA,80,extra"),
    ],
)
def test_source_conflicts_and_orphans(rules, file, row):
    f = fixture()
    f[file] += "\n" + row
    with pytest.raises(rules.Invalid):
        rules.parse_export(f, True)
