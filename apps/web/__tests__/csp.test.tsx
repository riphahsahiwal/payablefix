/**
 * Nonce-based CSP, Report-Only (Phase 4a, FR-17).
 *
 * Pins lib/csp.ts: the per-request nonce is base64 (a UUID's
 * hyphens are not valid in a CSP nonce-source), the Report-Only
 * policy carries the nonce + strict-dynamic and never
 * 'unsafe-inline', 'unsafe-eval' appears in dev only, and the
 * production connect-src has no localhost origin.
 */
import { describe, expect, it } from "vitest";

import { buildReportOnlyCsp, newNonce } from "../lib/csp";

describe("newNonce", () => {
  it("returns a base64 nonce (16 random bytes), different each call", () => {
    const a = newNonce();
    const b = newNonce();
    expect(a).toMatch(/^[A-Za-z0-9+/]{22}==$/);
    expect(a).not.toBe(b);
  });
});

describe("buildReportOnlyCsp", () => {
  const nonce = "abcDEF123+/456==";

  it("production: nonce + strict-dynamic, no unsafe-inline, no unsafe-eval, no localhost", () => {
    const csp = buildReportOnlyCsp(nonce, false);
    expect(csp).toContain(`'nonce-${nonce}'`);
    expect(csp).toContain("'strict-dynamic'");
    // No unsafe-inline in script-src (style-src keeps it: the app
    // uses inline styles, which the nonce policy does not cover).
    const scriptSrc = csp.split("; ").find((d) => d.startsWith("script-src")) ?? "";
    expect(scriptSrc).not.toContain("'unsafe-inline'");
    expect(csp).not.toContain("'unsafe-eval'");
    expect(csp).not.toContain("localhost");
    expect(csp).toContain("default-src 'self'");
    expect(csp).toContain("object-src 'none'");
    expect(csp).toContain("frame-ancestors 'none'");
    expect(csp).toContain("base-uri 'self'");
    expect(csp).toContain("form-action 'self'");
    expect(csp).toContain("https://payablefix.onrender.com");
    expect(csp).toContain("https://*.supabase.co");
  });

  it("dev: keeps unsafe-eval and the local API origin", () => {
    const csp = buildReportOnlyCsp(nonce, true);
    expect(csp).toContain(`'nonce-${nonce}'`);
    expect(csp).toContain("'strict-dynamic'");
    expect(csp).toContain("'unsafe-eval'");
    expect(csp).toContain("http://localhost:8000");
    const scriptSrc = csp.split("; ").find((d) => d.startsWith("script-src")) ?? "";
    expect(scriptSrc).not.toContain("'unsafe-inline'");
  });
});
