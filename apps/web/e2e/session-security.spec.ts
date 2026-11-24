/**
 * Session security (live, §8) — AUTH workstream, 24% program.
 *
 * Companion to the API tests in
 * apps/api/tests/integration/test_session_security.py: these specs
 * prove the same properties in a real browser, against the dev
 * server (stub auth). The production-build equivalents (actual CSP
 * without 'unsafe-eval', Secure cookie flag over HTTPS) are covered
 * by the standalone probe in ~/workspace/24pct-auth-probe/probe.mjs
 * — the dev server intentionally serves 'unsafe-eval' and plain HTTP.
 *
 * No test here logs in through the UI or the API: every session comes
 * from the saved storageState in auth.setup.ts, so these specs cost
 * zero login attempts against the 5/60s rate limit. The expired-token
 * case mints its token locally (HMAC-SHA256, public dev secret).
 */
import { createHmac } from "node:crypto";
import path from "node:path";

import { expect, test, type BrowserContext, type Cookie } from "@playwright/test";

import { APPROVER, CLERK, logout, pageAs } from "./helpers";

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

test.describe("session lifecycle (live)", () => {
  test("browser refresh keeps the signed-in session", async ({ browser }) => {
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

  test("no tokens in browser storage after sign-in", async ({ browser }) => {
    const { ctx, page } = await pageAs(browser, "clerk");
    try {
      const local = await page.evaluate(() => Object.entries(localStorage));
      const session = await page.evaluate(() => Object.entries(sessionStorage));
      for (const [k, v] of [...local, ...session]) {
        expect(`${k}=${v}`).not.toContain("ap_token");
        expect(`${k}=${v}`).not.toContain("sb-ap-invoice-auth-token");
      }
      // Stronger: the app stores no session material in web storage
      // at all — the token lives only in the ap_token cookie.
      expect(local).toEqual([]);
      expect(session).toEqual([]);
    } finally {
      await ctx.close();
    }
  });

  test("no Supabase traffic in stub mode", async ({ browser }) => {
    const ctx = await browser.newContext({
      storageState: path.resolve(__dirname, ".auth", "clerk.json"),
    });
    try {
      const page = await ctx.newPage();
      const supabaseReqs: string[] = [];
      page.on("request", (req) => {
        if (req.url().includes("supabase.co")) supabaseReqs.push(req.url());
      });
      await page.goto("/");
      await expect(page.getByRole("heading", { name: "Dashboard" })).toBeVisible();
      await page.goto("/invoices");
      await expect(page).toHaveURL(/\/invoices/);
      expect(supabaseReqs).toEqual([]);
    } finally {
      await ctx.close();
    }
  });

  test("sign out as clerk, sign in as approver: no cross-user leakage", async ({
    browser,
  }) => {
    const clerk = await pageAs(browser, "clerk");
    try {
      await expect(clerk.page.getByText(CLERK.email)).toBeVisible();
      await logout(clerk.page);
      await clerk.page.goto("/invoices");
      await expect(clerk.page).toHaveURL(/\/login/);
    } finally {
      await clerk.ctx.close();
    }
    const approver = await pageAs(browser, "approver");
    try {
      await expect(approver.page.getByText(APPROVER.email)).toBeVisible();
      await expect(approver.page.getByText(CLERK.email)).toHaveCount(0);
    } finally {
      await approver.ctx.close();
    }
  });

  test("an expired token is rejected, cleared, and redirects to login", async ({
    browser,
  }) => {
    const ctx: BrowserContext = await browser.newContext();
    try {
      await ctx.addCookies([
        {
          name: "ap_token",
          value: mintExpiredToken(),
          domain: "localhost",
          path: "/",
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
});

test.describe("CORS (live)", () => {
  test("a foreign origin gets no access; the web origin does", async ({
    request,
  }) => {
    const evil = await request.fetch("http://localhost:8000/api/v1/auth/me", {
      method: "OPTIONS",
      headers: {
        Origin: "https://evil.example",
        "Access-Control-Request-Method": "GET",
        "Access-Control-Request-Headers": "authorization",
      },
    });
    expect(evil.headers()["access-control-allow-origin"]).toBeUndefined();

    const allowed = await request.fetch("http://localhost:8000/api/v1/auth/me", {
      method: "OPTIONS",
      headers: {
        Origin: "http://localhost:3000",
        "Access-Control-Request-Method": "GET",
        "Access-Control-Request-Headers": "authorization",
      },
    });
    expect(allowed.headers()["access-control-allow-origin"]).toBe(
      "http://localhost:3000",
    );
  });
});
