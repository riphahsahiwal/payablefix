/**
 * Session cookie attributes on HTTPS (Phase 4a, FR-16 option (b)).
 *
 * Companion to cookies-http.test.tsx: on HTTPS both cookies carry
 * the Secure flag (the browser refuses a Secure cookie over plain
 * HTTP, so this only applies when the request actually arrived over
 * HTTPS — directly, or via a proxy that sets x-forwarded-proto).
 * The session cookie stays HttpOnly in both cases: JavaScript can
 * never read it.
 */
import { afterEach, describe, expect, it, vi } from "vitest";

import {
  csrfCookieAttributes,
  isHttpsRequest,
  isSupabaseAuthEnabled,
  sessionCookieAttributes,
} from "../lib/session-cookies";

afterEach(() => {
  vi.unstubAllEnvs();
});

describe("session cookie attributes on HTTPS", () => {
  it("ap_token is HttpOnly, SameSite=Lax, path-wide, Secure", () => {
    const attrs = sessionCookieAttributes(true);
    expect(attrs.httpOnly).toBe(true);
    expect(attrs.secure).toBe(true);
    expect(attrs.sameSite).toBe("lax");
    expect(attrs.path).toBe("/");
  });

  it("ap_csrf is JS-readable by design, SameSite=Lax, path-wide, Secure", () => {
    const attrs = csrfCookieAttributes(true);
    expect(attrs.httpOnly).toBe(false);
    expect(attrs.secure).toBe(true);
    expect(attrs.sameSite).toBe("lax");
    expect(attrs.path).toBe("/");
  });

  it("isHttpsRequest is true for an https URL and an https forwarded-proto", () => {
    expect(
      isHttpsRequest(new Request("https://payablefix.netlify.app/login")),
    ).toBe(true);
    expect(
      isHttpsRequest(
        new Request("http://localhost:3000/api/auth/session", {
          headers: { "x-forwarded-proto": "https" },
        }),
      ),
    ).toBe(true);
    // A proxy chain: the first entry is the client-facing protocol.
    expect(
      isHttpsRequest(
        new Request("http://localhost:3000/api/auth/session", {
          headers: { "x-forwarded-proto": "https, http" },
        }),
      ),
    ).toBe(true);
  });

  it("isSupabaseAuthEnabled is true only when both public variables are set", () => {
    vi.stubEnv("NEXT_PUBLIC_SUPABASE_URL", "https://xyzcompany.supabase.co");
    vi.stubEnv("NEXT_PUBLIC_SUPABASE_ANON_KEY", "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.test");
    expect(isSupabaseAuthEnabled()).toBe(true);
    vi.stubEnv("NEXT_PUBLIC_SUPABASE_ANON_KEY", "");
    expect(isSupabaseAuthEnabled()).toBe(false);
  });
});
