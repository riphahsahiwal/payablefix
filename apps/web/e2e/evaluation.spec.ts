import { expect, test } from "@playwright/test";

import { login, logout, openFirstExceptionFromList } from "./helpers";

const API = "http://localhost:8000/api/v1";

/**
 * Task 7 — evaluation experience, end to end through the real UI:
 * admin issues an invite (API) -> prospect redeems it (UI) -> signs
 * in as the trial user (UI) -> sees the trial banner + seeded data ->
 * submits feedback (UI) -> sees it listed.
 *
 * Runs in the `chromium` project (after auth.setup's 3 logins). Login
 * budget: setup 3 + this spec's admin API login + the trial UI login
 * = 5/60s, exactly at the limit; the shared login() helper retries
 * once after a window wait if the trial sign-in trips a 429.
 * The trial email is unique per run so re-runs never hit EMAIL_TAKEN.
 */
test("evaluation: invite -> redeem -> trial workspace -> feedback", async ({
  page,
  request,
}) => {
  const stamp = Date.now();
  const trialEmail = `eval-${stamp}@trial.test`;
  const trialPassword = "TrialPass123!x";

  // 1. Admin issues an invite via the API.
  const adminLogin = await request.post(`${API}/auth/login`, {
    data: { email: "admin@demo.test", password: "demo1234" },
  });
  expect(adminLogin.ok()).toBeTruthy();
  const adminToken = (await adminLogin.json()).access_token as string;
  const issued = await request.post(`${API}/evaluation/invites`, {
    headers: { Authorization: `Bearer ${adminToken}` },
    data: {
      company_name: "E2E Trial Co",
      role: "ap_clerk",
      expires_in_days: 14,
    },
  });
  expect(issued.status()).toBe(201);
  const code = (await issued.json()).code as string;
  expect(code.startsWith("eval-")).toBeTruthy();

  // 2. Redeem through the public UI page.
  await page.goto("/evaluation/redeem");
  await expect(
    page.getByRole("heading", { name: /Redeem your evaluation invite/ }),
  ).toBeVisible();
  await expect(page.getByText(/Real financial records/)).toBeVisible();
  await page.getByLabel("Invite code").fill(code);
  await page.getByLabel("Your name").fill("E2E Trial User");
  await page.getByLabel("Work email").fill(trialEmail);
  await page.getByLabel("Password", { exact: true }).fill(trialPassword);
  await page.getByLabel("Confirm password").fill(trialPassword);
  await page.getByRole("button", { name: "Redeem invite" }).click();
  await expect(
    page.getByText(/Your evaluation workspace is ready/),
  ).toBeVisible();

  // 3. Sign in as the trial user; the trial banner + seeded data show.
  await page.getByRole("link", { name: "Sign in" }).click();
  await login(page, { email: trialEmail, password: trialPassword });
  await expect(page.getByText(/Evaluation only/)).toBeVisible();
  await expect(
    page.getByText(/live ERP connections are NOT supported/),
  ).toBeVisible();
  // The seeded trial dataset: 3 invoices, 2 open exception rows' invoices.
  await expect(page.getByText("Total invoices")).toBeVisible();

  // 4. Feedback is optional, tenant-scoped, and lists after submit.
  await page.getByRole("link", { name: "Feedback" }).click();
  await expect(
    page.getByRole("heading", { name: "Evaluation feedback" }),
  ).toBeVisible();
  await page
    .getByLabel("What was easy or hard to use?")
    .fill("The exception list was clear.");
  await page.getByLabel("Current ERP").fill("Tally");
  await page.getByRole("button", { name: "Submit feedback" }).click();
  await expect(
    page.getByText("Thanks — your feedback was saved."),
  ).toBeVisible();
  await expect(page.getByText(/ERP: Tally/)).toBeVisible();
});

/**
 * Task 14 — two seats + feedback dashboard, end to end:
 * admin issues a clerk invite -> clerk redeems (UI) + submits
 * feedback (UI) -> admin issues a second-seat approver invite for
 * the same trial -> approver redeems (API) -> approver signs in
 * (UI) and approves a seeded exception (the clerk uploaded it, so
 * SoD passes) -> admin signs in (UI) and sees the feedback on the
 * admin dashboard.
 *
 * Login budget: setup 3 + the first test's 2 + this test's 4
 * (admin API, clerk UI, approver UI, admin UI), spread over
 * several minutes; the login() helper waits out one 60s window
 * and retries once if a UI sign-in trips the 5/60s limit.
 * The trial emails are unique per run so re-runs never hit
 * EMAIL_TAKEN.
 */
test("evaluation: second seat approves, admin sees the feedback dashboard", async ({
  page,
  request,
}) => {
  // Timeout 300s (default 120s): this test performs 4 logins on top of the
  // setup project's 3 and the first evaluation test's 2-3, and the API
  // rate-limits logins to 5 per 60s — so a 429 routinely fires and the
  // login() helper waits out one 65s window before retrying. The 120s
  // default budget cannot fit that wait plus the test's steps (measured
  // 126-156s with the page in the correct state at timeout); 300s
  // accommodates one wait. No assertion changed.
  test.setTimeout(300_000);
  const stamp = Date.now();
  const clerkEmail = `eval2-clerk-${stamp}@trial.test`;
  const approverEmail = `eval2-appr-${stamp}@trial.test`;
  // Company name is stamped per run: the admin dashboard lists EVERY
  // trial's feedback, so a fixed name would match rows from earlier
  // runs and break strict-mode assertions (and the trial lookup below
  // could find a stale trial).
  const company = `E2E Two Seat Co ${stamp}`;
  const trialPassword = "TrialPass123!x";

  // 1. Admin issues the first-seat (clerk) invite via the API.
  const adminLogin = await request.post(`${API}/auth/login`, {
    data: { email: "admin@demo.test", password: "demo1234" },
  });
  expect(adminLogin.ok()).toBeTruthy();
  const adminToken = (await adminLogin.json()).access_token as string;
  const issuedClerk = await request.post(`${API}/evaluation/invites`, {
    headers: { Authorization: `Bearer ${adminToken}` },
    data: {
      company_name: company,
      role: "ap_clerk",
      expires_in_days: 14,
    },
  });
  expect(issuedClerk.status()).toBe(201);
  const clerkCode = (await issuedClerk.json()).code as string;

  // 2. Clerk redeems through the public UI page (two-seat notice
  // visible), signs in, and submits feedback.
  await page.goto("/evaluation/redeem");
  await expect(
    page.getByText(/two seats — an AP Clerk and an Approver/),
  ).toBeVisible();
  await page.getByLabel("Invite code").fill(clerkCode);
  await page.getByLabel("Your name").fill("E2E Trial Clerk");
  await page.getByLabel("Work email").fill(clerkEmail);
  await page.getByLabel("Password", { exact: true }).fill(trialPassword);
  await page.getByLabel("Confirm password").fill(trialPassword);
  await page.getByRole("button", { name: "Redeem invite" }).click();
  await expect(
    page.getByText(/Your evaluation workspace is ready/),
  ).toBeVisible();
  await page.getByRole("link", { name: "Sign in" }).click();
  await login(page, { email: clerkEmail, password: trialPassword });
  await expect(page.getByText(/Evaluation only/)).toBeVisible();
  await page.getByRole("link", { name: "Feedback" }).click();
  await expect(
    page.getByRole("heading", { name: "Evaluation feedback" }),
  ).toBeVisible();
  await page
    .getByLabel("What was easy or hard to use?")
    .fill("Two-seat flow was clear.");
  await page.getByLabel("Current ERP").fill("Tally");
  await page.getByRole("button", { name: "Submit feedback" }).click();
  await expect(
    page.getByText("Thanks — your feedback was saved."),
  ).toBeVisible();

  // 3. Admin issues the second-seat (approver) invite for the SAME
  // trial tenant; the approver redeems it via the API.
  const trials = await request.get(`${API}/evaluation/trials`, {
    headers: { Authorization: `Bearer ${adminToken}` },
  });
  expect(trials.ok()).toBeTruthy();
  const trial = (await trials.json()).items.find(
    (t: { name: string }) => t.name === company,
  ) as { id: string; trial_expires_at: string };
  expect(trial).toBeDefined();
  const issuedApprover = await request.post(`${API}/evaluation/invites`, {
    headers: { Authorization: `Bearer ${adminToken}` },
    data: {
      company_name: company,
      role: "approver",
      approval_limit: "500000",
      expires_in_days: 14,
      tenant_id: trial.id,
    },
  });
  expect(issuedApprover.status()).toBe(201);
  const approverCode = (await issuedApprover.json()).code as string;
  const redeemedApprover = await request.post(`${API}/evaluation/redeem`, {
    data: {
      code: approverCode,
      contact_name: "E2E Trial Approver",
      email: approverEmail,
      password: trialPassword,
    },
  });
  expect(redeemedApprover.ok()).toBeTruthy();
  expect((await redeemedApprover.json()).tenant_id).toBe(trial.id);

  // 4. Approver signs in and approves a seeded exception (the clerk
  // uploaded it, so SoD passes for this seat).
  await logout(page);
  await login(page, { email: approverEmail, password: trialPassword });
  await page.goto("/exceptions");
  await openFirstExceptionFromList(page);
  await page.getByRole("button", { name: "Approve", exact: true }).click();
  await page.getByLabel("Reason (required)").fill("Verified against PO.");
  await page.getByRole("button", { name: /review decision/i }).click();
  await page.getByRole("button", { name: /confirm approval/i }).click();
  await expect(page.getByText(/Exception approved\. Audit event/)).toBeVisible();

  // 5. Admin signs in and sees the feedback on the dashboard.
  await logout(page);
  await login(page, { email: "admin@demo.test", password: "demo1234" });
  await expect(
    page.getByRole("link", { name: "Feedback (admin)" }),
  ).toBeVisible();
  await page.getByRole("link", { name: "Feedback (admin)" }).click();
  await expect(
    page.getByRole("heading", { name: "Evaluation feedback" }),
  ).toBeVisible();
  // Scope the assertions to THIS trial's row: the dashboard lists
  // feedback from every trial, and both tests submit ERP "Tally", so
  // unscoped getByText(/ERP: Tally/) matches two rows (strict-mode
  // violation). Scoping is stronger, not weaker — it proves the ERP
  // value and retention date are attached to this trial's row.
  const trialRow = page.locator("li", { hasText: company });
  await expect(trialRow).toBeVisible();
  await expect(trialRow.getByText(/ERP: Tally/)).toBeVisible();
  await expect(trialRow.getByText(/eligible for cleanup/)).toBeVisible();
});
