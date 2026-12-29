"""Build and score offline, anonymous synthetic exercises. No application access."""

import argparse
import csv
import json
import re
import runpy
from decimal import Decimal
from pathlib import Path
from statistics import median

ROOT = Path(__file__).resolve().parents[1]

FIELDS = ("case", "manual_seconds", "assisted_seconds", "result", "corrections")
CLOSEOUT = (
    "retention_terms_confirmed",
    "inventory_reconciled",
    "expiry_confirmed",
    "operator_authorized",
    "invitation_revocation_checked",
    "trial_access_denied",
    "purge_counts_match_receipt",
    "private_files_reconciled",
    "shared_identities_preserved",
    "external_accounts_reconciled",
    "audit_receipt_retained",
    "backup_expiry_reconciled",
)


def outstanding(record):
    """Report missing owner attestations. This function has no deletion authority."""
    if (
        type(record) is not dict
        or set(record) != set(CLOSEOUT)
        or any(type(v) is not bool for v in record.values())
    ):
        raise ValueError
    return [key for key in CLOSEOUT if not record[key]]


def read_closeout(path):
    def unique(pairs):
        if len(dict(pairs)) != len(pairs):
            raise ValueError
        return dict(pairs)

    if path.is_symlink() or not path.is_file() or path.stat().st_size > 4096:
        raise ValueError
    record = json.loads(path.read_text(encoding="utf-8-sig"), object_pairs_hook=unique)
    outstanding(record)
    return record


CASES = {
    "A": ("Correct invoice", "001", [(1, 10, 1000), (2, 5, 500)]),
    "B": ("Contract overcharge", "002", [(1, 10, 1200), (2, 5, 500)]),
    "C": ("Duplicate invoice", "001", [(1, 10, 1000), (2, 5, 500)]),
    "D": ("Split quantity", "005", [(3, 60, 250), (3, 60, 250)]),
    "E": ("Unknown vendor", "003", [(1, 2, 1000)]),
}


def originals():
    # Load only the pure renderer. The extraction package initializer loads
    # service configuration that a private, disconnected rehearsal lacks.
    renderer = ROOT / "apps/api/src/ap_invoice/extraction/sample_document.py"
    build_sample = runpy.run_path(str(renderer))["build_sample"]
    files = {}
    for key, (label, number, items) in CASES.items():
        lines = [
            {
                "sku": f"SKU-TRIAL-{sku}",
                "qty": Decimal(qty),
                "unit_price": Decimal(price),
                "amount": (Decimal(qty) * Decimal(price)).quantize(Decimal("0.0001")),
            }
            for sku, qty, price in items
        ]
        files[label] = build_sample(
            f"TRIAL-INV-{number}",
            None if key == "E" else "TRIAL-PO-001",
            lines,
            duplicate=key == "C",
        )[0]
    return files


def prepare(root):
    if not root.name:
        raise ValueError
    files = originals()
    source = ROOT / "docs/validation"
    html = (source / "practice.html").read_text(encoding="utf8")
    guide = (source / "SYNTHETIC_PILOT.md").read_text(encoding="utf8")
    review = (source / "PILOT_REVIEW.md").read_text(encoding="utf8")
    root.mkdir(mode=0o700, parents=False, exist_ok=False)
    participant = root / "participant"
    participant.mkdir(mode=0o700)
    for key, (label, _, _) in CASES.items():
        (participant / f"Case-{key}.pdf").write_bytes(files[label])
    (participant / "Start.html").write_text(html, encoding="utf8")
    (root / "Facilitator.md").write_text(guide, encoding="utf8")
    (root / "Private-review.md").write_text(review, encoding="utf8")
    (root / "closeout.json").write_text(
        json.dumps(dict.fromkeys(CLOSEOUT, False), indent=2) + "\n", encoding="utf8"
    )
    with (root / "session.csv").open("x", encoding="utf8", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(FIELDS)
        writer.writerows([key, "", "", "", ""] for key in CASES)


def _session(path):
    """Validate one five-case session. Never include supplied text in output."""
    if path.stat().st_size > 4096:
        raise ValueError
    with path.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.reader(handle, strict=True)
        if tuple(next(reader, ())) != FIELDS:
            raise ValueError
        rows = list(reader)
    if len(rows) != len(CASES) or any(len(row) != 5 for row in rows):
        raise ValueError
    if {row[0] for row in rows} != set(CASES):
        raise ValueError
    manual, assisted = [], []
    changes = 0
    for _, baseline, tool, outcome, edits in rows:
        if outcome not in ("", "correct", "assisted", "wrong", "stopped"):
            raise ValueError
        if any(t and not re.fullmatch(r"[1-9][0-9]{0,4}", t) for t in (baseline, tool)):
            raise ValueError
        if edits and not re.fullmatch(r"0|[1-9][0-9]?", edits):
            raise ValueError
        if outcome == "correct" and baseline and tool and edits:
            manual.append(int(baseline))
            assisted.append(int(tool))
            changes += int(edits)
    if len(manual) != len(CASES):
        return rows, {"complete": False, "pairs": len(manual)}
    before, after = median(manual), median(assisted)
    change = Decimal(100) * (before - after) / before
    return rows, {
        "complete": True,
        "pairs": len(manual),
        "manual_median_s": before,
        "assisted_median_s": after,
        "corrections": changes,
        "reduction_pct": f"{change:.2f}",
        "time_target": change >= 60,
    }


def score(path):
    return _session(path)[1]


def summarize(paths):
    """Count every exercise, including stopped sessions. No personal identifiers."""
    cases = {
        key: {
            "correct": 0,
            "assisted": 0,
            "wrong": 0,
            "stopped": 0,
            "blank": 0,
            "measured": 0,
            "below_target": 0,
            "corrections": 0,
        }
        for key in CASES
    }
    seen = set()
    complete = pairs = met = 0
    for path in paths:
        info = path.stat()
        key = (info.st_dev, info.st_ino)
        if path.is_symlink() or not path.is_file() or key in seen:
            raise ValueError
        seen.add(key)
        rows, result = _session(path)
        for case, baseline, tool, outcome, edits in rows:
            cases[case][outcome or "blank"] += 1
            if outcome == "correct" and baseline and tool and edits:
                cases[case]["measured"] += 1
                cases[case]["below_target"] += int(5 * int(tool) > 2 * int(baseline))
            cases[case]["corrections"] += int(edits or 0)
        complete += int(result["complete"])
        pairs += result["pairs"]
        met += int(result.get("time_target", False))
    if not seen:
        raise ValueError
    # A slow case must not hide a stopped or incorrect trial. Keep the
    # existing session-level time goal separate from facilitator guidance.
    steps = {}
    for case, counts in cases.items():
        for condition, action in (
            (counts["stopped"], "investigate_stop"),
            (counts["wrong"], "review_error"),
            (counts["assisted"], "repeat_unassisted"),
            (counts["measured"] < len(seen), "record_missing_pair"),
            (counts["below_target"], "review_time"),
            (counts["corrections"], "review_corrections"),
        ):
            if condition:
                steps[case] = action
                break
    report = {
        "next_steps": steps,
        "practice": {
            "within_size": 1 <= len(seen) <= 3,
            "ready_for_debrief": 1 <= len(seen) <= 3 and complete == len(seen),
            "invited": False,
            "release_authorized": False,
        },
        "sessions": len(seen),
        "complete_sessions": complete,
        "pairs": pairs,
        "cases": cases,
    }
    if complete == len(seen):
        report.update(meeting_target=met, time_target=met == complete)
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "operation", choices=("prepare", "score", "summary", "closeout")
    )
    parser.add_argument("path", type=Path)
    args = parser.parse_args()
    try:
        if args.operation == "prepare":
            prepare(args.path)
            print(
                "Five practice invoices and a blank worksheet prepared. No invitations sent."
            )
        elif args.operation == "closeout":
            gaps = outstanding(read_closeout(args.path))
            print(
                json.dumps(
                    {
                        "outstanding_attestations": gaps,
                        "provider_actions_performed": False,
                    },
                    indent=2,
                )
            )
            return int(bool(gaps))
        elif args.operation == "summary":
            if not args.path.name or args.path.is_symlink():
                raise ValueError
            print(
                json.dumps(
                    summarize(
                        p for p in args.path.iterdir() if p.suffix.lower() == ".csv"
                    ),
                    indent=2,
                )
            )
        else:
            print(json.dumps(score(args.path)))
    except (ValueError, OSError, csv.Error):
        parser.error(
            "Check the output folder, five-case worksheets or closeout inventory."
        )


if __name__ == "__main__":
    raise SystemExit(main())
