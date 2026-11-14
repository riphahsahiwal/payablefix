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
    fireEvent.click(screen.getByRole("button", { name: /Upload and extract/i }));

    await waitFor(() => {
      expect(screen.getByText(/File is too large/i)).toBeDefined();
    });
    expect(fetchMock.fetchMock).not.toHaveBeenCalledWith(
      expect.stringContaining("/invoices"),
      expect.objectContaining({ method: "POST" }),
    );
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
    fireEvent.click(screen.getByRole("button", { name: /Upload and extract/i }));

    await waitFor(() => {
      expect(screen.getByText(/Unsupported file type/i)).toBeDefined();
    });
  });
});
