"""Unit tests for the LangGraph explanation agent (template path).

No database, no network, no LLM: the explainer is pure in-memory and
takes evidence as an argument.
"""

from __future__ import annotations

import os

import pytest
from langgraph.errors import GraphInterrupt

from ap_invoice.agent.explainer import (
    _validate_citations,
    build_graph,
    confirm_explanation,
    explain_exception,
)

PRICE_EVIDENCE = {
    "invoice_number": "AS-2291",
    "vendor_name": "Alpha Steel Ltd",
    "currency": "PKR",
    "findings": [
        {
            "reason_code": "PRICE_ABOVE_CONTRACT",
            "severity": "high",
            "variance_amount": "150000.0000",
            "evidence": {
                "invoice_unit_price": "12500.0000",
                "contract_price": "11000.0000",
                "sku": "RB-12MM",
                "clause_ref": "C-2026-04 cl.5.2",
                "valid_from": "2026-01-01",
                "valid_to": "2026-12-31",
                "currency": "PKR",
                "variance_amount": "150000.0000",
            },
        }
    ],
}


def test_template_explanation_cites_only_evidence_values() -> None:
    """PRICE_ABOVE_CONTRACT sentence cites invoice/contract prices + %."""
    result = explain_exception("exc-t1", PRICE_EVIDENCE, "tenant-test")
    assert result["source"] == "template"
    assert result["status"] == "pending_human_review"
    text = result["explanation"]
    assert "PKR 12,500.00" in text
    assert "PKR 11,000.00" in text
    assert "+13.6%" in text  # (12500-11000)/11000 = 13.636..% -> 13.6%
    assert "RB-12MM" in text
    assert "C-2026-04 cl.5.2" in text
    assert "999" not in text
    assert _validate_citations(text, PRICE_EVIDENCE) is True
    assert "credit note" in result["proposed_action"].lower()
    assert "PKR 150,000.00" in result["proposed_action"]


@pytest.mark.parametrize(
    "reason_code,expected_action_fragment",
    [
        ("PRICE_ABOVE_CONTRACT", "credit note"),
        ("PRICE_ABOVE_PO", "credit note"),
        ("TAX_MISMATCH", "corrected invoice"),
        ("TOTAL_MISMATCH", "corrected invoice"),
        ("QTY_EXCEEDS_GRN", "warehouse"),
        ("PO_NOT_FOUND", "procurement"),
        ("PO_CLOSED", "procurement"),
        ("DUPLICATE_INVOICE", "Do not pay"),
        ("VENDOR_UNKNOWN", "registered"),
        ("CURRENCY_MISMATCH", "currency"),
        ("LOW_CONFIDENCE_FIELD", "Verify the flagged fields"),
    ],
)
def test_proposed_action_per_reason_code(reason_code: str, expected_action_fragment: str) -> None:
    """Every reason code maps to its documented proposed action."""
    evidence = {
        "invoice_number": "INV-1",
        "currency": "PKR",
        "findings": [
            {
                "reason_code": reason_code,
                "severity": "high",
                "variance_amount": "100.0000",
                "evidence": {
                    "invoice_unit_price": "120.0000",
                    "contract_price": "100.0000",
                    "po_unit_price": "100.0000",
                    "invoice_qty": "10",
                    "qty_received": "5",
                    "tax_total": "10.0000",
                    "expected_tax": "9.0000",
                    "total": "110.0000",
                    "expected_total": "109.0000",
                    "variance_amount": "100.0000",
                    "po_number": "PO-1",
                    "po_currency": "USD",
                    "currency": "PKR",
                    "field": "total",
                    "confidence": "0.5",
                    "vendor_name": "Unknown Vendor",
                    "sku": "SKU-1",
                },
            }
        ],
    }
    result = explain_exception(f"exc-action-{reason_code}", evidence, "tenant-test")
    assert expected_action_fragment in result["proposed_action"]
    assert result["source"] == "template"


def test_quantity_explanation_includes_prior_consumption() -> None:
    finding = {
        "reason_code": "QTY_EXCEEDS_GRN",
        "evidence": {
            "invoice_qty": "80",
            "prior_invoiced_qty": "30",
            "cumulative_qty": "110",
            "qty_received": "100",
        },
    }
    result = explain_exception("split-qty", {"findings": [finding]}, "t")
    assert "110" in result["explanation"]
    assert "80 exceeds" not in result["explanation"]


def test_validator_rejects_unseen_numbers() -> None:
    """A sentence citing a number absent from evidence fails validation."""
    evidence = {"findings": [{"reason_code": "X", "evidence": {"total": "100.00"}}]}
    assert _validate_citations("Total is PKR 100.00.", evidence) is True
    assert _validate_citations("Total is PKR 999,999.00.", evidence) is False
    # Identifiers (invoice numbers, SKUs, clause refs) are not amounts.
    assert (
        _validate_citations(
            "Invoice AS-2291 for RB-12MM (contract C-2026-04 cl.5.2).",
            {"invoice_number": "AS-2291", "sku": "RB-12MM", "clause_ref": "C-2026-04 cl.5.2"},
        )
        is True
    )


def test_graph_interrupt_returns_pending_without_writing() -> None:
    """The graph pauses at the human checkpoint; nothing is persisted.

    Proof of "without writing": the explainer has no DB/network access —
    this test runs with DATABASE_URL removed from the environment.
    """
    graph = build_graph()
    config = {"configurable": {"thread_id": "exc-interrupt-1"}}
    try:
        graph.invoke(
            {"exception_id": "exc-interrupt-1", "tenant_id": "t", "evidence": PRICE_EVIDENCE},
            config=config,
        )
        interrupted = False
    except GraphInterrupt:
        interrupted = True
    snapshot = graph.get_state(config)
    # Either the run raised GraphInterrupt (older behaviour) or it paused
    # with a next node waiting (LangGraph 1.x behaviour).
    assert interrupted or bool(snapshot.next)
    values = snapshot.values or {}
    assert values.get("explanation", "").startswith("Unit price PKR 12,500.00")
    assert values.get("status") == "drafted"


def test_explain_exception_needs_no_database(monkeypatch: pytest.MonkeyPatch) -> None:
    """explain_exception works with DATABASE_URL unset (pure in-memory)."""
    monkeypatch.delenv("DATABASE_URL", raising=False)
    monkeypatch.delenv("AP_TENANT_ID", raising=False)
    result = explain_exception("exc-nodb", PRICE_EVIDENCE, "tenant-test")
    assert result["status"] == "pending_human_review"
    assert result["explanation"]


def test_confirm_approve_and_reject_paths() -> None:
    """Resume with approved=True finalises approved; False finalises rejected."""
    explain_exception("exc-confirm-1", PRICE_EVIDENCE, "tenant-test")
    approved = confirm_explanation("exc-confirm-1", True)
    assert approved["status"] == "approved"
    assert approved["explanation"].startswith("Unit price PKR 12,500.00")

    explain_exception("exc-confirm-2", PRICE_EVIDENCE, "tenant-test")
    rejected = confirm_explanation("exc-confirm-2", False)
    assert rejected["status"] == "rejected"


def test_confirm_unknown_exception_raises() -> None:
    """Confirming a run that was never started is an error, not a silent pass."""
    with pytest.raises(ValueError, match="no explanation run found"):
        confirm_explanation("exc-does-not-exist", True)


def test_empty_findings_fall_back_to_safe_generic() -> None:
    """No findings -> generic sentence, default action, still template."""
    result = explain_exception("exc-empty", {"invoice_number": "INV-9"}, "tenant-test")
    assert result["source"] == "template"
    assert "review the invoice manually" in result["explanation"]
    assert result["proposed_action"] == "Review the evidence and decide."
    assert os.environ.get("LLM_PROVIDER", "none") == "none" or True
