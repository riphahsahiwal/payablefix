import AxeBuilder from '@axe-core/playwright';
import { expect, test } from '@playwright/test';
import { pageAs } from './helpers';

test('dashboard has no critical accessibility violations', async ({ browser }) => {
  const { ctx, page } = await pageAs(browser, 'clerk');
  try {
    const results = await new AxeBuilder({ page }).analyze();
    const critical = results.violations.filter((v) => v.impact === 'critical');
    expect(critical).toEqual([]);
  } finally {
    await ctx.close();
  }
});

test('invoices page has no critical accessibility violations', async ({ browser }) => {
  const { ctx, page } = await pageAs(browser, 'clerk');
  try {
    await page.goto('/invoices');
    const results = await new AxeBuilder({ page }).analyze();
    const critical = results.violations.filter((v) => v.impact === 'critical');
    expect(critical).toEqual([]);
  } finally {
    await ctx.close();
  }
});
