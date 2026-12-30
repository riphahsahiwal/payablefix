import { fireEvent, screen, waitFor } from "@testing-library/react";
import { beforeEach, describe, expect, it, vi } from "vitest";

import { formatMoney } from "../lib/api";
import { varianceExplanation } from "../lib/variance";
import { APPROVER_USER, DEMO_USER, installFetchMock, navMocks, renderPage } from "./helpers";
import DashboardPage from "../app/(app)/page";
import ExceptionsPage from "../app/(app)/exceptions/page";
import ApprovalsPage from "../app/(app)/approvals/page";

/**
 * FRONT workstream (Final 24% program): defects found while
 * re-verifying the P2 frontend fixes. Each test failed first
 * against the candidate code before the fix (TDD red-green).
 *
 * F1. varianceExplanation routes the amount through Number()
 *     (Math.abs + formatMoney on a float), so a large variance
 *     loses exact cents — the same defect class as P2 fix #1,
 *     in a sibling path the P2 fix did not touch.
 * F2. formatMoney renders a sub-cent negative amount as "-0.00"
 *     (negative zero) — a financial figure that reads as a
 *     negative amount of nothing.
 * F3. The exceptions queue search is client-side over the first
 *     25 loaded rows, but once a search is typed the "first 25"
 *     hint disappears and a no-match search shows the bare
 *     "No exceptions" empty state — as if no exceptions exist.
 * F4. The approvals list fetches limit=100 with no pagination
 *     and no hint, so a 101st open exception is silently absent.
 * F5 (regression guard for P2 fix #5). The dashboard "Flagged
 *     overcharge" card must carry no currency prefix and must say
 *     the mixed-currency sum is not converted.
 */

describe("F1 varianceExplanation keeps Decimal strings exact", () => {
  it("states a huge total mismatch without float precision loss", () => {
    expect(varianceExplanation("TOTAL_MISMATCH", "123456789012345678.90", "PKR")).toBe(
      "Invoice total is PKR 123,456,789,012,345,678.90 above the expected total.",
    );
  });

  it("states a huge negative total mismatch exactly", () => {
    expect(varianceExplanation("TOTAL_MISMATCH", "-123456789012345678.90", "PKR")).toBe(
      "Invoice total is PKR 123,456,789,012,345,678.90 below the expected total.",
    );
  });
});

describe("F2 formatMoney never renders negative zero", () => {
  it("renders sub-cent negatives as zero, string and number input", () => {
    expect(formatMoney("-0.001", "PKR")).toBe("PKR 0.00");
    expect(formatMoney("-0.004", "PKR")).toBe("PKR 0.00");
    expect(formatMoney(-0.001, "PKR")).toBe("PKR 0.00");
    // A real cent still keeps its sign.
    expect(formatMoney("-0.005", "PKR")).toBe("PKR -0.01");
    expect(formatMoney("-0.01", "PKR")).toBe("PKR -0.01");
  });
});

describe("F3 exceptions search requests all matching pages", () => {
  beforeEach(() => {
    vi.clearAllMocks();
    navMocks.pathname = "/exceptions";
    navMocks.params = {};
  });

  it("sends the search to the API and scopes the empty state", async () => {
    const fetchMock = installFetchMock();
    fetchMock.routes.push({
      match: (url) => url.includes("/exceptions"),
      response: {
        items: [
          {
            id: "exc-1",
            invoice_id: "inv-1",
            invoice_number: "INV-2026-209",
            reason_code: "PRICE_ABOVE_CONTRACT",
            severity: "high",
            variance_amount: "150000.0000",
            invoice_currency: "PKR",
            invoice_total: "1150000.0000",
            explanation_source: "template",
            agent_explanation: "Unit price exceeds contract price.",
            status: "open",
          },
        ],
        next_cursor: "cursor-abc",
      },
    });

    renderPage(<ExceptionsPage />, { user: APPROVER_USER });

    await waitFor(() => {
      expect(screen.getByRole("link", {name:"Price above contract"})).toBeDefined();
    });

    expect(screen.getByRole("button", {name: "Next"})).toBeDefined();
    fetchMock.routes.unshift({match: u => u.includes("q=zzz-no-such-invoice"), response:{items:[],next_cursor:null}});
    fireEvent.change(screen.getByLabelText(/Search/), {
      target: { value: "zzz-no-such-invoice" },
    });

    await waitFor(() => {
      expect(screen.getByText(/No exceptions match these filters/i)).toBeDefined();
      expect(screen.queryByRole("button", {name:"Next"})).toBeNull();
    });
  });
});

describe("F4 approvals list says when more than 100 are waiting", () => {
  beforeEach(() => {
    vi.clearAllMocks();
    navMocks.pathname = "/approvals";
    navMocks.params = {};
  });

  it("offers navigation when a next page exists", async () => {
    const fetchMock = installFetchMock();
    fetchMock.routes.push({
      match: (url) => url.includes("/exceptions"),
      response: {
        items: [
          {
            id: "exc-1",
            invoice_id: "inv-1",
            invoice_number: "INV-2026-209",
            reason_code: "PRICE_ABOVE_CONTRACT",
            severity: "high",
            variance_amount: "150000.0000",
            invoice_currency: "PKR",
            status: "open",
          },
        ],
        next_cursor: "cursor-abc",
      },
    });

    renderPage(<ApprovalsPage />, { user: APPROVER_USER });

    await waitFor(() => {
      expect(screen.getByText("Price above contract")).toBeDefined();
      expect(screen.getByRole("button", {name: "Next"})).toBeDefined();
    });
  });
});

describe("F5 dashboard flagged overcharge carries no currency label", () => {
  beforeEach(() => {
    vi.clearAllMocks();
    navMocks.pathname = "/";
    navMocks.params = {};
  });

  it("shows the mixed-currency sum with no PKR prefix and a not-converted note", async () => {
    const fetchMock = installFetchMock();
    fetchMock.routes.push({
      match: (url) => url.includes("/metrics/summary"),
      response: {
        total_invoices: 42,
        open_exceptions: 7,
        exception_rate: 0.1667,
        counts_by_status: { matched: 30, exception: 7, approved: 5 },
        open_by_reason: { PRICE_ABOVE_CONTRACT: 4 },
        flagged_savings: "150000.0000",
      },
    });
    fetchMock.routes.push({
      match: (url) => url.includes("/exceptions?"),
      response: { items: [], next_cursor: null },
    });

    renderPage(<DashboardPage />, { user: DEMO_USER });

    await waitFor(() => {
      const card = screen.getByText("Flagged overcharge").closest("section");
      expect(card).not.toBeNull();
      expect(card!.textContent).toContain("150,000.00");
      expect(card!.textContent).not.toMatch(/PKR/);
      expect(card!.textContent).toMatch(/not converted/i);
    });
  });
});
