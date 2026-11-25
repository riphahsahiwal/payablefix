/** Human-readable labels for the matching engine's reason codes
 *  (`apps/api/src/ap_invoice/domain/matching.py`). The code itself
 *  stays the stable identifier (filters, links, audit); the label
 *  is presentation only. Unknown codes fall back to a title-cased
 *  form of the code so a new reason never renders as raw
 *  SCREAMING_SNAKE in the UI. */

export const REASON_LABELS: Record<string, string> = {
  DUPLICATE_INVOICE: "Duplicate invoice",
  VENDOR_UNKNOWN: "Vendor unknown",
  PO_NOT_FOUND: "PO not found",
  PO_CLOSED: "PO closed",
  QTY_EXCEEDS_GRN: "Quantity exceeds GRN",
  PRICE_ABOVE_PO: "Price above PO",
  PRICE_ABOVE_CONTRACT: "Price above contract",
  TAX_MISMATCH: "Tax mismatch",
  TOTAL_MISMATCH: "Total mismatch",
  CURRENCY_MISMATCH: "Currency mismatch",
  VENDOR_MISMATCH: "Vendor mismatch",
  CREDIT_NOTE_REVIEW: "Credit note review",
  LOW_CONFIDENCE_FIELD: "Low-confidence field",
};

export function reasonLabel(code: string): string {
  const known = REASON_LABELS[code];
  if (known) return known;
  // Fallback: "SOME_NEW_CODE" -> "Some New Code".
  return code
    .split("_")
    .filter(Boolean)
    .map((word) => word.charAt(0).toUpperCase() + word.slice(1).toLowerCase())
    .join(" ");
}
