import { expect, test } from '@playwright/test';
import {
  forceTotalMismatch,
  openExceptionFromInvoice,
  pageAs,
  uploadInvoice,
} from './helpers';

test('approver can reject an exception with a reason', async ({ browser }) => {
  const { ctx, page } = await pageAs(browser, 'clerk');
  const approver = await pageAs(browser, 'approver');
  try {
    await uploadInvoice(page, 'clean-4.pdf');
    await forceTotalMismatch(page);
    await openExceptionFromInvoice(page, 'TOTAL_MISMATCH');
    const exceptionUrl = page.url();

    const approverPage = approver.page;
    await approverPage.goto(exceptionUrl);
    await approverPage.getByRole('button', { name: 'Reject', exact: true }).click();
    await approverPage
      .getByLabel('Reason (required)')
      .fill('Total does not add up; vendor must reissue.');
    await approverPage.getByRole('button', { name: /review decision/i }).click();
    await approverPage.getByRole('button', { name: /confirm rejection/i }).click();
    await expect(approverPage.getByText(/Exception rejected\. Audit event/)).toBeVisible();
  } finally {
    await ctx.close();
    await approver.ctx.close();
  }
});

test('decision without a reason is refused', async ({ browser }) => {
  const { ctx, page } = await pageAs(browser, 'clerk');
  const approver = await pageAs(browser, 'approver');
  try {
    await uploadInvoice(page, 'clean-5.pdf');
    await forceTotalMismatch(page);
    await openExceptionFromInvoice(page, 'TOTAL_MISMATCH');
    const exceptionUrl = page.url();

    // Approver with an empty reason: the API requires a reason (400).
    const approverPage = approver.page;
    await approverPage.goto(exceptionUrl);
    await approverPage.getByRole('button', { name: 'Approve', exact: true }).click();
    await approverPage.getByRole('button', { name: /review decision/i }).click();
    await expect(approverPage.getByText(/reason is required/i)).toBeVisible();
  } finally {
    await ctx.close();
    await approver.ctx.close();
  }
});
