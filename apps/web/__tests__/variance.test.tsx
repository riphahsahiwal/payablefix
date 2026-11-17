import { describe, expect, it } from "vitest";

import {
  comparisonText,
  formatVariance,
  varianceExplanation,
} from "../lib/variance";

describe("formatVariance", () => {
  it("formats a money variance with its currency", () => {
    expect(formatVariance("TOTAL_MISMATCH", "200.0000", "PKR")).toBe("PKR 200.00");
    expect(formatVariance("TOTAL_MISMATCH", "-1000.0000", "PKR")).toBe("PKR -1,000.00");
  });

  it("renders a quantity variance as units, never as money", () => {
    expect(formatVariance("QTY_EXCEEDS_GRN", "2.5000", "PKR")).toBe("2.50 units over received");
  });

  it("returns an em dash when there is no variance", () => {
    expect(formatVariance("VENDOR_UNKNOWN", null, "PKR")).toBe("—");
    expect(formatVariance("DUPLICATE_INVOICE", undefined, "PKR")).toBe("—");
  });
});

describe("varianceExplanation", () => {
  it("states the direction for a total mismatch above expected", () => {
    expect(varianceExplanation("TOTAL_MISMATCH", "200.0000", "PKR")).toBe(
      "Invoice total is PKR 200.00 above the expected total.",
    );
  });

  it("states the direction for a total mismatch below expected", () => {
    expect(varianceExplanation("TOTAL_MISMATCH", "-1000.0000", "PKR")).toBe(
      "Invoice total is PKR 1,000.00 below the expected total.",
    );
  });

  it("states the direction for a tax mismatch", () => {
    expect(varianceExplanation("TAX_MISMATCH", "-50.0000", "PKR")).toBe(
      "Tax total is PKR 50.00 below the recomputed tax.",
    );
  });

  it("names the price source for price variances", () => {
    expect(varianceExplanation("PRICE_ABOVE_PO", "10852.8000", "PKR")).toBe(
      "Invoice price is PKR 10,852.80 above the purchase order price.",
    );
    expect(varianceExplanation("PRICE_ABOVE_CONTRACT", "500.0000", "PKR")).toBe(
      "Invoice price is PKR 500.00 above the agreed contract price.",
    );
  });

  it("states a quantity variance in units", () => {
    expect(varianceExplanation("QTY_EXCEEDS_GRN", "2.5000", "PKR")).toBe(
      "2.50 units invoiced over the received quantity.",
    );
  });

  it("returns null when there is no variance to explain", () => {
    expect(varianceExplanation("VENDOR_UNKNOWN", null, "PKR")).toBeNull();
    expect(varianceExplanation("TOTAL_MISMATCH", "0.0000", "PKR")).toBeNull();
  });
});

describe("comparisonText", () => {
  it("compares invoice total against expected total", () => {
    expect(
      comparisonText(
        {
          reason_code: "TOTAL_MISMATCH",
          severity: "high",
          variance_amount: "200.0000",
          evidence: { invoice_total: "12000.0000", expected_total: "11800.0000" },
        },
        "PKR",
      ),
    ).toBe("Invoice total PKR 12,000.00 · Expected PKR 11,800.00");
  });

  it("compares tax totals", () => {
    expect(
      comparisonText(
        {
          reason_code: "TAX_MISMATCH",
          severity: "high",
          variance_amount: "-50.0000",
          evidence: { invoice_tax: "150.0000", expected_tax: "200.0000" },
        },
        "PKR",
      ),
    ).toBe("Tax total PKR 150.00 · Expected PKR 200.00");
  });

  it("compares unit prices for price findings", () => {
    expect(
      comparisonText(
        {
          reason_code: "PRICE_ABOVE_CONTRACT",
          severity: "high",
          variance_amount: "500.0000",
          evidence: { invoice_unit_price: "1500.0000", contract_price: "1000.0000" },
        },
        "PKR",
      ),
    ).toBe("Unit price PKR 1,500.00 · Contract price PKR 1,000.00");
  });

  it("compares quantities for a GRN over-receipt", () => {
    expect(
      comparisonText(
        {
          reason_code: "QTY_EXCEEDS_GRN",
          severity: "high",
          variance_amount: "2.5000",
          evidence: { cumulative_qty: "12.5000", qty_received: "10.0000" },
        },
        "PKR",
      ),
    ).toBe("Invoiced qty 12.5000 · Received qty 10.0000");
  });

  it("returns null when the evidence has no comparable pair", () => {
    expect(
      comparisonText(
        { reason_code: "VENDOR_UNKNOWN", severity: "medium", evidence: { invoice_number: "INV-1" } },
        "PKR",
      ),
    ).toBeNull();
  });
});
