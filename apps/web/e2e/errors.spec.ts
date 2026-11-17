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

test('viewer cannot decide an exception (UI explains the role block)', async ({ browser }) => {
  const { ctx, page } = await pageAs(browser, 'clerk');
  const viewer = await pageAs(browser, 'viewer');
  try {
    await uploadInvoice(page, 'clean-7.pdf');
    await forceTotalMismatch(page);
    await openExceptionFromInvoice(page, 'TOTAL_MISMATCH');
    const exceptionUrl = page.url();

    // A viewer cannot decide at all: the decision form is withheld
    // with an explanation instead of failing after a submit.
    const viewerPage = viewer.page;
    await viewerPage.goto(exceptionUrl);
    await expect(viewerPage.getByText(/Your role \(Viewer\) cannot decide/)).toBeVisible();
    await expect(viewerPage.getByRole('button', { name: /review decision/i })).toHaveCount(0);
  } finally {
    await ctx.close();
    await viewer.ctx.close();
  }
});

test('approver who uploaded the invoice sees the segregation explanation', async ({
  browser,
}) => {
  const { ctx, page } = await pageAs(browser, 'approver');
  try {
    await uploadInvoice(page, 'clean-12.pdf');
    await forceTotalMismatch(page);
    await openExceptionFromInvoice(page, 'TOTAL_MISMATCH');
    await expect(page.getByText(/You uploaded this invoice/)).toBeVisible();
    await expect(page.getByText(/another approver must decide/)).toBeVisible();
    await expect(page.getByRole('button', { name: /review decision/i })).toHaveCount(0);
  } finally {
    await ctx.close();
  }
});

test('approver who last edited the invoice sees the segregation explanation', async ({
  browser,
}) => {
  const { ctx, page } = await pageAs(browser, 'clerk');
  const approver = await pageAs(browser, 'approver');
  try {
    await uploadInvoice(page, 'clean-13.pdf');
    // The approver corrects the total, becoming the last field editor.
    const approverPage = approver.page;
    const invoiceUrl = page.url();
    await approverPage.goto(invoiceUrl);
    await forceTotalMismatch(approverPage);
    await openExceptionFromInvoice(approverPage, 'TOTAL_MISMATCH');
    await expect(approverPage.getByText(/You last edited this invoice/)).toBeVisible();
    await expect(approverPage.getByText(/another approver must decide/)).toBeVisible();
    await expect(
      approverPage.getByRole('button', { name: /review decision/i }),
    ).toHaveCount(0);
  } finally {
    await ctx.close();
    await approver.ctx.close();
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
