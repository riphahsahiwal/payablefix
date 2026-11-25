/**
 * Session cookie attributes on HTTP (Phase 4a, FR-16 option (b)).
 *
 * The session cookies are set by the SERVER (route handlers /
 * middleware), never by `document.cookie` — nothing in this file
 * touches the browser cookie jar. These tests pin the attributes
 * the server uses, on plain HTTP (local dev / E2E): the session
 * cookie is HttpOnly, SameSite=Lax, path-wide, and NOT Secure — a
 * Secure cookie set over plain HTTP is refused by the browser,
 * which would break local development. The CSRF cookie is
 * deliberately JS-readable (double-submit) but authenticates
 * nothing by itself.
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

describe("session cookie attributes on HTTP", () => {
  it("ap_token is HttpOnly, SameSite=Lax, path-wide, not Secure", () => {
    const attrs = sessionCookieAttributes(false);
    expect(attrs.httpOnly).toBe(true);
    expect(attrs.secure).toBe(false);
    expect(attrs.sameSite).toBe("lax");
    expect(attrs.path).toBe("/");
  });

  it("ap_csrf is JS-readable by design, SameSite=Lax, path-wide", () => {
    const attrs = csrfCookieAttributes(false);
    expect(attrs.httpOnly).toBe(false);
    expect(attrs.secure).toBe(false);
    expect(attrs.sameSite).toBe("lax");
    expect(attrs.path).toBe("/");
  });

  it("isHttpsRequest is false for plain HTTP and for an http forwarded-proto", () => {
    expect(
      isHttpsRequest(new Request("http://localhost:3000/api/auth/session")),
    ).toBe(false);
    expect(
      isHttpsRequest(
        new Request("http://localhost:3000/api/auth/session", {
          headers: { "x-forwarded-proto": "http" },
        }),
      ),
    ).toBe(false);
  });

  it("isSupabaseAuthEnabled is false without the public variables", () => {
    vi.stubEnv("NEXT_PUBLIC_SUPABASE_URL", "");
    vi.stubEnv("NEXT_PUBLIC_SUPABASE_ANON_KEY", "");
    expect(isSupabaseAuthEnabled()).toBe(false);
  });
});
