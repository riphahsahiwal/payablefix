import { formatMoney } from "./api";
import type { Finding } from "./types";

/** Variance display (Calm Finance): the engine's variance_amount is
 *  not always money. For QTY_EXCEEDS_GRN it is a quantity (cumulative
 *  invoiced minus received), so formatting it as PKR is wrong. For
 *  money reasons the variance is invoice minus expected: positive
 *  means the invoice is above the expected value, negative means
 *  below. The table form keeps the number; the explanation sentence
 *  states the direction in words. */

function formatQty(value: number): string {
  return new Intl.NumberFormat("en-US", {
    minimumFractionDigits: 2,
    maximumFractionDigits: 2,
  }).format(value);
}

/** Table-cell form: the variance, labelled with what it is. */
export function formatVariance(
  reasonCode: string,
  variance: string | number | null | undefined,
  currency?: string | null,
): string {
  if (variance === null || variance === undefined || variance === "") return "—";
  if (reasonCode === "QTY_EXCEEDS_GRN") {
    const numeric = Number(variance);
    const text = Number.isNaN(numeric) ? String(variance) : formatQty(numeric);
    return `${text} units over received`;
  }
  return formatMoney(variance, currency);
}

/** One sentence stating the variance and its direction, for detail
 *  views. Returns null when there is no variance to explain. */
export function varianceExplanation(
  reasonCode: string,
  variance: string | number | null | undefined,
  currency?: string | null,
): string | null {
  if (variance === null || variance === undefined || variance === "") return null;
  // Exact path for Decimal strings: never route the amount through
  // Number() — a large variance loses cents past float precision
  // (the same defect class as the formatMoney fix). Direction comes
  // from the leading sign; the magnitude is the unsigned string,
  // formatted exactly. Non-plain-decimal values keep the numeric
  // path below.
  const raw = typeof variance === "string" ? variance.trim() : null;
  let negative: boolean;
  let magnitude: string | number;
  if (raw !== null && /^-?\d+(?:\.\d+)?$/.test(raw)) {
    negative = raw.startsWith("-");
    magnitude = negative ? raw.slice(1) : raw;
    if (/^0*(\.0*)?$/.test(magnitude)) return null;
  } else {
    const numeric = Number(variance);
    if (Number.isNaN(numeric) || numeric === 0) return null;
    negative = numeric < 0;
    magnitude = Math.abs(numeric);
  }
  const amount = formatMoney(magnitude, currency);
  const direction = negative ? "below" : "above";
  switch (reasonCode) {
    case "TOTAL_MISMATCH":
      return `Invoice total is ${amount} ${direction} the expected total.`;
    case "TAX_MISMATCH":
      return `Tax total is ${amount} ${direction} the recomputed tax.`;
    case "PRICE_ABOVE_PO":
      return `Invoice price is ${amount} above the purchase order price.`;
    case "PRICE_ABOVE_CONTRACT":
      return `Invoice price is ${amount} above the agreed contract price.`;
    case "QTY_EXCEEDS_GRN":
      return `${formatQty(Number(variance))} units invoiced over the received quantity.`;
    default:
      return null;
  }
}

function isMoneyValue(value: unknown): value is string | number {
  return typeof value === "string" || typeof value === "number";
}

/** "A vs B" comparison for one finding, from its evidence keys.
 *  Returns null when the evidence carries no comparable pair. */
export function comparisonText(finding: Finding, currency?: string | null): string | null {
  const ev = finding.evidence ?? {};
  const moneyPair = (
    firstKey: string,
    secondKey: string,
    firstLabel: string,
    secondLabel: string,
  ): string | null => {
    const first = ev[firstKey];
    const second = ev[secondKey];
    if (!isMoneyValue(first) || !isMoneyValue(second)) return null;
    return `${firstLabel} ${formatMoney(first, currency)} · ${secondLabel} ${formatMoney(second, currency)}`;
  };
  switch (finding.reason_code) {
    case "TOTAL_MISMATCH":
      return (
        moneyPair("invoice_total", "expected_total", "Invoice total", "Expected") ??
        moneyPair("invoice_subtotal", "expected_subtotal", "Subtotal", "Expected") ??
        moneyPair("invoice_amount", "expected_amount", "Line amount", "Expected")
      );
    case "TAX_MISMATCH":
      return moneyPair("invoice_tax", "expected_tax", "Tax total", "Expected");
    case "PRICE_ABOVE_PO":
      return moneyPair("invoice_unit_price", "po_unit_price", "Unit price", "PO price");
    case "PRICE_ABOVE_CONTRACT":
      return moneyPair("invoice_unit_price", "contract_price", "Unit price", "Contract price");
    case "QTY_EXCEEDS_GRN": {
      const cumulative = ev["cumulative_qty"];
      const received = ev["qty_received"];
      if (cumulative === null || cumulative === undefined || received === null || received === undefined) {
        return null;
      }
      return `Invoiced qty ${String(cumulative)} · Received qty ${String(received)}`;
    }
    default:
      return null;
  }
}
