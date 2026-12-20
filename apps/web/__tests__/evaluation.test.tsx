import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { beforeEach, describe, expect, it, vi } from "vitest";

import { DEMO_USER, installFetchMock, navMocks, renderPage } from "./helpers";
import DashboardPage from "../app/(app)/page";
import FeedbackPage from "../app/(app)/feedback/page";
import AdminFeedbackPage from "../app/(app)/admin/feedback/page";
import RedeemPage from "../app/evaluation/redeem/page";
import RegisterPage from "../app/register/page";
import { TrialBanner } from "../components/TrialBanner";
import type { Me } from "../lib/types";

// Keep both sides of the expiry boundary valid whenever CI runs.
const tomorrow = new Date(Date.now() + 86_400_000).toISOString();
const yesterday = new Date(Date.now() - 86_400_000).toISOString();
const TRIAL_USER: Me = {
  id: "user-trial",
  email: "eval@acme.example",
  memberships: [
    {
      tenant_id: "trial-tenant",
      role: "ap_clerk",
      approval_limit: null,
      is_trial: true,
      trial_expires_at: tomorrow,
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
      trial_expires_at: yesterday,
    },
  ],
};

describe("TrialBanner", () => {
  it("shows the evaluation notice and expiry for a trial membership", () => {
    render(<TrialBanner membership={TRIAL_USER.memberships[0]} />);
    expect(screen.getByText(/Evaluation only/)).toBeDefined();
    expect(screen.getByText(/Real financial records/)).toBeDefined();
    expect(
      screen.getByText(/live ERP connections are NOT supported/),
    ).toBeDefined();
    expect(screen.getByText(/expires on/)).toBeDefined();
  });

  it("states the 30-day post-expiry retention (Task 14)", () => {
    render(<TrialBanner membership={TRIAL_USER.memberships[0]} />);
    expect(
      screen.getByText(/30 days after expiry, then becomes eligible/),
    ).toBeDefined();
  });

  it("renders nothing for a non-trial membership", () => {
    const { container } = render(
      <TrialBanner membership={DEMO_USER.memberships[0]} />,
    );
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

  it("requires a real invitation at the registration entry point", () => {
    render(<RegisterPage />);
    expect(screen.getByLabelText("Invite code")).toBeDefined();
    expect(screen.getByRole("button", { name: "Redeem invite" })).toBeDefined();
  });

  it("renders the evaluation notice and the invite form", () => {
    render(<RedeemPage />);
    expect(
      screen.getByRole("heading", { name: /Redeem your evaluation invite/ }),
    ).toBeDefined();
    expect(screen.getByText(/Real financial records/)).toBeDefined();
    expect(
      screen.getByText(/two seats — an AP Clerk and an Approver/),
    ).toBeDefined();
    expect(screen.getByText(/14 days from redemption/)).toBeDefined();
    expect(screen.getByText(/kept for 30 days after expiry/)).toBeDefined();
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

  it("does not claim success when a proxy returns an empty or non-JSON response", async () => {
    const fetchMock = installFetchMock();
    fetchMock.routes.push({
      match: (url) => url.includes("/api/evaluation/redeem"),
      response: {},
    });
    render(<RedeemPage />);
    for (const [label, value] of [
      ["Invite code", "eval-0123456789abcdef0123456789abcdef"],
      ["Work email", "eval@acme.example"],
      ["Password", "TrialPass123!x"],
      ["Confirm password", "TrialPass123!x"],
    ]) {
      fireEvent.change(screen.getByLabelText(label), { target: { value } });
    }
    fireEvent.click(screen.getByRole("button", { name: "Redeem invite" }));
    expect(
      await screen.findByText(/could not confirm your evaluation/i),
    ).toBeDefined();
    expect(screen.queryByText(/workspace is ready/)).toBeNull();
  });

  it("redeems a valid invite and shows the sign-in state", async () => {
    const fetchMock = installFetchMock();
    fetchMock.routes.push({
      match: (url) => url.includes("/api/evaluation/redeem"),
      response: {
        tenant_id: "trial-tenant",
        email: "eval@acme.example",
        role: "ap_clerk",
        trial_expires_at: tomorrow,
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
      expect(
        screen.getByText(/Your evaluation workspace is ready/),
      ).toBeDefined();
    });
    expect(screen.getByRole("link", { name: "Sign in" })).toBeDefined();
  });

  it("shows the server error for an invalid invite", async () => {
    const fetchMock = installFetchMock();
    fetchMock.routes.push({
      match: (url) => url.includes("/api/evaluation/redeem"),
      status: 400,
      response: {
        error: {
          code: "VALIDATION_ERROR",
          message: "Invalid or expired invite code.",
        },
      },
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
    expect(
      await screen.findByText("Invalid or expired invite code."),
    ).toBeDefined();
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
    expect(screen.queryByRole("link", { name: "Open practice invoices" })).toBeNull();
    expect(
      fetchMock.calls.filter((c) => c.url.includes("/metrics")),
    ).toHaveLength(0);
    expect(
      fetchMock.calls.filter((c) => c.url.includes("/exceptions")),
    ).toHaveLength(0);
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
    expect(screen.getByRole("link", { name: "Open practice invoices" }).getAttribute("href")).toBe("/invoices");
    expect(screen.getByText(/Show Total on page 1/)).toBeDefined();
    expect(screen.queryByText(/upload an invoice|upload new invoices/i)).toBeNull();
    expect(
      fetchMock.calls.filter((c) => c.url.includes("/metrics")),
    ).toHaveLength(1);
  });
});

describe("Participant feedback", () => {
  it.each([DEMO_USER, EXPIRED_TRIAL_USER, { ...TRIAL_USER, memberships: [...TRIAL_USER.memberships, ...DEMO_USER.memberships] }])(
    "does not load or accept feedback without one active trial", (user) => {
      const mock = installFetchMock();
      renderPage(<FeedbackPage />, { user });
      expect(screen.queryByRole("button", { name: "Submit feedback" })).toBeNull();
      expect(mock.calls).toHaveLength(0);
    },
  );

  it("keeps drafts on failure, blocks repeated submits and uses API limits", async () => {
    const mock = installFetchMock();
    mock.routes.push({
      match: (_, init) => init?.method === "POST",
      status: 503,
      response: { error: { code: "UNAVAILABLE", message: "Try later" } },
    });
    renderPage(<FeedbackPage />, { user: TRIAL_USER });
    await screen.findByText("Nothing submitted yet.");
    const notes = screen.getByLabelText("What was easy or hard to use?") as HTMLTextAreaElement;
    fireEvent.change(notes, { target: { value: "Practice feedback" } });
    fireEvent.submit(notes.form!);
    fireEvent.submit(notes.form!);
    await screen.findByRole("alert");
    expect(mock.calls.filter((c) => c.init?.method === "POST")).toHaveLength(1);
    expect(notes.value).toBe("Practice feedback");
    expect(notes.maxLength).toBe(2000);
    expect(screen.getByLabelText("Current ERP").getAttribute("maxlength")).toBe("200");
    expect(screen.getByText(/leave out names/i)).toBeDefined();
  });

  it("allows a manual retry after the history request fails", async () => {
    const mock = installFetchMock();
    mock.routes.push({ match: () => true, status: 503, response: {} });
    renderPage(<FeedbackPage />, { user: TRIAL_USER });
    const retry = await screen.findByRole("button", { name: "Retry loading feedback" });
    mock.routes.length = 0;
    fireEvent.click(retry);
    await screen.findByText("Nothing submitted yet.");
  });
});

describe("Feedback dashboard (admin, Task 14)", () => {
  const ADMIN_USER: Me = {
    id: "user-admin",
    email: "admin@demo.test",
    memberships: [
      {
        tenant_id: "11111111-1111-4111-8111-111111111111",
        role: "admin",
        approval_limit: "10000000.0000",
      },
    ],
  };

  const FEEDBACK_ALL = {
    items: [
      {
        id: "fb-1",
        tenant_id: "trial-a",
        tenant_name: "Dash A",
        trial_expires_at: tomorrow,
        trial_retention_until: "2027-01-12T00:00:00.000Z",
        usability_rating: 4,
        usability_notes: "The exception list was clear.",
        exception_workflow_notes: null,
        approx_invoice_volume: "200 per month",
        current_erp: "Tally",
        decision_role: "Finance manager",
        procurement_process: null,
        willingness_to_pay: "Yes, if priced per invoice.",
        created_at: "2026-11-29T10:00:00.000Z",
      },
      {
        id: "fb-2",
        tenant_id: "trial-b",
        tenant_name: "Dash B",
        trial_expires_at: tomorrow,
        trial_retention_until: "2027-01-12T00:00:00.000Z",
        usability_rating: null,
        usability_notes: null,
        exception_workflow_notes: "Approvals were easy to follow.",
        approx_invoice_volume: null,
        current_erp: "SAP",
        decision_role: null,
        procurement_process: null,
        willingness_to_pay: null,
        created_at: "2026-11-29T11:00:00.000Z",
      },
    ],
  };

  it("lists feedback across trials with tenant, expiry, and retention", async () => {
    const fetchMock = installFetchMock();
    fetchMock.routes.push({
      match: (url) => url.includes("/evaluation/feedback/all"),
      response: FEEDBACK_ALL,
    });
    renderPage(<AdminFeedbackPage />, { user: ADMIN_USER });
    await waitFor(() => {
      expect(screen.getByText("Dash A")).toBeDefined();
    });
    expect(screen.getByText("Dash B")).toBeDefined();
    expect(screen.getByText(/ERP: Tally/)).toBeDefined();
    expect(screen.getByText(/usability: 4\/5/)).toBeDefined();
    // Both rows carry a retention date.
    expect(screen.getAllByText(/eligible for cleanup/)).toHaveLength(2);
    expect(screen.getByText(/Cleanup is due 30 days after/)).toBeDefined();
  });

  it("shows the empty state when no feedback exists", async () => {
    installFetchMock();
    renderPage(<AdminFeedbackPage />, { user: ADMIN_USER });
    await waitFor(() => {
      expect(screen.getByText("No feedback submitted yet.")).toBeDefined();
    });
  });

  it("previews only due trials and requires confirmation before cleanup", async () => {
    const http = installFetchMock();
    const due = {
      id: "a",
      name: "Due company",
      trial_retention_until: yesterday,
      retention_due: true,
    };
    const trials = {
      items: [
        due,
        { ...due, id: "b", name: "Active company", retention_due: false },
      ],
    };
    http.routes.push(
      { match: (u) => u.endsWith("/evaluation/trials"), response: trials },
      {
        match: (u) => u.endsWith("/evaluation/trials/a"),
        response: { tenant_id: "a", deleted_counts: { memberships: 2 } },
      },
    );
    renderPage(<AdminFeedbackPage />, { user: ADMIN_USER });
    fireEvent.click(
      await screen.findByRole("button", {
        name: "Review cleanup for Due company",
      }),
    );
    expect(screen.queryByText(/Active company/)).toBeNull();
    const confirm = screen.getByRole("button", {
      name: "Delete trial records",
    }) as HTMLButtonElement;
    expect(confirm.disabled).toBe(true);
    expect(http.calls.some((c) => c.init?.method === "DELETE")).toBe(false);
    fireEvent.change(screen.getByLabelText(/Type the trial ID/), {
      target: { value: "a" },
    });
    trials.items = [];
    expect(confirm.disabled).toBe(true);
    fireEvent.click(screen.getByLabelText(/recorded the cleanup inventory/i));
    fireEvent.click(confirm);
    expect(await screen.findByText(/Removed trial records/)).toBeDefined();
    expect(screen.getByText(/backup expiry/i)).toBeDefined();
    expect(
      http.calls.filter((c) => c.init?.method === "DELETE").map((c) => c.url),
    ).toEqual(["/api/bff/evaluation/trials/a"]);
  });

  it("reconciles a lost response by reading the receipt without repeating deletion", async () => {
    const http = installFetchMock();
    http.routes.push(
      { match: (url) => url.endsWith("/evaluation/trials"),
        response: { items: [{ id: "lost", name: "Lost", retention_due: true, trial_retention_until: yesterday }] } },
      { match: (url) => url.endsWith("/evaluation/trials/lost"), status: 503,
        response: {error: {code: "UNAVAILABLE",message: "Connection lost"}} },
      { match: (url) => url.endsWith("/evaluation/trials/lost/receipt"),
        response: {tenant_id: "lost", deleted_counts: {memberships: 1, extraction_runs: 5}} },
    );
    renderPage(<AdminFeedbackPage />, { user: ADMIN_USER });
    fireEvent.click(await screen.findByRole("button", { name: "Review cleanup for Lost" }));
    fireEvent.change(screen.getByLabelText(/Type the trial ID/), {target: {value:"lost"}});
    fireEvent.click(screen.getByLabelText(/recorded the cleanup inventory/i));
    fireEvent.click(screen.getByRole("button", {name: "Delete trial records"}));
    fireEvent.click(await screen.findByRole("button", {name:"Check deletion receipt"}));
    expect(await screen.findByText(/5 source records/)).toBeDefined();
    expect(http.calls.filter((c) => c.init?.method === "DELETE")).toHaveLength(1);
  });

  it("keeps the cleanup request visible on rejection", async () => {
    const http = installFetchMock();
    http.routes.push(
      {
        match: (u) => u.endsWith("/evaluation/trials"),
        response: {
          items: [
            {
              id: "c",
              name: "Review",
              trial_retention_until: yesterday,
              retention_due: true,
            },
          ],
        },
      },
      {
        match: (u) => u.endsWith("/evaluation/trials/c"),
        status: 409,
        response: { error: { message: "Retention pending" } },
      },
    );
    renderPage(<AdminFeedbackPage />, { user: ADMIN_USER });
    fireEvent.click(
      await screen.findByRole("button", { name: "Review cleanup for Review" }),
    );
    fireEvent.change(screen.getByLabelText(/Type the trial ID/), {
      target: { value: "c" },
    });
    fireEvent.click(screen.getByLabelText(/recorded the cleanup inventory/i));
    fireEvent.click(
      screen.getByRole("button", { name: "Delete trial records" }),
    );
    expect(await screen.findByText(/Retention pending/)).toBeDefined();
    fireEvent.click(screen.getByRole("button", { name: "Cancel cleanup" }));
    expect(screen.queryByLabelText(/Type the trial ID/)).toBeNull();
  });

  it("shows the load failure when the API refuses (non-admin)", async () => {
    const fetchMock = installFetchMock();
    fetchMock.routes.push({
      match: (url) => url.includes("/evaluation/feedback/all"),
      status: 403,
      response: {
        error: {
          code: "FORBIDDEN",
          message: "Role ap_clerk cannot perform this action.",
        },
      },
    });
    renderPage(<AdminFeedbackPage />, { user: ADMIN_USER });
    await waitFor(() => {
      expect(screen.getByText("Feedback could not be loaded.")).toBeDefined();
    });
  });
});
