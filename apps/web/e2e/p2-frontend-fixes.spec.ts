import { expect, test } from '@playwright/test';
import { openExceptionFromInvoice, pageAs } from './helpers';

/**
 * P2 frontend fixes (27% program) — E2E coverage for the corrected
 * workflows, using seeded data only (no new uploads, so no fixture
 * file is consumed).
 *
 * 1. Dashboard "Flagged overcharge" no longer labels a mixed-currency
 *    sum as PKR: the card value carries no currency prefix and the
 *    sub-line says the sum is not converted.
 * 2. Exception detail for the seeded USD invoice (INV-2026-207,
 *    CURRENCY_MISMATCH) shows evidence money in USD even though the
 *    invoice fetch is a separate query from the exception payload.
 *    The exception's own evidence carries the currency (Invoice
 *    Currency USD) and the decision section's invoice total is
 *    rendered from the exception-carried currency + total
 *    (USD 342,694.42). Note the Evidence panel itself holds no money
 *    keys for this exception (po_number / po_currency /
 *    invoice_currency only), so the exact amount is asserted on the
 *    page's "Invoice total" line, which uses the same currency.
 */
test('dashboard flagged overcharge is not labelled as a PKR total', async ({ browser }) => {
  const { ctx, page } = await pageAs(browser, 'clerk');
  try {
    await page.goto('/');
    const card = page.locator('section[aria-label="Flagged overcharge"]');
    await expect(card).toBeVisible();
    const value = (await card.locator('.metric-value').textContent()) ?? '';
    expect(value.trim()).not.toMatch(/^PKR\b/);
    await expect(card).toContainText(/not converted/i);
  } finally {
    await ctx.close();
  }
});

test('USD exception evidence shows USD amounts', async ({ browser }) => {
  const { ctx, page } = await pageAs(browser, 'approver');
  try {
    await page.goto('/exceptions?reason_code=CURRENCY_MISMATCH');
    await expect(page.getByText('INV-2026-207').first()).toBeVisible();
    // Navigate via the shared helper, not a raw text click: the
    // invoice-number text is the /invoices/… link, not the exception
    // link, and a bare click on this list can be swallowed by a
    // React Query re-render (no navigation, no error — AGENTS.md).
    await openExceptionFromInvoice(page, 'CURRENCY_MISMATCH');
    await expect(page).toHaveURL(/\/exceptions\//);
    await expect(page.getByText('Currency mismatch')).toBeVisible();
    // Evidence panel: the exception-carried currency is shown
    // (Invoice Currency USD), not a blank while the invoice loads.
    const evidence = page.locator('section[aria-label="Evidence"]');
    await expect(evidence).toContainText(/USD/);
    await expect(evidence).toContainText(/Invoice Currency/);
    // Exact USD amount: the decision section's invoice total uses
    // the same exception-carried currency + total (342,694.42 is the
    // seeded total of INV-2026-207).
    await expect(page.getByText('Invoice total USD 342,694.42')).toBeVisible();
  } finally {
    await ctx.close();
  }
});
