import { describe, expect, it } from "vitest";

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
});
