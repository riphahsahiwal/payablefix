import AxeBuilder from '@axe-core/playwright';
import { expect, test, type Page } from '@playwright/test';
import { pageAs } from './helpers';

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
