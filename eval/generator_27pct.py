"""27% program: OCR evaluation extension generator (P2).

Builds a SECOND, independent synthetic set — different from the frozen
200-case set and from the RW set — covering document variation the
earlier evals never exercised: layouts, fonts, poor scans, skew, noise,
mixed tax lines, multi-page documents, missing values, duplicate
totals, non-PKR currencies, many line items, and contradictory totals.

Every file is synthetic (reportlab + rasterised degradations), never a
real customer document. Ground truth lives in ``labels.json`` in the
same shape as ``eval/generator.py`` (vendor/number/date/currency/
subtotal/tax_total/total/lines/expected_reasons + PO/GRN/contract
match context), so ``eval/runner.py``'s scoring helpers apply.

Usage:
    uv run python eval/generator_27pct.py [--out DIR] [--seed 27]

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

import numpy as np
from PIL import Image, ImageEnhance, ImageFilter

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "eval"))

import generator as gen  # noqa: E402  (frozen-set generator: reuse its cases)

from reportlab.lib.pagesizes import A4  # type: ignore[import-untyped]
from reportlab.pdfgen import canvas  # type: ignore[import-untyped]

DATASET_VERSION = "27pct-ocr-v1"
DEFAULT_SEED = 27

# category -> (fault of case 2; case 1 is always clean)
CATEGORIES = [
    "layout_standard",
    "layout_compact",
    "layout_two_column",
    "layout_minimal",
    "font_serif",
    "font_mono",
    "poor_scan",
    "skew",
    "noise",
    "mixed_tax",
    "multipage",
    "missing_values",
    "duplicate_totals",
    "currency_usd",
    "currency_aed",
    "many_lines",
    "ambiguous_totals",
]

FAULTS_SECOND = ("price-above-contract", "total-mismatch")


def _money2(value: Decimal) -> Decimal:
    return gen._money2(value)


def _extend_lines(case: dict, n_lines: int, rng: random.Random) -> dict:
    """Grow a case to ``n_lines`` lines, recomputing PO/GRN/totals."""
    _, _, skus = next(v for v in gen.VENDORS if v[0] == case["vendor"]["name"])
    po_number = case["po_number"]
    lines, po_lines, grn_lines = [], [], []
    for i in range(1, n_lines + 1):
        sku, desc, price = skus[(i - 1) % len(skus)]
        contract_price = Decimal(price)
        qty = Decimal(rng.randrange(2, 40))
        unit_price = contract_price
        if "PRICE_ABOVE_CONTRACT" in case.get("expected_reasons", []):
            # Preserve the price fault the case was built with.
            unit_price = gen._money(contract_price * Decimal("1.136"))
        amount = gen._money(qty * unit_price)
        lines.append(
            {
                "line_no": i,
                "sku": sku,
                "description": desc,
                "qty": str(qty),
                "unit_price": str(gen._money(unit_price)),
                "amount": str(amount),
                "tax_rate": str(gen.TAX_RATE),
            }
        )
        po_lines.append(
            {
                "id": gen._po_line_id(po_number, i),
                "line_no": i,
                "sku": sku,
                "qty": str(qty),
                "unit_price": str(gen._money(contract_price)),
                "tax_rate": str(gen.TAX_RATE),
            }
        )
        grn_lines.append(
            {"po_line_id": gen._po_line_id(po_number, i), "qty_received": str(qty)}
        )
    subtotal = gen._money(sum((Decimal(ln["amount"]) for ln in lines), Decimal(0)))
    tax_total = _money2(subtotal * gen.TAX_RATE)
    total = _money2(subtotal + tax_total)
    if "TOTAL_MISMATCH" in case.get("expected_reasons", []):
        # Preserve the total fault the case was built with.
        total = _money2(total + Decimal(500))
    case["lines"] = lines
    case["subtotal"] = str(subtotal)
    case["tax_total"] = str(tax_total)
    case["total"] = str(total)
    if case["po"] is not None:
        case["po"]["lines"] = po_lines
        case["grns"] = [{"po_id": case["po"]["id"], "lines": grn_lines}]
    return case


def _render_custom(path: Path, case: dict, kind: str) -> None:
    """Custom renders the frozen renderer cannot express."""
    c = canvas.Canvas(str(path), pagesize=A4)
    width, height = A4
    x, y = 48, height - 48

    def line_rows() -> list[str]:
        rows = []
        for ln in case["lines"]:
            qty = Decimal(ln["qty"])
            qty_s = str(int(qty)) if qty == int(qty) else str(qty)
            rate = Decimal(ln["tax_rate"]) * Decimal(100)
            rate_s = str(int(rate)) if rate == int(rate) else str(rate)
            rows.append(
                f"{ln['sku']} | {ln['description']} | {qty_s} | "
                f"{gen._fmt_amount(Decimal(ln['unit_price']), False)} | "
                f"{gen._fmt_amount(Decimal(ln['amount']), False)} | {rate_s}%"
            )
        return rows

    def totals_block(c: canvas.Canvas, y: int, case: dict, kind: str) -> int:
        subtotal = Decimal(case["subtotal"])
        tax_total = Decimal(case["tax_total"])
        total = Decimal(case["total"])
        c.drawString(x, y, f"Subtotal: {gen._fmt2(subtotal)}")
        y -= 14
        if kind == "mixed_tax":
            # A second tax line (withholding tax) alongside GST: the
            # parser must not mistake it for the tax total.
            wht = _money2(subtotal * Decimal("0.02"))
            c.drawString(x, y, f"Tax (18%): {gen._fmt2(tax_total)}")
            y -= 14
            c.drawString(x, y, f"WHT (2%): {gen._fmt2(wht)}")
            y -= 14
        else:
            c.drawString(x, y, f"Tax (18%): {gen._fmt2(tax_total)}")
            y -= 14
        c.drawString(x, y, f"Total: {gen._fmt2(total)}")
        y -= 14
        if kind == "duplicate_totals":
            # A second, different "total" further down the page.
            c.drawString(
                x, y, f"Amount Due: {gen._fmt2(total + Decimal(1000))}"
            )
            y -= 14
        return y

    if kind == "layout_two_column":
        c.setFont("Helvetica-Bold", 16)
        c.drawString(x, y, "TAX INVOICE")
        y -= 28
        c.setFont("Helvetica", 10)
        left = [
            f"Vendor: {case['vendor']['name']}",
            f"Invoice Number: {case['invoice_number']}",
        ]
        right = [
            f"Invoice Date: {case['invoice_date']}",
            f"PO Number: {case['po_number']}",
            f"Currency: {case['currency']}",
        ]
        for i, row in enumerate(left):
            c.drawString(x, y - i * 14, row)
        for i, row in enumerate(right):
            c.drawString(x + 280, y - i * 14, row)
        y -= 3 * 14 + 10
    elif kind == "layout_minimal":
        # No title, no column header, no separator rules — just the
        # fields and the pipe-delimited line rows.
        c.setFont("Helvetica", 10)
        for row in [
            f"Vendor: {case['vendor']['name']}",
            f"Invoice Number: {case['invoice_number']}",
            f"Invoice Date: {case['invoice_date']}",
            f"PO Number: {case['po_number']}",
            f"Currency: {case['currency']}",
        ]:
            c.drawString(x, y, row)
            y -= 14
        y -= 6
    else:
        c.setFont("Helvetica-Bold", 16)
        c.drawString(x, y, "TAX INVOICE")
        y -= 28
        c.setFont("Helvetica", 10)
        for row in [
            f"Vendor: {case['vendor']['name']}",
            f"Invoice Number: {case['invoice_number']}",
            f"Invoice Date: {case['invoice_date']}",
            f"PO Number: {case['po_number']}",
            f"Currency: {case['currency']}",
        ]:
            c.drawString(x, y, row)
            y -= 14
        y -= 10

    if kind == "multipage":
        rows = line_rows()
        c.setFont("Helvetica", 10)
        c.drawString(x, y, "SKU | Description | Qty | Unit Price | Amount | Tax%")
        y -= 14
        for row in rows[:6]:
            c.drawString(x, y, row)
            y -= 14
        c.drawString(x, y, "Continued on page 2")
        c.showPage()
        y = height - 48
        c.setFont("Helvetica", 10)
        for row in rows[6:]:
            c.drawString(x, y, row)
            y -= 14
        y -= 10
        totals_block(c, y, case, kind)
    else:
        c.setFont("Helvetica", 10)
        c.drawString(x, y, "SKU | Description | Qty | Unit Price | Amount | Tax%")
        y -= 14
        for row in line_rows():
            c.drawString(x, y, row)
            y -= 14
        y -= 10
        totals_block(c, y, case, kind)
    c.showPage()
    c.save()


def _rasterise_to_scan(src: Path, dst: Path, dpi: int, degrade: str,
                       rng: random.Random) -> None:
    """Render a text PDF to images, degrade, re-embed as image-only PDF."""
    import fitz  # pymupdf

    doc = fitz.open(src)
    out = fitz.open()
    for page in doc:
        pix = page.get_pixmap(dpi=dpi)
        img = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
        if degrade == "poor":
            img = img.filter(ImageFilter.GaussianBlur(radius=1.2))
            img = ImageEnhance.Contrast(img).enhance(0.55)
            img = ImageEnhance.Brightness(img).enhance(1.15)
        elif degrade == "skew2":
            img = img.rotate(2, expand=True, fillcolor="white")
        elif degrade == "skew5":
            img = img.rotate(5, expand=True, fillcolor="white")
        elif degrade == "noise":
            rng_np = np.random.default_rng(rng.randrange(1 << 30))
            arr = np.asarray(img).astype(np.int16)
            # Salt-and-pepper on ~2% of pixels only.
            mask = rng_np.random(arr.shape[:2]) < 0.02
            delta = rng_np.choice(np.array([-60, 60], dtype=np.int16),
                                  size=arr.shape[:2])
            arr[mask] = np.clip(arr[mask] + delta[mask][:, None], 0, 255)
            img = Image.fromarray(arr.astype(np.uint8))
            img = img.filter(ImageFilter.GaussianBlur(radius=0.6))
        buf = io.BytesIO()
        img.save(buf, format="JPEG", quality=88)
        # Page size in POINTS, not pixels: img pixels at ``dpi`` map
        # back to the A4 page the text was drawn on. Using pixel dims
        # as points inflates the page ~2.8x and makes OCR render at
        # 4595x6498 px (tesseract then takes minutes per page).
        w_pt = img.width * 72 / dpi
        h_pt = img.height * 72 / dpi
        rect = fitz.Rect(0, 0, w_pt, h_pt)
        pg = out.new_page(width=w_pt, height=h_pt)
        pg.insert_image(rect, stream=buf.getvalue())
    out.save(dst)
    out.close()
    doc.close()


def generate_dataset(out_dir: Path, seed: int = DEFAULT_SEED) -> list[dict]:
    rng = random.Random(seed)
    out_dir.mkdir(parents=True, exist_ok=True)
    tmp = out_dir / "_text"
    tmp.mkdir(exist_ok=True)
    cases: list[dict] = []
    n = 0
    for category in CATEGORIES:
        for variant in (1, 2):
            n += 1
            fault = "clean" if variant == 1 else FAULTS_SECOND[(n // 2) % 2]
            case_id = f"{category}-{variant}"
            case = gen._build_case(rng, case_id, fault)
            if category in ("currency_usd", "currency_aed"):
                cur = "USD" if category == "currency_usd" else "AED"
                case["currency"] = cur
                if case["po"] is not None:
                    case["po"]["currency"] = "PKR"  # PO stays PKR: mismatch
                case["expected_reasons"] = sorted(
                    set(case["expected_reasons"]) | {"CURRENCY_MISMATCH"}
                )
            if category == "many_lines":
                case = _extend_lines(case, 12, rng)
            if category == "multipage":
                case = _extend_lines(case, 12, rng)
            if category == "ambiguous_totals":
                # Printed subtotal is wrong (+500); total is the
                # correct subtotal+tax. Extraction should reproduce
                # the printed figures; the matcher must flag the
                # inconsistency (TOTAL_MISMATCH), never clear it.
                printed_sub = Decimal(case["subtotal"]) + Decimal(500)
                case["subtotal"] = str(gen._money(printed_sub))
                case["expected_reasons"] = sorted(
                    set(case["expected_reasons"]) | {"TOTAL_MISMATCH"}
                )
            case["category"] = category
            case["file"] = f"{case_id}.pdf"
            text_pdf = tmp / f"{case_id}.pdf"
            degrade = "none"
            dpi = 200
            layout: dict = {}
            if category == "layout_compact":
                layout = {"font": ("Helvetica", 8)}
            elif category == "font_serif":
                layout = {"font": ("Times-Roman", 10)}
            elif category == "font_mono":
                layout = {"font": ("Courier", 10)}
            elif category == "missing_values":
                layout = {"skip": ("po", "tax")}
                case["po_number"] = None
                case["po"] = None
                case["grns"] = []
                case["tax_total"] = None
                case["expected_reasons"] = sorted(
                    set(case["expected_reasons"]) | {"PO_NOT_FOUND"}
                )
            if category in ("layout_two_column", "layout_minimal",
                            "mixed_tax", "multipage", "duplicate_totals"):
                _render_custom(text_pdf, case, category)
            else:
                gen._render_pdf(text_pdf, case, layout)
            if category == "poor_scan":
                dpi, degrade = 100, "poor"
            elif category == "skew":
                degrade = "skew2" if variant == 1 else "skew5"
            elif category == "noise":
                degrade = "noise"
            _rasterise_to_scan(text_pdf, out_dir / case["file"], dpi, degrade, rng)
            cases.append(case)
    labels = {
        "dataset_version": DATASET_VERSION,
        "seed": seed,
        "total_cases": len(cases),
        "categories": CATEGORIES,
        "cases": cases,
    }
    (out_dir / "labels.json").write_text(json.dumps(labels, indent=2), encoding="utf-8")
    return cases


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="eval/datasets/27pct_ocr")
    ap.add_argument("--seed", type=int, default=DEFAULT_SEED)
    args = ap.parse_args()
    cases = generate_dataset(Path(args.out), args.seed)
    print(f"generated {len(cases)} scanned cases in {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
