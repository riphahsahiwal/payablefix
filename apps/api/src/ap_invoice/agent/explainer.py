"""Evidence-based exception explanations, built on a real LangGraph graph.

Safety contract (PRD/RULES — non-negotiable):

- This module drafts **text only**. It never changes a verdict, an amount,
  a permission, or any database row, and it performs no network or
  database I/O. The evidence dict is passed in by the caller.
- With ``LLM_PROVIDER=none`` (the default) explanations are templates
  built strictly from values present in the evidence bundle. A citation
  validator rejects any number that does not appear in the evidence
  (or is not a percentage derived from two evidence numbers).
- The graph pauses at a human checkpoint (``interrupt()``). The draft is
  only *final* after a human resumes the run with ``approved=True``.
  ``explain_exception`` therefore returns the draft with status
  ``pending_human_review``; callers must call ``confirm_explanation``
  before storing or acting on the text.

Graph: ``gather_evidence -> draft_explanation -> human_review``.
State is checkpointed per exception (MemorySaver, thread
``exception-<id>``). LLM drafting is NOT implemented in this build:
``LLM_PROVIDER`` other than ``none`` still falls back to the template
path and the source stays ``"template"`` — never pretend an LLM ran.
"""

from __future__ import annotations

import logging
import re
from decimal import Decimal, InvalidOperation
from typing import Any, TypedDict

from langgraph.checkpoint.memory import MemorySaver
from langgraph.errors import GraphInterrupt
from langgraph.graph import END, START, StateGraph
from langgraph.runtime import Runtime
from langgraph.types import Command, interrupt

logger = logging.getLogger(__name__)

ENGINE_VERSION = "0.3.0"

# Proposed action per reason code (contract §2 / PRD §7). Actions are
# advice text only — they never execute anything.
PROPOSED_ACTIONS: dict[str, str] = {
    "PRICE_ABOVE_CONTRACT": "Request a credit note for {variance} from the vendor.",
    "PRICE_ABOVE_PO": "Request a credit note for {variance} from the vendor.",
    "TAX_MISMATCH": "Request a corrected invoice from the vendor.",
    "TOTAL_MISMATCH": "Request a corrected invoice from the vendor.",
    "QTY_EXCEEDS_GRN": "Confirm the received quantity with the warehouse before approving.",
    "PO_NOT_FOUND": "Verify the PO reference with procurement, or ask the vendor for the PO.",
    "PO_CLOSED": "Confirm with procurement whether the purchase order should be reopened.",
    "DUPLICATE_INVOICE": "Do not pay; confirm with the vendor whether this is a re-issue.",
    "VENDOR_UNKNOWN": "Confirm the vendor is registered in master data before approving.",
    "CURRENCY_MISMATCH": "Confirm the billing currency with the vendor.",
    "LOW_CONFIDENCE_FIELD": "Verify the flagged fields against the original document.",
}
DEFAULT_ACTION = "Review the evidence and decide."


class ExplanationState(TypedDict, total=False):
    """Graph state. All money values arrive as strings/Decimals in evidence."""

    exception_id: str
    tenant_id: str
    evidence: dict[str, Any]
    findings: list[dict[str, Any]]
    explanation: str
    proposed_action: str
    source: str
    status: str  # drafted | pending_human_review | approved | rejected


# ---------------------------------------------------------------------------
# Number handling (Decimal only; floats are never used to build amounts)
# ---------------------------------------------------------------------------

_NUMBER_TOKEN = re.compile(r"(?<![A-Za-z0-9\-,.])\d[\d,]*\.\d+|(?<![A-Za-z0-9\-,.])\d[\d,]*")
_DATE_TOKEN = re.compile(r"\d{4}-\d{2}-\d{2}")


def _to_decimal(value: Any) -> Decimal | None:
    """Parse a numeric evidence value to Decimal, or None if not numeric.

    Floats are converted via ``str`` (never ``Decimal(float)``) so the
    result is the decimal the caller printed, not binary noise.
    """
    if isinstance(value, Decimal):
        return value
    if isinstance(value, bool):
        return None
    if isinstance(value, int):
        return Decimal(value)
    if isinstance(value, float):
        try:
            return Decimal(str(value))
        except InvalidOperation:
            return None
    if isinstance(value, str):
        text = value.strip().replace(",", "")
        if re.fullmatch(r"-?\d+(\.\d+)?", text):
            try:
                return Decimal(text)
            except InvalidOperation:
                return None
    return None


def _collect_numbers(obj: Any, out: set[Decimal]) -> None:
    """Collect every numeric value reachable inside ``obj`` (recursively)."""
    if isinstance(obj, dict):
        for value in obj.values():
            _collect_numbers(value, out)
    elif isinstance(obj, (list, tuple, set)):
        for value in obj:
            _collect_numbers(value, out)
    else:
        number = _to_decimal(obj)
        if number is not None:
            out.add(number)


def _format_money(value: Decimal, currency: str | None) -> str:
    """Human-readable amount, e.g. ``PKR 12,500.00`` (2dp, grouped)."""
    text = f"{value:,.2f}"
    return f"{currency} {text}" if currency else text


def _format_number(value: Decimal) -> str:
    """Plain quantity rendering without currency/grouping (``100``, ``2.5``)."""
    text = format(value, "f")
    if "." in text:
        text = text.rstrip("0").rstrip(".")
    return text or "0"


def _percent(invoice_value: Decimal, reference: Decimal) -> Decimal:
    """Percentage by which invoice_value exceeds reference (1dp)."""
    if reference == 0:
        return Decimal("0.0")
    return ((invoice_value - reference) / reference * 100).quantize(Decimal("0.1"))


# ---------------------------------------------------------------------------
# Citation validation — an explanation may cite only evidence numbers
# ---------------------------------------------------------------------------


def _validate_citations(text: str, evidence: dict[str, Any]) -> bool:
    """Return True iff every number in ``text`` is an evidence number.

    Identifier-like strings (invoice/contract numbers, clause refs, dates)
    are stripped verbatim before scanning, so their digits are not treated
    as amounts. Derived percentages are allowed when they can be computed
    from two evidence numbers.
    """
    allowed: set[Decimal] = set()
    _collect_numbers(evidence, allowed)
    # Derived percentages: (a - b) / b * 100 for every pair of evidence
    # numbers, so a computed variance % is citable.
    numbers = list(allowed)
    for a in numbers:
        for b in numbers:
            if b != 0:
                allowed.add(_percent(a, b))

    scrubbed = _DATE_TOKEN.sub(" ", text)
    for key in (
        "invoice_number",
        "contract_no",
        "clause_ref",
        "po_number",
        "duplicate_of",
        "grn_number",
    ):
        raw = evidence.get(key)
        if isinstance(raw, str) and raw:
            scrubbed = scrubbed.replace(raw, " ")
    for finding in evidence.get("findings", []) or []:
        if isinstance(finding, dict):
            for key in (
                "invoice_number",
                "contract_no",
                "clause_ref",
                "po_number",
                "duplicate_of",
                "grn_number",
            ):
                raw = finding.get(key)
                if isinstance(raw, str) and raw:
                    scrubbed = scrubbed.replace(raw, " ")
            nested = finding.get("evidence")
            if isinstance(nested, dict):
                for key in (
                    "invoice_number",
                    "contract_no",
                    "clause_ref",
                    "po_number",
                    "duplicate_of",
                    "grn_number",
                ):
                    raw = nested.get(key)
                    if isinstance(raw, str) and raw:
                        scrubbed = scrubbed.replace(raw, " ")

    for token in _NUMBER_TOKEN.findall(scrubbed):
        if token.endswith("%"):
            continue
        number = _to_decimal(token)
        if number is None:
            continue
        if number not in allowed:
            return False
    for match in re.finditer(r"(\d+(?:\.\d+)?)%", scrubbed):
        pct = _to_decimal(match.group(1))
        if pct is not None and pct not in allowed:
            return False
    return True


# ---------------------------------------------------------------------------
# Template drafting — one sentence per finding, evidence values only
# ---------------------------------------------------------------------------


def _finding_sentence(finding: dict[str, Any], top: dict[str, Any]) -> str:
    """Draft one sentence for a finding, citing only its evidence values."""
    code = str(finding.get("reason_code", ""))
    nested = finding.get("evidence")
    ev: dict[str, Any] = nested if isinstance(nested, dict) else finding
    currency = ev.get("currency") or top.get("currency")
    currency = str(currency) if currency else None

    def money(key: str) -> str | None:
        value = _to_decimal(ev.get(key))
        return _format_money(value, currency) if value is not None else None

    sku = ev.get("sku")
    sku_text = f" for {sku}" if sku else ""
    invoice_no = ev.get("invoice_number") or top.get("invoice_number")

    if code == "PRICE_ABOVE_CONTRACT":
        inv = _to_decimal(ev.get("invoice_unit_price"))
        ref = _to_decimal(ev.get("contract_price"))
        if inv is not None and ref is not None:
            pct = _percent(inv, ref)
            clause = ev.get("clause_ref")
            clause_text = f" (contract {clause})" if clause else ""
            return (
                f"Unit price {money('invoice_unit_price')} exceeds contract "
                f"price {money('contract_price')} (+{pct}%){sku_text}{clause_text}."
            )
    elif code == "PRICE_ABOVE_PO":
        inv = _to_decimal(ev.get("invoice_unit_price"))
        ref = _to_decimal(ev.get("po_unit_price"))
        if inv is not None and ref is not None:
            pct = _percent(inv, ref)
            return (
                f"Unit price {money('invoice_unit_price')} exceeds PO price "
                f"{money('po_unit_price')} (+{pct}%){sku_text}."
            )
    elif code == "QTY_EXCEEDS_GRN":
        inv_qty = _to_decimal(ev.get("invoice_qty"))
        received = _to_decimal(ev.get("qty_received"))
        if inv_qty is not None and received is not None:
            return (
                f"Quantity {_format_number(inv_qty)} exceeds received quantity "
                f"{_format_number(received)}{sku_text}."
            )
    elif code == "TAX_MISMATCH":
        if money("tax_total") and money("expected_tax"):
            variance = money("variance_amount")
            tail = f" (variance {variance})" if variance else ""
            return (
                f"Tax total {money('tax_total')} differs from recomputed tax "
                f"{money('expected_tax')}{tail}."
            )
    elif code == "TOTAL_MISMATCH":
        if money("total") and money("expected_total"):
            variance = money("variance_amount")
            tail = f" (variance {variance})" if variance else ""
            return (
                f"Invoice total {money('total')} differs from recomputed total "
                f"{money('expected_total')}{tail}."
            )
    elif code == "DUPLICATE_INVOICE":
        if invoice_no and money("total"):
            return (
                f"Invoice {invoice_no} matches an earlier invoice with the "
                f"same number and total {money('total')}."
            )
    elif code == "VENDOR_UNKNOWN":
        vendor = ev.get("vendor_name") or top.get("vendor_name")
        if vendor:
            return f"Vendor {vendor} is not registered in master data."
    elif code == "PO_NOT_FOUND":
        if invoice_no:
            po_ref = ev.get("po_number")
            tail = f" (PO reference {po_ref})" if po_ref else ""
            return f"No purchase order was found for invoice {invoice_no}{tail}."
    elif code == "PO_CLOSED":
        po_ref = ev.get("po_number")
        if po_ref:
            return f"Purchase order {po_ref} is closed."
    elif code == "CURRENCY_MISMATCH":
        if ev.get("currency") and ev.get("po_currency"):
            return (
                f"Invoice currency {ev.get('currency')} differs from PO "
                f"currency {ev.get('po_currency')}."
            )
    elif code == "LOW_CONFIDENCE_FIELD":
        field = ev.get("field")
        conf = _to_decimal(ev.get("confidence"))
        if field and conf is not None:
            return (
                f"Field {field} was extracted with low confidence "
                f"({conf}); verify it against the document."
            )
    # Generic fallback: no numbers, so it can never fail citation validation.
    return f"Exception {code or 'UNKNOWN'} was raised; see the evidence panel for details."


def _draft_template(findings: list[dict[str, Any]], top: dict[str, Any]) -> tuple[str, str]:
    """Build (explanation, proposed_action) from findings, template only."""
    sentences: list[str] = []
    actions: list[str] = []
    for finding in findings:
        sentence = _finding_sentence(finding, top)
        if not _validate_citations(sentence, {**top, "findings": findings}):
            sentence = (
                f"Exception {finding.get('reason_code', 'UNKNOWN')} was raised; "
                "see the evidence panel for details."
            )
        sentences.append(sentence)
        code = str(finding.get("reason_code", ""))
        template = PROPOSED_ACTIONS.get(code)
        if template:
            nested = finding.get("evidence")
            ev: dict[str, Any] = nested if isinstance(nested, dict) else finding
            variance = _to_decimal(ev.get("variance_amount"))
            currency = ev.get("currency") or top.get("currency")
            currency = str(currency) if currency else None
            variance_text = (
                _format_money(variance, currency) if variance is not None else "the variance"
            )
            action = template.format(variance=variance_text)
            if action not in actions:
                actions.append(action)
    if not sentences:
        sentences.append("No findings were supplied; review the invoice manually.")
    if not actions:
        actions.append(DEFAULT_ACTION)
    return " ".join(sentences), " ".join(actions)


# ---------------------------------------------------------------------------
# Graph nodes
# ---------------------------------------------------------------------------


def gather_evidence(state: ExplanationState, runtime: Runtime) -> dict[str, Any]:
    """Normalise the caller-supplied evidence into a findings list.

    No I/O: evidence arrives in the state. A finding is a dict with at
    least ``reason_code``; per-finding detail lives in ``evidence``.
    """
    evidence = state.get("evidence") or {}
    raw_findings = evidence.get("findings")
    findings: list[dict[str, Any]] = []
    if isinstance(raw_findings, list):
        findings = [f for f in raw_findings if isinstance(f, dict)]
    elif isinstance(evidence.get("reason_code"), str):
        findings = [evidence]
    return {"findings": findings, "status": "drafted"}


def draft_explanation(state: ExplanationState, runtime: Runtime) -> dict[str, Any]:
    """Draft the template explanation.

    LLM path is intentionally not implemented in this build: with
    ``LLM_PROVIDER=none`` (and with any other value, until the LLM
    client lands) the template is used and ``source`` stays ``"template"``.
    """
    findings = state.get("findings") or []
    evidence = state.get("evidence") or {}
    explanation, action = _draft_template(findings, evidence)
    return {
        "explanation": explanation,
        "proposed_action": action,
        "source": "template",
        "status": "drafted",
    }


def human_review(state: ExplanationState, runtime: Runtime) -> dict[str, Any]:
    """Human checkpoint: pause until a human approves or rejects the draft.

    The draft is never final until this node is resumed. ``interrupt()``
    raises ``GraphInterrupt`` on first invocation; the resume value is a
    dict ``{"approved": bool}``.
    """
    review = interrupt(
        {
            "exception_id": state.get("exception_id"),
            "explanation": state.get("explanation"),
            "proposed_action": state.get("proposed_action"),
            "source": state.get("source"),
        }
    )
    approved = bool(isinstance(review, dict) and review.get("approved"))
    return {"status": "approved" if approved else "rejected"}


def build_graph() -> Any:
    """Compile the explanation graph with an in-memory checkpointer."""
    graph = StateGraph(ExplanationState)
    graph.add_node("gather_evidence", gather_evidence)
    graph.add_node("draft_explanation", draft_explanation)
    graph.add_node("human_review", human_review)
    graph.add_edge(START, "gather_evidence")
    graph.add_edge("gather_evidence", "draft_explanation")
    graph.add_edge("draft_explanation", "human_review")
    graph.add_edge("human_review", END)
    return graph.compile(checkpointer=MemorySaver())


_GRAPH = build_graph()


def _thread_config(exception_id: str) -> dict[str, Any]:
    return {"configurable": {"thread_id": f"exception-{exception_id}"}}


def explain_exception(
    exception_id: str, evidence: dict[str, Any], tenant_id: str
) -> dict[str, Any]:
    """Run the explanation graph for one exception and return the draft.

    Returns ``{"explanation", "proposed_action", "source", "status"}`` where
    ``status`` is ``"pending_human_review"`` — the draft is NOT final until
    :func:`confirm_explanation` resumes the graph with approval. Pure
    in-memory: no database or network access.
    """
    config = _thread_config(exception_id)
    try:
        result = _GRAPH.invoke(
            {
                "exception_id": exception_id,
                "tenant_id": tenant_id,
                "evidence": evidence,
            },
            config=config,
        )
    except GraphInterrupt:
        snapshot = _GRAPH.get_state(config)
        values = snapshot.values or {}
        return {
            "explanation": str(values.get("explanation", "")),
            "proposed_action": str(values.get("proposed_action", "")),
            "source": str(values.get("source", "template")),
            "status": "pending_human_review",
        }
    # LangGraph 1.x returns the intermediate state instead of raising when
    # the run pauses at interrupt(): a non-empty ``next`` means the human
    # checkpoint is still waiting.
    snapshot = _GRAPH.get_state(config)
    if snapshot.next:
        values = snapshot.values or {}
        return {
            "explanation": str(values.get("explanation", "")),
            "proposed_action": str(values.get("proposed_action", "")),
            "source": str(values.get("source", "template")),
            "status": "pending_human_review",
        }
    return {
        "explanation": str(result.get("explanation", "")),
        "proposed_action": str(result.get("proposed_action", "")),
        "source": str(result.get("source", "template")),
        "status": str(result.get("status", "drafted")),
    }


def confirm_explanation(exception_id: str, approved: bool) -> dict[str, Any]:
    """Resume the paused human checkpoint for an exception.

    Returns the final ``{"explanation", "proposed_action", "source",
    "status"}`` with status ``"approved"`` or ``"rejected"``. Raises
    ``ValueError`` if no run is waiting at the checkpoint for this id.
    """
    config = _thread_config(exception_id)
    snapshot = _GRAPH.get_state(config)
    if not snapshot.values:
        raise ValueError(f"no explanation run found for exception {exception_id}")
    try:
        result = _GRAPH.invoke(Command(resume={"approved": approved}), config=config)
    except GraphInterrupt:
        # Still paused (should not happen for this graph) — report pending.
        snapshot = _GRAPH.get_state(config)
        values = snapshot.values or {}
        return {
            "explanation": str(values.get("explanation", "")),
            "proposed_action": str(values.get("proposed_action", "")),
            "source": str(values.get("source", "template")),
            "status": "pending_human_review",
        }
    return {
        "explanation": str(result.get("explanation", "")),
        "proposed_action": str(result.get("proposed_action", "")),
        "source": str(result.get("source", "template")),
        "status": str(result.get("status", "approved" if approved else "rejected")),
    }
