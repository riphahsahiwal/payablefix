import { fireEvent, screen, waitFor } from "@testing-library/react";
import { beforeEach, describe, expect, it, vi } from "vitest";

import { DEMO_USER, installFetchMock, navMocks, renderPage } from "./helpers";
import SettingsPage from "../app/(app)/settings/page";

describe("Settings page", () => {
  beforeEach(() => {
    vi.clearAllMocks();
    navMocks.pathname = "/settings";
    navMocks.params = {};
  });

  it("shows the tolerance form to admins and saves changes", async () => {
    const fetchMock = installFetchMock();
    fetchMock.routes.push({
      match: (url) => url.includes("/settings"),
      response: {
        price_tolerance_pct: "0",
        qty_tolerance_pct: "0.02",
        amount_tolerance: "0.01",
        confidence_threshold: "0.70",
      },
    });

    renderPage(<SettingsPage />, {
      user: {
        ...DEMO_USER,
        id: "user-admin",
        email: "admin@demo.test",
        memberships: [
          {
            tenant_id: "11111111-1111-4111-8111-111111111111",
            role: "admin",
            approval_limit: null,
          },
        ],
      },
    });

    await waitFor(() => {
      expect(screen.getByLabelText(/Price tolerance/i)).toBeDefined();
      expect(screen.getByLabelText(/Quantity tolerance/i)).toBeDefined();
    });

    fireEvent.change(screen.getByLabelText(/Quantity tolerance/i), {
      target: { value: "0.05" },
    });
    fireEvent.click(screen.getByRole("button", { name: /Save settings/i }));

    await waitFor(() => {
      const call = fetchMock.calls.find(
        (c) => c.url.includes("/settings") && c.init?.method === "PUT",
      );
      expect(call).toBeDefined();
      expect(String(call?.init?.body)).toContain("0.05");
    });
  });

  it("explains that settings are admin-only to other roles", async () => {
    installFetchMock();
    renderPage(<SettingsPage />, { user: DEMO_USER });

    await waitFor(() => {
      expect(screen.getByText(/managed by an administrator/i)).toBeDefined();
    });
  });
});
