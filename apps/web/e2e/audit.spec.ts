import { expect, test } from '@playwright/test';
import {
  forceTotalMismatch,
  openExceptionFromInvoice,
  pageAs,
  uploadInvoice,
} from './helpers';

test('audit log lists events and the hash chain verifies intact', async ({ browser }) => {
  const { ctx, page } = await pageAs(browser, 'clerk');
  const approver = await pageAs(browser, 'approver');
  try {
    // Create a fresh audited decision so the log is non-empty.
    await uploadInvoice(page, 'clean-6.pdf');
    await forceTotalMismatch(page);
    await openExceptionFromInvoice(page, 'TOTAL_MISMATCH');
    const exceptionUrl = page.url();

    const approverPage = approver.page;
    await approverPage.goto(exceptionUrl);
    await approverPage.getByRole('button', { name: 'Approve', exact: true }).click();
    await approverPage.getByLabel('Reason (required)').fill('Verified against PO; approve.');
    await approverPage.getByRole('button', { name: /review decision/i }).click();
    await approverPage.getByRole('button', { name: /confirm approval/i }).click();
    // The toast says "Exception approved." without the audit event id;
    // the status card includes it, so match the card's full text.
    await expect(approverPage.getByText(/Exception approved\. Audit event/)).toBeVisible();

    await page.goto('/audit');
    await expect(page.getByRole('heading', { name: 'Audit log' })).toBeVisible();
    // The approval is audited as exception_decided.
    await expect(page.getByText('exception_decided').first()).toBeVisible();
    await page.getByRole('button', { name: /verify chain/i }).click();
    await expect(page.getByText(/Chain intact — \d+ events checked/)).toBeVisible();
  } finally {
    await ctx.close();
    await approver.ctx.close();
  }
});
