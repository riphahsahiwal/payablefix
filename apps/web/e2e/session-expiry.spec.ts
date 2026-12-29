import { expect, test, type Page } from '@playwright/test';
import { pageAs } from './helpers';

/**
 * Regression tests for an expired or invalidated session (production
 * verification 2026-11-17: the expired-session check could NOT be
 * performed in the verification browser, which cannot delete cookies).
 *
 * The behaviour pinned here lives in the session route
 * (app/api/auth/session/route.ts) and the AuthProvider (lib/auth.tsx):
 * a failed session restore, or a 401 from the session route, is
 * treated as unauthenticated — the session cookie is cleared and
 * pages redirect to /login. In this suite the app runs in stub mode,
 * so the local JWT in the HttpOnly `ap_token` cookie is the session;
 * the Supabase refresh path itself is only reachable with a Supabase
 * project configured, but it funnels into the same "no usable session"
 * outcome tested here.
 */

// A well-formed JWT whose `exp` is one hour in the past. The signature is
// intentionally invalid (dummy secret) — the API rejects it with 401, the
// same way it rejects a genuinely expired token. What these tests pin is
// the app's behaviour once the server refuses the session, not JWT
// mechanics; the route-interception test below covers that path without
// any token at all.
function expiredToken(): string {
  const b64 = (o: unknown) => Buffer.from(JSON.stringify(o)).toString('base64url');
  return [
    b64({ alg: 'HS256', typ: 'JWT' }),
    b64({
      sub: '00000000-0000-0000-0000-000000000000',
      exp: Math.floor(Date.now() / 1000) - 3600,
    }),
    'invalid-signature',
  ].join('.');
}

async function setExpiredToken(page: Page) {
  await page.context().addCookies([
    { name: 'ap_token', value: expiredToken(), url: 'http://localhost:3000' },
  ]);
}

async function expectLoginRedirect(page: Page) {
  await expect(page).toHaveURL(/\/login/);
  // Signed-out: the sign-in form is shown and no app content renders.
  // (Do NOT assert on 'clerk@demo.test': the local login page itself lists
  // the demo accounts, so that address is present while signed out.)
  await expect(page.getByRole('button', { name: /sign in/i })).toBeVisible();
  await expect(page.getByRole('heading', { name: 'Dashboard' })).toHaveCount(0);
}

test('expired token on a protected route redirects to login', async ({ page }) => {
  await setExpiredToken(page);
  await page.goto('/invoices');
  await expectLoginRedirect(page);
  // The rejected token is cleared, so a later visit does not retry it.
  const cookies = await page.context().cookies();
  expect(cookies.find((c) => c.name === 'ap_token')).toBeUndefined();
});

test('garbage token on a protected route redirects to login', async ({ page }) => {
  await page.context().addCookies([
    { name: 'ap_token', value: 'not-a-token', url: 'http://localhost:3000' },
  ]);
  await page.goto('/exceptions');
  await expectLoginRedirect(page);
});

test('expired token redirects from every protected route', async ({ page }) => {
  test.setTimeout(90000);
  const routes = [
    '/', '/invoices', '/exceptions', '/approvals', '/audit', '/settings',
    '/feedback', '/admin/feedback', '/master-data',
  ];
  if (process.env.NEXT_PUBLIC_RESEARCH_ENABLED === 'true') routes.push('/research');
  for (const route of routes) {
    await test.step(route, async () => {
      await setExpiredToken(page);
      await page.goto(route);
      await expectLoginRedirect(page);
      expect((await page.context().cookies()).some((c) => c.name === 'ap_token')).toBe(false);
    });
  }
});

test('a valid session invalidated mid-session redirects on reload', async ({
  browser,
}) => {
  const { ctx, page } = await pageAs(browser, 'clerk');
  await expect(page.getByRole('heading', { name: 'Dashboard' })).toBeVisible();
  // Simulate expiry/revocation: replace the live session token with an
  // expired one, as happens when the token expires while the tab is open
  // and the refresh fails.
  await ctx.addCookies([
    { name: 'ap_token', value: expiredToken(), url: 'http://localhost:3000' },
  ]);
  await page.reload();
  await expectLoginRedirect(page);
  await ctx.close();
});

test('revalidation failure (GET /api/auth/session 401) redirects to login', async ({
  browser,
}) => {
  const { ctx, page } = await pageAs(browser, 'clerk');
  await expect(page.getByRole('heading', { name: 'Dashboard' })).toBeVisible();
  // The server now refuses the session (revoked server-side): every
  // revalidation fails, so the app must treat the user as signed out.
  // The browser never calls the API directly any more (Phase 4a BFF)
  // — the revalidation is GET /api/auth/session.
  await page.route('**/api/auth/session', (route) =>
    route.fulfill({
      status: 401,
      contentType: 'application/json',
      body: JSON.stringify({
        error: { code: 'UNAUTHENTICATED', message: 'Session is not valid.' },
      }),
    }),
  );
  await page.reload();
  await expectLoginRedirect(page);
  await ctx.close();
});
