"""Offline client review. Collect no customer material and authorize no operations."""

import argparse
import json
import stat
import sys
from datetime import UTC, datetime
from pathlib import Path

import launch_review
from review_inventory import unique

REASONS = (
    "DUPLICATE_INVOICE",
    "VENDOR_UNKNOWN",
    "PO_NOT_FOUND",
    "PO_CLOSED",
    "QTY_EXCEEDS_GRN",
    "PRICE_ABOVE_PO",
    "PRICE_ABOVE_CONTRACT",
    "TAX_MISMATCH",
    "TOTAL_MISMATCH",
    "CURRENCY_MISMATCH",
    "LOW_CONFIDENCE_FIELD",
    "VENDOR_MISMATCH",
    "CREDIT_NOTE_REVIEW",
)
CHECKS = {
    "operations": [
        "current_build_verified",
        "hosted_session_expiry",
        "isolated_restore_verified",
        "synthetic_pilot_reviewed",
        "trial_access_closed",
        "hosted_financial_hold_tested",
        "zero_cost_rechecked",
    ],
    "commercial": [
        "buyer_and_budget_verified",
        "scope_and_exit_agreed",
        "price_agreed",
        "currency_and_credit_policy",
        "erp_scope_agreed",
        "accountant_review",
        "qualified_terms_review",
        "signed_terms",
    ],
    "protection": [
        "signed_processing_terms",
        "written_consent",
        "permitted_fields_defined",
        "providers_and_locations_reviewed",
        "retention_and_backup_expiry_agreed",
        "withdrawal_and_incident_plan",
        "fresh_tenant_isolation_tested",
        "individual_access_and_mfa",
        "private_files_verified",
        "external_models_off",
    ],
    "validation": [
        "protocol_reviewed",
        "approver_and_labels_agreed",
        "sensitive_exclusions_agreed",
        "stop_rules_acknowledged",
        "secure_closeout_plan",
        "owner_protocol_approved",
    ],
    "outcomes": [
        "customer_authorization_recorded",
        "independent_labels_checked",
        "aggregate_results_reviewed",
        "safety_incidents_resolved",
        "withdrawals_reconciled",
        "access_revocation_verified",
        "retention_or_deletion_verified",
        "customer_decision_recorded",
    ],
}
INTERVIEWS = (
    "completed",
    "roles",
    "costly_incidents",
    "recurring",
    "demo_or_pilot_requests",
    "buyer_identified",
    "erp_required",
    "auto_approval_required",
)
CELLS = (
    "overbilled_flagged",
    "overbilled_cleared",
    "other_wrong_flagged",
    "other_wrong_cleared",
    "clean_flagged",
    "clean_cleared",
)
COUNTS = CELLS + (
    "sensitive_excluded",
    "withdrawn",
    "label_disagreements",
    "unresolved_labels",
    "text_pdfs",
    "manual_scans",
)
LIMITS = {"live_data_authorized": False, "financial_actions_authorized": False}
SAMPLE_SIZE = 20


def require(ok):
    if not ok:
        raise ValueError("Inconsistent evidence")


def schema(doc, fields):
    require(type(doc) is dict and set(doc) == set(fields))


def count(n):
    require(type(n) is int and 0 <= n <= 2**31 - 1)
    return n


def discovery(data):
    """Apply the proposal in VALIDATION_SCORECARD, never a buying decision."""
    schema(data, INTERVIEWS)
    n = count(data["completed"])
    require(all(count(x) <= n for x in data.values()))
    require(data["roles"] <= 3 and bool(n) == bool(data["roles"]))
    criteria = {
        "five_interviews": n >= 5,
        "two_roles": data["roles"] >= 2,
        "costly_incidents": data["costly_incidents"] >= 3,
        "recurring": data["recurring"] >= 3,
        "demo_or_pilot_requests": data["demo_or_pilot_requests"] >= 2,
        "buyer_identified": data["buyer_identified"] >= 1,
        "erp_required_by_majority": data["erp_required"] * 2 <= n,
        "auto_approval_required_by_majority": data["auto_approval_required"] * 2 <= n,
    }
    gaps = [key for key, ok in criteria.items() if not ok]
    if n < 5:
        result = "collect_interviews"
    elif gaps:
        result = "revisit_fit"
    else:
        result = "discuss_pilot"
    return {"completed": n, "result": result, "unmet_or_disqualifying": gaps}


def assess(data, now, launch_folder=None):
    """Keep proposed interview signals separate from signed evidence and launch data."""
    schema(data, ("discovery", "checks"))
    findings = discovery(data["discovery"])
    checks = data["checks"]
    schema(checks, CHECKS)
    outstanding = {}
    for group, keys in CHECKS.items():
        values = checks[group]
        schema(values, keys)
        require(all(type(x) is bool for x in values.values()))
        outstanding[group] = [k for k in keys if not values[k]]
    blockers = ["launch_evidence_missing"]
    if launch_folder is not None:
        blockers = launch_review.assess(launch_folder, now)["blockers"]
    preparing = bool(
        blockers
        or any(gaps for group, gaps in outstanding.items() if group != "outcomes")
        or findings["unmet_or_disqualifying"]
    )
    return {
        **LIMITS,
        "preparation": "hold" if preparing else "owner_review_only",
        "status": "hold"
        if preparing or outstanding["outcomes"]
        else "owner_review_only",
        "discovery": findings,
        "open": outstanding,
        "launch": blockers,
    }


def ratio(hits, total):
    return [hits, total] if total else None


def measure(data):
    """Use joint counts to prevent hiding an unsafe clearance in separate totals."""
    schema(data, (*COUNTS, "reasons"))
    for key in COUNTS:
        count(data[key])
    flagged, missed, other, other_missed, burden, clean = (data[k] for k in CELLS)
    n = sum(data[k] for k in CELLS)
    require(n == data["text_pdfs"] + data["manual_scans"] and n <= SAMPLE_SIZE)
    require(data["unresolved_labels"] <= data["label_disagreements"] <= n)
    wrong = flagged + missed + other + other_missed
    reasons = data["reasons"]
    require(type(reasons) is dict and set(reasons) <= set(REASONS))
    per_reason = {}
    labelled = 0
    undetected = 0
    for code in REASONS:
        pair = reasons.get(code, [0, 0])
        require(type(pair) is list and len(pair) == 2)
        truth, hits = map(count, pair)
        require(hits <= truth <= wrong and hits <= flagged + other)
        labelled += truth
        undetected += truth - hits
        per_reason[code] = ratio(hits, truth)
    # Reasons can overlap. Every wrong invoice needs a label and each
    # falsely cleared invoice must have at least one missed reason.
    false_clears = missed + other_missed
    require(labelled >= wrong and undetected >= false_clears)
    positive = flagged + missed
    if false_clears:
        outcome = "stop"
    elif (
        n != SAMPLE_SIZE
        or not positive
        or data["unresolved_labels"]
        or data["manual_scans"]
    ):
        outcome = "inconclusive"
    else:
        outcome = "review_only"
    return {
        "outcome": outcome,
        "retained": n,
        "excluded": data["sensitive_excluded"],
        "withdrawn": data["withdrawn"],
        "text_pdfs": data["text_pdfs"],
        "manual_scans": data["manual_scans"],
        "label_disagreements": data["label_disagreements"],
        "unresolved_labels": data["unresolved_labels"],
        "overbilling_recall": ratio(flagged, positive),
        "recall_below_target": 100 * flagged < 95 * positive if positive else None,
        "false_clears": false_clears,
        "per_reason": per_reason,
        "clean_wrongly_flagged": ratio(burden, clean + burden),
    }


def read(path):
    info = path.lstat()
    require(stat.S_ISREG(info.st_mode) and info.st_size <= 65536)
    with path.open("rb") as stream:
        raw = stream.read(65537)
    require(len(raw) <= 65536)
    return json.loads(raw.decode("utf-8-sig"), object_pairs_hook=unique)


def sample(path):
    doc = read(path)
    schema(doc, ("synthetic_only", "counts"))
    require(doc["synthetic_only"] is True)
    return doc["counts"]


def rehearse():
    base = sample(Path(__file__).with_name("client-sample.synthetic.json"))
    scenarios = {
        "complete": base,
        "unsafe_clear": dict(base, overbilled_flagged=5, overbilled_cleared=1),
        "no_overbilling": dict(
            base,
            overbilled_flagged=0,
            clean_cleared=16,
            reasons={"DUPLICATE_INVOICE": [1, 1]},
        ),
        "withdrawn_pending_replacement": dict(
            base, withdrawn=2, text_pdfs=19, clean_cleared=9
        ),
        "unresolved": dict(base, unresolved_labels=1),
    }
    results = {key: measure(value) for key, value in scenarios.items()}
    require(results["complete"]["outcome"] == "review_only")
    require(results["unsafe_clear"]["outcome"] == "stop")
    require(
        all(
            results[k]["outcome"] == "inconclusive"
            for k in ("no_overbilling", "withdrawn_pending_replacement", "unresolved")
        )
    )
    return {**LIMITS, "synthetic_only": True, "scenarios": results}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    check = sub.add_parser("review")
    check.add_argument("file", type=Path)
    check.add_argument("--launch", type=Path)
    sub.add_parser("score-synthetic").add_argument("file", type=Path)
    sub.add_parser("rehearse")
    args = parser.parse_args(argv)
    try:
        if args.action == "review":
            result = assess(read(args.file), datetime.now(UTC), args.launch)
            hold = result["status"] == "hold"
        elif args.action == "score-synthetic":
            stats = measure(sample(args.file))
            result = {**LIMITS, "synthetic_only": True, "measurement": stats}
            hold = stats["outcome"] != "review_only"
        else:
            result = rehearse()
            hold = False
    except (
        ValueError,
        TypeError,
        AttributeError,
        KeyError,
        OSError,
        OverflowError,
        SyntaxError,
        RecursionError,
    ):
        print(
            "Invalid or missing evidence. Keep processing on hold. Check the local template.",
            file=sys.stderr,
        )
        return 2
    print(json.dumps(result, indent=2))
    return int(hold)


if __name__ == "__main__":
    raise SystemExit(main())
