import { fireEvent, screen, waitFor } from "@testing-library/react";
import { beforeEach, describe, expect, it, vi } from "vitest";

import { installFetchMock, APPROVER_USER, navMocks, renderPage } from "./helpers";
import ExceptionsPage from "../app/(app)/exceptions/page";

const EXCEPTIONS = {
  items: [
    {
      id: "exc-1",
      invoice_id: "inv-1",
      reason_code: "PRICE_ABOVE_CONTRACT",
      severity: "high",
      variance_amount: "150000.0000",
      invoice_currency: "PKR",
      invoice_total: "1150000.0000",
      explanation_source: "template",
      agent_explanation: "Unit price 12,500 exceeds contract price 11,000 (+13.6%).",
      status: "open",
    },
    {
      id: "exc-2",
      invoice_id: "inv-2",
      reason_code: "TAX_MISMATCH",
      severity: "medium",
      variance_amount: "5000.0000",
      invoice_currency: "PKR",
      invoice_total: "205000.0000",
      explanation_source: "template",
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

  it("never transfers a reason or approval to a different exception", async () => {
    const http = installFetchMock();
    http.routes.push({ match: (url) => url.includes("/exceptions"), response: EXCEPTIONS });
    renderPage(<ExceptionsPage />, { user: APPROVER_USER });
    fireEvent.click(await screen.findByRole("button", {name:/Approve \(A\)/}));
    fireEvent.change(screen.getByLabelText(/Reason \(required\)/), {target: {value: "Invoice 1 only"}});
    fireEvent.click(screen.getByRole("button", {name:/Review decision/i}));
    fireEvent.keyDown(window, {key:"j"});
    expect(screen.queryByText("Invoice 1 only")).toBeNull();
    expect((screen.getByLabelText(/Reason \(required\)/) as HTMLTextAreaElement).value).toBe("");
    expect(screen.getByRole("button", {name:/Approve \(A\)/}).getAttribute("aria-pressed")).toBe("false");
    expect(http.calls.some(c => c.url.includes("/decision"))).toBe(false);
  });

  it("pages forward and back and searches the whole queue", async () => {
    const http = installFetchMock();
    http.routes.push(
      {match: u => u.includes("cursor=second") || u.includes("q=Tax"), response: {items:[EXCEPTIONS.items[1]], next_cursor:null}},
      {match: u => u.includes("/exceptions"), response: {items:[EXCEPTIONS.items[0]], next_cursor:"second"}},
    );
    renderPage(<ExceptionsPage />);
    fireEvent.click(await screen.findByRole("button",{name:"Next"}));
    await screen.findByRole("link",{name:"Tax mismatch"});
    fireEvent.click(screen.getByRole("button",{name:"Previous"}));
    await screen.findByRole("link",{name:"Price above contract"});
    fireEvent.change(screen.getByLabelText(/Search/),{target:{value:"  Tax  "}});
    await screen.findByRole("link",{name:"Tax mismatch"});
    expect(http.calls.some(c => c.url.includes("q=Tax") && !c.url.includes("cursor="))).toBe(true);
  });

  it("keeps queue navigation while financial decisions are on hold", async () => {
    const fetchMock = installFetchMock();
    fetchMock.routes.push({ match: (url) => url.includes("/exceptions"), response: EXCEPTIONS });
    renderPage(<ExceptionsPage />, { user: { ...APPROVER_USER, financial_action_hold: true } });
    expect(await screen.findByText(/decisions are on hold/i)).toBeDefined();
    for (const key of ["a", "j", "r"]) fireEvent.keyDown(window, { key });
    expect(screen.getByRole("link", { name: "Full detail" }).getAttribute("href")).toBe("/exceptions/exc-2");
    expect(screen.queryByRole("button", { name: /approve|reject/i })).toBeNull();
    expect(fetchMock.calls.some((c) => c.url.includes("/decision"))).toBe(false);
  });

  it("renders the queue with reasons and variances", async () => {
    const fetchMock = installFetchMock();
    fetchMock.routes.push({
      match: (url) => url.includes("/exceptions"),
      response: EXCEPTIONS,
    });

    renderPage(<ExceptionsPage />);

    await waitFor(() => {
      expect(screen.getAllByText("Price above contract").length).toBeGreaterThan(0);
      expect(screen.getAllByText("Tax mismatch").length).toBeGreaterThan(0);
      expect(screen.getAllByText(/PKR 150,000.00/).length).toBeGreaterThan(0);
      expect(screen.getAllByText(/PKR 5,000.00/).length).toBeGreaterThan(0);
    });
  });

  it("moves the selection with J/K and requires a reason to decide", async () => {
    const fetchMock = installFetchMock();
    fetchMock.routes.push({
      match: (url) => url.includes("/exceptions"),
      response: EXCEPTIONS,
    });

    renderPage(<ExceptionsPage />, { user: APPROVER_USER });
    // Wait for the rows to load (variance only renders with data) before
    // pressing J, otherwise the selection clamps against an empty list.
    await waitFor(() => {
      expect(screen.getAllByText(/150,000.00/).length).toBeGreaterThan(0);
    });

    // J moves selection to the second row (Tax mismatch).
    fireEvent.keyDown(window, { key: "j" });
    await waitFor(() => {
      expect(
        screen.getByRole("heading", { name: /Decide: Tax mismatch/ }),
      ).toBeDefined();
    });

    // A arms the Approve decision; submitting without a reason is refused.
    fireEvent.keyDown(window, { key: "a" });
    fireEvent.click(screen.getByRole("button", { name: /Review decision/i }));
    await waitFor(() => {
      expect(screen.getByText(/A reason is required/i)).toBeDefined();
    });
    expect(fetchMock.calls.filter((c) => c.url.includes("/decision"))).toHaveLength(0);
  });

  it("submits a decision with an idempotency key", async () => {
    const fetchMock = installFetchMock();
    // The selected exception's detail (uploader: the clerk, so the
    // approver is not blocked) must match before the list route.
    fetchMock.routes.push({
      match: (url) => url.includes("/exceptions/exc-1"),
      response: { ...EXCEPTIONS.items[0], uploaded_by: "user-clerk" },
    });
    fetchMock.routes.push({
      match: (url) => url.includes("/exceptions") && !url.includes("/decision"),
      response: EXCEPTIONS,
    });
    fetchMock.routes.push({
      match: (url) => url.includes("/decision"),
      response: { exception_id: "exc-1", status: "approved", audit_event_id: 42 },
    });

    renderPage(<ExceptionsPage />, { user: APPROVER_USER });
    await waitFor(() => {
      expect(screen.getByText(/Decide: Price above contract/)).toBeDefined();
    });

    fireEvent.click(screen.getByRole("button", { name: /^Approve \(A\)/i }));
    fireEvent.change(screen.getByLabelText(/Reason \(required\)/i), {
      target: { value: "Credit note agreed with vendor." },
    });
    fireEvent.click(screen.getByRole("button", { name: /Review decision/i }));
    // The confirmation step restates the decision, the invoice total
    // (the amount the approval limit is checked against — not the
    // variance), the variance, and the limit.
    await waitFor(() => {
      expect(screen.getByRole("heading", { name: /Confirm approval/i })).toBeDefined();
      expect(screen.getByText(/Credit note agreed with vendor\./)).toBeDefined();
      expect(screen.getByText("PKR 1,150,000.00")).toBeDefined();
      // The variance appears twice: the queue row and the
      // confirmation's own Variance row.
      expect(screen.getAllByText("PKR 150,000.00").length).toBe(2);
      expect(screen.getByText("PKR 500,000.00")).toBeDefined();
    });
    fireEvent.click(screen.getByRole("button", { name: /Confirm approval/i }));

    await waitFor(() => {
      const call = fetchMock.calls.find((c) => c.url.includes("/decision"));
      expect(call).toBeDefined();
      expect(call?.init?.method).toBe("POST");
      const headers = call?.init?.headers as Headers | undefined;
      expect(headers?.get("Idempotency-Key")).toBeTruthy();
    });
  });

  it("explains upfront when the approver uploaded the selected invoice", async () => {
    const fetchMock = installFetchMock();
    fetchMock.routes.push({
      match: (url) => url.includes("/exceptions/exc-1"),
      response: { ...EXCEPTIONS.items[0], uploaded_by: "user-approver" },
    });
    fetchMock.routes.push({
      match: (url) => url.includes("/exceptions") && !url.includes("/decision"),
      response: EXCEPTIONS,
    });

    renderPage(<ExceptionsPage />, { user: APPROVER_USER });

    await waitFor(() => {
      expect(screen.getByText(/You uploaded this invoice/)).toBeDefined();
      expect(screen.getByText(/another approver must decide/)).toBeDefined();
    });
    expect(screen.queryByRole("button", { name: /Review decision/i })).toBeNull();
    expect(fetchMock.calls.filter((c) => c.url.includes("/decision"))).toHaveLength(0);
  });
});
