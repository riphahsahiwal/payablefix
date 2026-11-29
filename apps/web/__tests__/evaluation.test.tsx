import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { beforeEach, describe, expect, it, vi } from "vitest";

import { DEMO_USER, installFetchMock, navMocks, renderPage } from "./helpers";
import DashboardPage from "../app/(app)/page";
import RedeemPage from "../app/evaluation/redeem/page";
import { TrialBanner } from "../components/TrialBanner";
import type { Me } from "../lib/types";

const TRIAL_USER: Me = {
  id: "user-trial",
  email: "eval@acme.example",
  memberships: [
    {
      tenant_id: "trial-tenant",
      role: "ap_clerk",
      approval_limit: null,
      is_trial: true,
      trial_expires_at: "2026-12-13T00:00:00.000Z",
    },
  ],
};

const EXPIRED_TRIAL_USER: Me = {
  ...TRIAL_USER,
  memberships: [
    {
      tenant_id: "trial-tenant",
      role: "ap_clerk",
      approval_limit: null,
      is_trial: true,
      trial_expires_at: "2026-11-01T00:00:00.000Z",
    },
  ],
};

describe("TrialBanner", () => {
  it("shows the evaluation notice and expiry for a trial membership", () => {
    render(<TrialBanner membership={TRIAL_USER.memberships[0]} />);
    expect(screen.getByText(/Evaluation only/)).toBeDefined();
    expect(screen.getByText(/Real financial records/)).toBeDefined();
    expect(screen.getByText(/live ERP connections are NOT supported/)).toBeDefined();
    expect(screen.getByText(/expires on/)).toBeDefined();
  });

  it("renders nothing for a non-trial membership", () => {
    const { container } = render(<TrialBanner membership={DEMO_USER.memberships[0]} />);
    expect(container.innerHTML).toBe("");
  });

  it("renders nothing with no membership", () => {
    const { container } = render(<TrialBanner membership={undefined} />);
    expect(container.innerHTML).toBe("");
  });
});

describe("Redeem page", () => {
  beforeEach(() => {
    vi.clearAllMocks();
    navMocks.pathname = "/evaluation/redeem";
    navMocks.params = {};
  });

  it("renders the evaluation notice and the invite form", () => {
    render(<RedeemPage />);
    expect(screen.getByRole("heading", { name: /Redeem your evaluation invite/ })).toBeDefined();
    expect(screen.getByText(/Real financial records/)).toBeDefined();
    expect(screen.getByLabelText("Invite code")).toBeDefined();
    expect(screen.getByLabelText("Work email")).toBeDefined();
    expect(screen.getByLabelText("Password")).toBeDefined();
  });

  it("shows client-side errors for an empty submit", async () => {
    render(<RedeemPage />);
    fireEvent.click(screen.getByRole("button", { name: "Redeem invite" }));
    expect(await screen.findByText("Enter your invite code.")).toBeDefined();
    expect(screen.getByText("Enter a valid work email.")).toBeDefined();
  });

  it("redeems a valid invite and shows the sign-in state", async () => {
    const fetchMock = installFetchMock();
    fetchMock.routes.push({
      match: (url) => url.includes("/api/evaluation/redeem"),
      response: {
        tenant_id: "trial-tenant",
        email: "eval@acme.example",
        role: "ap_clerk",
        trial_expires_at: "2026-12-13T00:00:00.000Z",
      },
    });
    render(<RedeemPage />);
    fireEvent.change(screen.getByLabelText("Invite code"), {
      target: { value: "eval-0123456789abcdef0123456789abcdef" },
    });
    fireEvent.change(screen.getByLabelText("Your name"), {
      target: { value: "Trial User" },
    });
    fireEvent.change(screen.getByLabelText("Work email"), {
      target: { value: "eval@acme.example" },
    });
    fireEvent.change(screen.getByLabelText("Password"), {
      target: { value: "TrialPass123!x" },
    });
    fireEvent.change(screen.getByLabelText("Confirm password"), {
      target: { value: "TrialPass123!x" },
    });
    fireEvent.click(screen.getByRole("button", { name: "Redeem invite" }));
    await waitFor(() => {
      expect(screen.getByText(/Your evaluation workspace is ready/)).toBeDefined();
    });
    expect(screen.getByRole("link", { name: "Sign in" })).toBeDefined();
  });

  it("shows the server error for an invalid invite", async () => {
    const fetchMock = installFetchMock();
    fetchMock.routes.push({
      match: (url) => url.includes("/api/evaluation/redeem"),
      status: 400,
      response: { error: { code: "VALIDATION_ERROR", message: "Invalid or expired invite code." } },
    });
    render(<RedeemPage />);
    fireEvent.change(screen.getByLabelText("Invite code"), {
      target: { value: "eval-0123456789abcdef0123456789abcdef" },
    });
    fireEvent.change(screen.getByLabelText("Work email"), {
      target: { value: "eval@acme.example" },
    });
    fireEvent.change(screen.getByLabelText("Password"), {
      target: { value: "TrialPass123!x" },
    });
    fireEvent.change(screen.getByLabelText("Confirm password"), {
      target: { value: "TrialPass123!x" },
    });
    fireEvent.click(screen.getByRole("button", { name: "Redeem invite" }));
    expect(await screen.findByText("Invalid or expired invite code.")).toBeDefined();
  });
});

describe("Dashboard expired trial", () => {
  beforeEach(() => {
    vi.clearAllMocks();
    navMocks.pathname = "/";
    navMocks.params = {};
  });

  it("shows the expired state and issues no data queries", async () => {
    const fetchMock = installFetchMock();
    renderPage(<DashboardPage />, { user: EXPIRED_TRIAL_USER });
    await waitFor(() => {
      expect(screen.getByText(/This evaluation has expired/)).toBeDefined();
    });
    expect(screen.queryByText("Total invoices")).toBeNull();
    expect(fetchMock.calls.filter((c) => c.url.includes("/metrics"))).toHaveLength(0);
    expect(fetchMock.calls.filter((c) => c.url.includes("/exceptions"))).toHaveLength(0);
  });

  it("shows the trial banner state for a live trial (queries still run)", async () => {
    const fetchMock = installFetchMock();
    fetchMock.routes.push({
      match: (url) => url.includes("/metrics/summary"),
      response: {
        total_invoices: 3,
        open_exceptions: 2,
        exception_rate: 0.6667,
        counts_by_status: { matched: 1, exception: 2 },
        open_by_reason: { PRICE_ABOVE_CONTRACT: 1 },
        flagged_savings: "2000.0000",
      },
    });
    fetchMock.routes.push({
      match: (url) => url.includes("/exceptions?"),
      response: { items: [], next_cursor: null },
    });
    renderPage(<DashboardPage />, { user: TRIAL_USER });
    await waitFor(() => {
      expect(screen.getByText("Total invoices")).toBeDefined();
    });
    expect(fetchMock.calls.filter((c) => c.url.includes("/metrics"))).toHaveLength(1);
  });
});
