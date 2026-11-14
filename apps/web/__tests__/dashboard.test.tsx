import { screen, waitFor } from "@testing-library/react";
import { beforeEach, describe, expect, it, vi } from "vitest";

import { DEMO_USER, installFetchMock, navMocks, renderPage } from "./helpers";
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

    renderPage(<DashboardPage />, { user: DEMO_USER });

    await waitFor(() => {
      expect(screen.getAllByText("42").length).toBeGreaterThan(0);
      expect(screen.getAllByText("7").length).toBeGreaterThan(0);
      expect(screen.getByText(/16.7%/)).toBeDefined();
      expect(screen.getByText("PRICE_ABOVE_CONTRACT")).toBeDefined();
      expect(screen.getByText(/150,000.00/)).toBeDefined();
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
