"""Render approved synthetic evidence. No strings from requests or user accounts."""

from __future__ import annotations

import base64
from decimal import Decimal
from typing import Any

import pymupdf


def build_sample(
    number: str, po: str | None, lines: list[dict[str, Any]], *, duplicate: bool = False
) -> tuple[bytes, dict[str, Any]]:
    """Store the exact PDF snapshot with its coordinates inside the trial transaction."""
    subtotal = sum((line["amount"] for line in lines), Decimal(0))
    fields = {
        "vendor_name": "Acme Supplies (Trial)" if po else "Unlisted Supplies (Trial)",
        "invoice_number": number,
        "invoice_date": "2026-11-02",
        "currency": "PKR",
        "subtotal": f"{subtotal:.2f}",
        "tax_total": "0.00",
        "total": f"{subtotal:.2f}",
    }
    if po:
        fields["po_number"] = po
    boxes: dict[str, dict[str, int]] = {}
    with pymupdf.open() as doc:  # type: ignore[no-untyped-call]
        page = doc.new_page(width=595, height=842)

        def put(x: int, y: int, value: str, key: str = "", size: int = 11) -> None:
            page.insert_text((x, y), value, fontsize=size, color=(0.06, 0.18, 0.28))
            if key:
                width = int(pymupdf.get_text_length(value, fontsize=size)) + 3  # type: ignore[no-untyped-call]
                boxes[key] = {"page": 0, "x0": x, "y0": y - size - 2, "x1": x + width, "y1": y + 4}

        put(44, 50, "PAYABLEFIX    /    SYNTHETIC EXAMPLE    /    DO NOT PAY", size=10)
        put(44, 103, "Invoice copy" if duplicate else "Invoice", size=26)
        for index, (field, label) in enumerate(
            [
                ("vendor_name", "Supplier"),
                ("invoice_number", "Invoice number"),
                ("invoice_date", "Issue date"),
                ("po_number", "Purchase order"),
                ("currency", "Currency"),
            ]
        ):
            y = 153 + 25 * index
            put(44, y, label)
            if field in fields:
                put(198, y, fields[field], field)
            else:
                put(198, y, "Not provided")
        page.draw_line((44, 296), (551, 296), color=(0.03, 0.43, 0.43))
        for x, heading in [(44, "Item"), (210, "Quantity"), (310, "Unit price"), (448, "Amount")]:
            put(x, 321, heading)
        for index, line in enumerate(lines):
            y = 354 + 30 * index
            for x, k in [(44, "sku"), (210, "qty"), (310, "unit_price"), (448, "amount")]:
                value = str(line[k]) if k in ("sku", "qty") else f"{line[k]:.2f}"
                put(x, y, value, f"lines.{index + 1}.{k}")
        page.draw_line((44, 435), (551, 435), color=(0.03, 0.43, 0.43))
        for y, key, label in [
            (472, "subtotal", "Subtotal"),
            (500, "tax_total", "Tax"),
            (534, "total", "Total"),
        ]:
            put(310, y, label)
            put(448, y, fields[key], key)
        put(44, 782, "Practice document only. No payment is due.")
        text = page.get_text()
        content = doc.tobytes(deflate=True, no_new_id=True)
    return content, {
        **fields,
        "sample_pdf": base64.b64encode(content).decode("ascii"),
        "raw_text": text,
        "field_bbox": boxes,
        "field_confidence": {key: 1 for key in boxes},
    }
