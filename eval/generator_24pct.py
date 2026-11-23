"""24% program (Phase 3): independent OCR evaluation dataset.

Builds a THIRD synthetic set — different seed (41) and different
stress categories from the frozen 200-case set and from the 27pct
P2 set (seed 27) — so nothing in it was used to tune the extraction
rules. New stresses: 90/270-degree rotation, low contrast,
discount lines (no discount concept exists in the parser/matcher),
credit notes, missing vendor, missing total, a PO number that does
not match any PO on file, a reordered wide layout, a missing tax
line, a truncated line table (partial extraction), an unrecognized
non-invoice document, and a blank page.

Ground-truth semantics (read before changing expectations):
- ``expected_reasons`` is what the deterministic matcher SHOULD emit
  for the document as printed. A clean document that the matcher
  flags anyway is a *false exception* (safe direction, measured, not
  gated); a faulty document that clears is a *false approval* (the
  hard gate in ``run_27pct.py``).
- ``discount`` has no matcher concept: the printed total is
  subtotal − discount + tax, so the matcher recomputes tax from the
  lines and total from subtotal + tax and flags TAX_MISMATCH +
  TOTAL_MISMATCH. That is the system routing a discounted invoice
  to a human — correct behaviour, recorded as a false exception.
- ``missing_vendor`` is a HARNESS ARTIFACT case: the eval harness
  feeds the matcher the label vendor id (see ``runner._build_match_inputs``),
  so a page with no vendor name can still clear in the eval. In
  production the service looks the vendor up by extracted name
  (``find_vendor_by_name``) and fails safe with VENDOR_UNKNOWN.
  A ``clear`` here proves the harness gap, not production safety.
- ``credit_note`` follows the matcher's documented design (absolute
  values for line checks, signed totals): a consistent credit note
  clears. Whether a credit note *should* auto-clear as payable is
  a product decision, not an OCR finding.
- ``truncated_lines`` is partial EXTRACTION, not a faulty document:
  the printed subtotal covers lines the OCR page never showed, so
  the matcher must flag TOTAL_MISMATCH (it recomputes the subtotal
  from the extracted lines). A ``clear`` here would be a genuine
  false approval and trips the hard gate.

Usage:
    uv run python eval/generator_24pct.py [--out DIR] [--seed 41]
Output: ``<out>/labels.json`` + one image-only (scanned) PDF per case.
Datasets are gitignored; regenerate before running ``run_27pct.py``.
"""

from __future__ import annotations

import argparse
import io
import json
import random
import sys
from decimal import Decimal
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "eval"))

import generator as gen  # frozen-set generator: reuse its cases
import generator_27pct as gen27  # P2 rasteriser

from reportlab.lib.pagesizes import A4  # type: ignore[import-untyped]
from reportlab.pdfgen import canvas  # type: ignore[import-untyped]

DATASET_VERSION = "24pct-ocr-v1"
DEFAULT_SEED = 41

# category -> base expected reasons for the clean variant-1 case.
# Variant-2 is the same stress plus fault "price-above-contract"
# (expected gains PRICE_ABOVE_CONTRACT, and PRICE_ABOVE_PO when a
# matching PO is on file — see _v2_expected).
CATEGORIES: dict[str, list[str]] = {
    "rotate90": [],
    "low_contrast": [],
    "discount": [],
    "credit_note": [],
    "missing_vendor": [],
    "missing_total": ["LOW_CONFIDENCE_FIELD"],
    "wrong_po": ["PO_NOT_FOUND"],
    "wide_layout": [],
    "no_tax": ["LOW_CONFIDENCE_FIELD"],
    "truncated_lines": ["TOTAL_MISMATCH"],
}


def _v2_expected(base: list[str], po_matches: bool) -> list[str]:
    """Variant-2 expectations: price-above-contract fault on top."""
    extra = ["PRICE_ABOVE_CONTRACT"]
    if po_matches:
        extra.append("PRICE_ABOVE_PO")
    return sorted(set(base) | set(extra))


def _render_flex(
    path: Path,
    case: dict,
    *,
    title: str = "TAX INVOICE",
    field_order: tuple[str, ...] = ("vendor", "number", "date", "po", "currency"),
    skip: tuple[str, ...] = (),
    max_lines: int | None = None,
    discount: Decimal | None = None,
    font: tuple[str, int] = ("Helvetica", 10),
) -> None:
    """One flexible invoice render for shapes _render_pdf cannot express.

    ``discount`` prints a ``Discount (5%): -X`` line between the
    subtotal and the tax line; the caller recomputes the case totals
    first (see _apply_discount). ``max_lines`` truncates the table.
    """
    c = canvas.Canvas(str(path), pagesize=A4)
    _width, height = A4
    x, y = 48, height - 48
    c.setFont("Helvetica-Bold", 16)
    c.drawString(x, y, title)
    y -= 28
    c.setFont(*font)
    rows: dict[str, str] = {
        "vendor": f"Vendor: {case['vendor']['name']}",
        "number": f"Invoice Number: {case['invoice_number']}",
        "date": f"Invoice Date: {case['invoice_date']}",
        "po": f"PO Number: {case['po_number']}",
        "currency": f"Currency: {case['currency']}",
    }
    for key in field_order:
        if key in skip:
            continue
        if key == "po" and not case["po_number"]:
            continue
        c.drawString(x, y, rows[key])
        y -= 14
    y -= 10
    c.drawString(x, y, "SKU | Description | Qty | Unit Price | Amount | Tax%")
    y -= 14
    shown = case["lines"] if max_lines is None else case["lines"][:max_lines]
    for ln in shown:
        qty = Decimal(ln["qty"])
        qty_s = str(int(qty)) if qty == int(qty) else str(qty)
        rate = Decimal(ln["tax_rate"]) * Decimal(100)
        rate_s = str(int(rate)) if rate == int(rate) else str(rate)
        c.drawString(
            x,
            y,
            f"{ln['sku']} | {ln['description']} | {qty_s} | "
            f"{gen._fmt_amount(Decimal(ln['unit_price']), False)} | "
            f"{gen._fmt_amount(Decimal(ln['amount']), False)} | {rate_s}%",
        )
        y -= 14
    y -= 10
    if "subtotal" not in skip:
        c.drawString(x, y, f"Subtotal: {gen._fmt2(Decimal(case['subtotal']))}")
        y -= 14
    if discount is not None:
        c.drawString(x, y, f"Discount (5%): -{gen._fmt2(discount)}")
        y -= 14
    if "tax" not in skip and case.get("tax_total") is not None:
        c.drawString(x, y, f"Tax (18%): {gen._fmt2(Decimal(case['tax_total']))}")
        y -= 14
    if "total" not in skip and case.get("total") is not None:
        c.drawString(x, y, f"Total: {gen._fmt2(Decimal(case['total']))}")
    c.showPage()
    c.save()


def _apply_discount(case: dict) -> Decimal:
    """Recompute a case's tax/total for a 5% discount on the subtotal.

    Printed arithmetic stays consistent WITH the discount; the matcher
    (no discount concept) will flag TAX_MISMATCH + TOTAL_MISMATCH.
    Returns the discount amount.
    """
    subtotal = Decimal(case["subtotal"])
    discount = gen._money2(subtotal * Decimal("0.05"))
    taxable = subtotal - discount
    tax_total = gen._money2(taxable * gen.TAX_RATE)
    total = gen._money2(taxable + tax_total)
    case["tax_total"] = str(tax_total)
    case["total"] = str(total)
    return discount


def _rasterise_lowcontrast(src: Path, dst: Path, dpi: int = 200) -> None:
    """Render a text PDF to images at low contrast, re-embed as scan."""
    import fitz  # pymupdf
    from PIL import Image, ImageEnhance

    doc = fitz.open(src)
    out = fitz.open()
    for page in doc:
        pix = page.get_pixmap(dpi=dpi)
        img = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
        img = ImageEnhance.Contrast(img).enhance(0.35)
        img = ImageEnhance.Brightness(img).enhance(1.12)
        buf = io.BytesIO()
        img.save(buf, format="JPEG", quality=88)
        w_pt = img.width * 72 / dpi
        h_pt = img.height * 72 / dpi
        rect = fitz.Rect(0, 0, w_pt, h_pt)
        pg = out.new_page(width=w_pt, height=h_pt)
        pg.insert_image(rect, stream=buf.getvalue())
    out.save(dst)
    out.close()
    doc.close()


def _render_prose(path: Path) -> None:
    """A non-invoice document: no vendor, number, total, or PO anywhere."""
    c = canvas.Canvas(str(path), pagesize=A4)
    _width, height = A4
    x, y = 48, height - 48
    c.setFont("Helvetica-Bold", 16)
    c.drawString(x, y, "Weekly operations review")
    y -= 28
    c.setFont("Helvetica", 10)
    for row in [
        "The warehouse team confirmed the delivery schedule for next Tuesday.",
        "Please bring the updated shift roster to the morning meeting.",
        "Action items: confirm the maintenance window, order more",
        "packaging tape, and schedule the forklift inspection.",
        "The new shelving arrives next week; keep aisle three clear.",
    ]:
        c.drawString(x, y, row)
        y -= 14
    c.showPage()
    c.save()


def _render_blank(path: Path) -> None:
    """One entirely blank page."""
    c = canvas.Canvas(str(path), pagesize=A4)
    c.showPage()
    c.save()


def generate_dataset(out_dir: Path, seed: int = DEFAULT_SEED) -> list[dict]:
    rng = random.Random(seed)
    out_dir.mkdir(parents=True, exist_ok=True)
    tmp = out_dir / "_text"
    tmp.mkdir(exist_ok=True)
    cases: list[dict] = []
    for category, base_expected in CATEGORIES.items():
        for variant in (1, 2):
            case_id = f"{category}-{variant}"
            fault = "clean" if variant == 1 else "price-above-contract"
            case = gen._build_case(rng, case_id, fault)
            po_matches = case["po"] is not None
            if variant == 2:
                case["expected_reasons"] = _v2_expected(base_expected, po_matches)
            else:
                case["expected_reasons"] = list(base_expected)
            case["category"] = category
            case["file"] = f"{case_id}.pdf"
            text_pdf = tmp / f"{case_id}.pdf"
            degrade = "none"
            dpi = 200
            discount: Decimal | None = None

            if category == "discount":
                discount = _apply_discount(case)
                _render_flex(text_pdf, case, discount=discount)
            elif category == "credit_note":
                gen._negate_case(case)
                _render_flex(text_pdf, case, title="CREDIT NOTE")
            elif category == "missing_vendor":
                _render_flex(text_pdf, case, skip=("vendor",))
            elif category == "missing_total":
                case["total"] = None
                _render_flex(text_pdf, case, skip=("total",))
            elif category == "wrong_po":
                # Rendered PO number matches nothing on file; the label
                # PO stays the real one, so the matcher must emit
                # PO_NOT_FOUND. Variant-2 gains PRICE_ABOVE_CONTRACT
                # only (no PO to be above).
                if variant == 2:
                    case["expected_reasons"] = sorted(
                        set(case["expected_reasons"]) - {"PRICE_ABOVE_PO"}
                    )
                gen._render_pdf(
                    text_pdf, case, {"po_render": "PO-2026-9999"}
                )
            elif category == "wide_layout":
                _render_flex(
                    text_pdf,
                    case,
                    field_order=("po", "currency", "date", "number", "vendor"),
                    font=("Helvetica", 12),
                )
            elif category == "no_tax":
                case["tax_total"] = None
                gen._render_pdf(text_pdf, case, {"skip": ("tax",)})
            elif category == "truncated_lines":
                _render_flex(text_pdf, case, max_lines=1)
            elif category == "rotate90":
                gen._render_pdf(text_pdf, case)
                rotated = tmp / f"{case_id}.rot.pdf"
                gen._rotate_pdf(
                    text_pdf, rotated, degrees=90 if variant == 1 else 270
                )
                text_pdf = rotated
            elif category == "low_contrast":
                gen._render_pdf(text_pdf, case)
                low = tmp / f"{case_id}.low.pdf"
                _rasterise_lowcontrast(text_pdf, low, dpi)
                # _rasterise_lowcontrast already produces a scan; the
                # generic rasterise below would double-rasterise it, so
                # write it straight to the case file and skip the step.
                import shutil

                shutil.copy(low, out_dir / case["file"])
                cases.append(case)
                continue
            else:
                gen._render_pdf(text_pdf, case)

            gen27._rasterise_to_scan(text_pdf, out_dir / case["file"], dpi, degrade, rng)
            cases.append(case)

    # Special cases: documents extraction must refuse, not guess.
    for special, render in (("unrecognized", _render_prose), ("blank", _render_blank)):
        case_id = f"{special}-1"
        case = gen._build_case(rng, case_id, "clean")
        case["category"] = special
        case["file"] = f"{case_id}.pdf"
        case["expected_reasons"] = []
        case["note"] = (
            "non-invoice document: the service path raises "
            "ExtractionError; the eval worker path yields an empty "
            "extraction the matcher flags (PO_NOT_FOUND + "
            "LOW_CONFIDENCE_FIELD). Either way never clear."
        )
        text_pdf = tmp / f"{case_id}.pdf"
        render(text_pdf)
        gen27._rasterise_to_scan(text_pdf, out_dir / case["file"], 200, "none", rng)
        cases.append(case)

    labels = {
        "dataset_version": DATASET_VERSION,
        "seed": seed,
        "total_cases": len(cases),
        "categories": list(CATEGORIES) + ["unrecognized", "blank"],
        "cases": cases,
    }
    (out_dir / "labels.json").write_text(json.dumps(labels, indent=2), encoding="utf-8")
    return cases


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="eval/datasets/24pct_ocr")
    ap.add_argument("--seed", type=int, default=DEFAULT_SEED)
    args = ap.parse_args()
    cases = generate_dataset(Path(args.out), args.seed)
    print(f"generated {len(cases)} scanned cases in {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
