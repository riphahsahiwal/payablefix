import { fireEvent, screen, waitFor } from "@testing-library/react";
import { beforeEach, describe, expect, it, vi } from "vitest";

import { installFetchMock, navMocks, renderPage } from "./helpers";
import ExceptionsPage from "../app/(app)/exceptions/page";

const EXCEPTIONS = {
  items: [
    {
      id: "exc-1",
      invoice_id: "inv-1",
      reason_code: "PRICE_ABOVE_CONTRACT",
      severity: "high",
      variance_amount: "150000.0000",
      agent_explanation: "Unit price 12,500 exceeds contract price 11,000 (+13.6%).",
      status: "open",
    },
    {
      id: "exc-2",
      invoice_id: "inv-2",
      reason_code: "TAX_MISMATCH",
      severity: "medium",
      variance_amount: "5000.0000",
      agent_explanation: "Tax total does not match the recomputed tax.",
      status: "open",
    },
  ],
  next_cursor: null,
};

describe("Exceptions queue page", () => {
  beforeEach(() => {
    vi.clearAllMocks();
    navMocks.pathname = "/exceptions";
    navMocks.params = {};
  });

  it("renders the queue with reasons and variances", async () => {
    const fetchMock = installFetchMock();
    fetchMock.routes.push({
      match: (url) => url.includes("/exceptions"),
      response: EXCEPTIONS,
    });

    renderPage(<ExceptionsPage />);

    await waitFor(() => {
      expect(screen.getAllByText("PRICE_ABOVE_CONTRACT").length).toBeGreaterThan(0);
      expect(screen.getAllByText("TAX_MISMATCH").length).toBeGreaterThan(0);
      expect(screen.getByText(/150,000.00/)).toBeDefined();
    });
  });

  it("moves the selection with J/K and requires a reason to decide", async () => {
    const fetchMock = installFetchMock();
    fetchMock.routes.push({
      match: (url) => url.includes("/exceptions"),
      response: EXCEPTIONS,
    });

    renderPage(<ExceptionsPage />);
    // Wait for the rows to load (variance only renders with data) before
    // pressing J, otherwise the selection clamps against an empty list.
    await waitFor(() => {
      expect(screen.getByText(/150,000.00/)).toBeDefined();
    });

    // J moves selection to the second row (TAX_MISMATCH).
    fireEvent.keyDown(window, { key: "j" });
    await waitFor(() => {
      expect(
        screen.getByRole("heading", { name: /Decide: TAX_MISMATCH/ }),
      ).toBeDefined();
    });

    // A arms the Approve decision; submitting without a reason is refused.
    fireEvent.keyDown(window, { key: "a" });
    fireEvent.click(screen.getByRole("button", { name: /Submit decision/i }));
    await waitFor(() => {
      expect(screen.getByText(/A reason is required/i)).toBeDefined();
    });
    expect(fetchMock.calls.filter((c) => c.url.includes("/decision"))).toHaveLength(0);
  });

  it("submits a decision with an idempotency key", async () => {
    const fetchMock = installFetchMock();
    fetchMock.routes.push({
      match: (url) => url.includes("/exceptions") && !url.includes("/decision"),
      response: EXCEPTIONS,
    });
    fetchMock.routes.push({
      match: (url) => url.includes("/decision"),
      response: { exception_id: "exc-1", status: "approved", audit_event_id: 42 },
    });

    renderPage(<ExceptionsPage />);
    await waitFor(() => {
      expect(screen.getByText(/Decide: PRICE_ABOVE_CONTRACT/)).toBeDefined();
    });

    fireEvent.click(screen.getByRole("button", { name: /^Approve \(A\)/i }));
    fireEvent.change(screen.getByLabelText(/Reason \(required\)/i), {
      target: { value: "Credit note agreed with vendor." },
    });
    fireEvent.click(screen.getByRole("button", { name: /Submit decision/i }));

    await waitFor(() => {
      const call = fetchMock.calls.find((c) => c.url.includes("/decision"));
      expect(call).toBeDefined();
      expect(call?.init?.method).toBe("POST");
      const headers = call?.init?.headers as Headers | undefined;
      expect(headers?.get("Idempotency-Key")).toBeTruthy();
    });
  });
});
