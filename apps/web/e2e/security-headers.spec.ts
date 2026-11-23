/**
 * P0 security headers + cookies, verified in a real browser (27% program).
 *
 * RC-3 verification gap: the cookie attributes and the CSP were only
 * ever checked in jsdom unit tests and by hand in DevTools (which the
 * controlled browser cannot open). These specs inspect live response
 * headers and the real cookie jar instead.
 *
 * What is pinned here, and what is NOT:
 * - The `ap_token` cookie the app actually sets: `SameSite=Lax`,
 *   `Path=/`, session lifetime, no `Secure` on plain HTTP — and
 *   explicitly NOT HttpOnly. That last point is the known, documented
 *   trade-off of the current token architecture (lib/api.ts,
 *   docs/implementation-contract.md §6): JavaScript must read the
 *   token to send it as a Bearer. It is asserted as the known state,
 *   not as a pass — the HttpOnly hardening (Supabase SSR cookies)
 *   is a separate, founder-gated change.
 * - The dev-server CSP contains 'unsafe-eval' ON PURPOSE (next dev
 *   serves eval sourcemaps; RC-3 candidate fix). Production CSP is
 *   verified two other ways: the vitest test on next.config
 *   (security-headers.test.tsx — production branch, no unsafe-eval)
 *   and the live Netlify headers (AUDIT_27PCT.md §4.3).
 * - In stub mode (local/E2E) no Supabase session cookie exists:
 *   the only session material is ap_token.
 * - Logout deletes ap_token and protected routes keep redirecting.
 * - An invalid/expired token behaves as unauthenticated in the
 *   browser (getMe fails -> token cleared -> /login).
 */
import {
  expect,
  request as playwrightRequest,
  test,
  type Cookie,
} from '@playwright/test';

import { logout, pageAs } from './helpers';

const API = 'http://localhost:8000/api/v1';

function findCookie(cookies: Cookie[], name: string) {
  return cookies.find((c) => c.name === name);
}

test.describe('security headers (live)', () => {
  test('document responses carry the hardening headers', async ({ browser }) => {
    const { ctx, page } = await pageAs(browser, 'clerk');
    try {
      const resp = await page.goto('/invoices');
      expect(resp).not.toBeNull();
      const headers = resp!.headers();
      expect(headers['x-content-type-options']).toBe('nosniff');
      expect(headers['x-frame-options']).toBe('DENY');
      expect(headers['referrer-policy']).toBe(
        'strict-origin-when-cross-origin',
      );
      expect(headers['permissions-policy']).toContain('camera=()');
      expect(headers['permissions-policy']).toContain('microphone=()');
      const csp = headers['content-security-policy'] ?? '';
      expect(csp).toContain("default-src 'self'");
      expect(csp).toContain("object-src 'none'");
      expect(csp).toContain("frame-ancestors 'none'");
      expect(csp).toContain("base-uri 'self'");
      expect(csp).toContain('https://payablefix.onrender.com');
      expect(csp).toContain('https://*.supabase.co');
      // Dev-only exception, pinned deliberately: next dev needs
      // 'unsafe-eval' for its sourcemaps. Production must NOT have
      // it — see security-headers.test.tsx + the live Netlify check
      // in AUDIT_27PCT.md. If this assertion fails, the dev
      // exception changed; re-check both before calling it safe.
      expect(csp).toContain("'unsafe-eval'");
    } finally {
      await ctx.close();
    }
  });
});

test.describe('session cookies (live)', () => {
  test('ap_token is SameSite=Lax, path-wide, session-lived, not HttpOnly', async ({
    browser,
  }) => {
    const { ctx } = await pageAs(browser, 'clerk');
    try {
      const cookies = await ctx.cookies();
      const token = findCookie(cookies, 'ap_token');
      expect(token).toBeDefined();
      expect(token!.path).toBe('/');
      expect(token!.sameSite).toBe('Lax');
      // Session cookie: no expiry (expires -1 in Playwright).
      expect(token!.expires).toBe(-1);
      // Plain-HTTP dev: no Secure flag (a Secure cookie set over
      // HTTP is refused by the browser). HTTPS behaviour is covered
      // by the jsdom cookie tests (cookies-secure.test.tsx).
      expect(token!.secure).toBe(false);
      // KNOWN STATE, not a pass: the token cookie is readable by
      // JavaScript by design (Bearer flow, see lib/api.ts). Any XSS
      // can steal it; the HttpOnly SSR hardening is a separate change.
      expect(token!.httpOnly).toBe(false);
      // Stub mode: no Supabase session cookie is set at all.
      expect(findCookie(cookies, 'sb-ap-invoice-auth-token')).toBeUndefined();
    } finally {
      await ctx.close();
    }
  });

  test('sign out deletes ap_token and protected routes stay locked', async ({
    browser,
  }) => {
    const { ctx, page } = await pageAs(browser, 'clerk');
    try {
      expect(findCookie(await ctx.cookies(), 'ap_token')).toBeDefined();
      await logout(page);
      expect(findCookie(await ctx.cookies(), 'ap_token')).toBeUndefined();
      await page.goto('/invoices');
      await expect(page).toHaveURL(/\/login/);
      await page.reload();
      await expect(page).toHaveURL(/\/login/);
    } finally {
      await ctx.close();
    }
  });

  test('a garbage ap_token is treated as unauthenticated', async ({ browser }) => {
    const ctx = await browser.newContext();
    try {
      await ctx.addCookies([
        {
          name: 'ap_token',
          value: 'garbage-token',
          domain: 'localhost',
          path: '/',
        },
      ]);
      const page = await ctx.newPage();
      await page.goto('/invoices');
      await expect(page).toHaveURL(/\/login/);
      // The failed /auth/me must have cleared the bad token.
      expect(findCookie(await ctx.cookies(), 'ap_token')).toBeUndefined();
    } finally {
      await ctx.close();
    }
  });
});

test.describe('unauthenticated API access (live)', () => {
  test('protected endpoints 401 without a token and with a garbage token', async () => {
    const api = await playwrightRequest.newContext();
    try {
      const headerSets: Array<Record<string, string>> = [
        {},
        { Authorization: 'Bearer garbage-token' },
      ];
      for (const headers of headerSets) {
        const me = await api.get(`${API}/auth/me`, { headers });
        expect(me.status()).toBe(401);
        const list = await api.get(`${API}/exceptions`, { headers });
        expect(list.status()).toBe(401);
      }
    } finally {
      await api.dispose();
    }
  });
});
