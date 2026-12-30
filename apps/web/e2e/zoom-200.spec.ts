import { expect, test, type Browser, type BrowserContext, type Page } from '@playwright/test';
import path from 'node:path';
import { uploadInvoice, type Role } from './helpers';

// Phase 3 (item 4): 200% zoom at a 1280px window is a 640 CSS px layout
// viewport, and WCAG 1.4.10 reflow is 320 CSS px — so this spec checks
// both widths. At each width the page must not scroll horizontally,
// its primary actions must stay visible, and headings/buttons/links/
// table cells must not clip their text.

async function pageAsZoom(
  browser: Browser,
  role: Role,
  width: number,
): Promise<{ ctx: BrowserContext; page: Page }> {
  const ctx = await browser.newContext({
    storageState: path.resolve(__dirname, '.auth', `${role}.json`),
    viewport: { width, height: 800 },
  });
  const page = await ctx.newPage();
  await page.goto('/');
  await expect(page.getByRole('heading', { name: 'Dashboard' })).toBeVisible();
  return { ctx, page };
}

async function expectNoHorizontalOverflow(page: Page, label: string) {
  const overflow = await page.evaluate(() => {
    const doc = document.documentElement;
    return { scrollWidth: doc.scrollWidth, innerWidth: window.innerWidth };
  });
  expect(
    overflow.scrollWidth,
    `${label}: horizontal overflow at ${overflow.innerWidth}px viewport ` +
      `(scrollWidth ${overflow.scrollWidth})`,
  ).toBeLessThanOrEqual(overflow.innerWidth + 1);
}

async function expectNoClippedText(page: Page, label: string) {
  const clipped = await page.evaluate(() => {
    const found: string[] = [];
    for (const el of document.querySelectorAll('h1, h2, h3, button, a, th, td, label')) {
      const html = el as HTMLElement;
      if (html.offsetParent === null) continue; // hidden
      if (html.scrollWidth > html.clientWidth + 1) {
        found.push(
          `${html.tagName.toLowerCase()} "${(html.innerText || '').trim().slice(0, 40)}" ` +
            `scrollWidth ${html.scrollWidth} > clientWidth ${html.clientWidth}`,
        );
      }
    }
    return found;
  });
  expect(clipped, `${label}: clipped text — ${clipped.join('; ')}`).toEqual([]);
}

async function expectZoomOk(page: Page, label: string) {
  // Measure the settled page: a check taken during the loading skeleton
  // would miss the tables, which are exactly what overflows at 320px.
  await page.waitForLoadState('networkidle');
  await expectNoHorizontalOverflow(page, label);
  await expectNoClippedText(page, label);
}

test('200% zoom (640px): dashboard, invoices and exceptions', async ({ browser }) => {
  const { ctx, page } = await pageAsZoom(browser, 'clerk', 640);
  try {
    await expectZoomOk(page, 'dashboard @640');
    const menu = page.getByRole('button', { name: 'Menu' });
    await expect(menu).toHaveAttribute('aria-expanded', 'false');
    await menu.click();
    await expect(page.getByRole('button', { name: /sign out/i })).toBeVisible();
    await expectZoomOk(page, 'open navigation @640');
    await menu.press('Escape');
    await expect(menu).toBeFocused();
    await expect(menu).toHaveAttribute('aria-expanded', 'false');

    await page.goto('/invoices');
    await expectZoomOk(page, 'invoices @640');
    await expect(page.getByRole('button', { name: /upload invoice/i })).toBeVisible();

    await page.goto('/exceptions');
    await expectZoomOk(page, 'exceptions @640');
  } finally {
    await ctx.close();
  }
});

test('200% zoom (640px): invoice detail', async ({ browser }) => {
  const { ctx, page } = await pageAsZoom(browser, 'clerk', 640);
  try {
    await uploadInvoice(page, 'clean-10.pdf');
    await expectZoomOk(page, 'invoice detail @640');
    await expect(page.getByRole('button', { name: /correct fields/i })).toBeVisible();
  } finally {
    await ctx.close();
  }
});

test('200% zoom (640px): login page', async ({ browser }) => {
  const ctx = await browser.newContext({ viewport: { width: 640, height: 800 } });
  const page = await ctx.newPage();
  try {
    await page.goto('/login');
    await expectZoomOk(page, 'login @640');
    await expect(page.getByRole('button', { name: /sign in/i })).toBeVisible();
  } finally {
    await ctx.close();
  }
});

test('reflow (320px): dashboard, invoices, exceptions and invoice detail', async ({
  browser,
}) => {
  const { ctx, page } = await pageAsZoom(browser, 'clerk', 320);
  try {
    await expectZoomOk(page, 'dashboard @320');
    await page.goto('/invoices');
    await expectZoomOk(page, 'invoices @320');
    await page.goto('/exceptions');
    await expectZoomOk(page, 'exceptions @320');
    // The invoice detail page carries the widest tables (7-column lines).
    // clean-11.pdf: every fixture may be uploaded only once per run —
    // a second upload of the same file is a duplicate (409, no
    // navigation). clean-1..clean-7 are taken by the older specs and
    // clean-8/9 by screen-reader.spec.ts, so this file uses clean-10/11.
    await uploadInvoice(page, 'clean-11.pdf');
    await expectZoomOk(page, 'invoice detail @320');
  } finally {
    await ctx.close();
  }
});
