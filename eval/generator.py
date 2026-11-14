"""Deterministic synthetic invoice generator (eval harness).

Generates a frozen test set of invoice PDFs (reportlab, monospace layout
the text-layer parser can read) plus ``labels.json`` with ground-truth
fields, fault type, expected reason codes, and the match context
(PO / GRNs / contract prices / duplicate links) the eval runner needs
to build match-engine inputs.

Deterministic: ``random.Random(42)``; same seed → same files, same
labels, same UUIDs (uuid5). Synthetic data only — no real vendors,
prices, or invoice numbers.

Faults (8 categories, 25 cases each, 200 total):
    clean, duplicate, price-above-contract, qty-above-grn,
    tax-mismatch, total-mismatch, unknown-vendor, missing-po.

Usage:
    uv run python eval/generator.py [--out DIR] [--total 200] [--seed 42]
    uv run python eval/generator.py --samples [--out DIR]
"""

from __future__ import annotations

import argparse
import json
import random
import uuid
from datetime import date, timedelta
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path
from typing import Any

from reportlab.lib.pagesizes import A4  # type: ignore[import-untyped]
from reportlab.pdfgen import canvas  # type: ignore[import-untyped]

DEFAULT_SEED = 42
TAX_RATE = Decimal("0.18")
CONTRACT_VALID_FROM = date(2026, 1, 1)
CONTRACT_VALID_TO = date(2026, 12, 31)
DATASET_VERSION = "frozen_test-v1"

FAULTS = (
    "clean",
    "duplicate",
    "price-above-contract",
    "qty-above-grn",
    "tax-mismatch",
    "total-mismatch",
    "unknown-vendor",
    "missing-po",
)

# --- Synthetic vendor universe -------------------------------------------
# (vendor name, invoice prefix, [(sku, description, contract unit price)])


VENDORS: list[tuple[str, str, list[tuple[str, str, str]]]] = [
    (
        "Alpha Steel Ltd",
        "AS",
        [
            ("RB-12MM", "Rebar 12mm", "11000"),
            ("RB-16MM", "Rebar 16mm", "13500"),
            ("MS-PLT", "MS Plate 10mm", "8500"),
        ],
    ),
    (
        "BuildMart Traders",
        "BM",
        [
            ("CMT-BAG", "Cement 50kg", "1150"),
            ("SAND-T", "Sand per ton", "3200"),
            ("BRK-1000", "Bricks 1000pc", "14500"),
        ],
    ),
    (
        "TechSupply (Pvt) Ltd",
        "TS",
        [
            ("LAP-14", "Laptop 14in", "185000"),
            ("MON-24", "Monitor 24in", "42000"),
            ("KBD-WL", "Keyboard wireless", "6500"),
        ],
    ),
    (
        "Office Depot PK",
        "OD",
        [
            ("PAP-A4", "Paper A4 ream", "950"),
            ("INK-BK", "Ink cartridge black", "12500"),
            ("CHR-EX", "Chair executive", "38000"),
        ],
    ),
    (
        "Fasteners & Co",
        "FC",
        [
            ("BLT-M8", "Bolt M8 box", "2400"),
            ("NUT-M8", "Nut M8 box", "1800"),
            ("WSH-M8", "Washer M8 box", "900"),
        ],
    ),
    (
        "GreenEnergy Solar",
        "GS",
        [
            ("PNL-550", "Solar panel 550W", "68000"),
            ("INV-5K", "Inverter 5kW", "245000"),
            ("BAT-100", "Battery 100Ah", "42000"),
        ],
    ),
]

GHOST_VENDORS = (
    "Ghost Supplies (Pvt) Ltd",
    "Phantom Traders",
    "NoName Enterprises",
    "Mystery Goods Co",
    "Unknown Vendor LLC",
)


def _uuid(kind: str, key: str) -> str:
    return str(uuid.uuid5(uuid.NAMESPACE_DNS, f"ap-invoice:{kind}:{key}"))


def _money(value: Decimal) -> Decimal:
    return value.quantize(Decimal("0.0001"), rounding=ROUND_HALF_UP)


def _money2(value: Decimal) -> Decimal:
    """Round to 2dp — what is actually printed on the invoice.

    Tax/total are printed with 2 decimals, so labels must store the
    2dp-rounded value; otherwise the label disagrees with the PDF by a
    fraction of a cent and extraction looks wrong.
    """
    return value.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def _fmt2(value: Decimal) -> str:
    return f"{value:.2f}"


def _po_line_id(po_number: str, line_no: int) -> str:
    return _uuid("po-line", f"{po_number}:{line_no}")


def _contract_prices(vendor_idx: int) -> list[dict[str, Any]]:
    _, _, skus = VENDORS[vendor_idx]
    return [
        {
            "sku": sku,
            "agreed_unit_price": str(_money(Decimal(price))),
            "valid_from": CONTRACT_VALID_FROM.isoformat(),
            "valid_to": CONTRACT_VALID_TO.isoformat(),
            "clause_ref": f"C-2026-{vendor_idx + 1:02d} cl.5.2",
            "contract_no": f"C-2026-{vendor_idx + 1:02d}",
        }
        for sku, _, price in skus
    ]


def _build_case(rng: random.Random, case_id: str, fault: str) -> dict[str, Any]:
    """Build one case: invoice fields + match context + expected reasons."""
    vendor_idx = rng.randrange(len(VENDORS))
    vendor_name, prefix, skus = VENDORS[vendor_idx]
    vendor_id: str | None = _uuid("vendor", vendor_name)
    seq = rng.randrange(1000, 9999)
    invoice_number = f"{prefix}-{seq}"
    invoice_date = date(2026, 10, 1) + timedelta(days=rng.randrange(0, 44))
    po_number = f"PO-2026-{rng.randrange(1000, 9999):04d}"
    po_id = _uuid("po", po_number)

    n_lines = rng.choice([1, 2, 2, 3])
    chosen = rng.sample(skus, n_lines)
    lines: list[dict[str, Any]] = []
    po_lines: list[dict[str, Any]] = []
    grn_lines: list[dict[str, Any]] = []
    for i, (sku, desc, price) in enumerate(chosen, start=1):
        contract_price = Decimal(price)
        qty = Decimal(rng.randrange(5, 201))
        received = qty
        unit_price = contract_price
        if fault == "price-above-contract":
            unit_price = _money(contract_price * Decimal("1.136"))
        if fault == "qty-above-grn":
            received = max(Decimal(1), qty - Decimal(rng.randrange(10, 31)))
        amount = _money(qty * unit_price)
        lines.append(
            {
                "line_no": i,
                "sku": sku,
                "description": desc,
                "qty": str(qty),
                "unit_price": str(_money(unit_price)),
                "amount": str(amount),
                "tax_rate": str(TAX_RATE),
            }
        )
        po_lines.append(
            {
                "id": _po_line_id(po_number, i),
                "line_no": i,
                "sku": sku,
                "qty": str(qty),
                "unit_price": str(_money(contract_price)),
                "tax_rate": str(TAX_RATE),
            }
        )
        grn_lines.append(
            {"po_line_id": _po_line_id(po_number, i), "qty_received": str(received)}
        )

    subtotal = _money(sum((Decimal(ln["amount"]) for ln in lines), Decimal(0)))
    tax_total = _money2(subtotal * TAX_RATE)
    total = _money2(subtotal + tax_total)
    expected: list[str] = []

    if fault == "tax-mismatch":
        tax_total = _money2(subtotal * Decimal("0.17"))
        total = _money2(subtotal + tax_total)
        expected = ["TAX_MISMATCH"]
    elif fault == "total-mismatch":
        total = _money2(total + Decimal(500))
        expected = ["TOTAL_MISMATCH"]
    elif fault == "price-above-contract":
        expected = ["PRICE_ABOVE_CONTRACT", "PRICE_ABOVE_PO"]
    elif fault == "qty-above-grn":
        expected = ["QTY_EXCEEDS_GRN"]

    po: dict[str, Any] | None = {
        "id": po_id,
        "po_number": po_number,
        "vendor_id": vendor_id,
        "currency": "PKR",
        "status": "open",
        "lines": po_lines,
    }
    grns = [{"po_id": po_id, "lines": grn_lines}]
    contract_prices = _contract_prices(vendor_idx)

    if fault == "unknown-vendor":
        vendor_name = GHOST_VENDORS[rng.randrange(len(GHOST_VENDORS))]
        vendor_id = None
        po = None
        grns = []
        contract_prices = []
        expected = ["VENDOR_UNKNOWN", "PO_NOT_FOUND"]
    elif fault == "missing-po":
        po = None
        grns = []
        expected = ["PO_NOT_FOUND"]
        # Prices stay at contract rates, so no price finding fires.
    elif fault == "duplicate":
        expected = ["DUPLICATE_INVOICE"]

    return {
        "case_id": case_id,
        "fault": fault,
        "vendor": {"id": vendor_id, "name": vendor_name},
        "invoice_number": invoice_number,
        "invoice_date": invoice_date.isoformat(),
        "po_number": po_number if fault != "unknown-vendor" else None,
        "currency": "PKR",
        "subtotal": str(subtotal),
        "tax_total": str(tax_total),
        "total": str(total),
        "tax_rate": str(TAX_RATE),
        "lines": lines,
        "expected_reasons": expected,
        "po": po,
        "grns": grns,
        "contract_prices": contract_prices,
        "duplicate_of": None,
    }


def _render_pdf(path: Path, case: dict[str, Any]) -> None:
    """Render one invoice PDF in the fixed monospace layout."""
    c = canvas.Canvas(str(path), pagesize=A4)
    _width, height = A4
    x, y = 48, height - 48
    c.setFont("Helvetica-Bold", 16)
    c.drawString(x, y, "TAX INVOICE")
    y -= 28
    c.setFont("Courier", 10)
    rows = [
        f"Vendor: {case['vendor']['name']}",
        f"Invoice Number: {case['invoice_number']}",
        f"Invoice Date: {case['invoice_date']}",
    ]
    if case["po_number"]:
        rows.append(f"PO Number: {case['po_number']}")
    rows.append(f"Currency: {case['currency']}")
    for row in rows:
        c.drawString(x, y, row)
        y -= 14
    y -= 10
    c.drawString(x, y, "SKU | Description | Qty | Unit Price | Amount | Tax%")
    y -= 14
    c.drawString(x, y, "-" * 78)
    y -= 14
    for ln in case["lines"]:
        qty = Decimal(ln["qty"])
        qty_s = str(int(qty)) if qty == int(qty) else str(qty)
        rate = Decimal(ln["tax_rate"]) * Decimal(100)
        rate_s = str(int(rate)) if rate == int(rate) else str(rate)
        c.drawString(
            x,
            y,
            f"{ln['sku']} | {ln['description']} | {qty_s} | "
            f"{_fmt2(Decimal(ln['unit_price']))} | {_fmt2(Decimal(ln['amount']))} | {rate_s}%",
        )
        y -= 14
    c.drawString(x, y, "-" * 78)
    y -= 18
    c.drawString(x, y, f"Subtotal: {_fmt2(Decimal(case['subtotal']))}")
    y -= 14
    c.drawString(
        x, y, f"Tax (18%): {_fmt2(Decimal(case['tax_total']))}"
    )
    y -= 14
    c.drawString(x, y, f"Total: {_fmt2(Decimal(case['total']))}")
    c.showPage()
    c.save()


def generate_dataset(
    out_dir: Path, total: int = 200, seed: int = DEFAULT_SEED
) -> list[dict[str, Any]]:
    """Generate the frozen set (PDFs + labels.json) into ``out_dir``."""
    rng = random.Random(seed)
    out_dir.mkdir(parents=True, exist_ok=True)
    per_fault = total // len(FAULTS)
    remainder = total % len(FAULTS)
    cases: list[dict[str, Any]] = []
    clean_cases: list[dict[str, Any]] = []
    n = 0
    for fault in FAULTS:
        count = per_fault + (1 if remainder > 0 else 0)
        remainder -= 1
        for _ in range(count):
            n += 1
            case_id = f"{fault}-{n:03d}"
            case = _build_case(rng, case_id, fault)
            if fault == "duplicate" and clean_cases:
                # Copy an earlier clean case's identity (new file, same
                # vendor + number + amount + date) — the fuzzy duplicate.
                original = clean_cases[rng.randrange(len(clean_cases))]
                case["vendor"] = dict(original["vendor"])
                case["invoice_number"] = original["invoice_number"]
                case["invoice_date"] = original["invoice_date"]
                case["total"] = original["total"]
                case["duplicate_of"] = original["case_id"]
                # Keep the duplicate's own lines/totals consistent with
                # its total: reuse the original's lines and subtotal/tax.
                case["lines"] = [dict(ln) for ln in original["lines"]]
                case["subtotal"] = original["subtotal"]
                case["tax_total"] = original["tax_total"]
                case["po_number"] = original["po_number"]
                case["po"] = original["po"]
                case["grns"] = original["grns"]
                case["contract_prices"] = original["contract_prices"]
            if fault == "clean":
                clean_cases.append(case)
            case["file"] = f"{case_id}.pdf"
            _render_pdf(out_dir / case["file"], case)
            cases.append(case)
    labels = {
        "dataset_version": DATASET_VERSION,
        "seed": seed,
        "total_cases": len(cases),
        "faults": {fault: sum(1 for c in cases if c["fault"] == fault) for fault in FAULTS},
        "cases": cases,
    }
    (out_dir / "labels.json").write_text(
        json.dumps(labels, indent=2), encoding="utf-8"
    )
    return cases


def generate_samples(out_dir: Path, count: int = 5, seed: int = DEFAULT_SEED) -> list[dict[str, Any]]:
    """Generate a small set of clean sample PDFs (upload smoke tests)."""
    rng = random.Random(seed + 1)
    out_dir.mkdir(parents=True, exist_ok=True)
    cases = []
    for i in range(count):
        case = _build_case(rng, f"sample-{i + 1:02d}", "clean")
        case["file"] = f"{case['case_id']}.pdf"
        _render_pdf(out_dir / case["file"], case)
        cases.append(case)
    (out_dir / "labels.json").write_text(
        json.dumps(
            {"dataset_version": "samples-v1", "seed": seed + 1, "cases": cases},
            indent=2,
        ),
        encoding="utf-8",
    )
    return cases


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate synthetic invoice datasets.")
    parser.add_argument("--out", type=Path, default=Path("eval/datasets/frozen_test"))
    parser.add_argument("--total", type=int, default=200)
    parser.add_argument("--seed", type=int, default=DEFAULT_SEED)
    parser.add_argument("--samples", action="store_true",
                        help="generate clean sample PDFs instead of the frozen set")
    args = parser.parse_args()
    if args.samples:
        cases = generate_samples(args.out, seed=args.seed)
        print(f"generated {len(cases)} sample PDFs in {args.out}")
    else:
        cases = generate_dataset(args.out, total=args.total, seed=args.seed)
        print(f"generated {len(cases)} frozen cases in {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
