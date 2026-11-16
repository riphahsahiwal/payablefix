import { screen, waitFor } from "@testing-library/react";
import { beforeEach, describe, expect, it, vi } from "vitest";

import { DEMO_USER, installFetchMock, navMocks, renderPage } from "./helpers";
import ApprovalsPage from "../app/(app)/approvals/page";

describe("Approvals page", () => {
  beforeEach(() => {
    vi.clearAllMocks();
    navMocks.pathname = "/approvals";
    navMocks.params = {};
  });

  it("lists open exceptions and shows the approver limit", async () => {
    const fetchMock = installFetchMock();
    fetchMock.routes.push({
      match: (url) => url.includes("/exceptions"),
      response: {
        items: [
          {
            id: "exc-1",
            invoice_id: "inv-1",
            reason_code: "PRICE_ABOVE_CONTRACT",
            severity: "high",
            variance_amount: "150000.0000",
            status: "open",
          },
        ],
        next_cursor: null,
      },
    });

    renderPage(<ApprovalsPage />, {
      user: {
        ...DEMO_USER,
        id: "user-approver",
        email: "approver@demo.test",
        memberships: [
          {
            tenant_id: "11111111-1111-4111-8111-111111111111",
            role: "approver",
            approval_limit: "500000.0000",
          },
        ],
      },
    });

    await waitFor(() => {
      expect(screen.getByText("Price above contract")).toBeDefined();
      expect(screen.getByText(/approval limit is PKR 500,000.00/i)).toBeDefined();
    });
  });

  it("shows an empty state when nothing is pending", async () => {
    const fetchMock = installFetchMock();
    fetchMock.routes.push({
      match: (url) => url.includes("/exceptions"),
      response: { items: [], next_cursor: null },
    });

    renderPage(<ApprovalsPage />);

    await waitFor(() => {
      expect(screen.getByText(/Nothing is waiting/i)).toBeDefined();
    });
  });
});
