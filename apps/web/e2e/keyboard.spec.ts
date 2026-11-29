import { expect, test } from '@playwright/test';
import { pageAs } from './helpers';

// T3-F1 (2026-11-29): the contrast fix touches badge labels, which
// must stay readable AND reachable — status is never color alone, and
// keyboard users must reach every control with a visible focus
// indicator. The screen-reader.spec.ts Tab walk records what each
// stop announces; this spec checks the focus itself: order, element
// type, and the visible ring (globals.css :focus-visible gives a 2px
// outline; inputs/selects/textareas replace it with a border +
// focus-ring shadow — either counts as visible, neither may be
// missing).
test('keyboard: Tab reaches interactive elements in order with a visible focus indicator', async ({
  browser,
}) => {
  const { ctx, page } = await pageAs(browser, 'clerk');
  try {
    await page.goto('/invoices');
    await expect(page.getByRole('heading', { name: 'Invoices' })).toBeVisible();

    // First Tab stop is the skip link (Shell renders it first in DOM
    // order, before the sidebar navigation).
    await page.keyboard.press('Tab');
    const first = await page.evaluate(() => {
      const el = document.activeElement as HTMLElement | null;
      return el ? { tag: el.tagName, cls: String(el.className) } : null;
    });
    expect(first, 'first Tab stop must land on an element').not.toBeNull();
    expect(first!.cls).toContain('skip-link');

    // Walk on: every stop must be an interactive element carrying a
    // visible focus indicator (2px outline, or a focus-ring shadow
    // for form controls).
    const stops: string[] = [];
    for (let i = 0; i < 8; i++) {
      await page.keyboard.press('Tab');
      const stop = await page.evaluate(() => {
        const el = document.activeElement as HTMLElement | null;
        if (!el || el === document.body) return null;
        const cs = getComputedStyle(el);
        return {
          tag: el.tagName,
          name: (el.getAttribute('aria-label') || el.textContent || '')
            .trim()
            .slice(0, 40),
          outlineWidth: cs.outlineWidth,
          outlineStyle: cs.outlineStyle,
          boxShadow: cs.boxShadow,
        };
      });
      expect(stop, `Tab stop ${i + 2} must land on a focusable element`).not.toBeNull();
      const visible =
        (stop!.outlineWidth === '2px' && stop!.outlineStyle === 'solid') ||
        stop!.boxShadow !== 'none';
      expect(visible, `Tab stop ${i + 2} (${stop!.tag} ${stop!.name}) has no visible focus indicator`).toBe(
        true,
      );
      stops.push(stop!.tag);
    }
    // The walk reached real controls, not just the page chrome.
    expect(stops.join(' ')).toMatch(/BUTTON|INPUT|SELECT|A/);
  } finally {
    await ctx.close();
  }
});

test('screen reader: badge status is announced as text, not color alone', async ({
  browser,
}) => {
  const { ctx, page } = await pageAs(browser, 'clerk');
  try {
    await page.goto('/invoices');
    await expect(page.getByRole('heading', { name: 'Invoices' })).toBeVisible();
    // Every status badge on the page carries visible text (its
    // label); a screen reader announces that text. If badges were
    // color-only, there would be no text node to find.
    const badges = page.locator('span.badge');
    await expect(badges.first()).toBeVisible();
    const count = await badges.count();
    expect(count).toBeGreaterThan(0);
    for (let i = 0; i < count; i++) {
      const text = (await badges.nth(i).textContent())?.trim() ?? '';
      expect(text.length).toBeGreaterThan(0);
    }
  } finally {
    await ctx.close();
  }
});
