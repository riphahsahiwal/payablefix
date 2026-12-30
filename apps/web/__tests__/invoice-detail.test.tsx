import { fireEvent, screen, waitFor } from "@testing-library/react";
import { beforeEach, describe, expect, it, vi } from "vitest";

import { APPROVER_USER, installFetchMock, navMocks, renderPage } from "./helpers";
import InvoiceDetailPage from "../app/(app)/invoices/[id]/page";

const INVOICE = {
  id: "inv-1",
  status: "exception",
  vendor: { id: "v1", name: "Alpha Steel Ltd" },
  invoice_number: "AS-2291",
  invoice_date: "2026-11-02",
  po_number: "PO-100",
  currency: "PKR",
  subtotal: "1250000.0000",
  tax_total: "212500.0000",
  total: "1462500.0000",
  file_sha256: "9f2ce1",
  field_confidence: { invoice_number: 0.99, total: 0.65 },
  field_bbox: { total: { page: 1, x0: 10, y0: 20, x1: 100, y1: 30 } },
  raw_text: "Alpha Steel Ltd\nInvoice AS-2291\nTotal 1,462,500.00",
  lines: [
    {
      line_no: 1,
      sku: "RB-12MM",
      description: "Rebar 12mm",
      qty: "100",
      unit_price: "12500.0000",
      amount: "1250000.0000",
      field_confidence: { unit_price: 0.97 },
    },
  ],
  match: {
    outcome: "exception",
    engine_version: "0.3.0",
    rules_version: "2026.11.1",
    findings: [
      {
        reason_code: "PRICE_ABOVE_CONTRACT",
        severity: "high",
        variance_amount: "150000.0000",
        evidence: {
          invoice_unit_price: "12500.0000",
          contract_price: "11000.0000",
        },
      },
    ],
  },
};

describe("Invoice detail page", () => {
  it("opens nested extraction evidence, zooms and falls back if page rendering fails", async () => {
    const http = installFetchMock();
    http.routes.push({
      match: (url) => url.includes("/invoices/inv-1"),
      response: {
        id: "inv-1",
        status: "exception",
        storage_path: "file.pdf",
        extraction: {
          raw_text: "Original page text",
          field_bbox: INVOICE.field_bbox,
          field_confidence: INVOICE.field_confidence,
        },
      },
    });
    http.routes.push({
      match: (url) => url.includes("/exceptions"),
      response: { items: [] },
    });
    renderPage(<InvoiceDetailPage />);
    const source = await screen.findByRole("button", {
      name: /show total on page 2/i,
    });
    expect(
      screen.queryByRole("button", { name: /show currency on/i }),
    ).toBeNull();
    source.focus();
    fireEvent.click(source);
    const image = screen.getByRole("img", {
      name: /total highlighted on page 2/i,
    });
    expect(image.getAttribute("src")).toContain("/inv-1/preview?field=total");
    fireEvent.click(screen.getByRole("button", { name: "Zoom in" }));
    expect(screen.getByText("125%")).toBeDefined();
    fireEvent.error(image);
    expect(screen.getByText(/preview unavailable/i)).toBeDefined();
    expect(screen.getByText("Original page text")).toBeDefined();
    const preview = screen.getByRole("region", {name:"Document preview"});
    expect(document.activeElement).toBe(preview);
    fireEvent.keyDown(preview, {key:"Escape"});
    expect(document.activeElement).toBe(source);
  });
  beforeEach(() => {
    vi.clearAllMocks();
    navMocks.pathname = "/invoices/inv-1";
    navMocks.params = { id: "inv-1" };
  });

  it("renders extracted fields with confidence chips and match findings", async () => {
    const fetchMock = installFetchMock();
    fetchMock.routes.push({
      match: (url) => url.includes("/invoices/inv-1"),
      response: INVOICE,
    });
    fetchMock.routes.push({
      match: (url) => url.includes("/exceptions"),
      response: { items: [], next_cursor: null },
    });

    renderPage(<InvoiceDetailPage />);

    await waitFor(() => {
      expect(screen.getAllByText("AS-2291").length).toBeGreaterThan(0);
      expect(screen.getAllByText("Alpha Steel Ltd").length).toBeGreaterThan(0);
      expect(screen.getByText(/99% high/)).toBeDefined();
      expect(screen.getByText(/65% low/)).toBeDefined();
      expect(screen.getByText("Price above contract")).toBeDefined();
      expect(screen.getByText(/150,000.00/)).toBeDefined();
      // The comparison column shows the invoice value against the
      // expected value, not just the variance.
      expect(
        screen.getByText(
          /Unit price PKR 12,500.00 · Contract price PKR 11,000.00/,
        ),
      ).toBeDefined();
      expect(screen.getByText(/Total 1,462,500\.00/)).toBeDefined();
    });
  });

  it("explains how to check a faint scan without guessing missing digits", async () => {
    const fetchMock = installFetchMock();
    fetchMock.routes.push({
      match: (url) => url.includes("/invoices/inv-1"),
      response: { ...INVOICE, status: "failed", raw_text: null, lines: [] },
    });
    fetchMock.routes.push({
      match: (url) => url.includes("/exceptions"),
      response: { items: [], next_cursor: null },
    });
    renderPage(<InvoiceDetailPage />);
    const banner = await screen.findByText(/Extraction failed for this file/);
    expect(banner.textContent).toMatch(/rescan the original/i);
    expect(banner.textContent).toMatch(/decimal point/i);
    expect(banner.textContent).toMatch(/manually/i);
  });

  it("points to manual entry when no text could be read", async () => {
    const fetchMock = installFetchMock();
    fetchMock.routes.push({
      match: (url) => url.includes("/invoices/inv-1"),
      response: {
        ...INVOICE,
        status: "exception",
        raw_text: null,
        lines: [],
      },
    });
    fetchMock.routes.push({
      match: (url) => url.includes("/exceptions"),
      response: { items: [], next_cursor: null },
    });

    renderPage(<InvoiceDetailPage />);

    await waitFor(() => {
      expect(
        screen.getByText(/No text could be read from this file/),
      ).toBeDefined();
      expect(
        screen.getByText(/Enter the invoice manually with Correct fields/),
      ).toBeDefined();
    });
  });

  it("reads invoice-specific exceptions even outside the newest 100", async () => {
    const http = installFetchMock();
    http.routes.push({match:u=>u.includes("/invoices/inv-1"),response:{
      ...INVOICE, exceptions:[{id:"older",invoice_id:"inv-1",reason_code:"TAX_MISMATCH",status:"open",severity:"high"}],
    }});
    renderPage(<InvoiceDetailPage />);
    expect((await screen.findByRole("link",{name:"Tax mismatch"})).getAttribute("href")).toBe("/exceptions/older");
    expect(http.calls.some(c=>c.url.includes("/exceptions?"))).toBe(false);
    expect(screen.getByRole("region",{name:"Extracted invoice text"}).tabIndex).toBe(0);
  });

  it("does not flash 'No exceptions' while exception data loads", async () => {
    const fetchMock = installFetchMock();
    fetchMock.routes.push({
      match: (url) => url.includes("/invoices/inv-1"),
      response: INVOICE,
    });
    fetchMock.routes.push({
      match: (url) => url.includes("/exceptions"),
      response: { items: [], next_cursor: null },
    });
    // Hold the exceptions response briefly: the section must show a
    // loading state in that window, never the empty state.
    const impl = fetchMock.fetchMock.getMockImplementation() as
      ((url: string, init?: RequestInit) => Promise<Response>) | undefined;
    fetchMock.fetchMock.mockImplementation(
      async (url: string, init?: RequestInit) => {
        if (String(url).includes("/exceptions")) {
          await new Promise((resolve) => setTimeout(resolve, 50));
        }
        return impl!(url, init);
      },
    );

    renderPage(<InvoiceDetailPage />);

    await waitFor(() => {
      expect(screen.getByText("AS-2291")).toBeDefined();
    });
    // Invoice loaded, exceptions still in flight: no empty message.
    expect(screen.queryByText("No exceptions on this invoice.")).toBeNull();
    // Once the (empty) exceptions load, the empty state may appear.
    await waitFor(() => {
      expect(screen.getByText("No exceptions on this invoice.")).toBeDefined();
    });
  });

  it("opens the correction form and saves fields", async () => {
    const fetchMock = installFetchMock();
    fetchMock.routes.push({
      match: (url) =>
        url.includes("/invoices/inv-1") && !url.includes("rematch"),
      response: INVOICE,
    });
    fetchMock.routes.push({
      match: (url) => url.includes("/exceptions"),
      response: { items: [], next_cursor: null },
    });

    renderPage(<InvoiceDetailPage />);
    await waitFor(() => {
      expect(screen.getByText("AS-2291")).toBeDefined();
    });

    fireEvent.click(screen.getByRole("button", { name: /Correct fields/i }));
    const totalInput = screen.getByLabelText(/^Total$/i) as HTMLInputElement;
    fireEvent.change(totalInput, { target: { value: "1462500.0000" } });
    fireEvent.click(screen.getByRole("button", { name: /Save corrections/i }));

    await waitFor(() => {
      const patchCall = fetchMock.calls.find(
        (c) =>
          c.url.includes("/invoices/inv-1/fields") &&
          c.init?.method === "PATCH",
      );
      expect(patchCall).toBeDefined();
    });
  });
});

describe("Phase 5 financial policy (FR-07 / FR-08 / FR-30 / FR-33)", () => {
  beforeEach(() => {
    vi.clearAllMocks();
    navMocks.pathname = "/invoices/inv-1";
    navMocks.params = { id: "inv-1" };
  });

  function mockInvoice(
    fetchMock: ReturnType<typeof installFetchMock>,
    invoice: object,
  ) {
    fetchMock.routes.push({
      match: (url) => url.includes("/invoices/inv-1"),
      response: invoice,
    });
    fetchMock.routes.push({
      match: (url) => url.includes("/exceptions"),
      response: { items: [], next_cursor: null },
    });
  }

  it("hides new and retry posting actions during a financial hold", async () => {
    mockInvoice(installFetchMock(), {
      ...INVOICE,
      status: "approved",
      latest_posting: { status: "failed", transient: true, idempotency_key: "retry-1" },
    });
    renderPage(<InvoiceDetailPage />, {
      user: { ...APPROVER_USER, financial_action_hold: true },
    });
    expect(await screen.findByText(/ERP posting is on hold/i)).toBeDefined();
    expect(screen.queryByRole("button", { name: /post draft|retry posting/i })).toBeNull();
    expect(screen.getByRole("button", { name: /re-run match/i })).toBeDefined();
  });

  it("retries a transient failed posting with the stored key (FR-30)", async () => {
    const fetchMock = installFetchMock();
    mockInvoice(fetchMock, {
      ...INVOICE,
      status: "approved",
      latest_posting: {
        status: "failed",
        idempotency_key: "stored-key-123",
        attempts: 1,
        transient: true,
        error: "ERP timeout",
      },
    });
    fetchMock.routes.push({
      match: (url) => url.includes("/post"),
      response: { invoice_id: "inv-1", status: "posted", draft_id: "D-1" },
    });

    renderPage(<InvoiceDetailPage />, {user:APPROVER_USER});

    await waitFor(() => {
      expect(
        screen.getByRole("button", { name: /Retry posting \(same key\)/ }),
      ).toBeDefined();
    });
    fireEvent.click(
      screen.getByRole("button", { name: /Retry posting \(same key\)/ }),
    );

    await waitFor(() => {
      const call = fetchMock.calls.find((c) => c.url.includes("/post"));
      expect(call).toBeDefined();
      const headers = call?.init?.headers as Headers | undefined;
      expect(headers?.get("Idempotency-Key")).toBe("stored-key-123");
    });
  });

  it("offers no same-key retry for a permanent posting failure (FR-31)", async () => {
    const fetchMock = installFetchMock();
    mockInvoice(fetchMock, {
      ...INVOICE,
      status: "approved",
      latest_posting: {
        status: "failed",
        idempotency_key: "stored-key-123",
        attempts: 1,
        transient: false,
        error: "ERP rejected the draft",
      },
    });

    renderPage(<InvoiceDetailPage />, {user:APPROVER_USER});

    await waitFor(() => {
      expect(screen.getByText("AS-2291")).toBeDefined();
    });
    expect(
      screen.queryByRole("button", { name: /Retry posting \(same key\)/ }),
    ).toBeNull();
    // A fresh post (new key) is still the operator's path after fixing
    // the cause — the button stays.
    expect(
      screen.getByRole("button", { name: /Post draft to ERP/ }),
    ).toBeDefined();
  });

  it("shows the repaired-PO signal with verbatim and repaired values (FR-33)", async () => {
    const fetchMock = installFetchMock();
    mockInvoice(fetchMock, {
      ...INVOICE,
      status: "matched",
      po_number: "PO-2026-1849",
      match: {
        outcome: "clear",
        engine_version: "0.5.0",
        rules_version: "2026.11.25",
        findings: [],
        details: { po_number_repaired: true, po_number_raw: "P0-2026-1849" },
      },
    });

    renderPage(<InvoiceDetailPage />);

    await waitFor(() => {
      expect(screen.getByText(/PO number repaired from OCR/)).toBeDefined();
      expect(screen.getByText(/P0-2026-1849/)).toBeDefined();
    });
  });

  it("shows the credit-note banner and link form until linked (FR-07)", async () => {
    const fetchMock = installFetchMock();
    mockInvoice(fetchMock, {
      ...INVOICE,
      document_type: "credit_note",
      original_invoice_id: null,
      total: "-1462500.0000",
    });
    fetchMock.routes.push({
      match: (url) => url.includes("/link-original"),
      response: {
        ...INVOICE,
        document_type: "credit_note",
        original_invoice_id: "orig-1",
      },
    });

    renderPage(<InvoiceDetailPage />);

    await waitFor(() => {
      expect(
        screen.getByText(/Credit note — approved in two steps/),
      ).toBeDefined();
      expect(screen.getByLabelText(/Original invoice ID/)).toBeDefined();
    });
    fireEvent.change(screen.getByLabelText(/Original invoice ID/), {
      target: { value: "orig-1" },
    });
    fireEvent.click(
      screen.getByRole("button", { name: /Link to original invoice/ }),
    );

    await waitFor(() => {
      const call = fetchMock.calls.find((c) =>
        c.url.includes("/link-original"),
      );
      expect(call).toBeDefined();
      expect(call?.init?.method).toBe("POST");
      expect(call?.init?.body).toContain("orig-1");
    });
  });

  it("keeps destructive changes behind a confirmation for this invoice", async () => {
    const http = installFetchMock();
    mockInvoice(http, INVOICE);
    const confirm = vi.spyOn(window, "confirm").mockReturnValue(false);
    try {
      renderPage(<InvoiceDetailPage />, {user:APPROVER_USER});
      fireEvent.click(await screen.findByRole("button", {name:"Void invoice"}));
      fireEvent.click(screen.getByRole("button", {name:"Mark disputed"}));
      expect(confirm).toHaveBeenCalledTimes(2);
      expect(confirm.mock.calls.every(([message]) => message?.includes("AS-2291"))).toBe(true);
      expect(http.calls.some(c=>c.url.endsWith("/void") || c.url.endsWith("/dispute"))).toBe(false);
    } finally { confirm.mockRestore(); }
  });

  it("keeps approver controls out of the clerk workspace", async () => {
    const http = installFetchMock();
    mockInvoice(http, { ...INVOICE, status:"approved" });
    renderPage(<InvoiceDetailPage />);
    await screen.findByText("AS-2291");
    expect(screen.queryByRole("button",{name:/Void invoice|Mark disputed|Post draft to ERP/})).toBeNull();
  });

  it("marks disputed and voided invoices, and offers both actions (FR-08)", async () => {
    const fetchMock = installFetchMock();
    mockInvoice(fetchMock, { ...INVOICE, status: "exception" });

    renderPage(<InvoiceDetailPage />, {user:APPROVER_USER});

    await waitFor(() => {
      expect(
        screen.getByRole("button", { name: /Mark disputed/ }),
      ).toBeDefined();
      expect(
        screen.getByRole("button", { name: /Void invoice/ }),
      ).toBeDefined();
    });
  });
});
