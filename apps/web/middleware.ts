/**
 * Middleware (Phase 4a: FR-16 SSR sessions + FR-17 nonce-CSP spike).
 *
 * Runs on every page request (not /api/*, not static assets):
 *
 * 1. CSP Report-Only (FR-17): a per-request nonce is generated, put
 *    on the `x-nonce` request header (Next.js uses it for its own
 *    inline scripts), and baked into a `Content-Security-Policy-
 *    Report-Only` response header. Report-Only changes NO
 *    enforcement — the interim enforced policy from next.config.ts
 *    still applies. Violations surface in the DevTools console
 *    (no report-uri endpoint exists yet).
 * 2. Session refresh + protected-route redirect (FR-16, Supabase
 *    mode only): the server client refreshes the session and writes
 *    the refreshed HttpOnly cookies onto the response. A request to
 *    a protected page with no session redirects to /login. In stub
 *    mode (local dev / E2E) there is no server session to refresh —
 *    the client-side AuthProvider still owns the redirect there,
 *    exactly as before.
 *
 * Public pages (no redirect): /login, /forgot-password,
 * /reset-password, /register (static UI only — the backend has no
 * sign-up yet), /mfa/* — the MFA pages need an AAL1 session to
 * run, and the login page must be reachable without one.
 */

import { NextResponse, type NextRequest } from "next/server";

import { buildReportOnlyCsp, newNonce } from "./lib/csp";
import { isHttpsRequest, isSupabaseAuthEnabled } from "./lib/session-cookies";
import { createMiddlewareClient } from "./lib/supabase-server";

const PUBLIC_PATHS = ["/login", "/forgot-password", "/reset-password", "/register", "/evaluation/redeem"];
const PUBLIC_PREFIXES = ["/mfa/"];

function isPublicPath(pathname: string): boolean {
  if (PUBLIC_PATHS.includes(pathname)) return true;
  return PUBLIC_PREFIXES.some((p) => pathname.startsWith(p));
}

export async function middleware(request: NextRequest): Promise<NextResponse> {
  const nonce = newNonce();
  const isDev = process.env.NODE_ENV === "development";
  const requestHeaders = new Headers(request.headers);
  requestHeaders.set("x-nonce", nonce);

  const response = NextResponse.next({ request: { headers: requestHeaders } });
  response.headers.set(
    "Content-Security-Policy-Report-Only",
    buildReportOnlyCsp(nonce, isDev),
  );

  if (!isSupabaseAuthEnabled()) return response;

  // x-forwarded-proto aware: behind Netlify/Render the Next server
  // sees plain HTTP internally even for HTTPS clients, so
  // request.url alone would wrongly drop the Secure flag.
  const secure = isHttpsRequest(request);
  const supabase = createMiddlewareClient(request, response, secure);
  if (!supabase) return response;
  const {
    data: { user },
  } = await supabase.auth.getUser();
  if (!user && !isPublicPath(request.nextUrl.pathname)) {
    const loginUrl = request.nextUrl.clone();
    loginUrl.pathname = "/login";
    // A Supabase auth cookie was presented but the session is no
    // longer valid (expired / revoked) — say so on the login page.
    // No cookie at all means a fresh visit: bare sign-in form.
    const hadSessionCookie = request.cookies
      .getAll()
      .some((c) => c.name.startsWith("sb-") && c.name.endsWith("-auth-token"));
    if (hadSessionCookie) loginUrl.searchParams.set("session", "ended");
    return NextResponse.redirect(loginUrl);
  }
  return response;
}

export const config = {
  matcher: [
    "/((?!api|_next/static|_next/image|favicon.ico|.*\\.(?:svg|png|jpg|jpeg|gif|webp|ico|css|js|map)$).*)",
  ],
};
