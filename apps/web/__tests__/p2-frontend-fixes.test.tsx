import { screen, waitFor } from "@testing-library/react";
import { beforeEach, describe, expect, it, vi } from "vitest";

import { formatMoney } from "../lib/api";
import { installFetchMock, navMocks, renderPage } from "./helpers";
import InvoicesPage from "../app/(app)/invoices/page";
import ExceptionDetailPage from "../app/(app)/exceptions/[id]/page";

/**
 * P2 frontend fixes (27% program): demonstrable bugs found in the
 * clerk/approver/admin audit, each with a failing test first.
 *
 * 1. formatMoney converts Decimal strings through Number(), so large
 *    financial amounts lose exact cents (float precision).
 * 2. Invoices list shows "Unknown vendor" while the vendors lookup is
 *    still loading — a loading state misread as a data fact.
 * 3. Exception detail passes the (still-loading) invoice currency to
 *    the evidence panel, so evidence money renders with no currency
 *    code even though the exception already carries invoice_currency.
 * 4. Invoices list says "Showing N invoices." with no hint that more
 *    pages exist when next_cursor is set.
 */

describe("formatMoney keeps Decimal strings exact", () => {
  it("formats a large amount without float precision loss", () => {
    expect(formatMoney("123456789012345678.90", "PKR")).toBe(
      "PKR 123,456,789,012,345,678.90",
    );
  });

  it("formats a large amount with no currency exactly", () => {
    expect(formatMoney("999999999999999999999999.99")).toBe(
      "999,999,999,999,999,999,999,999.99",
    );
  });

  it("keeps ordinary amounts, negatives and nulls unchanged", () => {
    expect(formatMoney("1462500.0000", "PKR")).toBe("PKR 1,462,500.00");
    expect(formatMoney("-1234.50", "PKR")).toBe("PKR -1,234.50");
    expect(formatMoney("0.10", "USD")).toBe("USD 0.10");
    expect(formatMoney(null, "PKR")).toBe("—");
    expect(formatMoney("", "PKR")).toBe("—");
  });
});

describe("Invoices list vendor loading state", () => {
  beforeEach(() => {
    vi.clearAllMocks();
    navMocks.pathname = "/invoices";
    navMocks.params = {};
  });

  it("does not call a vendor 'Unknown' while the vendors list is still loading", async () => {
    const fetchMock = installFetchMock();
    // Invoices resolve at once; the vendors lookup never resolves in
    // this test, so the page is observed mid-load.
    let resolveVendors: (v: unknown) => void = () => {};
    const vendorsPending = new Promise((resolve) => {
      resolveVendors = resolve;
    });
    const baseFetch = global.fetch as unknown as (
      url: string | URL | Request,
      init?: RequestInit,
    ) => Promise<Response>;
    global.fetch = (async (url: string | URL | Request, init?: RequestInit) => {
      if (String(url).includes("/vendors")) {
        await vendorsPending;
        return baseFetch(url, init);
      }
      return baseFetch(url, init);
    }) as typeof fetch;
    fetchMock.routes.push({
      match: (url) => url.includes("/invoices"),
      response: {
        items: [
          {
            id: "inv-1",
            status: "exception",
            vendor: null,
            vendor_id: "v1",
            invoice_number: "AS-2291",
            invoice_date: "2026-11-02",
            currency: "PKR",
            total: "1462500.0000",
          },
        ],
        next_cursor: null,
      },
    });
    fetchMock.routes.push({
      match: (url) => url.includes("/vendors"),
      response: { items: [{ id: "v1", name: "Alpha Steel Ltd" }] },
    });

    renderPage(<InvoicesPage />);

    await waitFor(() => {
      expect(screen.getByText("AS-2291")).toBeDefined();
    });
    // The vendor column must not assert "Unknown vendor" while the
    // lookup is still in flight.
    expect(screen.queryByText("Unknown vendor")).toBeNull();
    expect(screen.queryByText("Not identified")).toBeNull();
    // Release the lookup so the test ends cleanly.
    resolveVendors({ items: [{ id: "v1", name: "Alpha Steel Ltd" }] });
    await waitFor(() => {
      expect(screen.getByText("Alpha Steel Ltd")).toBeDefined();
    });
  });

  it("says when more invoice pages exist", async () => {
    const fetchMock = installFetchMock();
    fetchMock.routes.push({
      match: (url) => url.includes("/invoices"),
      response: {
        items: [
          {
            id: "inv-1",
            status: "matched",
            vendor: { id: "v1", name: "Alpha Steel Ltd" },
            invoice_number: "AS-2291",
            invoice_date: "2026-11-02",
            currency: "PKR",
            total: "1462500.0000",
          },
        ],
        next_cursor: "cursor-abc",
      },
    });

    renderPage(<InvoicesPage />);

    await waitFor(() => {
      expect(screen.getByText("AS-2291")).toBeDefined();
      expect(screen.getByText(/more invoices|first 25/i)).toBeDefined();
    });
  });
});

describe("Exception detail evidence currency", () => {
  beforeEach(() => {
    vi.clearAllMocks();
    navMocks.pathname = "/exceptions/exc-1";
    navMocks.params = { id: "exc-1" };
  });

  it("shows evidence money in the exception currency before the invoice fetch resolves", async () => {
    const fetchMock = installFetchMock();
    fetchMock.routes.push({
      match: (url) => url.includes("/exceptions/exc-1"),
      response: {
        id: "exc-1",
        invoice_id: "inv-1",
        invoice_number: "US-100",
        invoice_currency: "USD",
        invoice_total: "342694.42",
        reason_code: "CURRENCY_MISMATCH",
        severity: "high",
        variance_amount: null,
        evidence: {
          invoice_currency: "USD",
          expected_currency: "PKR",
          // A tax value: the decision section never renders tax, so
          // "USD 100.00" can only come from the evidence panel.
          invoice_tax: "100.00",
        },
        agent_explanation: "Invoice is in USD; only PKR invoices can be approved.",
        explanation_source: "template",
        status: "open",
        created_at: "2026-11-14T10:00:00Z",
      },
    });
    // The invoice fetch never resolves in this test: the evidence
    // panel must use the currency the exception already carries.
    const never = new Promise(() => {});
    const baseFetch = global.fetch as unknown as (
      url: string | URL | Request,
      init?: RequestInit,
    ) => Promise<Response>;
    global.fetch = (async (url: string | URL | Request, init?: RequestInit) => {
      if (String(url).includes("/invoices/inv-1")) {
        await never;
      }
      return baseFetch(url, init);
    }) as typeof fetch;

    renderPage(<ExceptionDetailPage />);

    await waitFor(() => {
      expect(screen.getByText(/USD 100\.00/)).toBeDefined();
    });
  });
});
