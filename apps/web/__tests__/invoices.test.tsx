import { fireEvent, screen, waitFor } from "@testing-library/react";
import { beforeEach, describe, expect, it, vi } from "vitest";

import { installFetchMock, navMocks, renderPage } from "./helpers";
import InvoicesPage from "../app/(app)/invoices/page";

const INVOICES = {
  items: [
    {
      id: "inv-1",
      status: "exception",
      vendor: { id: "v1", name: "Alpha Steel Ltd" },
      invoice_number: "AS-2291",
      invoice_date: "2026-11-02",
      currency: "PKR",
      total: "1462500.0000",
      match: { outcome: "exception" },
    },
    {
      id: "inv-2",
      status: "matched",
      vendor: { id: "v2", name: "Beta Cement" },
      invoice_number: "BC-100",
      invoice_date: "2026-11-03",
      currency: "PKR",
      total: "50000.0000",
      match: { outcome: "clear" },
    },
  ],
  next_cursor: null,
};

describe("Invoices list page", () => {
  beforeEach(() => {
    vi.clearAllMocks();
    navMocks.pathname = "/invoices";
    navMocks.params = {};
  });

  it("renders invoices with status badges and totals", async () => {
    const fetchMock = installFetchMock();
    fetchMock.routes.push({
      match: (url) => url.includes("/invoices"),
      response: INVOICES,
    });

    renderPage(<InvoicesPage />);

    await waitFor(() => {
      expect(screen.getByText("AS-2291")).toBeDefined();
      expect(screen.getByText("Alpha Steel Ltd")).toBeDefined();
      expect(screen.getByText(/1,462,500.00/)).toBeDefined();
      expect(screen.getAllByText("Exception").length).toBeGreaterThan(0);
      expect(screen.getAllByText("Matched").length).toBeGreaterThan(0);
    });
  });

  // 15s, not the 5s default: building an 11 MB File in jsdom under a
  // full parallel run can take most of the default budget before the
  // assertions even run. The assertions are unchanged; the file must
  // stay above the 10 MB limit to trigger the error.
  it("rejects an oversize file before uploading", async () => {
    const fetchMock = installFetchMock();
    fetchMock.routes.push({
      match: (url) => url.includes("/invoices"),
      response: { items: [], next_cursor: null },
    });

    renderPage(<InvoicesPage />);
    await waitFor(() => {
      expect(screen.getByText(/No invoices match/i)).toBeDefined();
    });

    const big = new File(["x".repeat(11 * 1024 * 1024)], "big.pdf", {
      type: "application/pdf",
    });
    const input = screen.getByLabelText(/Invoice file/i) as HTMLInputElement;
    fireEvent.change(input, { target: { files: [big] } });
    fireEvent.click(screen.getByRole("button", { name: /Upload invoice/i }));

    await waitFor(() => {
      expect(screen.getByText(/File is too large/i)).toBeDefined();
    });
    expect(fetchMock.fetchMock).not.toHaveBeenCalledWith(
      expect.stringContaining("/invoices"),
      expect.objectContaining({ method: "POST" }),
    );
  }, 15000);

  it("shows the vendor name from the vendors list when the list row has only vendor_id", async () => {
    const fetchMock = installFetchMock();
    fetchMock.routes.push({
      match: (url) => url.includes("/invoices"),
      response: {
        items: [
          {
            id: "inv-3",
            status: "matched",
            vendor: null,
            vendor_id: "v1",
            invoice_number: "AS-3000",
            invoice_date: "2026-11-04",
            currency: "PKR",
            total: "1000.0000",
          },
        ],
        next_cursor: null,
      },
    });
    fetchMock.routes.push({
      match: (url) => url.includes("/vendors"),
      response: { items: [{ id: "v1", name: "Alpha Steel Ltd" }], next_cursor: null },
    });

    renderPage(<InvoicesPage />);

    await waitFor(() => {
      expect(screen.getByText("AS-3000")).toBeDefined();
      expect(screen.getByText("Alpha Steel Ltd")).toBeDefined();
    });
  });

  it("shows the chosen file name and size before uploading", async () => {
    const fetchMock = installFetchMock();
    fetchMock.routes.push({
      match: (url) => url.includes("/invoices"),
      response: { items: [], next_cursor: null },
    });

    renderPage(<InvoicesPage />);
    await waitFor(() => {
      expect(screen.getByText(/No invoices match/i)).toBeDefined();
    });

    const file = new File(["%PDF-1.4"], "clean-1.pdf", { type: "application/pdf" });
    const input = screen.getByLabelText(/Invoice file/i) as HTMLInputElement;
    fireEvent.change(input, { target: { files: [file] } });

    await waitFor(() => {
      expect(screen.getByText(/clean-1\.pdf/)).toBeDefined();
      expect(screen.getByText(/8 B/)).toBeDefined();
    });
    expect(
      (screen.getByRole("button", { name: /Upload invoice/i }) as HTMLButtonElement).disabled,
    ).toBe(false);
  });

  it("rejects an unsupported file type before uploading", async () => {
    const fetchMock = installFetchMock();
    fetchMock.routes.push({
      match: (url) => url.includes("/invoices"),
      response: { items: [], next_cursor: null },
    });

    renderPage(<InvoicesPage />);
    await waitFor(() => {
      expect(screen.getByText(/No invoices match/i)).toBeDefined();
    });

    const exe = new File(["MZ"], "evil.exe", { type: "application/octet-stream" });
    const input = screen.getByLabelText(/Invoice file/i) as HTMLInputElement;
    fireEvent.change(input, { target: { files: [exe] } });
    fireEvent.click(screen.getByRole("button", { name: /Upload invoice/i }));

    await waitFor(() => {
      expect(screen.getByText(/Unsupported file type/i)).toBeDefined();
    });
  });

  it("explains which file types are read automatically and which go to manual entry", async () => {
    const fetchMock = installFetchMock();
    fetchMock.routes.push({
      match: (url) => url.includes("/invoices"),
      response: { items: [], next_cursor: null },
    });

    renderPage(<InvoicesPage />);
    await waitFor(() => {
      expect(screen.getByText(/No invoices match/i)).toBeDefined();
    });

    expect(
      screen.getByText(/Text-layer PDFs and TXT files are read automatically/),
    ).toBeDefined();
    expect(
      screen.getByText(/scanned PDFs, PNG, and JPG images have no text to read/),
    ).toBeDefined();
    expect(screen.getByText(/saved for manual entry/)).toBeDefined();
  });

  it("shows a hint when submitting with no file chosen", async () => {
    const fetchMock = installFetchMock();
    fetchMock.routes.push({
      match: (url) => url.includes("/invoices"),
      response: { items: [], next_cursor: null },
    });

    renderPage(<InvoicesPage />);
    await waitFor(() => {
      expect(screen.getByText(/No invoices match/i)).toBeDefined();
    });

    fireEvent.click(screen.getByRole("button", { name: /Upload invoice/i }));

    await waitFor(() => {
      expect(screen.getByText("Choose a file first.")).toBeDefined();
    });
  });

  it("says 'Not identified' when no vendor was resolved, not a bare dash", async () => {
    const fetchMock = installFetchMock();
    fetchMock.routes.push({
      match: (url) => url.includes("/invoices"),
      response: {
        items: [
          {
            id: "inv-4",
            status: "exception",
            vendor: null,
            vendor_id: null,
            invoice_number: "UNK-1",
            invoice_date: "2026-11-05",
            currency: "PKR",
            total: "5000.0000",
          },
        ],
        next_cursor: null,
      },
    });
    fetchMock.routes.push({
      match: (url) => url.includes("/vendors"),
      response: { items: [], next_cursor: null },
    });

    renderPage(<InvoicesPage />);

    await waitFor(() => {
      expect(screen.getByText("UNK-1")).toBeDefined();
      expect(screen.getByText("Not identified")).toBeDefined();
      // The date column is a formatted date, not a raw ISO string.
      expect(screen.getByText("Nov 5, 2026")).toBeDefined();
    });
  });

  it("hides the date filters under 'More filters' until opened", async () => {
    const fetchMock = installFetchMock();
    fetchMock.routes.push({
      match: (url) => url.includes("/invoices"),
      response: { items: [], next_cursor: null },
    });

    renderPage(<InvoicesPage />);
    await waitFor(() => {
      expect(screen.getByText(/No invoices match/i)).toBeDefined();
    });

    expect(screen.queryByLabelText(/From date/i)).toBeNull();
    expect(screen.queryByLabelText(/To date/i)).toBeNull();
    fireEvent.click(screen.getByRole("button", { name: /More filters/i }));
    expect(screen.getByLabelText(/From date/i)).toBeDefined();
    expect(screen.getByLabelText(/To date/i)).toBeDefined();
    // Setting a date filter shows the count on the toggle.
    fireEvent.change(screen.getByLabelText(/From date/i), {
      target: { value: "2026-11-01" },
    });
    expect(screen.getByRole("button", { name: /More filters \(1\)/i })).toBeDefined();
  });
});
