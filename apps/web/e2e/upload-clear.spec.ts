import { expect, test } from '@playwright/test';
import { pageAs, uploadInvoice } from './helpers';

test('upload a clean invoice -> matched, no findings', async ({ browser }) => {
  const { ctx, page } = await pageAs(browser, 'clerk');
  try {
    const invoiceId = await uploadInvoice(page, 'clean-1.pdf');
    // All four match legs passed: each leg shows as a Matched row.
    for (const leg of ['PO', 'GRN', 'Contract price', 'Tax & totals']) {
      await expect(page.getByText(leg, { exact: true })).toBeVisible();
    }
    await expect(page.getByText('No exceptions on this invoice.')).toBeVisible();
    await expect(page.getByRole('heading', { name: 'Match results' })).toBeVisible();
    await expect(
      page.getByRole('heading', { name: /Invoice E2E-1001/ }),
    ).toBeVisible();
    expect(invoiceId).toMatch(/^[0-9a-f-]{36}$/);
    await page.getByRole('button', { name: 'Show Total on page 1', exact: true }).click();
    const preview = page.getByRole('img', { name: 'Total highlighted on page 1' });
    await expect(preview).toBeVisible();
    await expect.poll(() => preview.evaluate((node: HTMLImageElement) => node.naturalWidth)).toBeGreaterThan(0);
    await page.getByRole('button', { name: 'Zoom in' }).click();
    await expect(page.getByText('125%', { exact: true })).toBeVisible();
    await page.getByRole('button', { name: 'Close preview' }).click();
    const loads: number[] = [];
    for (let visit = 0; visit < 2; visit++) {
      const start = Date.now();
      await page.goto('/invoices');
      await expect(page.getByRole('link', { name: 'E2E-1001' }).first()).toBeVisible();
      loads.push(Date.now() - start);
    }
    // Use a browser-local clock so transport to Playwright is excluded.
    const interaction = await page.evaluate(async () => {
      const button = Array.from(document.querySelectorAll('button')).find(
        (b) => b.textContent?.includes('More filters'),
      )!;
      const start = performance.now();
      button.click();
      await new Promise<void>((done) => requestAnimationFrame(() => requestAnimationFrame(() => done())));
      return Math.round(performance.now() - start);
    });
    await expect(page.locator('#more-filters')).toBeVisible();
    console.log(`Browser timings (ms) initial list=${loads[0]} repeat list=${loads[1]} filter=${interaction}`);
  } finally {
    await ctx.close();
  }
});
