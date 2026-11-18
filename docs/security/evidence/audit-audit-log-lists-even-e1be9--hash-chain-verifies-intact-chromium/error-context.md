# Instructions

- Following Playwright test failed.
- Explain why, be concise, respect Playwright best practices.
- Provide a snippet of code with the fix, if possible.

# Test info

- Name: audit.spec.ts >> audit log lists events and the hash chain verifies intact
- Location: e2e/audit.spec.ts:9:1

# Error details

```
Error: expect(page).toHaveURL(expected) failed

Expected pattern: /\/invoices\/[0-9a-f-]+/
Received string:  "http://localhost:3000/invoices"
Timeout: 30000ms

Call log:
  - Expect "toHaveURL" with timeout 30000ms
    44 × locator resolved to <html lang="en">…</html>
       - unexpected value "http://localhost:3000/invoices"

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
  - text: "clerk@demo.test Role: AP Clerk Restricted demo"
  - button "Sign out"
- main:
  - heading "Invoices" [level=1]
  - paragraph: Upload, search, and review supplier invoices.
  - button "Download CSV"
  - region "Upload an invoice":
    - heading "Upload an invoice" [level=2]
    - text: Drop a file here, or choose one PDF, PNG, JPG or TXT, max 10 MB. Text-layer PDFs and TXT files are read automatically; scanned PDFs, PNG, and JPG images have no text to read, so they are saved for manual entry.
    - button "Invoice file (PDF, PNG, JPG or TXT, max 10 MB)"
    - paragraph:
      - text: clean-6.pdf · 1.9 KB
      - button "Remove clean-6.pdf": Remove
    - button "Upload invoice"
  - region "Filter invoices":
    - text: Status
    - combobox "Status":
      - option "All statuses" [selected]
      - option "Matched"
      - option "Exception"
      - option "Approved"
      - option "Rejected"
      - option "Posted"
      - option "Failed"
      - option "Extracting"
    - text: Search
    - searchbox "Search"
    - text: Sort
    - combobox "Sort":
      - option "Newest first" [selected]
      - option "Oldest first"
    - button "More filters"
  - paragraph: Showing 22 invoices.
  - table:
    - rowgroup:
      - row "Invoice Vendor Date Total Status":
        - columnheader "Invoice"
        - columnheader "Vendor"
        - columnheader "Date"
        - columnheader "Total"
        - columnheader "Status"
    - rowgroup:
      - row "INV-2026-100 Alpha Steel Ltd Nov 2, 2026 PKR 142,808.32 Matched":
        - cell "INV-2026-100":
          - link "INV-2026-100":
            - /url: /invoices/99309ed1-af2d-59b1-91e5-9050b4adf6ba
        - cell "Alpha Steel Ltd"
        - cell "Nov 2, 2026"
        - cell "PKR 142,808.32"
        - cell "Matched"
      - row "INV-2026-101 Lahore Textiles (Pvt) Ltd Nov 2, 2026 PKR 91,144.38 Matched":
        - cell "INV-2026-101":
          - link "INV-2026-101":
            - /url: /invoices/c5d679bf-d947-5052-87b7-603d25b1f089
        - cell "Lahore Textiles (Pvt) Ltd"
        - cell "Nov 2, 2026"
        - cell "PKR 91,144.38"
        - cell "Matched"
      - row "INV-2026-102 Karachi Cement Suppliers Nov 2, 2026 PKR 130,017.12 Matched":
        - cell "INV-2026-102":
          - link "INV-2026-102":
            - /url: /invoices/5447e284-6978-5e36-b1e5-1f0dc06c5d01
        - cell "Karachi Cement Suppliers"
        - cell "Nov 2, 2026"
        - cell "PKR 130,017.12"
        - cell "Matched"
      - row "INV-2026-103 Punjab Packaging Co Nov 2, 2026 PKR 90,061.14 Matched":
        - cell "INV-2026-103":
          - link "INV-2026-103":
            - /url: /invoices/cfaf8948-0471-5622-bafa-eb53ab26a337
        - cell "Punjab Packaging Co"
        - cell "Nov 2, 2026"
        - cell "PKR 90,061.14"
        - cell "Matched"
      - row "INV-2026-104 Indus Electronics Nov 2, 2026 PKR 343,060.22 Matched":
        - cell "INV-2026-104":
          - link "INV-2026-104":
            - /url: /invoices/d97fe931-ad22-5bd0-b5fb-170c45f93e01
        - cell "Indus Electronics"
        - cell "Nov 2, 2026"
        - cell "PKR 343,060.22"
        - cell "Matched"
      - row "INV-2026-105 Ravi River Logistics Nov 2, 2026 PKR 235,935.10 Matched":
        - cell "INV-2026-105":
          - link "INV-2026-105":
            - /url: /invoices/580dbcd7-50b4-5c5f-95f7-53f387ac940e
        - cell "Ravi River Logistics"
        - cell "Nov 2, 2026"
        - cell "PKR 235,935.10"
        - cell "Matched"
      - row "INV-2026-106 Chenab Foods Ltd Nov 2, 2026 PKR 171,843.40 Matched":
        - cell "INV-2026-106":
          - link "INV-2026-106":
            - /url: /invoices/0be82e7f-b3db-5675-b115-605caf1f9f13
        - cell "Chenab Foods Ltd"
        - cell "Nov 2, 2026"
        - cell "PKR 171,843.40"
        - cell "Matched"
      - row "INV-2026-107 Bolton Market Traders Nov 2, 2026 PKR 84,814.86 Matched":
        - cell "INV-2026-107":
          - link "INV-2026-107":
            - /url: /invoices/2d5e6e2a-3b13-5b46-9d6d-253a3a647daa
        - cell "Bolton Market Traders"
        - cell "Nov 2, 2026"
        - cell "PKR 84,814.86"
        - cell "Matched"
      - row "INV-2026-100 Alpha Steel Ltd Nov 2, 2026 PKR 142,808.32 Exception":
        - cell "INV-2026-100":
          - link "INV-2026-100":
            - /url: /invoices/9573bc28-46a4-570b-a142-692dac0bf9ea
        - cell "Alpha Steel Ltd"
        - cell "Nov 2, 2026"
        - cell "PKR 142,808.32"
        - cell "Exception"
      - row "INV-2026-202 Gulberg Office Supplies Nov 2, 2026 PKR 448,993.00 Exception":
        - cell "INV-2026-202":
          - link "INV-2026-202":
            - /url: /invoices/0074ec90-2d51-5eb6-aed0-a4fc7d4a037e
        - cell "Gulberg Office Supplies"
        - cell "Nov 2, 2026"
        - cell "PKR 448,993.00"
        - cell "Exception"
      - row "INV-2026-203 Faisalabad Spinners Nov 2, 2026 PKR 286,970.98 Exception":
        - cell "INV-2026-203":
          - link "INV-2026-203":
            - /url: /invoices/ccce18a6-8fb7-517a-9a6b-f75f85e241b6
        - cell "Faisalabad Spinners"
        - cell "Nov 2, 2026"
        - cell "PKR 286,970.98"
        - cell "Exception"
      - row "INV-2026-204 Not identified Nov 2, 2026 PKR 11,800.00 Exception":
        - cell "INV-2026-204":
          - link "INV-2026-204":
            - /url: /invoices/2ce3cb2e-c1d7-53c8-952d-f1cc4b765400
        - cell "Not identified"
        - cell "Nov 2, 2026"
        - cell "PKR 11,800.00"
        - cell "Exception"
      - row "INV-2026-205 Multan Agro Traders Nov 2, 2026 PKR 406,202.02 Exception":
        - cell "INV-2026-205":
          - link "INV-2026-205":
            - /url: /invoices/12a3536b-ef08-5ae0-ba8f-5e1f09523726
        - cell "Multan Agro Traders"
        - cell "Nov 2, 2026"
        - cell "PKR 406,202.02"
        - cell "Exception"
      - row "INV-2026-206 Peshawar Timber Co Nov 2, 2026 PKR 515,208.06 Exception":
        - cell "INV-2026-206":
          - link "INV-2026-206":
            - /url: /invoices/aeee053e-b1c7-53a0-9d90-2d5c40357d59
        - cell "Peshawar Timber Co"
        - cell "Nov 2, 2026"
        - cell "PKR 515,208.06"
        - cell "Exception"
      - row "INV-2026-207 Hyderabad Pharma Distributors Nov 2, 2026 USD 342,694.42 Exception":
        - cell "INV-2026-207":
          - link "INV-2026-207":
            - /url: /invoices/957dffec-bed0-5f39-8af0-3395cbae0194
        - cell "Hyderabad Pharma Distributors"
        - cell "Nov 2, 2026"
        - cell "USD 342,694.42"
        - cell "Exception"
      - row "INV-2026-208 Rawalpindi Auto Parts Nov 2, 2026 PKR 548,547.78 Exception":
        - cell "INV-2026-208":
          - link "INV-2026-208":
            - /url: /invoices/86299484-7331-5e51-b77c-d6555424fd87
        - cell "Rawalpindi Auto Parts"
        - cell "Nov 2, 2026"
        - cell "PKR 548,547.78"
        - cell "Exception"
      - row "CN-2026-001 Sialkot Sports Goods Nov 2, 2026 PKR -201,231.30 Matched":
        - cell "CN-2026-001":
          - link "CN-2026-001":
            - /url: /invoices/c28b5aa1-a999-5e1d-beec-ba62a57aa487
        - cell "Sialkot Sports Goods"
        - cell "Nov 2, 2026"
        - cell "PKR -201,231.30"
        - cell "Matched"
      - row "INV-2026-209 Peshawar Timber Co Nov 2, 2026 PKR 638,641.72 Exception":
        - cell "INV-2026-209":
          - link "INV-2026-209":
            - /url: /invoices/214a3bfe-43b6-56b7-b818-b3b535179249
        - cell "Peshawar Timber Co"
        - cell "Nov 2, 2026"
        - cell "PKR 638,641.72"
        - cell "Exception"
      - row "INV-2026-210 Alpha Steel Ltd Nov 2, 2026 PKR 58,411.18 Matched":
        - cell "INV-2026-210":
          - link "INV-2026-210":
            - /url: /invoices/94389902-f08b-5e60-b8fa-b2cf8e538483
        - cell "Alpha Steel Ltd"
        - cell "Nov 2, 2026"
        - cell "PKR 58,411.18"
        - cell "Matched"
      - row "INV-2026-211 Bahawalpur Cotton Ginners Nov 2, 2026 PKR 241,029.16 Matched":
        - cell "INV-2026-211":
          - link "INV-2026-211":
            - /url: /invoices/0324deed-4a33-51d2-8a18-010eab698f6d
        - cell "Bahawalpur Cotton Ginners"
        - cell "Nov 2, 2026"
        - cell "PKR 241,029.16"
        - cell "Matched"
      - row "INV-2026-201 Quetta Marble Works Nov 2, 2026 PKR 578,743.98 Rejected":
        - cell "INV-2026-201":
          - link "INV-2026-201":
            - /url: /invoices/2a44812a-7343-52a2-8579-5c8e5b0016b2
        - cell "Quetta Marble Works"
        - cell "Nov 2, 2026"
        - cell "PKR 578,743.98"
        - cell "Rejected"
      - row "INV-2026-200 Saddar Hardware House Nov 2, 2026 PKR 213,247.00 Posted":
        - cell "INV-2026-200":
          - link "INV-2026-200":
            - /url: /invoices/765e90fb-72c2-57d7-ab0e-76876a268c20
        - cell "Saddar Hardware House"
        - cell "Nov 2, 2026"
        - cell "PKR 213,247.00"
        - cell "Posted"
  - button "Previous" [disabled]
  - button "Next" [disabled]
- status
- alert
```

# Test source

```ts
  1   | import { expect, type Browser, type BrowserContext, type Page } from '@playwright/test';
  2   | import path from 'node:path';
  3   | 
  4   | import { reasonLabel } from '../lib/reasons';
  5   | 
  6   | export const CLERK = { email: 'clerk@demo.test', password: 'demo1234' };
  7   | export const APPROVER = { email: 'approver@demo.test', password: 'demo1234' };
  8   | export const VIEWER = { email: 'viewer@demo.test', password: 'demo1234' };
  9   | 
  10  | export type Role = 'clerk' | 'approver' | 'viewer';
  11  | 
  12  | /**
  13  |  * Open a page already signed in as `role`, reusing the session saved by
  14  |  * auth.setup.ts. Do NOT call the UI login here: the API rate-limits
  15  |  * logins (5 per 60s), and a login per test would trip it.
  16  |  */
  17  | export async function pageAs(
  18  |   browser: Browser,
  19  |   role: Role,
  20  | ): Promise<{ ctx: BrowserContext; page: Page }> {
  21  |   const ctx = await browser.newContext({
  22  |     storageState: path.resolve(__dirname, '.auth', `${role}.json`),
  23  |   });
  24  |   const page = await ctx.newPage();
  25  |   await page.goto('/');
  26  |   await expect(page.getByRole('heading', { name: 'Dashboard' })).toBeVisible();
  27  |   return { ctx, page };
  28  | }
  29  | 
  30  | /** UI login (rate-limited): only login.spec.ts uses this. */
  31  | export async function login(page: Page, user: { email: string; password: string }) {
  32  |   await page.goto('/login');
  33  |   await page.getByLabel('Email').fill(user.email);
  34  |   // Exact: the show/hide password toggle is also labelled "*password".
  35  |   await page.getByLabel('Password', { exact: true }).fill(user.password);
  36  |   await page.getByRole('button', { name: /sign in/i }).click();
  37  |   await expect(page.getByRole('heading', { name: 'Dashboard' })).toBeVisible();
  38  | }
  39  | 
  40  | export async function logout(page: Page) {
  41  |   await page.getByRole('button', { name: /sign out/i }).click();
  42  |   await expect(page).toHaveURL(/\/login/);
  43  | }
  44  | 
  45  | /** Upload a fixture PDF from the Invoices page; returns the invoice id. */
  46  | export async function uploadInvoice(page: Page, fixture: string): Promise<string> {
  47  |   await page.goto('/invoices');
  48  |   const fileInput = page.locator(
  49  |     'section[aria-label="Upload an invoice"] input[type="file"]',
  50  |   );
  51  |   await fileInput.setInputFiles(path.resolve(__dirname, 'fixtures', fixture));
  52  |   await page.getByRole('button', { name: /upload invoice/i }).click();
  53  |   // 30s, not the 10s default: the first navigation to /invoices/[id] after
  54  |   // a fresh `next dev` start (or after [id]/page.tsx changed) cold-compiles
  55  |   // that route, which took ~9s on this VM and tripped the default timeout
  56  |   // even though the upload itself had already returned 202. A failed
  57  |   // upload still surfaces inline (uploadError) and never navigates, so
  58  |   // the longer window does not mask an app failure.
> 59  |   await expect(page).toHaveURL(/\/invoices\/[0-9a-f-]+/, { timeout: 30000 });
      |                      ^ Error: expect(page).toHaveURL(expected) failed
  60  |   return page.url().split('/invoices/')[1];
  61  | }
  62  | 
  63  | /** On an invoice detail page, set Total so it no longer adds up. */
  64  | export async function forceTotalMismatch(page: Page, badTotal = '12000.00') {
  65  |   await page.getByRole('button', { name: /correct fields/i }).click();
  66  |   const total = page.getByLabel('Total', { exact: true });
  67  |   await total.fill(badTotal);
  68  |   await page.getByRole('button', { name: /save corrections/i }).click();
  69  |   // Two "Total mismatch" nodes exist once the Exceptions list refreshes
  70  |   // (match table cell + link), so assert on the first.
  71  |   await expect(page.getByText('Total mismatch').first()).toBeVisible();
  72  | }
  73  | 
  74  | /** Open the given exception from the invoice detail page.
  75  |  *  `reason` is the engine reason code (e.g. TOTAL_MISMATCH); the UI
  76  |  *  shows the readable label, so the link is found by that label. */
  77  | export async function openExceptionFromInvoice(page: Page, reason: string) {
  78  |   const label = reasonLabel(reason);
  79  |   // Wait for the link itself, not just the reason text: after a
  80  |   // correction the match table re-renders first and the Exceptions
  81  |   // list a beat later, and clicking a link that React Query is about
  82  |   // to replace can land on a detached node with no navigation.
  83  |   const link = page.getByRole('link', { name: label }).first();
  84  |   await expect(link).toBeVisible();
  85  |   // Retry the click: the list can re-render between the visibility
  86  |   // check and the click, swallowing it (audit.spec failed this way
  87  |   // once — the click landed, the URL never changed, no error). Each
  88  |   // attempt re-resolves the link, so a replaced node is re-found.
  89  |   // The click itself gets a short timeout: on a slow run the link can
  90  |   // stay unstable for 30 s (invoice polling + match re-run after a
  91  |   // correction), and one unbounded click would eat the whole test
  92  |   // budget before the retry loop ever runs (audit.spec, full suite
  93  |   // 2026-11-17). A failed click falls through to the next attempt.
  94  |   for (let attempt = 0; attempt < 3; attempt++) {
  95  |     try {
  96  |       await link.click({ timeout: 5000 });
  97  |       await page.waitForURL(/\/exceptions\/[0-9a-f-]+/, { timeout: 5000 });
  98  |       return;
  99  |     } catch {
  100 |       // The click can land after the wait gives up (slow navigation):
  101 |       // check the URL first, or the re-check runs on the exception
  102 |       // page, where no such link exists. The navigation can also land
  103 |       // between that check and the re-check, so if the link check
  104 |       // then fails, look at the URL once more before giving up
  105 |       // (fix-screenshots.spec hit this race on a cold run, 2026-11-17).
  106 |       if (/\/exceptions\/[0-9a-f-]+/.test(page.url())) return;
  107 |       try {
  108 |         await expect(link).toBeVisible();
  109 |       } catch (err) {
  110 |         if (/\/exceptions\/[0-9a-f-]+/.test(page.url())) return;
  111 |         throw err;
  112 |       }
  113 |     }
  114 |   }
  115 |   await expect(page).toHaveURL(/\/exceptions\/[0-9a-f-]+/, { timeout: 10000 });
  116 | }
  117 | 
```