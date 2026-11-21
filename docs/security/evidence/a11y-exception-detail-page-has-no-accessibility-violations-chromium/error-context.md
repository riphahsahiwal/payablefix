# Instructions

- Following Playwright test failed.
- Explain why, be concise, respect Playwright best practices.
- Provide a snippet of code with the fix, if possible.

# Test info

- Name: a11y.spec.ts >> exception detail page has no accessibility violations
- Location: e2e/a11y.spec.ts:55:1

# Error details

```
Error: expect(page).toHaveURL(expected) failed

Expected pattern: /\/exceptions\/[0-9a-f-]{36}/
Received string:  "http://localhost:3000/exceptions"
Timeout: 10000ms

Call log:
  - Expect "toHaveURL" with timeout 10000ms
    18 × locator resolved to <html lang="en">…</html>
       - unexpected value "http://localhost:3000/exceptions"

```

```yaml
- link "Skip to main content":
  - /url: "#main-content"
- complementary "Main navigation":
  - button "Collapse sidebar" [expanded]
  - text: PayableFix Invoice exception management
  - navigation:
    - link "Dashboard":
      - /url: /
    - link "Invoices":
      - /url: /invoices
    - link "Exceptions":
      - /url: /exceptions
    - link "Approvals":
      - /url: /approvals
    - link "Master data":
      - /url: /master-data
    - link "Audit log":
      - /url: /audit
    - link "Settings":
      - /url: /settings
  - text: "approver@demo.test Role: Approver Approval limit: PKR 500,000.00 Restricted demo"
  - button "Sign out"
- main:
  - heading "Exceptions" [level=1]
  - paragraph: "Keyboard: J/K move · A approve · R reject · / search. Every decision needs a reason and is written to the audit log."
  - region "Filters":
    - text: Status
    - combobox "Status":
      - option "Open" [selected]
      - option "All"
      - option "Approved"
      - option "Rejected"
    - text: Reason
    - combobox "Reason":
      - option "All reasons" [selected]
      - option "Duplicate invoice"
      - option "Vendor unknown"
      - option "PO not found"
      - option "PO closed"
      - option "Quantity exceeds GRN"
      - option "Price above PO"
      - option "Price above contract"
      - option "Tax mismatch"
      - option "Total mismatch"
      - option "Currency mismatch"
      - option "Low-confidence field"
    - text: Search ( / )
    - searchbox "Search ( / )"
  - paragraph: Showing 10 open exceptions.
  - table:
    - rowgroup:
      - row "Reason Severity Invoice Variance Status":
        - columnheader "Reason"
        - columnheader "Severity"
        - columnheader "Invoice"
        - columnheader "Variance"
        - columnheader "Status"
    - rowgroup:
      - row "Duplicate invoice High INV-2026-100 — Open" [selected]:
        - cell "Duplicate invoice":
          - link "Duplicate invoice":
            - /url: /exceptions/2980431e-ed36-4534-abaf-2c199346f7f5
        - cell "High"
        - cell "INV-2026-100":
          - link "INV-2026-100":
            - /url: /invoices/9573bc28-46a4-570b-a142-692dac0bf9ea
        - cell "—"
        - cell "Open"
      - row "Tax mismatch High INV-2026-202 PKR -1,000.00 Open":
        - cell "Tax mismatch":
          - link "Tax mismatch":
            - /url: /exceptions/686d0867-d3b2-4133-bc1c-65506aa7b0ac
        - cell "High"
        - cell "INV-2026-202":
          - link "INV-2026-202":
            - /url: /invoices/0074ec90-2d51-5eb6-aed0-a4fc7d4a037e
        - cell "PKR -1,000.00"
        - cell "Open"
      - row "Total mismatch High INV-2026-203 PKR 100.00 Open":
        - cell "Total mismatch":
          - link "Total mismatch":
            - /url: /exceptions/3517dfc0-fc89-44ad-9b4e-034ee0cbd4a4
        - cell "High"
        - cell "INV-2026-203":
          - link "INV-2026-203":
            - /url: /invoices/ccce18a6-8fb7-517a-9a6b-f75f85e241b6
        - cell "PKR 100.00"
        - cell "Open"
      - row "Vendor unknown Medium INV-2026-204 — Open":
        - cell "Vendor unknown":
          - link "Vendor unknown":
            - /url: /exceptions/2a679ecf-a93c-4147-9414-fb332c042390
        - cell "Medium"
        - cell "INV-2026-204":
          - link "INV-2026-204":
            - /url: /invoices/2ce3cb2e-c1d7-53c8-952d-f1cc4b765400
        - cell "—"
        - cell "Open"
      - row "PO not found Medium INV-2026-204 — Open":
        - cell "PO not found":
          - link "PO not found":
            - /url: /exceptions/9e59b209-8211-4dea-ac14-4ee30958b04d
        - cell "Medium"
        - cell "INV-2026-204":
          - link "INV-2026-204":
            - /url: /invoices/2ce3cb2e-c1d7-53c8-952d-f1cc4b765400
        - cell "—"
        - cell "Open"
      - row "PO not found Medium INV-2026-205 — Open":
        - cell "PO not found":
          - link "PO not found":
            - /url: /exceptions/2548b90a-2437-4054-ad32-72c0caa46356
        - cell "Medium"
        - cell "INV-2026-205":
          - link "INV-2026-205":
            - /url: /invoices/12a3536b-ef08-5ae0-ba8f-5e1f09523726
        - cell "—"
        - cell "Open"
      - row "PO closed Medium INV-2026-206 — Open":
        - cell "PO closed":
          - link "PO closed":
            - /url: /exceptions/d4a527cf-c563-484a-baf8-f43676478da4
        - cell "Medium"
        - cell "INV-2026-206":
          - link "INV-2026-206":
            - /url: /invoices/aeee053e-b1c7-53a0-9d90-2d5c40357d59
        - cell "—"
        - cell "Open"
      - row "Currency mismatch Medium INV-2026-207 — Open":
        - cell "Currency mismatch":
          - link "Currency mismatch":
            - /url: /exceptions/81d39389-8018-4936-9edc-b936b9c69b2a
        - cell "Medium"
        - cell "INV-2026-207":
          - link "INV-2026-207":
            - /url: /invoices/957dffec-bed0-5f39-8af0-3395cbae0194
        - cell "—"
        - cell "Open"
      - row "Low-confidence field Low INV-2026-208 — Open":
        - cell "Low-confidence field":
          - link "Low-confidence field":
            - /url: /exceptions/ffdd54b3-4ef2-4b59-b593-c5a7577a0830
        - cell "Low"
        - cell "INV-2026-208":
          - link "INV-2026-208":
            - /url: /invoices/86299484-7331-5e51-b77c-d6555424fd87
        - cell "—"
        - cell "Open"
      - row "Price above PO Medium INV-2026-209 PKR 10,852.80 Open":
        - cell "Price above PO":
          - link "Price above PO":
            - /url: /exceptions/42c2438d-b0df-461d-84fb-e881b4f59971
        - cell "Medium"
        - cell "INV-2026-209":
          - link "INV-2026-209":
            - /url: /invoices/214a3bfe-43b6-56b7-b818-b3b535179249
        - cell "PKR 10,852.80"
        - cell "Open"
  - form "Decide selected exception":
    - 'heading "Decide: Duplicate invoice" [level=2]'
    - paragraph: Invoice INV-2026-100 · Your approval limit is PKR 500,000.00.
    - heading "Rule-based explanation" [level=3]
    - paragraph: Invoice INV-2026-100 matches an earlier invoice with the same number and total PKR 142,808.32.
    - paragraph: "Source: rule-based template — no AI model ran."
    - group "Decision":
      - button "Approve (A)"
      - button "Reject (R)"
      - link "Full detail":
        - /url: /exceptions/2980431e-ed36-4534-abaf-2c199346f7f5
    - text: Reason (required)
    - textbox "Reason (required)"
    - button "Review decision" [disabled]
- status
- alert
```

# Test source

```ts
  1   | import AxeBuilder from '@axe-core/playwright';
  2   | import { expect, test, type Page } from '@playwright/test';
  3   | import { pageAs } from './helpers';
  4   | 
  5   | // Phase 2 P4 (2026-11-15): the manual review found the app's pages
  6   | // each rendered their own <main> inside the Shell's <main> (duplicate
  7   | // + nested main landmarks, axe "moderate"). The suite now asserts ZERO
  8   | // violations at any impact on the covered pages, so a regression fails
  9   | // here instead of waiting for the next manual review.
  10  | async function expectNoViolations(page: Page) {
  11  |   const results = await new AxeBuilder({ page }).analyze();
  12  |   expect(results.violations).toEqual([]);
  13  | }
  14  | 
  15  | test('dashboard has no accessibility violations', async ({ browser }) => {
  16  |   const { ctx, page } = await pageAs(browser, 'clerk');
  17  |   try {
  18  |     await expectNoViolations(page);
  19  |   } finally {
  20  |     await ctx.close();
  21  |   }
  22  | });
  23  | 
  24  | test('invoices page has no accessibility violations', async ({ browser }) => {
  25  |   const { ctx, page } = await pageAs(browser, 'clerk');
  26  |   try {
  27  |     await page.goto('/invoices');
  28  |     await expectNoViolations(page);
  29  |   } finally {
  30  |     await ctx.close();
  31  |   }
  32  | });
  33  | 
  34  | test('exceptions page has no accessibility violations', async ({ browser }) => {
  35  |   const { ctx, page } = await pageAs(browser, 'approver');
  36  |   try {
  37  |     await page.goto('/exceptions');
  38  |     await expectNoViolations(page);
  39  |   } finally {
  40  |     await ctx.close();
  41  |   }
  42  | });
  43  | 
  44  | test('login page has no accessibility violations', async ({ browser }) => {
  45  |   const ctx = await browser.newContext();
  46  |   const page = await ctx.newPage();
  47  |   try {
  48  |     await page.goto('/login');
  49  |     await expectNoViolations(page);
  50  |   } finally {
  51  |     await ctx.close();
  52  |   }
  53  | });
  54  | 
  55  | test('exception detail page has no accessibility violations', async ({ browser }) => {
  56  |   const { ctx, page } = await pageAs(browser, 'approver');
  57  |   try {
  58  |     await page.goto('/exceptions');
  59  |     // The seeded dev DB always has open exceptions; open the first.
  60  |     await page.locator('table tbody tr').first().locator('a').first().click();
> 61  |     await expect(page).toHaveURL(/\/exceptions\/[0-9a-f-]{36}/);
      |                        ^ Error: expect(page).toHaveURL(expected) failed
  62  |     // The explanation heading only renders once the detail loads.
  63  |     await expect(page.getByText(/Rule-based explanation|AI-generated explanation/)).toBeVisible();
  64  |     await expectNoViolations(page);
  65  |   } finally {
  66  |     await ctx.close();
  67  |   }
  68  | });
  69  | 
  70  | test('approvals page has no accessibility violations', async ({ browser }) => {
  71  |   const { ctx, page } = await pageAs(browser, 'approver');
  72  |   try {
  73  |     await page.goto('/approvals');
  74  |     await expect(page.getByRole('heading', { name: 'Approvals' })).toBeVisible();
  75  |     await expectNoViolations(page);
  76  |   } finally {
  77  |     await ctx.close();
  78  |   }
  79  | });
  80  | 
  81  | // Dark mode: the design tokens switch under
  82  | // @media (prefers-color-scheme: dark), so the same pages get a
  83  | // second axe pass with the dark scheme emulated.
  84  | test('dashboard has no accessibility violations in dark mode', async ({ browser }) => {
  85  |   const { ctx, page } = await pageAs(browser, 'clerk');
  86  |   try {
  87  |     await page.emulateMedia({ colorScheme: 'dark' });
  88  |     await page.reload();
  89  |     await expect(page.getByRole('heading', { name: 'Dashboard' })).toBeVisible();
  90  |     await expectNoViolations(page);
  91  |   } finally {
  92  |     await ctx.close();
  93  |   }
  94  | });
  95  | 
  96  | test('invoices page has no accessibility violations in dark mode', async ({ browser }) => {
  97  |   const { ctx, page } = await pageAs(browser, 'clerk');
  98  |   try {
  99  |     await page.emulateMedia({ colorScheme: 'dark' });
  100 |     await page.goto('/invoices');
  101 |     await expect(page.getByRole('heading', { name: 'Invoices' })).toBeVisible();
  102 |     await expectNoViolations(page);
  103 |   } finally {
  104 |     await ctx.close();
  105 |   }
  106 | });
  107 | 
  108 | test('login page has no accessibility violations in dark mode', async ({ browser }) => {
  109 |   const ctx = await browser.newContext();
  110 |   const page = await ctx.newPage();
  111 |   try {
  112 |     await page.emulateMedia({ colorScheme: 'dark' });
  113 |     await page.goto('/login');
  114 |     await expect(page.getByRole('heading', { name: /PayableFix/ })).toBeVisible();
  115 |     await expectNoViolations(page);
  116 |   } finally {
  117 |     await ctx.close();
  118 |   }
  119 | });
  120 | 
```