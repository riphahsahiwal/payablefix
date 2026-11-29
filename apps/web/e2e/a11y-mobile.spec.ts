import AxeBuilder from '@axe-core/playwright';
import { expect, test, type Browser, type Page } from '@playwright/test';
import path from 'node:path';

// T3-F1 (2026-11-29): the light-mode contrast failures were caught on
// desktop widths only. These tests run the same zero-violations axe
// pass at a 390px phone viewport, where the badge/table layouts
// differ. The 'Needs your attention' table is wider than the viewport
// at this width (known reflow finding from the screenshot audit) —
// axe has no reflow rule, so that finding does not fail this spec;
// if it ever becomes an axe violation it belongs to a reflow task,
// not to this contrast spec.
async function pageAsMobile(browser: Browser, role: 'clerk' | 'approver') {
  const ctx = await browser.newContext({
    viewport: { width: 390, height: 844 },
    storageState: path.resolve(__dirname, '.auth', `${role}.json`),
  });
  const page = await ctx.newPage();
  await page.goto('/');
  await expect(page.getByRole('heading', { name: 'Dashboard' })).toBeVisible();
  return { ctx, page };
}

async function expectNoViolations(page: Page) {
  const results = await new AxeBuilder({ page }).analyze();
  expect(results.violations).toEqual([]);
}

test('dashboard has no accessibility violations at 390px', async ({ browser }) => {
  const { ctx, page } = await pageAsMobile(browser, 'clerk');
  try {
    await expect(page.locator('.metric-value').first()).toBeVisible({ timeout: 30000 });
    await expectNoViolations(page);
  } finally {
    await ctx.close();
  }
});

test('invoices page has no accessibility violations at 390px', async ({ browser }) => {
  const { ctx, page } = await pageAsMobile(browser, 'clerk');
  try {
    await page.goto('/invoices');
    await expect(page.getByRole('heading', { name: 'Invoices' })).toBeVisible();
    await expectNoViolations(page);
  } finally {
    await ctx.close();
  }
});
