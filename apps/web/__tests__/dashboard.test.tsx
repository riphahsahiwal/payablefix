import { screen, waitFor } from "@testing-library/react";
import { beforeEach, describe, expect, it, vi } from "vitest";

import { DEMO_USER, APPROVER_USER, installFetchMock, navMocks, renderPage } from "./helpers";
import DashboardPage from "../app/(app)/page";

describe("Dashboard page", () => {
  beforeEach(() => {
    vi.clearAllMocks();
    navMocks.pathname = "/";
    navMocks.params = {};
  });

  it("renders metrics from /metrics/summary", async () => {
    const fetchMock = installFetchMock();
    fetchMock.routes.push({
      match: (url) => url.includes("/metrics/summary"),
      response: {
        total_invoices: 42,
        open_exceptions: 7,
        exception_rate: 0.1667,
        counts_by_status: { matched: 30, exception: 7, approved: 5 },
        open_by_reason: { PRICE_ABOVE_CONTRACT: 4, TAX_MISMATCH: 3 },
        flagged_savings: "150000.0000",
      },
    });

    fetchMock.routes.push({
      match: (url) => url.includes("/exceptions?"),
      response: {
        items: [
          {
            id: "exc-1",
            invoice_number: "INV-2026-209",
            reason_code: "PRICE_ABOVE_CONTRACT",
            severity: "high",
            variance_amount: "10852.8000",
            status: "open",
          },
          {
            id: "exc-2",
            invoice_number: "INV-2026-202",
            reason_code: "TAX_MISMATCH",
            severity: "high",
            variance_amount: "-1000.0000",
            status: "open",
          },
        ],
        next_cursor: null,
      },
    });

    renderPage(<DashboardPage />, { user: DEMO_USER });

    await waitFor(() => {
      expect(screen.getAllByText("42").length).toBeGreaterThan(0);
      expect(screen.getAllByText("7").length).toBeGreaterThan(0);
      expect(screen.getByText(/16.7%/)).toBeDefined();
      // The rate names its own numerator and denominator: 7 invoices
      // in exception status out of 42 — not 7 open exception rows.
      expect(screen.getByText(/7 of 42/)).toBeDefined();
      expect(screen.getByText("Flagged overcharge")).toBeDefined();
      // The label appears in both the attention queue and the
      // open-by-reason table.
      expect(screen.getAllByText("Price above contract").length).toBeGreaterThan(0);
      expect(screen.getAllByText("Tax mismatch").length).toBeGreaterThan(0);
      expect(screen.getByText(/150,000.00/)).toBeDefined();
      expect(screen.getByText("INV-2026-209")).toBeDefined();
    });
  });

  it("tells an approver the open exceptions, with PKR variances", async () => {
    const fetchMock = installFetchMock();
    fetchMock.routes.push({
      match: (url) => url.includes("/metrics/summary"),
      response: {
        total_invoices: 2,
        open_exceptions: 1,
        exception_rate: 0.5,
        counts_by_status: { exception: 1, matched: 1 },
        open_by_reason: { PRICE_ABOVE_CONTRACT: 1 },
        flagged_savings: "10852.8000",
      },
    });
    fetchMock.routes.push({
      match: (url) => url.includes("/exceptions?"),
      response: {
        items: [
          {
            id: "exc-1",
            invoice_number: "INV-2026-209",
            reason_code: "PRICE_ABOVE_CONTRACT",
            severity: "high",
            variance_amount: "10852.8000",
            invoice_currency: "PKR",
            status: "open",
          },
        ],
        next_cursor: null,
      },
    });

    renderPage(<DashboardPage />, { user: APPROVER_USER });

    await waitFor(() => {
      // The heading must not present every open exception as the
      // viewer's own decision: segregation of duties blocks some.
      expect(screen.getByText(/Open exceptions \(1 open\)/)).toBeDefined();
      expect(screen.queryByText(/Needs a decision/)).toBeNull();
      expect(screen.queryByText(/Needs your decision/)).toBeNull();
      expect(screen.getByText(/Segregation of duties/)).toBeDefined();
      // The rate names its numerator and denominator.
      expect(screen.getByText(/50.0% of invoices are in exception status \(1 of 2\)/)).toBeDefined();
      // The variance appears in the queue row (and the same figure is
      // the flagged-savings metric in this mock, so match either).
      expect(screen.getAllByText(/PKR 10,852.80/).length).toBeGreaterThan(0);
    });
  });

  it("shows a clerk the attention queue without the decision wording", async () => {
    const fetchMock = installFetchMock();
    fetchMock.routes.push({
      match: (url) => url.includes("/metrics/summary"),
      response: {
        total_invoices: 1,
        open_exceptions: 1,
        exception_rate: 1,
        counts_by_status: { exception: 1 },
        open_by_reason: { TAX_MISMATCH: 1 },
        flagged_savings: "0",
      },
    });
    fetchMock.routes.push({
      match: (url) => url.includes("/exceptions?"),
      response: { items: [], next_cursor: null },
    });

    renderPage(<DashboardPage />, { user: DEMO_USER });

    await waitFor(() => {
      expect(screen.getByText(/Needs your attention \(1 open\)/)).toBeDefined();
      expect(screen.queryByText(/Segregation of duties/)).toBeNull();
    });
  });

  it("shows an empty state when there are no invoices", async () => {
    const fetchMock = installFetchMock();
    fetchMock.routes.push({
      match: (url) => url.includes("/metrics/summary"),
      response: { total_invoices: 0, counts_by_status: {}, open_by_reason: {} },
    });

    renderPage(<DashboardPage />);

    await waitFor(() => {
      expect(screen.getByText(/No invoices yet/i)).toBeDefined();
    });
  });

  it("shows a retryable error when metrics fail", async () => {
    const fetchMock = installFetchMock();
    fetchMock.routes.push({
      match: (url) => url.includes("/metrics/summary"),
      response: {
        error: { code: "UNKNOWN", message: "Metrics unavailable", request_id: "req_1" },
      },
      status: 500,
    });

    renderPage(<DashboardPage />);

    await waitFor(() => {
      expect(screen.getByText(/Metrics could not be loaded/i)).toBeDefined();
      expect(screen.getByText(/req_1/)).toBeDefined();
    });
  });
});
