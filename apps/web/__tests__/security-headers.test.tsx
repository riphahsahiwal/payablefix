import { describe, expect, it, vi } from "vitest";

import nextConfig from "../next.config";

describe("security headers (next.config)", () => {
  it("sends the hardening headers on every route", async () => {
    expect(nextConfig.headers).toBeDefined();
    const routes = await nextConfig.headers!();
    expect(routes).toHaveLength(1);
    expect(routes[0].source).toBe("/(.*)");
    const map = Object.fromEntries(
      routes[0].headers.map((h) => [h.key, h.value]),
    );
    expect(map["X-Content-Type-Options"]).toBe("nosniff");
    expect(map["X-Frame-Options"]).toBe("DENY");
    expect(map["Referrer-Policy"]).toBe("strict-origin-when-cross-origin");
    expect(map["Permissions-Policy"]).toContain("camera=()");
    expect(map["Permissions-Policy"]).toContain("microphone=()");
    expect(map["Content-Security-Policy"]).toContain("default-src 'self'");
    expect(map["Content-Security-Policy"]).toContain("object-src 'none'");
    expect(map["Content-Security-Policy"]).toContain("frame-ancestors 'none'");
    expect(map["Content-Security-Policy"]).toContain("base-uri 'self'");
    // The API and Supabase Auth are the only other origins the app
    // talks to; a policy that omitted them would break production.
    expect(map["Content-Security-Policy"]).toContain(
      "https://payablefix.onrender.com",
    );
    expect(map["Content-Security-Policy"]).toContain("https://*.supabase.co");
  });

  it("production script-src has no unsafe-eval (P0: RC-3 verification gap)", async () => {
    // Vitest runs with NODE_ENV=test, so next.config takes the
    // production branch here (only NODE_ENV=development gets the
    // eval exception). This pins the production policy: no eval.
    const routes = await nextConfig.headers!();
    const map = Object.fromEntries(
      routes[0].headers.map((h) => [h.key, h.value]),
    );
    const csp = map["Content-Security-Policy"];
    expect(csp).not.toContain("'unsafe-eval'");
    // Residual, documented in next.config.ts: Next.js needs
    // 'unsafe-inline' for its own inline scripts/styles without a
    // nonce setup, so this policy pins origins but does not stop
    // XSS by itself. The nonce assessment is in AUDIT_27PCT.md §4.
    expect(csp).toContain("script-src 'self' 'unsafe-inline'");
  });

  it("production connect-src has no localhost:8000 (O-3)", async () => {
    // Vitest runs with NODE_ENV=test, so next.config takes the
    // production branch here. A production policy that allowed the
    // local dev API origin would let any site that can reach a
    // developer's localhost call it with the user's credentials.
    const routes = await nextConfig.headers!();
    const map = Object.fromEntries(
      routes[0].headers.map((h) => [h.key, h.value]),
    );
    const csp = map["Content-Security-Policy"];
    expect(csp).not.toContain("http://localhost:8000");
    expect(csp).toContain("https://payablefix.onrender.com");
  });

  it("development connect-src keeps localhost:8000 (next dev + E2E)", async () => {
    vi.stubEnv("NODE_ENV", "development");
    try {
      vi.resetModules();
      const devConfig = (await import("../next.config")).default;
      const routes = await devConfig.headers!();
      const map = Object.fromEntries(
        routes[0].headers.map((h) => [h.key, h.value]),
      );
      expect(map["Content-Security-Policy"]).toContain(
        "http://localhost:8000",
      );
    } finally {
      vi.unstubAllEnvs();
      vi.resetModules();
    }
  });

  it("development script-src keeps the unsafe-eval exception (next dev sourcemaps)", async () => {
    vi.stubEnv("NODE_ENV", "development");
    try {
      vi.resetModules();
      const devConfig = (await import("../next.config")).default;
      const routes = await devConfig.headers!();
      const map = Object.fromEntries(
        routes[0].headers.map((h) => [h.key, h.value]),
      );
      expect(map["Content-Security-Policy"]).toContain("'unsafe-eval'");
    } finally {
      vi.unstubAllEnvs();
      vi.resetModules();
    }
  });
});
