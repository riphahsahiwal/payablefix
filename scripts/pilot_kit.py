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
    root.mkdir(mode=0o700, parents=False, exist_ok=False)
    participant = root / "participant"
    participant.mkdir(mode=0o700)
    for key, (label, _, _) in CASES.items():
        (participant / f"Case-{key}.pdf").write_bytes(files[label])
    (participant / "Start.html").write_text(html, encoding="utf8")
    (root / "Facilitator.md").write_text(guide, encoding="utf8")
    with (root / "session.csv").open("x", encoding="utf8", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(FIELDS)
        writer.writerows([key, "", "", "", ""] for key in CASES)


def score(path):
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
        return {"complete": False, "pairs": len(manual)}
    before, after = median(manual), median(assisted)
    change = Decimal(100) * (before - after) / before
    return {
        "complete": True,
        "pairs": len(manual),
        "manual_median_s": before,
        "assisted_median_s": after,
        "corrections": changes,
        "reduction_pct": f"{change:.2f}",
        "time_target": change >= 60,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("operation", choices=("prepare", "score"))
    parser.add_argument("path", type=Path)
    args = parser.parse_args()
    try:
        if args.operation == "prepare":
            prepare(args.path)
            print(
                "Five practice invoices and a blank worksheet prepared. No invitations sent."
            )
        else:
            print(json.dumps(score(args.path)))
    except (ValueError, OSError, csv.Error):
        parser.error(
            "Use a new folder with an existing parent or an intact five-case worksheet."
        )


if __name__ == "__main__":
    main()
