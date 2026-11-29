import { expect, test } from "@playwright/test";

import { login } from "./helpers";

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
