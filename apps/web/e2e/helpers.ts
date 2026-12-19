import { expect, type Browser, type BrowserContext, type Page } from '@playwright/test';
import path from 'node:path';

import { reasonLabel } from '../lib/reasons';

export const CLERK = { email: 'clerk@demo.test', password: 'demo1234' };
export const APPROVER = { email: 'approver@demo.test', password: 'demo1234' };
export const VIEWER = { email: 'viewer@demo.test', password: 'demo1234' };

export type Role = 'clerk' | 'approver' | 'viewer';

/**
 * Open a page already signed in as `role`, reusing the session saved by
 * auth.setup.ts. Do NOT call the UI login here: the API rate-limits
 * logins (5 per 60s), and a login per test would trip it.
 */
export async function pageAs(
  browser: Browser,
  role: Role,
): Promise<{ ctx: BrowserContext; page: Page }> {
  const ctx = await browser.newContext({
    storageState: path.resolve(__dirname, '.auth', `${role}.json`),
  });
  const page = await ctx.newPage();
  await page.goto('/');
  await expect(page.getByRole('heading', { name: 'Dashboard' })).toBeVisible();
  return { ctx, page };
}

/**
 * UI login (rate-limited): only login.spec.ts uses this.
 *
 * The API rate-limits logins (5 per 60s per IP, failed attempts
 * included — the check runs before authentication). The E2E setup
 * project logs in 3 roles right before this spec, so on a fast
 * runner the 3rd UI login of login.spec.ts is the 6th attempt in
 * the window and the API answers 429 ("Rate limit exceeded"),
 * which the login page shows in its alert. When that exact error
 * appears, wait out one window and retry the sign-in once — the
 * same thing a real user would do. Any other failure re-throws
 * immediately, so a genuinely broken login is never masked.
 */
export async function login(page: Page, user: { email: string; password: string }) {
  await page.goto('/login');
  await submitLogin(page, user);
}

export async function submitLogin(page: Page, user: { email: string; password: string }) {
  await page.getByLabel('Email').fill(user.email);
  // Exact: the show/hide password toggle is also labelled "*password".
  await page.getByLabel('Password', { exact: true }).fill(user.password);
  await page.getByRole('button', { name: /sign in/i }).click();
  try {
    await expect(page.getByRole('heading', { name: 'Dashboard' })).toBeVisible();
  } catch (err) {
    // The page carries two alert nodes (the form error + an empty
    // aria-live region), so a bare getByRole('alert') is ambiguous:
    // textContent() throws a strict-mode violation, the catch above
    // swallows it as '', and the retry never fires even though the
    // rate-limit alert is visible. Filter to the alert that actually
    // carries the rate-limit text, so the check is unambiguous.
    const rateLimitAlert = page
      .getByRole('alert')
      .filter({ hasText: 'Rate limit' });
    if (await rateLimitAlert.isVisible().catch(() => false)) {
      // One 60s window, plus a margin: the oldest hit in the window
      // can be up to 60s old when the 429 lands.
      await page.waitForTimeout(65_000);
      await page.getByRole('button', { name: /sign in/i }).click();
      await expect(page.getByRole('heading', { name: 'Dashboard' })).toBeVisible();
      return;
    }
    throw err;
  }
}

export async function logout(page: Page) {
  await page.getByRole('button', { name: /sign out/i }).click();
  await expect(page).toHaveURL(/\/login/);
}

/** Upload a fixture PDF from the Invoices page; returns the invoice id. */
export async function uploadInvoice(page: Page, fixture: string): Promise<string> {
  await page.goto('/invoices');
  const fileInput = page.locator(
    'section[aria-label="Upload an invoice"] input[type="file"]',
  );
  await fileInput.setInputFiles(path.resolve(__dirname, 'fixtures', fixture));
  await page.getByRole('button', { name: /upload invoice/i }).click();
  // 30s, not the 10s default: the first navigation to /invoices/[id] after
  // a fresh `next dev` start (or after [id]/page.tsx changed) cold-compiles
  // that route, which took ~9s on this VM and tripped the default timeout
  // even though the upload itself had already returned 202. A failed
  // upload still surfaces inline (uploadError) and never navigates, so
  // the longer window does not mask an app failure.
  await expect(page).toHaveURL(/\/invoices\/[0-9a-f-]+/, { timeout: 30000 });
  return page.url().split('/invoices/')[1];
}

/** On an invoice detail page, set Total so it no longer adds up. */
export async function forceTotalMismatch(page: Page, badTotal = '12000.00') {
  await page.getByRole('button', { name: /correct fields/i }).click();
  const total = page.getByLabel('Total', { exact: true });
  await total.fill(badTotal);
  await page.getByRole('button', { name: /save corrections/i }).click();
  // Two "Total mismatch" nodes exist once the Exceptions list refreshes
  // (match table cell + link), so assert on the first.
  await expect(page.getByText('Total mismatch').first()).toBeVisible();
}

/** Open the first exception from the exceptions list page.
 *  Retries the click like openExceptionFromInvoice: the list can
 *  re-render (React Query refetch) between the visibility check and
 *  the click, swallowing it — the click lands, the URL never
 *  changes, no error (a11y.spec failed this way repeatedly, and the
 *  trace showed an 8.9s detail-route request plus a dev-server
 *  rebuild landing mid-navigation). The axe assertions in the
 *  calling test are unchanged; only the navigation is retried. */
export async function openFirstExceptionFromList(page: Page) {
  const link = page.locator('table tbody tr').first().locator('a').first();
  await expect(link).toBeVisible();
  for (let attempt = 0; attempt < 3; attempt++) {
    try {
      await link.click({ timeout: 5000 });
      await page.waitForURL(/\/exceptions\/[0-9a-f-]{36}/, { timeout: 5000 });
      return;
    } catch {
      // The click can land after the wait gives up (slow navigation):
      // check the URL first, or the re-check runs on the exception
      // page, where no such link exists.
      if (/\/exceptions\/[0-9a-f-]{36}/.test(page.url())) return;
      try {
        await expect(link).toBeVisible();
      } catch (err) {
        if (/\/exceptions\/[0-9a-f-]{36}/.test(page.url())) return;
        throw err;
      }
    }
  }
  await expect(page).toHaveURL(/\/exceptions\/[0-9a-f-]{36}/, { timeout: 10000 });
}

/** Open the given exception from the invoice detail page.
 *  `reason` is the engine reason code (e.g. TOTAL_MISMATCH); the UI
 *  shows the readable label, so the link is found by that label. */
export async function openExceptionFromInvoice(page: Page, reason: string) {
  const label = reasonLabel(reason);
  // Wait for the link itself, not just the reason text: after a
  // correction the match table re-renders first and the Exceptions
  // list a beat later, and clicking a link that React Query is about
  // to replace can land on a detached node with no navigation.
  const link = page.getByRole('link', { name: label }).first();
  await expect(link).toBeVisible();
  // Retry the click: the list can re-render between the visibility
  // check and the click, swallowing it (audit.spec failed this way
  // once — the click landed, the URL never changed, no error). Each
  // attempt re-resolves the link, so a replaced node is re-found.
  // The click itself gets a short timeout: on a slow run the link can
  // stay unstable for 30 s (invoice polling + match re-run after a
  // correction), and one unbounded click would eat the whole test
  // budget before the retry loop ever runs (audit.spec, full suite
  // 2026-11-17). A failed click falls through to the next attempt.
  for (let attempt = 0; attempt < 3; attempt++) {
    try {
      await link.click({ timeout: 5000 });
      await page.waitForURL(/\/exceptions\/[0-9a-f-]+/, { timeout: 5000 });
      return;
    } catch {
      // The click can land after the wait gives up (slow navigation):
      // check the URL first, or the re-check runs on the exception
      // page, where no such link exists. The navigation can also land
      // between that check and the re-check, so if the link check
      // then fails, look at the URL once more before giving up
      // (fix-screenshots.spec hit this race on a cold run, 2026-11-17).
      if (/\/exceptions\/[0-9a-f-]+/.test(page.url())) return;
      try {
        await expect(link).toBeVisible();
      } catch (err) {
        if (/\/exceptions\/[0-9a-f-]+/.test(page.url())) return;
        throw err;
      }
    }
  }
  await expect(page).toHaveURL(/\/exceptions\/[0-9a-f-]+/, { timeout: 10000 });
}
