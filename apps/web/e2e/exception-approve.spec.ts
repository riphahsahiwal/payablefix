import { expect, test } from '@playwright/test';
import {
  forceTotalMismatch,
  openExceptionFromInvoice,
  pageAs,
  uploadInvoice,
} from './helpers';

test('split overbilling reaches the approver with both invoice lines', async ({ browser }) => {
  const clerk = await pageAs(browser, 'clerk');
  const approver = await pageAs(browser, 'approver');
  try {
    await uploadInvoice(clerk.page, 'split-overbill.pdf');
    await openExceptionFromInvoice(clerk.page, 'QTY_EXCEEDS_GRN');
    await approver.page.goto(clerk.page.url());
    await expect(approver.page.getByRole('row', { name: /Invoice Lines/ })).toContainText(
      /1,\s*2/,
    );
    await expect(approver.page.getByRole('button', { name: 'Reject', exact: true })).toBeVisible();
  } finally {
    await clerk.ctx.close();
    await approver.ctx.close();
  }
});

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
    await expect(page.getByText(/Rule-based explanation/)).toBeVisible();
    await expect(page.getByText(/Source: rule-based template — no AI model ran/)).toBeVisible();
    await expect(page.getByText(/Proposed action/)).toBeVisible();
    const exceptionUrl = page.url();

    // Clerk (uploader, and not an approver) must not be able to decide:
    // the UI explains the role block instead of offering the form.
    // (The server's 403 for non-approvers is covered by the API suite.)
    await expect(page.getByText(/Your role \(AP Clerk\) cannot decide/)).toBeVisible();
    await expect(page.getByRole('button', { name: /review decision/i })).toHaveCount(0);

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
