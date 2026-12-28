from copy import deepcopy

import pytest
from shadow_lab import frappe
from test_erpnext_review import fixture


def run(docs):
    return frappe(
        {
            "documents": list(docs.values()),
            "inventory": [
                {"doctype": k, "name": n, "modified": d["modified"]}
                for (k, n), d in docs.items()
            ],
        },
        lifecycle=True,
    )


def pair():
    docs = fixture()
    a = docs["Purchase Invoice", "D1"]
    a["items"] += docs.pop(("Purchase Invoice", "D2"))["items"]
    return docs, a


def test_multiline_and_return():
    docs, a = pair()
    assert run(docs) == {
        "invoices": 14,
        "lines": 15,
        "held": 0,
        "returns": 0,
        "amendments": 0,
    }
    r = deepcopy(a)
    r.update(name="R", is_return=1, return_against="D1", bill_no="CREDIT")
    r["items"] = [dict(a["items"][0], name="R1", qty="-3")]
    docs["Purchase Invoice", "R"] = r
    result = run(docs)
    assert result["returns"] == 1 and result["held"] == 1
    r["items"][0]["qty"] = "-11"
    with pytest.raises(ValueError):
        run(docs)


def test_amendment_and_overclaim():
    docs, a = pair()
    a["docstatus"] = 2
    b = deepcopy(a)
    b.update(name="V2", amended_from="D1", docstatus=1)
    docs["Purchase Invoice", "V2"] = b
    assert run(docs)["amendments"] == 1 and run(docs)["held"] == 1
    a["docstatus"] = 1
    with pytest.raises(ValueError):
        run(docs)
    del docs["Purchase Invoice", "V2"]
    a["items"][1]["qty"] = "11"
    assert run(docs)["held"] == 1


@pytest.mark.parametrize(
    "bad",
    [
        {"company": "OTHER"},
        {"supplier": "S2"},
        {"currency": "USD"},
        {"docstatus": 0},
        {"update_stock": 1},
        {"amended_from": "absent"},
    ],
)
def test_scope(bad):
    docs, a = pair()
    a.update(bad)
    with pytest.raises(ValueError):
        run(docs)


def test_receipt_excess_and_parent_mismatch():
    docs, a = pair()
    docs["Purchase Receipt", "G1"]["items"][0]["qty"] = "11"
    assert run(docs)["held"] == 1
    a["items"][0]["purchase_order"] = "O2"
    with pytest.raises(ValueError):
        run(docs)


def test_referenced_receipt_cannot_be_spent_twice():
    docs, a = pair()
    receipt = docs["Purchase Receipt", "G1"]
    receipt["items"][0]["qty"] = "5"
    receipt["items"].append(dict(receipt["items"][0], name="SECOND"))
    a["items"][0].update(qty="4", pr_detail="REC1")
    a["items"].append(dict(a["items"][0], name="THIRD"))
    assert run(docs)["held"] == 1
    a["items"][-1]["pr_detail"] = "SECOND"
    assert run(docs)["held"] == 0
    a["items"][0]["pr_detail"] = "REC2"
    with pytest.raises(ValueError):
        run(docs)


def test_credit_must_match_original_receipt():
    docs, invoice = pair()
    invoice["items"][0].update(pr_detail="REC1", purchase_receipt="G1")
    docs["Purchase Receipt", "G1"]["items"][0]["qty"] = "5"
    docs["Purchase Receipt", "G1"]["items"].append(
        dict(docs["Purchase Receipt", "G1"]["items"][0], name="SPLIT")
    )
    credit = deepcopy(invoice)
    credit.update(name="RETURN", bill_no="CR", is_return=1, return_against="D1")
    credit["items"] = [
        dict(invoice["items"][0], name="CR1", qty="-2", pr_detail="SPLIT")
    ]
    docs["Purchase Invoice", "RETURN"] = credit
    with pytest.raises(ValueError):
        run(docs)
    credit["items"][0]["pr_detail"] = "REC1"
    assert run(docs)["returns"] == 1


def test_possible_duplicate_format_holds_both():
    docs, a = pair()
    a["bill_no"] = "n-3"
    assert run(docs)["held"] == 2


def test_crossed_item_codes_cannot_hide_behind_matching_units():
    docs, a = pair()
    docs["Purchase Order", "O1"]["items"][0]["item_code"] = "BOLT"
    docs["Purchase Receipt", "G1"]["items"][0]["item_code"] = "BOLT"
    a["items"][0]["item_code"] = "NUT"
    with pytest.raises(ValueError):
        run(docs)
    a["items"][0]["item_code"] = "BOLT"
    assert not run(docs)["held"]
    del docs["Purchase Receipt", "G1"]["items"][0]["item_code"]
    with pytest.raises(ValueError):
        run(docs)
