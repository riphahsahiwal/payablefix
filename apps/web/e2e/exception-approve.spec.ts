import { expect, test } from '@playwright/test';
import {
  forceTotalMismatch,
  openExceptionFromInvoice,
  pageAs,
  uploadInvoice,
} from './helpers';

test('upload -> exception -> evidence -> approve -> ERP post', async ({ browser }) => {
  const { ctx, page } = await pageAs(browser, 'clerk');
  const approver = await pageAs(browser, 'approver');
  try {
    // Clerk: upload and force a TOTAL_MISMATCH by correcting the total.
    const invoiceId = await uploadInvoice(page, 'clean-3.pdf');
    await forceTotalMismatch(page);
    await expect(page.getByText('Total mismatch').first()).toBeVisible();

    // Evidence + explanation on the exception detail page.
    await openExceptionFromInvoice(page, 'TOTAL_MISMATCH');
    await expect(page.getByText('Total mismatch')).toBeVisible();
    await expect(page.getByText(/Agent explanation/)).toBeVisible();
    await expect(page.getByText(/Source: template/)).toBeVisible();
    await expect(page.getByText(/Proposed action/)).toBeVisible();
    const exceptionUrl = page.url();

    // Clerk (uploader) must not be able to decide: expect a 403 error.
    // (The page also contains Next.js's route-announcer alert, so scope
    // to the decision form's own error element.)
    await page.getByRole('button', { name: 'Approve', exact: true }).click();
    await page.getByLabel('Reason (required)').fill('self approve attempt');
    await page.getByRole('button', { name: /review decision/i }).click();
    await page.getByRole('button', { name: /confirm approval/i }).click();
    await expect(page.locator('#exc-decision-error')).toBeVisible();
    await expect(page.locator('#exc-decision-error')).toContainText(/cannot perform/);

    // Approver: approve.
    const approverPage = approver.page;
    await approverPage.goto(exceptionUrl);
    await approverPage.getByRole('button', { name: 'Approve', exact: true }).click();
    await approverPage
      .getByLabel('Reason (required)')
      .fill('Credit note agreed with vendor.');
    await approverPage.getByRole('button', { name: /review decision/i }).click();
    await approverPage.getByRole('button', { name: /confirm approval/i }).click();
    await expect(approverPage.getByText(/Exception approved\. Audit event/)).toBeVisible();

    // Invoice is approved; posting to the mock ERP works.
    await approverPage.goto(`/invoices/${invoiceId}`);
    await expect(
      approverPage.getByRole('button', { name: /post draft to erp/i }),
    ).toBeVisible();
    await approverPage.getByRole('button', { name: /post draft to erp/i }).click();
    // The success text appears twice (status card + toast region). The
    // toast region is a DIV and the card is a P, so target the card
    // directly. NOTE: getByRole('status', { name }) does NOT match this
    // card — Playwright computes an empty accessible name for role=status
    // live regions, so the named role query always finds 0 elements even
    // though the ARIA snapshot shows the text. Verified live 2026-11-14.
    await expect(
      approverPage.locator('p.card[role="status"]'),
    ).toContainText(/Draft posted to ERP/);
  } finally {
    await ctx.close();
    await approver.ctx.close();
  }
});
