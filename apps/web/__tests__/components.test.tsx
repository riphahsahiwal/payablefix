import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";

import { DEMO_USER, navMocks, renderPage } from "./helpers";
import { AuditTimeline } from "../components/AuditTimeline";
import { ConfidenceChip } from "../components/ConfidenceChip";
import { EmptyState } from "../components/EmptyState";
import { EvidencePanel } from "../components/EvidencePanel";
import { LoadingSkeleton } from "../components/LoadingSkeleton";
import { Shell } from "../components/Shell";
import { StatusBadge } from "../components/StatusBadge";
import { Tabs } from "../components/Tabs";
import { AuthContext, type AuthContextValue } from "../lib/auth";
import type { Me } from "../lib/types";

describe("StatusBadge", () => {
  it("pairs an icon with text for every status", () => {
    render(<StatusBadge status="exception" />);
    expect(screen.getByText("Exception")).toBeDefined();
    render(<StatusBadge status="matched" />);
    expect(screen.getByText("Matched")).toBeDefined();
    render(<StatusBadge status="approved" />);
    expect(screen.getByText("Approved")).toBeDefined();
  });
});

describe("ConfidenceChip", () => {
  it("classifies high, medium and low confidence", () => {
    render(
      <>
        <ConfidenceChip value={0.97} />
        <ConfidenceChip value={0.8} />
        <ConfidenceChip value={0.4} />
        <ConfidenceChip value={null} />
      </>,
    );
    expect(screen.getByText("97% high")).toBeDefined();
    expect(screen.getByText("80% medium")).toBeDefined();
    expect(screen.getByText("40% low")).toBeDefined();
    expect(screen.getByText("no score")).toBeDefined();
  });
});

describe("EvidencePanel", () => {
  it("renders contract evidence on the contract tab", () => {
    render(
      <EvidencePanel
        evidence={{
          invoice_unit_price: "12500.0000",
          contract_price: "11000.0000",
          contract_ref: "C-2026-04 cl.5.2",
          valid_from: "2026-01-01",
        }}
        currency="PKR"
      />,
    );
    // Contract tab exists because contract evidence is present.
    fireEvent.click(screen.getByRole("tab", { name: "Contract" }));
    expect(screen.getByText(/Contract price/i)).toBeDefined();
    expect(screen.getByText(/11,000.00/)).toBeDefined();
    expect(screen.getByText("C-2026-04 cl.5.2")).toBeDefined();
  });
});

describe("AuditTimeline", () => {
  it("renders events with actor, time and hash chip", () => {
    render(
      <AuditTimeline
        events={[
          {
            id: 3,
            event_type: "exception.approved",
            actor: "approver@demo.test",
            entity_type: "exception",
            entity_id: "exc-1",
            hash: "deadbeef0123",
            created_at: "2026-11-14T11:00:00Z",
          },
        ]}
      />,
    );
    expect(screen.getByText("exception.approved")).toBeDefined();
    expect(screen.getByText(/approver@demo.test/)).toBeDefined();
    expect(screen.getByText(/hash deadbeef0123/)).toBeDefined();
    // The timestamp names its timezone instead of relying on the
    // viewer's locale default. The zone itself is the runtime's
    // (GMT+5 on the dev VM, UTC on CI) — either is explicit.
    expect(screen.getByText(/Nov 14, 2026, \d{1,2}:\d{2} [AP]M (GMT[+-]\d+|[A-Z]{3,5})/)).toBeDefined();
  });

  it("renders an empty message when there are no events", () => {
    render(<AuditTimeline events={[]} />);
    expect(screen.getByText(/No audit events yet/i)).toBeDefined();
  });
});

describe("EmptyState and LoadingSkeleton", () => {
  it("renders a message and action", () => {
    render(
      <EmptyState message="Nothing here yet." action={<button type="button">Do it</button>} />,
    );
    expect(screen.getByText("Nothing here yet.")).toBeDefined();
    expect(screen.getByRole("button", { name: "Do it" })).toBeDefined();
  });

  it("renders a busy skeleton with a valid loading role", () => {
    render(<LoadingSkeleton lines={2} />);
    // role="status" is what makes aria-label legal here: axe flags
    // aria-prohibited-attr on a bare div (invoices page, a11y E2E).
    const skeleton = screen.getByRole("status");
    expect(skeleton.getAttribute("aria-label")).toBe("Loading");
    expect(skeleton.getAttribute("aria-busy")).toBe("true");
  });
});

describe("Shell", () => {
  it("renders navigation with the active page marked", () => {
    vi.clearAllMocks();
    navMocks.pathname = "/invoices";
    renderPage(
      <Shell>
        <p>content</p>
      </Shell>,
      { user: DEMO_USER },
    );
    expect(screen.getByLabelText("PayableFix")).toBeDefined();
    expect(screen.getByText("Invoice exception management")).toBeDefined();
    expect(screen.queryByText("Restricted demo")).toBeNull();
    expect(screen.getByRole("button", { name: "Menu" })).toBeDefined();
    expect(screen.getByRole("button", { name: /Collapse sidebar/i })).toBeDefined();
    expect(screen.getByText("clerk@demo.test")).toBeDefined();
    expect(screen.getByText("Role: AP Clerk")).toBeDefined();
    const invoicesLink = screen.getByRole("link", { name: /Invoices/ });
    expect(invoicesLink.getAttribute("aria-current")).toBe("page");
    expect(screen.getByRole("button", { name: /Sign out/i })).toBeDefined();
  });

  it("collapses and expands the sidebar", () => {
    vi.clearAllMocks();
    navMocks.pathname = "/";
    renderPage(
      <Shell>
        <p>content</p>
      </Shell>,
      { user: DEMO_USER },
    );
    const shell = document.querySelector(".shell");
    expect(shell?.classList.contains("shell-collapsed")).toBe(false);
    fireEvent.click(screen.getByRole("button", { name: /Collapse sidebar/i }));
    expect(shell?.classList.contains("shell-collapsed")).toBe(true);
    expect(screen.getByRole("button", { name: /Expand sidebar/i })).toBeDefined();
    fireEvent.click(screen.getByRole("button", { name: /Expand sidebar/i }));
    expect(shell?.classList.contains("shell-collapsed")).toBe(false);
  });

  it("redirects an ended session to login with ?session=ended", async () => {
    vi.clearAllMocks();
    navMocks.pathname = "/invoices";
    // renderPage defaults an omitted user to DEMO_USER, so an
    // explicitly-unauthenticated Shell needs its own provider.
    const authValue: AuthContextValue = {
      user: undefined,
      mfaRequired: false,
      sessionEnded: true,
      login: vi.fn(),
      logout: vi.fn(),
      refresh: vi.fn(),
    };
    render(
      <AuthContext.Provider value={authValue}>
        <Shell>
          <p>content</p>
        </Shell>
      </AuthContext.Provider>,
    );
    await waitFor(() =>
      expect(navMocks.replace).toHaveBeenCalledWith("/login?session=ended"),
    );
  });

  it("redirects a fresh visit with no session to the bare login page", async () => {
    vi.clearAllMocks();
    navMocks.pathname = "/invoices";
    const authValue: AuthContextValue = {
      user: undefined,
      mfaRequired: false,
      sessionEnded: false,
      login: vi.fn(),
      logout: vi.fn(),
      refresh: vi.fn(),
    };
    render(
      <AuthContext.Provider value={authValue}>
        <Shell>
          <p>content</p>
        </Shell>
      </AuthContext.Provider>,
    );
    await waitFor(() => expect(navMocks.replace).toHaveBeenCalledWith("/login"));
  });
});

describe("Shell role display", () => {
  const PILOT_TENANT = "11111111-1111-4111-8111-111111111111";
  const OTHER_TENANT = "22222222-2222-4222-8222-222222222222";
  const APPROVER: Me = {
    id: "user-approver",
    email: "approver@demo.test",
    memberships: [
      {
        tenant_id: PILOT_TENANT,
        role: "approver",
        approval_limit: "500000.0000",
      },
    ],
  };

  function renderShell(user: Me) {
    vi.clearAllMocks();
    navMocks.pathname = "/";
    renderPage(
      <Shell>
        <p>content</p>
      </Shell>,
      { user },
    );
  }

  it("shows AP Clerk for the clerk's membership and no approval limit", () => {
    renderShell(DEMO_USER);
    expect(screen.getByText("Role: AP Clerk")).toBeDefined();
    expect(screen.queryByText(/Approval limit:/)).toBeNull();
  });

  it("shows Approver and the approval limit for the approver's membership", () => {
    renderShell(APPROVER);
    expect(screen.getByText("Role: Approver")).toBeDefined();
    expect(screen.getByText(/Approval limit:/)).toBeDefined();
    expect(screen.getByText("PKR 500,000.00")).toBeDefined();
  });

  it("shows no role when the user has no memberships", () => {
    renderShell({ id: "user-none", email: "none@demo.test", memberships: [] });
    expect(screen.queryByText(/Role:/)).toBeNull();
  });

  it("shows no role when the user has several memberships (never another tenant's role)", () => {
    renderShell({
      id: "user-multi",
      email: "multi@demo.test",
      memberships: [
        {
          tenant_id: PILOT_TENANT,
          role: "approver",
          approval_limit: "500000.0000",
        },
        { tenant_id: OTHER_TENANT, role: "viewer", approval_limit: null },
      ],
    });
    expect(screen.queryByText(/Role:/)).toBeNull();
  });
});

describe("Tabs", () => {
  const TABS = [
    { id: "a", label: "First" },
    { id: "b", label: "Second" },
    { id: "c", label: "Third" },
  ];

  it("moves between tabs with arrow keys and labels the panel", () => {
    render(
      <Tabs tabs={TABS} label="Example">
        {(activeId) => <p>Panel {activeId}</p>}
      </Tabs>,
    );
    const first = screen.getByRole("tab", { name: "First" });
    const second = screen.getByRole("tab", { name: "Second" });
    const third = screen.getByRole("tab", { name: "Third" });
    expect(screen.getByRole("tabpanel").getAttribute("aria-labelledby")).toBe("tab-a");
    expect(screen.getByText("Panel a")).toBeDefined();
    expect(first.getAttribute("aria-selected")).toBe("true");

    first.focus();
    fireEvent.keyDown(first, { key: "ArrowRight" });
    expect(document.activeElement).toBe(second);
    expect(second.getAttribute("aria-selected")).toBe("true");
    expect(screen.getByText("Panel b")).toBeDefined();
    expect(screen.getByRole("tabpanel").getAttribute("aria-labelledby")).toBe("tab-b");

    fireEvent.keyDown(second, { key: "End" });
    expect(document.activeElement).toBe(third);
    fireEvent.keyDown(third, { key: "Home" });
    expect(document.activeElement).toBe(first);
  });
});
