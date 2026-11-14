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
});
