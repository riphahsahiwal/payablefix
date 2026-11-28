import { expect, test, type BrowserContext, type Page } from '@playwright/test';
import {
  forceTotalMismatch,
  openExceptionFromInvoice,
  pageAs,
  uploadInvoice,
} from './helpers';

/**
 * No-bypass + idempotency at the browser-session layer (master mission
 * stream C). The API suite already proves these guards with direct
 * Bearer calls; these specs prove the same guards hold through the
 * path a real browser takes — HttpOnly session cookie + BFF proxy +
 * double-submit CSRF — so a clerk (or an over-limit approver) cannot
 * route around the UI by calling the BFF directly.
 *
 * Fixtures clean-14/15/16 are this file's own (see
 * fixtures/make-fixtures.py COUNT = 16); clean-1..13 are taken by
 * the older specs and each file may be uploaded only once per run.
 */

async function csrfToken(ctx: BrowserContext): Promise<string> {
  const cookies = await ctx.cookies();
  const csrf = cookies.find((c) => c.name === 'ap_csrf');
  expect(csrf, 'ap_csrf cookie present after sign-in').toBeDefined();
  return csrf!.value;
}

/** POST a decision through the BFF with the caller's session + CSRF. */
async function decideViaBff(
  page: Page,
  ctx: BrowserContext,
  exceptionId: string,
  decision: 'approve' | 'reject',
  reason: string,
  key: string,
) {
  return page.request.post(`/api/bff/exceptions/${exceptionId}/decision`, {
    headers: {
      'Content-Type': 'application/json',
      'X-CSRF-Token': await csrfToken(ctx),
      'Idempotency-Key': key,
    },
    data: { decision, reason },
  });
}

async function getViaBff(page: Page, path: string) {
  const res = await page.request.get(`/api/bff${path}`);
  expect(res.ok(), `GET ${path} should succeed`).toBeTruthy();
  return res.json();
}

test('clerk approve via direct API is refused; over-limit approver approve is refused', async ({
  browser,
}) => {
  const { ctx, page } = await pageAs(browser, 'clerk');
  const approver = await pageAs(browser, 'approver');
  try {
    await uploadInvoice(page, 'clean-14.pdf');
    // Total above the PKR 500,000 approver limit.
    await forceTotalMismatch(page, '600000.00');
    await openExceptionFromInvoice(page, 'TOTAL_MISMATCH');
    const exceptionId = page.url().split('/exceptions/')[1];
    expect(exceptionId).toMatch(/^[0-9a-f-]{36}$/);

    // (a) Clerk tries to approve by calling the BFF directly,
    // bypassing the UI (which withholds the decision form).
    const clerkAttempt = await decideViaBff(
      page,
      ctx,
      exceptionId,
      'approve',
      'Clerk trying to approve directly.',
      'e2e-no-bypass-clerk',
    );
    expect(clerkAttempt.status()).toBe(403);
    expect((await clerkAttempt.json()).error.code).toBe('FORBIDDEN');

    // (b) Approver tries the same over the PKR 500,000 limit.
    const overLimitAttempt = await decideViaBff(
      approver.page,
      approver.ctx,
      exceptionId,
      'approve',
      'Over-limit approval attempt.',
      'e2e-no-bypass-overlimit',
    );
    expect(overLimitAttempt.status()).toBe(403);
    expect((await overLimitAttempt.json()).error.code).toBe(
      'APPROVAL_LIMIT_EXCEEDED',
    );

    // Neither attempt decided anything: the exception is still open.
    const exception = await getViaBff(
      approver.page,
      `/exceptions/${exceptionId}`,
    );
    expect(exception.status).toBe('open');
    const invoice = await getViaBff(
      approver.page,
      `/invoices/${exception.invoice_id}`,
    );
    expect(invoice.status).toBe('exception');
  } finally {
    await ctx.close();
    await approver.ctx.close();
  }
});

test('approver decision replay via direct API returns the stored result', async ({
  browser,
}) => {
  const { ctx, page } = await pageAs(browser, 'clerk');
  const approver = await pageAs(browser, 'approver');
  try {
    const invoiceId = await uploadInvoice(page, 'clean-15.pdf');
    await forceTotalMismatch(page);
    await openExceptionFromInvoice(page, 'TOTAL_MISMATCH');
    const exceptionId = page.url().split('/exceptions/')[1];

    const first = await decideViaBff(
      approver.page,
      approver.ctx,
      exceptionId,
      'approve',
      'Verified against PO; approve.',
      'e2e-decision-replay-1',
    );
    expect(first.status()).toBe(200);
    const firstBody = await first.json();
    expect(firstBody.replayed).toBe(false);

    const replay = await decideViaBff(
      approver.page,
      approver.ctx,
      exceptionId,
      'approve',
      'Verified against PO; approve.',
      'e2e-decision-replay-1',
    );
    expect(replay.status()).toBe(200);
    const replayBody = await replay.json();
    expect(replayBody.replayed).toBe(true);

    // Exactly one decision landed: exception + invoice both approved.
    const exception = await getViaBff(
      approver.page,
      `/exceptions/${exceptionId}`,
    );
    expect(exception.status).toBe('approved');
    const invoice = await getViaBff(approver.page, `/invoices/${invoiceId}`);
    expect(invoice.status).toBe('approved');
  } finally {
    await ctx.close();
    await approver.ctx.close();
  }
});

test('same-key manual ERP retry posts exactly once', async ({ browser }) => {
  const { ctx, page } = await pageAs(browser, 'clerk');
  const approver = await pageAs(browser, 'approver');
  try {
    const invoiceId = await uploadInvoice(page, 'clean-16.pdf');
    await forceTotalMismatch(page);
    await openExceptionFromInvoice(page, 'TOTAL_MISMATCH');
    const exceptionUrl = page.url();

    // Approve through the UI confirmation flow.
    const approverPage = approver.page;
    await approverPage.goto(exceptionUrl);
    await approverPage.getByRole('button', { name: 'Approve', exact: true }).click();
    await approverPage
      .getByLabel('Reason (required)')
      .fill('Credit note agreed with vendor.');
    await approverPage.getByRole('button', { name: /review decision/i }).click();
    await approverPage.getByRole('button', { name: /confirm approval/i }).click();
    await expect(approverPage.getByText(/Exception approved\. Audit event/)).toBeVisible();

    // First manual post through the UI.
    await approverPage.goto(`/invoices/${invoiceId}`);
    await approverPage.getByRole('button', { name: /post draft to erp/i }).click();
    await expect(approverPage.locator('p.card[role="status"]')).toContainText(
      /Draft posted to ERP/,
    );

    // The stored key is on the invoice detail (latest_posting).
    const posted = await getViaBff(approverPage, `/invoices/${invoiceId}`);
    expect(posted.status).toBe('posted');
    const storedKey: string = posted.latest_posting?.idempotency_key;
    expect(storedKey).toBeTruthy();

    // Same-key manual retry through the BFF: replay, not a 2nd posting.
    const retry = await approverPage.request.post(
      `/api/bff/invoices/${invoiceId}/post`,
      {
        headers: {
          'Content-Type': 'application/json',
          'X-CSRF-Token': await csrfToken(approver.ctx),
          'Idempotency-Key': storedKey,
        },
        data: {},
      },
    );
    expect(retry.status()).toBe(200);
    const retryBody = await retry.json();
    expect(retryBody.replayed).toBe(true);

    const after = await getViaBff(approverPage, `/invoices/${invoiceId}`);
    expect(after.status).toBe('posted');
    expect(after.latest_posting?.idempotency_key).toBe(storedKey);
  } finally {
    await ctx.close();
    await approver.ctx.close();
  }
});

test('USD invoice INV-2026-207 cannot be approved via direct API and stays open', async ({
  browser,
}) => {
  const approver = await pageAs(browser, 'approver');
  try {
    await approver.page.goto('/exceptions?reason_code=CURRENCY_MISMATCH');
    await expect(approver.page.getByText('INV-2026-207').first()).toBeVisible();
    await openExceptionFromInvoice(approver.page, 'CURRENCY_MISMATCH');
    const exceptionId = approver.page.url().split('/exceptions/')[1];
    expect(exceptionId).toMatch(/^[0-9a-f-]{36}$/);

    const attempt = await decideViaBff(
      approver.page,
      approver.ctx,
      exceptionId,
      'approve',
      'Attempt to approve the USD guard-test invoice.',
      'e2e-no-bypass-usd-207',
    );
    expect(attempt.status()).toBe(403);
    expect((await attempt.json()).error.code).toBe('CURRENCY_NOT_SUPPORTED');

    const exception = await getViaBff(
      approver.page,
      `/exceptions/${exceptionId}`,
    );
    expect(exception.status).toBe('open');
    const invoice = await getViaBff(
      approver.page,
      `/invoices/${exception.invoice_id}`,
    );
    expect(invoice.status).toBe('exception');
    expect(invoice.currency).toBe('USD');
    expect(invoice.invoice_number).toBe('INV-2026-207');
  } finally {
    await approver.ctx.close();
  }
});
