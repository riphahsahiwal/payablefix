/**
 * Session cookies (Phase 4a, FR-16 option (b) — SSR HttpOnly cookies).
 *
 * The tokens live in HttpOnly cookies set by the SERVER (route
 * handlers / middleware), never by `document.cookie`:
 *
 * - `ap_token` (stub mode) — the API's stub JWT, set by
 *   POST /api/auth/login. HttpOnly, SameSite=Lax, path-wide,
 *   Secure on HTTPS only (a Secure cookie set over plain HTTP is
 *   refused by the browser, which would break local dev / E2E).
 * - `sb-<project-ref>-auth-token*` (Supabase mode) — the Supabase
 *   session, set by @supabase/ssr's server client with the same
 *   attributes (see ./supabase-server).
 * - `ap_csrf` — the double-submit CSRF token. Deliberately NOT
 *   HttpOnly: the browser client must read it to send the
 *   `X-CSRF-Token` header on mutations through the BFF proxy. It
 *   authenticates nothing by itself — it only proves the request
 *   came from a page that could read this origin's cookies
 *   (same-origin policy), which a cross-site attacker cannot.
 *
 * Nothing in this file touches `document.cookie`: the client never
 * reads or writes session material. `getCsrfToken` (in ./api) is
 * the only client-side cookie read, and it reads `ap_csrf` only.
 */

/** API stub token cookie (stub mode). HttpOnly, server-set. */
export const TOKEN_COOKIE = "ap_token";

/** Double-submit CSRF cookie (JS-readable by design). */
export const CSRF_COOKIE = "ap_csrf";

/** Supabase Auth is in use when both public project variables are set. */
export function isSupabaseAuthEnabled(): boolean {
  return Boolean(
    process.env.NEXT_PUBLIC_SUPABASE_URL && process.env.NEXT_PUBLIC_SUPABASE_ANON_KEY,
  );
}

/** True when the request arrived over HTTPS (direct or via a proxy
 *  that sets `x-forwarded-proto`). A Secure cookie set over plain
 *  HTTP is refused by the browser, so local dev / E2E (HTTP) must
 *  not set Secure. */
export function isHttpsRequest(request: Request): boolean {
  const forwarded = request.headers.get("x-forwarded-proto");
  if (forwarded) return forwarded.split(",")[0].trim() === "https";
  try {
    return new URL(request.url).protocol === "https:";
  } catch {
    return false;
  }
}

/** Attributes for the HttpOnly session cookies. `maxAge` is left
 *  unset (session cookie): closing the browser signs out, matching
 *  the previous behaviour. */
export function sessionCookieAttributes(secure: boolean): {
  httpOnly: boolean;
  secure: boolean;
  sameSite: "lax";
  path: string;
} {
  return { httpOnly: true, secure, sameSite: "lax", path: "/" };
}

/** Attributes for the CSRF cookie (JS-readable by design). */
export function csrfCookieAttributes(secure: boolean): {
  httpOnly: boolean;
  secure: boolean;
  sameSite: "lax";
  path: string;
} {
  return { httpOnly: false, secure, sameSite: "lax", path: "/" };
}

/** A fresh CSRF token (double-submit value). */
export function newCsrfToken(): string {
  return crypto.randomUUID();
}
