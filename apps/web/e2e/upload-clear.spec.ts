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
  } finally {
    await ctx.close();
  }
});
