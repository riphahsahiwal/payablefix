import path from 'node:path';
import { expect, test } from '@playwright/test';
import { pageAs, uploadInvoice } from './helpers';

test('uploading the same file twice is a duplicate', async ({ browser }) => {
  const { ctx, page } = await pageAs(browser, 'clerk');
  try {
    await uploadInvoice(page, 'clean-2.pdf');
    await page.goto('/invoices');
    const fileInput = page.locator(
      'section[aria-label="Upload an invoice"] input[type="file"]',
    );
    await fileInput.setInputFiles(path.resolve(__dirname, 'fixtures', 'clean-2.pdf'));
    await page.getByRole('button', { name: /upload and extract/i }).click();
    await expect(page.getByText('This file was already uploaded.')).toBeVisible();
    await expect(page).toHaveURL(/\/invoices$/);
  } finally {
    await ctx.close();
  }
});
