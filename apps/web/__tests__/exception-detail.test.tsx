import { fireEvent, screen, waitFor } from "@testing-library/react";
import { beforeEach, describe, expect, it, vi } from "vitest";

import { installFetchMock, APPROVER_USER, navMocks, renderPage } from "./helpers";
import ExceptionDetailPage from "../app/(app)/exceptions/[id]/page";

const EXCEPTION = {
  id: "exc-1",
  invoice_id: "inv-1",
  reason_code: "PRICE_ABOVE_CONTRACT",
  severity: "high",
  variance_amount: "150000.0000",
  evidence: {
    invoice_unit_price: "12500.0000",
    contract_price: "11000.0000",
    contract_ref: "C-2026-04 cl.5.2",
    valid_from: "2026-01-01",
    valid_to: "2026-12-31",
  },
  agent_explanation: "Unit price 12,500 exceeds contract price 11,000 (+13.6%) for RB-12MM.",
  explanation_source: "template",
  proposed_action: "Request credit note for 150,000 from vendor.",
  status: "open",
  created_at: "2026-11-14T10:00:00Z",
};

const INVOICE = {
  id: "inv-1",
  status: "exception",
  vendor: { id: "v1", name: "Alpha Steel Ltd" },
  invoice_number: "AS-2291",
  currency: "PKR",
};

describe("Exception detail page", () => {
  beforeEach(() => {
    vi.clearAllMocks();
    navMocks.pathname = "/exceptions/exc-1";
    navMocks.params = { id: "exc-1" };
  });

  it("keeps evidence available during a financial hold without a decision form", async () => {
    installFetchMock().routes.push(
      { match: (url) => url.includes("/exceptions/exc-1"), response: EXCEPTION },
      { match: (url) => url.includes("/invoices/inv-1"), response: INVOICE },
    );
    renderPage(<ExceptionDetailPage />, {
      user: { ...APPROVER_USER, financial_action_hold: true },
    });
    expect(await screen.findByText(/decisions are on hold/i)).toBeDefined();
    expect(screen.getByText(EXCEPTION.agent_explanation)).toBeDefined();
    expect(screen.queryByRole("button", { name: /approve|reject|submit decision/i })).toBeNull();
  });

  it("shows the template banner, explanation, and contract evidence", async () => {
    const fetchMock = installFetchMock();
    fetchMock.routes.push({
      match: (url) => url.includes("/exceptions/exc-1"),
      response: EXCEPTION,
    });
    fetchMock.routes.push({
      match: (url) => url.includes("/invoices/inv-1"),
      response: INVOICE,
    });

    renderPage(<ExceptionDetailPage />);

    // 5s, not the 1s default: the invoice fetch resolves after the
    // exception fetch, and under a full parallel run both hops can
    // take longer than 1s — the assertions below are unchanged.
    await waitFor(() => {
      expect(screen.getByText(/AI explanations are unavailable/i)).toBeDefined();
      // The heading names the provenance: the template draft is a
      // rule-based explanation, not an "Agent explanation".
      expect(screen.getByRole("heading", { name: "Rule-based explanation" })).toBeDefined();
      expect(screen.getByText(/no AI model ran/i)).toBeDefined();
      expect(screen.getByText(/Unit price 12,500 exceeds contract price 11,000/)).toBeDefined();
      expect(screen.getByText(/Request credit note for 150,000/)).toBeDefined();
      expect(screen.getAllByText("Alpha Steel Ltd").length).toBeGreaterThan(0);
      // Variance direction in words, and the created date with a timezone.
      expect(screen.getByText(/Invoice price is PKR 150,000.00 above the agreed contract price/)).toBeDefined();
      expect(screen.getByText(/Nov 14, 2026, \d{1,2}:\d{2} [AP]M/)).toBeDefined();
    }, { timeout: 5000 });
    // Contract evidence lives on the Contract tab, not the default PO tab.
    fireEvent.click(screen.getByRole("tab", { name: "Contract" }));
    expect(screen.getAllByText("Contract Price").length).toBe(1);
    expect(screen.getByText(/11,000.00/)).toBeDefined();
  });

  it("blocks submission without a reason and shows segregation errors", async () => {
    const fetchMock = installFetchMock();
    fetchMock.routes.push({
      match: (url) => url.includes("/exceptions/exc-1") && !url.includes("/decision"),
      response: EXCEPTION,
    });
    fetchMock.routes.push({
      match: (url) => url.includes("/invoices/inv-1"),
      response: INVOICE,
    });
    fetchMock.routes.push({
      match: (url) => url.includes("/decision"),
      response: {
        error: {
          code: "SEGREGATION_OF_DUTIES",
          message: "Approver cannot be the uploader.",
          request_id: "req_2",
        },
      },
      status: 403,
    });

    // An approver who neither uploaded nor edited: the form stays
    // usable and the server's 403 is translated into plain language.
    renderPage(<ExceptionDetailPage />, { user: APPROVER_USER });
    await waitFor(() => {
      expect(screen.getByText(/Unit price 12,500/)).toBeDefined();
    });

    // No reason yet: refused client-side.
    fireEvent.click(screen.getByRole("button", { name: /Review decision/i }));
    await waitFor(() => {
      expect(screen.getByText(/A reason is required/i)).toBeDefined();
    });

    // With a reason: the confirmation step appears, then the API 403
    // is translated into plain language.
    fireEvent.change(screen.getByLabelText(/Reason \(required\)/i), {
      target: { value: "Vendor agreed a credit note." },
    });
    fireEvent.click(screen.getByRole("button", { name: /Review decision/i }));
    await waitFor(() => {
      expect(screen.getByRole("heading", { name: /Confirm approval/i })).toBeDefined();
    });
    fireEvent.click(screen.getByRole("button", { name: /Confirm approval/i }));
    await waitFor(() => {
      expect(screen.getByText(/you uploaded or edited the invoice/i)).toBeDefined();
    });
  });

  it("explains upfront when the approver uploaded the invoice", async () => {
    const fetchMock = installFetchMock();
    fetchMock.routes.push({
      match: (url) => url.includes("/exceptions/exc-1"),
      response: { ...EXCEPTION, uploaded_by: "user-approver" },
    });
    fetchMock.routes.push({
      match: (url) => url.includes("/invoices/inv-1"),
      response: { ...INVOICE, uploaded_by: "user-approver" },
    });

    renderPage(<ExceptionDetailPage />, { user: APPROVER_USER });

    await waitFor(() => {
      expect(screen.getByText(/You uploaded this invoice/)).toBeDefined();
      expect(screen.getByText(/another approver must decide/)).toBeDefined();
    });
    expect(screen.queryByRole("button", { name: /Review decision/i })).toBeNull();
    expect(fetchMock.calls.filter((c) => c.url.includes("/decision"))).toHaveLength(0);
  });

  it("explains upfront when the approver last edited the invoice", async () => {
    const fetchMock = installFetchMock();
    fetchMock.routes.push({
      match: (url) => url.includes("/exceptions/exc-1"),
      response: { ...EXCEPTION, uploaded_by: "user-clerk" },
    });
    fetchMock.routes.push({
      match: (url) => url.includes("/invoices/inv-1"),
      response: { ...INVOICE, uploaded_by: "user-clerk" },
    });
    fetchMock.routes.push({
      match: (url) => url.includes("/audit"),
      response: {
        items: [
          {
            id: 9,
            event_type: "invoice_fields_updated",
            actor_id: "user-approver",
            entity_type: "invoice",
            entity_id: "inv-1",
          },
        ],
        next_cursor: null,
      },
    });

    renderPage(<ExceptionDetailPage />, { user: APPROVER_USER });

    await waitFor(() => {
      expect(screen.getByText(/You last edited this invoice/)).toBeDefined();
      expect(screen.getByText(/another approver must decide/)).toBeDefined();
    });
    expect(screen.queryByRole("button", { name: /Review decision/i })).toBeNull();
  });

  it("tells a clerk their role cannot decide", async () => {
    const fetchMock = installFetchMock();
    fetchMock.routes.push({
      match: (url) => url.includes("/exceptions/exc-1"),
      response: EXCEPTION,
    });
    fetchMock.routes.push({
      match: (url) => url.includes("/invoices/inv-1"),
      response: INVOICE,
    });

    renderPage(<ExceptionDetailPage />);

    await waitFor(() => {
      expect(screen.getByText(/Your role \(AP Clerk\) cannot decide/)).toBeDefined();
    });
    expect(screen.queryByRole("button", { name: /Review decision/i })).toBeNull();
  });

  it("shows the invoice total from the exception payload, not the invoice fetch (B1)", async () => {
    // B1: the "Invoice total" line flashed "Invoice total —" while the
    // invoice query resolved, because it read invoice.total. The
    // exception payload already carries invoice_total (the API joins
    // it in), so the total must render as soon as the exception loads
    // — even when the invoice fetch returns no total at all.
    const fetchMock = installFetchMock();
    fetchMock.routes.push({
      match: (url) => url.includes("/exceptions/exc-1") && !url.includes("/decision"),
      response: { ...EXCEPTION, invoice_currency: "PKR", invoice_total: "1100000.0000" },
    });
    // Deliberately no route for /invoices/inv-1: the mock answers with
    // an empty page, so the invoice carries no total.

    renderPage(<ExceptionDetailPage />, { user: APPROVER_USER });

    // The 5000ms timeout matches the sibling test: under parallel load
    // the exception fetch can take longer than the 1000ms default.
    await waitFor(
      () => {
        expect(screen.getByText(/Invoice total PKR 1,100,000.00/)).toBeDefined();
      },
      { timeout: 5000 },
    );
    expect(screen.queryByText(/Invoice total —/)).toBeNull();

    // The same total reaches the decision confirmation, which reads
    // the same value.
    fireEvent.change(screen.getByLabelText(/Reason \(required\)/i), {
      target: { value: "Vendor agreed a credit note." },
    });
    fireEvent.click(screen.getByRole("button", { name: /Review decision/i }));
    await waitFor(
      () => {
        expect(screen.getByRole("heading", { name: /Confirm approval/i })).toBeDefined();
        expect(screen.getByText("PKR 1,100,000.00")).toBeDefined();
      },
      { timeout: 5000 },
    );
    expect(fetchMock.calls.filter((c) => c.url.includes("/invoices/inv-1")).length).toBeGreaterThan(0);
  });
});
