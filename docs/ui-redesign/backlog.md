# PayableFix UI backlog

Small, verified UI issues found after the Calm Finance redesign shipped
(2026-11-17). Each entry states the observed behaviour, the evidence, and
the suggested fix. Entries are implemented only on founder approval; the
restricted demo stays unchanged while they are open.

## B1 — "Invoice total —" flashes on the exception detail page while the invoice loads (OPEN, minor)

- **Observed (production, 2026-11-17):** on the exception detail page, the
  Decision summary line reads "Invoice total —" until the invoice data
  arrives, for both the approver and the clerk, on E2E-1002 and INV-2026-204.
  The approval dialog on the same page showed the correct total
  (PKR 11,800.00 for INV-2026-204).
- **Cause (code):** `apps/web/app/(app)/exceptions/[id]/page.tsx` renders
  `Invoice total {formatMoney(invoice?.total, currency)}` in the Decision
  section (role-block, SoD-block, and form lines), where `invoice` comes
  from a separate `getInvoice(exception?.invoice_id)` query. While that
  query is pending, `invoice` is `undefined` and `formatMoney` returns "—"
  (`apps/web/lib/api.ts`). The dialog reads the same value, so once the
  query resolves both show the correct total — the dash is the loading
  state, not missing data.
- **Impact:** cosmetic and transient. No data is wrong and no decision is
  affected — the approval-limit check runs server-side against the real
  total, and the confirmation dialog always shows the correct total.
- **Suggested fix:** render the summary from `exception.invoice_total`,
  which `GET /exceptions/{id}` already returns, or show a loading state
  instead of a dash. Add a regression test: with the invoice query delayed,
  the summary never shows "—".
- **Source:** production verification report
  (`docs/ui-redesign/production-verification-report-2026-11-17.md`, §C.3).
