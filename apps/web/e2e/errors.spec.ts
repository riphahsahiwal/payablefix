import path from 'node:path';
import { expect, test } from '@playwright/test';
import {
  forceTotalMismatch,
  openExceptionFromInvoice,
  pageAs,
  uploadInvoice,
} from './helpers';

test('unsupported file type is refused before upload', async ({ browser }) => {
  const { ctx, page } = await pageAs(browser, 'clerk');
  try {
    await page.goto('/invoices');
    const fileInput = page.locator(
      'section[aria-label="Upload an invoice"] input[type="file"]',
    );
    await fileInput.setInputFiles(
      path.resolve(__dirname, 'fixtures', 'not-an-invoice.exe'),
    );
    // Validation runs on selection, so the refusal shows before any upload
    // is attempted and no submit click is needed.
    await expect(page.getByText(/Unsupported file type/)).toBeVisible();
  } finally {
    await ctx.close();
  }
});

test('upload with no file chosen shows a hint', async ({ browser }) => {
  const { ctx, page } = await pageAs(browser, 'clerk');
  try {
    await page.goto('/invoices');
    await page.getByRole('button', { name: /upload and extract/i }).click();
    await expect(page.getByText('Choose a file first.')).toBeVisible();
  } finally {
    await ctx.close();
  }
});

test('viewer cannot decide an exception (API refuses with 403)', async ({ browser }) => {
  const { ctx, page } = await pageAs(browser, 'clerk');
  const viewer = await pageAs(browser, 'viewer');
  try {
    await uploadInvoice(page, 'clean-7.pdf');
    await forceTotalMismatch(page);
    await openExceptionFromInvoice(page, 'TOTAL_MISMATCH');
    const exceptionUrl = page.url();

    const viewerPage = viewer.page;
    await viewerPage.goto(exceptionUrl);
    await viewerPage.getByRole('button', { name: 'Approve', exact: true }).click();
    await viewerPage.getByLabel('Reason (required)').fill('viewer tries to approve');
    await viewerPage.getByRole('button', { name: /review decision/i }).click();
    await viewerPage.getByRole('button', { name: /confirm approval/i }).click();
    await expect(viewerPage.locator('#exc-decision-error')).toBeVisible();
    await expect(viewerPage.locator('#exc-decision-error')).toContainText(/cannot perform/);
  } finally {
    await ctx.close();
    await viewer.ctx.close();
  }
});

test('viewer can read but the approvals queue shows no decision controls', async ({
  browser,
}) => {
  const { ctx, page } = await pageAs(browser, 'viewer');
  try {
    await page.goto('/approvals');
    await expect(page.getByRole('heading', { name: 'Approvals' })).toBeVisible();
    await expect(page.getByRole('button', { name: /review decision/i })).toHaveCount(0);
  } finally {
    await ctx.close();
  }
});
