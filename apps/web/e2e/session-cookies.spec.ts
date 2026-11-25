/**
 * Session cookies (live, Phase 4a FR-16 option (b)).
 *
 * The session is an HttpOnly `ap_token` cookie the server sets on
 * login; the browser never sees a token and `document.cookie`
 * contains no session material. The only JS-readable cookie is
 * `ap_csrf` (double-submit CSRF token, by design).
 *
 * One test here logs in through the UI (the login journey itself);
 * the rest reuse the saved storageState from auth.setup.ts, so
 * this spec costs one login attempt against the 5/60s rate limit.
 * The expired-token case mints its token locally (HMAC-SHA256,
 * public dev secret) — see session-security.spec.ts.
 */
import { createHmac } from "node:crypto";

import { expect, test, type Cookie } from "@playwright/test";

import { CLERK, login, logout, pageAs } from "./helpers";

const DEV_SECRET = "dev-only-secret-change-me";

function b64url(input: string): string {
  return Buffer.from(input).toString("base64url");
}

/** HS256 stub token whose exp is already in the past. */
function mintExpiredToken(): string {
  const header = b64url(JSON.stringify({ alg: "HS256", typ: "JWT" }));
  const now = Math.floor(Date.now() / 1000);
  const payload = b64url(
    JSON.stringify({
      sub: "33333333-3333-4333-8333-333333333331",
      email: "clerk@demo.test",
      iat: now - 7200,
      exp: now - 3600,
    }),
  );
  const sig = createHmac("sha256", DEV_SECRET)
    .update(`${header}.${payload}`)
    .digest("base64url");
  return `${header}.${payload}.${sig}`;
}

function findCookie(cookies: Cookie[], name: string) {
  return cookies.find((c) => c.name === name);
}

test("UI login sets an HttpOnly session cookie and no token in document.cookie", async ({
  page,
}) => {
  await page.goto("/login");
  await page.getByLabel(/email/i).fill("clerk@demo.test");
  // Exact: the show/hide password toggle is also labelled
  // "*password", so a /password/i match is ambiguous (strict-mode
  // violation) — see e2e/helpers.ts login().
  await page.getByLabel("Password", { exact: true }).fill("demo1234");
  await page.getByRole("button", { name: /sign in/i }).click();
  await expect(page.getByRole("heading", { name: "Dashboard" })).toBeVisible();

  const cookies = await page.context().cookies();
  const token = findCookie(cookies, "ap_token");
  expect(token).toBeDefined();
  expect(token!.httpOnly).toBe(true);
  expect(token!.sameSite).toBe("Lax");
  expect(token!.path).toBe("/");
  // Session-lived: no expiry.
  expect(token!.expires).toBe(-1);
  // The CSRF cookie is present and JS-readable by design.
  const csrf = findCookie(cookies, "ap_csrf");
  expect(csrf).toBeDefined();
  expect(csrf!.httpOnly).toBe(false);
  // No session material is visible to JavaScript at all.
  const readable = await page.evaluate(() => document.cookie);
  expect(readable).not.toContain("ap_token");
  expect(readable).toContain("ap_csrf");
});

test("refresh keeps the session and the HttpOnly cookie", async ({ browser }) => {
  const { ctx, page } = await pageAs(browser, "clerk");
  try {
    await page.goto("/invoices");
    await expect(page).toHaveURL(/\/invoices/);
    await page.reload();
    await expect(page).toHaveURL(/\/invoices/);
    expect(findCookie(await ctx.cookies(), "ap_token")).toBeDefined();
  } finally {
    await ctx.close();
  }
});

test("logout clears both cookies and document.cookie has no token", async ({
  page,
}) => {
  // Phase 4a: logout REVOKES the token server-side — this test must
  // NOT use the shared setup token (pageAs); sign in through the UI
  // instead so revoking it poisons nothing later.
  await login(page, CLERK);
  const ctx = page.context();
  try {
    await expect(page.getByRole("heading", { name: "Dashboard" })).toBeVisible();
    await logout(page);
    expect(findCookie(await ctx.cookies(), "ap_token")).toBeUndefined();
    expect(findCookie(await ctx.cookies(), "ap_csrf")).toBeUndefined();
    const readable = await page.evaluate(() => document.cookie);
    expect(readable).not.toContain("ap_token");
  } finally {
    await ctx.close();
  }
});

test("an expired HttpOnly token is rejected, cleared, and redirects to login", async ({
  browser,
}) => {
  const ctx = await browser.newContext();
  try {
    await ctx.addCookies([
      {
        name: "ap_token",
        value: mintExpiredToken(),
        domain: "localhost",
        path: "/",
        httpOnly: true,
      },
    ]);
    const page = await ctx.newPage();
    await page.goto("/invoices");
    await expect(page).toHaveURL(/\/login/);
    expect(findCookie(await ctx.cookies(), "ap_token")).toBeUndefined();
  } finally {
    await ctx.close();
  }
});
