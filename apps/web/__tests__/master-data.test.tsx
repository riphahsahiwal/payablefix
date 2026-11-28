import { fireEvent, screen, waitFor } from "@testing-library/react";
import { beforeEach, describe, expect, it, vi } from "vitest";

import { installFetchMock, navMocks, renderPage } from "./helpers";
import MasterDataPage from "../app/(app)/master-data/page";

describe("Master data page", () => {
  beforeEach(() => {
    vi.clearAllMocks();
    navMocks.pathname = "/master-data";
    navMocks.params = {};
  });

  it("shows vendors by default and switches to purchase orders", async () => {
    const fetchMock = installFetchMock();
    fetchMock.routes.push({
      match: (url) => url.includes("/vendors"),
      response: {
        items: [{ id: "v1", name: "Alpha Steel Ltd", tax_id: "NTN-1", currency: "PKR" }],
        next_cursor: null,
      },
    });
    fetchMock.routes.push({
      match: (url) => url.includes("/purchase-orders"),
      response: {
        items: [
          { id: "po-1", po_number: "PO-100", vendor_name: "Alpha Steel Ltd", currency: "PKR", status: "open", total: "100000.0000" },
        ],
        next_cursor: null,
      },
    });

    renderPage(<MasterDataPage />);

    await waitFor(() => {
      expect(screen.getByText("Alpha Steel Ltd")).toBeDefined();
    });

    fireEvent.click(screen.getByRole("tab", { name: "Purchase orders" }));
    await waitFor(() => {
      expect(screen.getByText("PO-100")).toBeDefined();
      expect(screen.getByText(/100,000.00/)).toBeDefined();
    });
  });

  it("formats goods-receipt and contract dates like the rest of the app", async () => {
    const fetchMock = installFetchMock();
    fetchMock.routes.push({
      match: (url) => url.includes("/vendors"),
      response: { items: [], next_cursor: null },
    });
    fetchMock.routes.push({
      match: (url) => url.includes("/goods-receipts"),
      response: {
        items: [
          { id: "g1", grn_number: "GRN-1", po_number: "PO-100", received_date: "2026-11-02", lines: [] },
        ],
        next_cursor: null,
      },
    });
    fetchMock.routes.push({
      match: (url) => url.includes("/contracts"),
      response: {
        items: [
          { id: "c1", contract_no: "CT-1", vendor_name: "Alpha Steel Ltd", valid_from: "2026-01-01", valid_to: "2026-12-31", prices: [] },
        ],
        next_cursor: null,
      },
    });

    renderPage(<MasterDataPage />);

    fireEvent.click(screen.getByRole("tab", { name: "Goods receipts" }));
    await waitFor(() => {
      expect(screen.getByText("GRN-1")).toBeDefined();
      expect(screen.getByText("Nov 2, 2026")).toBeDefined();
    });

    fireEvent.click(screen.getByRole("tab", { name: "Contracts" }));
    await waitFor(() => {
      expect(screen.getByText("CT-1")).toBeDefined();
      expect(screen.getByText("Jan 1, 2026")).toBeDefined();
      expect(screen.getByText("Dec 31, 2026")).toBeDefined();
    });
  });
});
