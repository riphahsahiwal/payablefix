import AxeBuilder from '@axe-core/playwright';
import { expect, test, type Page } from '@playwright/test';
import { openFirstExceptionFromList, pageAs } from './helpers';

// Phase 2 P4 (2026-11-15): the manual review found the app's pages
// each rendered their own <main> inside the Shell's <main> (duplicate
// + nested main landmarks, axe "moderate"). The suite now asserts ZERO
// violations at any impact on the covered pages, so a regression fails
// here instead of waiting for the next manual review.
async function expectNoViolations(page: Page) {
  const results = await new AxeBuilder({ page }).analyze();
  expect(results.violations).toEqual([]);
}

test('dashboard has no accessibility violations', async ({ browser }) => {
  const { ctx, page } = await pageAs(browser, 'clerk');
  try {
    // Wait for the real metric cards: the page renders a loading
    // skeleton first, and axe on the skeleton would miss the
    // metric-value contrast (T3-F1: the accent value only exists
    // once the dashboard data loads).
    await expect(page.locator('.metric-value').first()).toBeVisible({ timeout: 30000 });
    await expectNoViolations(page);
    await page.getByRole('button', { name: 'Collapse sidebar' }).click();
    await expect(page.getByRole('link', { name: 'Invoices', exact: true })).toBeVisible();
    await expect(page.getByRole('button', { name: 'Sign out' })).toBeVisible();
    await expectNoViolations(page);
  } finally {
    await ctx.close();
  }
});

test('invoices page has no accessibility violations', async ({ browser }) => {
  const { ctx, page } = await pageAs(browser, 'clerk');
  try {
    await page.goto('/invoices');
    await expectNoViolations(page);
  } finally {
    await ctx.close();
  }
});

test('exceptions page has no accessibility violations', async ({ browser }) => {
  const { ctx, page } = await pageAs(browser, 'approver');
  try {
    await page.goto('/exceptions');
    await expectNoViolations(page);
  } finally {
    await ctx.close();
  }
});

test('login page has no accessibility violations', async ({ browser }) => {
  const ctx = await browser.newContext();
  const page = await ctx.newPage();
  try {
    await page.goto('/login');
    await expectNoViolations(page);
  } finally {
    await ctx.close();
  }
});

test('exception detail page has no accessibility violations', async ({ browser }) => {
  const { ctx, page } = await pageAs(browser, 'approver');
  try {
    await page.goto('/exceptions');
    // The seeded dev DB always has open exceptions; open the first.
    // Retry the click: the list can re-render between the check and
    // the click, swallowing it with no navigation (see helpers).
    await openFirstExceptionFromList(page);
    // The explanation heading only renders once the detail loads.
    await expect(page.getByText(/Rule-based explanation|AI-generated explanation/)).toBeVisible();
    await expectNoViolations(page);
  } finally {
    await ctx.close();
  }
});

test('approvals page has no accessibility violations', async ({ browser }) => {
  const { ctx, page } = await pageAs(browser, 'approver');
  try {
    await page.goto('/approvals');
    await expect(page.getByRole('heading', { name: 'Approvals' })).toBeVisible();
    await expectNoViolations(page);
  } finally {
    await ctx.close();
  }
});

// Dark mode: the design tokens switch under
// @media (prefers-color-scheme: dark), so the same pages get a
// second axe pass with the dark scheme emulated.
test('dashboard has no accessibility violations in dark mode', async ({ browser }) => {
  const { ctx, page } = await pageAs(browser, 'clerk');
  try {
    await page.emulateMedia({ colorScheme: 'dark' });
    await page.reload();
    await expect(page.getByRole('heading', { name: 'Dashboard' })).toBeVisible();
    await expect(page.locator('.metric-value').first()).toBeVisible({ timeout: 30000 });
    await expectNoViolations(page);
  } finally {
    await ctx.close();
  }
});

test('invoices page has no accessibility violations in dark mode', async ({ browser }) => {
  const { ctx, page } = await pageAs(browser, 'clerk');
  try {
    await page.emulateMedia({ colorScheme: 'dark' });
    await page.goto('/invoices');
    await expect(page.getByRole('heading', { name: 'Invoices' })).toBeVisible();
    await expectNoViolations(page);
  } finally {
    await ctx.close();
  }
});

test('login page has no accessibility violations in dark mode', async ({ browser }) => {
  const ctx = await browser.newContext();
  const page = await ctx.newPage();
  try {
    await page.emulateMedia({ colorScheme: 'dark' });
    await page.goto('/login');
    await expect(page.getByRole('heading', { name: /PayableFix/ })).toBeVisible();
    await expectNoViolations(page);
  } finally {
    await ctx.close();
  }
});

// T3-F1 (2026-11-29): the light-mode color-contrast failures lived on
// the exceptions, exception detail and approvals pages, but only the
// dashboard, invoices and login pages had a dark-mode pass. These
// three close the gap so a future token change that re-breaks contrast
// in EITHER theme fails loudly on the exact page.
test('exceptions page has no accessibility violations in dark mode', async ({ browser }) => {
  const { ctx, page } = await pageAs(browser, 'approver');
  try {
    await page.emulateMedia({ colorScheme: 'dark' });
    await page.goto('/exceptions');
    await expect(page.getByRole('heading', { name: 'Exceptions' })).toBeVisible();
    await expectNoViolations(page);
  } finally {
    await ctx.close();
  }
});

test('exception detail page has no accessibility violations in dark mode', async ({ browser }) => {
  const { ctx, page } = await pageAs(browser, 'approver');
  try {
    await page.emulateMedia({ colorScheme: 'dark' });
    await page.goto('/exceptions');
    await openFirstExceptionFromList(page);
    await expect(page.getByText(/Rule-based explanation|AI-generated explanation/)).toBeVisible();
    await expectNoViolations(page);
  } finally {
    await ctx.close();
  }
});

test('approvals page has no accessibility violations in dark mode', async ({ browser }) => {
  const { ctx, page } = await pageAs(browser, 'approver');
  try {
    await page.emulateMedia({ colorScheme: 'dark' });
    await page.goto('/approvals');
    await expect(page.getByRole('heading', { name: 'Approvals' })).toBeVisible();
    await expectNoViolations(page);
  } finally {
    await ctx.close();
  }
});
