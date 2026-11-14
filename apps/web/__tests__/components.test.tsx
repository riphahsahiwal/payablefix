import { fireEvent, render, screen } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";

import { DEMO_USER, navMocks, renderPage } from "./helpers";
import { AuditTimeline } from "../components/AuditTimeline";
import { ConfidenceChip } from "../components/ConfidenceChip";
import { EmptyState } from "../components/EmptyState";
import { EvidencePanel } from "../components/EvidencePanel";
import { LoadingSkeleton } from "../components/LoadingSkeleton";
import { Shell } from "../components/Shell";
import { StatusBadge } from "../components/StatusBadge";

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

  it("renders a busy skeleton", () => {
    render(<LoadingSkeleton lines={2} />);
    expect(screen.getByLabelText("Loading")).toBeDefined();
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
    expect(screen.getByText("AP Invoice Exception Agent")).toBeDefined();
    expect(screen.getByText("clerk@demo.test")).toBeDefined();
    expect(screen.getByText("Role: ap_clerk")).toBeDefined();
    const invoicesLink = screen.getByRole("link", { name: /Invoices/ });
    expect(invoicesLink.getAttribute("aria-current")).toBe("page");
    expect(screen.getByRole("button", { name: /Sign out/i })).toBeDefined();
  });
});
