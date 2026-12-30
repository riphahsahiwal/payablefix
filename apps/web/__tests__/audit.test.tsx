import { fireEvent, screen, waitFor } from "@testing-library/react";
import { beforeEach, describe, expect, it, vi } from "vitest";

import { installFetchMock, navMocks, renderPage } from "./helpers";
import AuditPage from "../app/(app)/audit/page";

describe("Audit log page", () => {
  beforeEach(() => {
    vi.clearAllMocks();
    navMocks.pathname = "/audit";
    navMocks.params = {};
  });

  it("displays the timestamp supplied by PostgreSQL and allows older events", async () => {
    const http = installFetchMock();
    http.routes.push({match:u=>u.includes("/audit"),response:{items:[{id:1,event_type:"invoice_downloaded",occurred_at:"2026-11-14T10:00:00Z"}], next_cursor:"more"}});
    renderPage(<AuditPage />);
    await screen.findByText(/2026/);
    expect(screen.getByRole("button",{name:"Next"})).toBeDefined();
  });

  it("lists audit events with hashes and verifies the chain", async () => {
    const fetchMock = installFetchMock();
    fetchMock.routes.push({
      match: (url) => url.includes("/audit") && !url.includes("/verify"),
      response: {
        items: [
          {
            id: 1,
            event_type: "invoice.uploaded",
            actor: "clerk@demo.test",
            entity_type: "invoice",
            entity_id: "inv-1",
            hash: "abcdef0123456789",
            created_at: "2026-11-14T10:00:00Z",
          },
        ],
        next_cursor: null,
      },
    });
    fetchMock.routes.push({
      match: (url) => url.includes("/audit/verify"),
      response: { intact: true, first_broken_id: null, checked: 1 },
    });

    renderPage(<AuditPage />);

    await waitFor(() => {
      expect(screen.getByText("invoice.uploaded")).toBeDefined();
      expect(screen.getByText(/hash abcdef012345/)).toBeDefined();
    });

    fireEvent.click(screen.getByRole("button", { name: /Verify chain/i }));
    await waitFor(() => {
      expect(screen.getByText(/Chain intact — 1 events checked/i)).toBeDefined();
    });
  });

  it("reports the first broken link when the chain is broken", async () => {
    const fetchMock = installFetchMock();
    fetchMock.routes.push({
      match: (url) => url.includes("/audit") && !url.includes("/verify"),
      response: { items: [], next_cursor: null },
    });
    fetchMock.routes.push({
      match: (url) => url.includes("/audit/verify"),
      response: { intact: false, first_broken_id: 7, checked: 10 },
    });

    renderPage(<AuditPage />);
    await waitFor(() => {
      expect(screen.getByText(/No audit events yet/i)).toBeDefined();
    });

    fireEvent.click(screen.getByRole("button", { name: /Verify chain/i }));
    await waitFor(() => {
      expect(screen.getByText(/Chain broken at event 7/i)).toBeDefined();
    });
  });
});
