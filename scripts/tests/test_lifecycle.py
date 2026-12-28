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
