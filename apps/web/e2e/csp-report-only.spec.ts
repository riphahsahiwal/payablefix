/**
 * Nonce-based CSP, Report-Only (live, Phase 4a FR-17).
 *
 * The middleware adds a per-request `Content-Security-Policy-Report-
 * Only` header built by lib/csp.ts (nonce + strict-dynamic, with
 * 'unsafe-eval' only in dev). Enforcement is deliberately NOT on yet:
 * this spec pins the Report-Only header and that the page still
 * loads and hydrates with it. The enforced `content-security-policy`
 * header from next.config.ts is asserted alongside, unchanged.
 *
 * The nonce is random per request, so the spec asserts its shape
 * (a base64 nonce-... source) rather than a fixed value.
 */
import { expect, test } from "@playwright/test";

import { pageAs } from "./helpers";

test("document responses carry a Report-Only CSP with a fresh nonce", async ({
  browser,
}) => {
  const { ctx, page } = await pageAs(browser, "clerk");
  try {
    const resp = await page.goto("/invoices");
    expect(resp).not.toBeNull();
    const headers = resp!.headers();
    const reportOnly = headers["content-security-policy-report-only"] ?? "";
    expect(reportOnly).not.toBe("");
    // Nonce present and base64-shaped; strict-dynamic keeps the
    // nonce effective for dynamically added scripts.
    expect(reportOnly).toMatch(/'nonce-[A-Za-z0-9+/=]+'/);
    expect(reportOnly).toContain("'strict-dynamic'");
    expect(reportOnly).toContain("default-src 'self'");
    expect(reportOnly).toContain("object-src 'none'");
    expect(reportOnly).toContain("frame-ancestors 'none'");
    // No unsafe-inline in script-src: scripts run by nonce only
    // (style-src keeps it — the app uses inline styles).
    const scriptSrc =
      reportOnly.split("; ").find((d) => d.startsWith("script-src")) ?? "";
    expect(scriptSrc).not.toContain("'unsafe-inline'");
    // A second request gets a different nonce (per-request).
    const resp2 = await page.goto("/invoices");
    const reportOnly2 =
      resp2!.headers()["content-security-policy-report-only"] ?? "";
    expect(reportOnly2).not.toBe(reportOnly);
    // The page still loads and hydrates with the header in place.
    await expect(page.getByRole("heading", { name: "Invoices" })).toBeVisible();
    // The enforced policy from next.config.ts is untouched.
    const enforced = headers["content-security-policy"] ?? "";
    expect(enforced).toContain("default-src 'self'");
  } finally {
    await ctx.close();
  }
});

test("Report-Only CSP is present on the login page too", async ({ page }) => {
  const resp = await page.goto("/login");
  expect(resp).not.toBeNull();
  const reportOnly =
    resp!.headers()["content-security-policy-report-only"] ?? "";
  expect(reportOnly).toMatch(/'nonce-[A-Za-z0-9+/=]+'/);
  await expect(page.getByRole("button", { name: /sign in/i })).toBeVisible();
});
