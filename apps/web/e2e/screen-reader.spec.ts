import { expect, test, type Page } from '@playwright/test';
import {
  forceTotalMismatch,
  openExceptionFromInvoice,
  pageAs,
  uploadInvoice,
} from './helpers';

// Phase 3 (item 4): what a screen reader consumes is the accessibility
// tree, so this spec audits the tree directly — every interactive
// control and heading must announce a name, heading levels must not
// skip, and there must be exactly one `main` landmark — plus a Tab
// walk that records what would be announced at each stop. A live
// NVDA/VoiceOver walkthrough by a person is still owed (no screen
// reader runs on this VM); see docs/accessibility-review.md.
//
// NOTE: Playwright 1.65 removed page.accessibility.snapshot(), so the
// tree comes from page.ariaSnapshotJSON() — the same tree, as JSON.
// NOTE: `status` and `alert` live regions are deliberately NOT in the
// named-role set: Playwright computes an empty accessible name for
// them (verified live 2026-11-14, see AGENTS.md), but their text is
// still in the tree and is what a screen reader announces.

type AxNode = {
  role: string;
  name?: string;
  level?: number;
  children?: (AxNode | string)[];
};

const NAMED_ROLES = new Set([
  'button',
  'link',
  'textbox',
  'searchbox',
  'checkbox',
  'combobox',
  'spinbutton',
  'radio',
  'slider',
  'menuitem',
  'tab',
  'heading',
  'img',
  'switch',
]);

function auditTree(
  node: AxNode | string,
  problems: string[],
  headings: number[],
  state: { mains: number },
) {
  if (typeof node === 'string') return; // text node, no role to audit
  if (NAMED_ROLES.has(node.role) && !(node.name ?? '').trim()) {
    problems.push(`unnamed ${node.role}`);
  }
  if (node.role === 'heading') headings.push(node.level ?? 0);
  if (node.role === 'main') state.mains += 1;
  for (const child of node.children ?? []) {
    auditTree(child, problems, headings, state);
  }
}

async function expectReadableTree(page: Page, label: string) {
  const nodes = (await page.ariaSnapshotJSON()) as AxNode[];
  expect(nodes.length, `${label}: no accessibility tree`).toBeGreaterThan(0);
  const problems: string[] = [];
  const headings: number[] = [];
  const state = { mains: 0 };
  for (const node of nodes) auditTree(node, problems, headings, state);
  expect(problems, `${label}: ${problems.join('; ')}`).toEqual([]);
  expect(state.mains, `${label}: expected exactly one main landmark`).toBe(1);
  expect(headings.length, `${label}: expected at least one heading`).toBeGreaterThan(0);
  expect(headings[0], `${label}: first heading must be h1`).toBe(1);
  for (let i = 1; i < headings.length; i += 1) {
    expect(
      headings[i] - headings[i - 1],
      `${label}: heading level jumps ${headings[i - 1]} -> ${headings[i]}`,
    ).toBeLessThanOrEqual(1);
  }
}

/** What a screen reader would announce for the focused element. */
async function focusedAnnouncement(page: Page): Promise<string | null> {
  return page.evaluate(() => {
    const el = document.activeElement as HTMLElement | null;
    if (!el || el === document.body) return null;
    // The Next.js dev overlay portal is focusable in `next dev` only —
    // production builds do not render it — so it is not a real stop.
    if (el.tagName.toLowerCase() === 'nextjs-portal') return '__SKIP__';
    const labelledBy = el.getAttribute('aria-labelledby');
    const byId =
      labelledBy &&
      document
        .getElementById(labelledBy)
        ?.textContent?.trim()
        .replace(/\s+/g, ' ');
    const labelFor =
      el.id &&
      document
        .querySelector(`label[for="${el.id}"]`)
        ?.textContent?.trim()
        .replace(/\s+/g, ' ');
    const name =
      el.getAttribute('aria-label') ||
      byId ||
      labelFor ||
      el.closest('label')?.textContent?.trim().replace(/\s+/g, ' ') ||
      (el.innerText || el.textContent || '').trim().replace(/\s+/g, ' ') ||
      (el as HTMLInputElement).placeholder ||
      (el as HTMLInputElement).value ||
      '';
    return name ? `${el.tagName.toLowerCase()}: ${name.slice(0, 80)}` : '';
  });
}

async function tabStops(page: Page, maxTabs = 40): Promise<string[]> {
  await page.evaluate(() => (document.activeElement as HTMLElement | null)?.blur());
  const stops: string[] = [];
  for (let i = 0; i < maxTabs; i += 1) {
    await page.keyboard.press('Tab');
    const stop = await focusedAnnouncement(page);
    if (stop === null) break; // focus wrapped back to body
    if (stop === '__SKIP__') continue; // dev-only Next.js portal
    stops.push(stop);
  }
  return stops;
}

test('dashboard accessibility tree is screen-reader readable', async ({ browser }) => {
  const { ctx, page } = await pageAs(browser, 'clerk');
  try {
    await expectReadableTree(page, 'dashboard');
  } finally {
    await ctx.close();
  }
});

test('invoices page accessibility tree is screen-reader readable', async ({ browser }) => {
  const { ctx, page } = await pageAs(browser, 'clerk');
  try {
    await page.goto('/invoices');
    await expectReadableTree(page, 'invoices');
  } finally {
    await ctx.close();
  }
});

test('exceptions page accessibility tree is screen-reader readable', async ({ browser }) => {
  const { ctx, page } = await pageAs(browser, 'approver');
  try {
    await page.goto('/exceptions');
    await expectReadableTree(page, 'exceptions');
  } finally {
    await ctx.close();
  }
});

test('login page accessibility tree is screen-reader readable', async ({ browser }) => {
  const ctx = await browser.newContext();
  const page = await ctx.newPage();
  try {
    await page.goto('/login');
    await expectReadableTree(page, 'login');
  } finally {
    await ctx.close();
  }
});

test('invoice detail accessibility tree is screen-reader readable', async ({ browser }) => {
  const { ctx, page } = await pageAs(browser, 'clerk');
  try {
    // clean-8/9: each fixture may be uploaded only once per run (a
    // second upload is a duplicate, 409). clean-1..clean-7 are taken
    // by the older specs; see zoom-200.spec.ts.
    await uploadInvoice(page, 'clean-8.pdf');
    await expectReadableTree(page, 'invoice detail');
  } finally {
    await ctx.close();
  }
});

test('exception detail accessibility tree is screen-reader readable', async ({ browser }) => {
  const { ctx, page } = await pageAs(browser, 'clerk');
  try {
    await uploadInvoice(page, 'clean-9.pdf');
    await forceTotalMismatch(page);
    await openExceptionFromInvoice(page, 'TOTAL_MISMATCH');
    await expectReadableTree(page, 'exception detail');
  } finally {
    await ctx.close();
  }
});

test('dashboard Tab order announces every stop, nav first', async ({ browser }) => {
  const { ctx, page } = await pageAs(browser, 'clerk');
  try {
    const stops = await tabStops(page);
    expect(stops.length).toBeGreaterThanOrEqual(8);
    for (const stop of stops) {
      const name = stop.split(': ').slice(1).join(': ');
      expect(name.trim(), `Tab stop with no announcement: ${stop}`).not.toBe('');
    }
    // The sidebar navigation comes first in DOM order, so a screen
    // reader user meets the nav before the page content.
    const firstNav = stops.findIndex((s) => /dashboard/i.test(s));
    expect(firstNav, 'Dashboard nav link not reachable by Tab').toBeGreaterThanOrEqual(0);
    expect(firstNav).toBeLessThan(4);
    expect(
      stops.some((s) => /sign out/i.test(s)),
      'Sign out not reachable by Tab',
    ).toBe(true);
  } finally {
    await ctx.close();
  }
});

// Phase 4a (FR-18): the login page gained a "Forgot password?" link
// (the password-recovery entry point). The design-system redesign
// (2026-11-29) added a "Create one" register link after it — the
// backend has no sign-up yet, but the static /register page is
// reachable. Task 7 (evaluation, 2026-11-29) added a "Redeem it"
// invite link after that. The tab order is now seven stops, in this
// order, by design.
test('login Tab order is email, password, show password, sign in, forgot password, create one, redeem it', async ({ browser }) => {
  const ctx = await browser.newContext();
  const page = await ctx.newPage();
  try {
    await page.goto('/login');
    const stops = await tabStops(page);
    expect(stops.length).toBe(7);
    expect(stops[0]).toMatch(/email/i);
    expect(stops[1]).toMatch(/password/i);
    expect(stops[2]).toMatch(/show password/i);
    expect(stops[3]).toMatch(/sign in/i);
    expect(stops[4]).toMatch(/forgot password/i);
    expect(stops[5]).toMatch(/create one/i);
    expect(stops[6]).toMatch(/redeem it/i);
  } finally {
    await ctx.close();
  }
});
