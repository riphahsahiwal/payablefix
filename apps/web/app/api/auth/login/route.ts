/**
 * POST /api/auth/login — server-side sign-in (Phase 4a, FR-16 (b)).
 *
 * The browser never sees a token: this route signs in and the
 * session is written to HttpOnly cookies by the server.
 *
 * - Stub mode: POST the credentials to the API's /auth/login and
 *   set the returned stub JWT as the HttpOnly `ap_token` cookie.
 * - Supabase mode: sign in through the server Supabase client
 *   (cookies set via its setAll adapter). When the signed-in user
 *   is an approver/admin at AAL1, the API answers /auth/me with
 *   403 MFA_REQUIRED (FR-18) — the route returns
 *   `{ mfa_required: true, enrolled }` instead of the user, and the
 *   login page steers to /mfa/verify (enrolled) or /mfa/enroll.
 *   A clerk/viewer at AAL1 (MFA optional) signs in normally.
 *
 * Returns `{ user }` on success, `{ mfa_required, enrolled }` when
 * MFA must be completed first. Invalid credentials are a 401 with
 * the API/Supabase message (never a stack trace, never a token).
 */

import { NextResponse, type NextRequest } from "next/server";

import type { Factor } from "@supabase/supabase-js";

import { apiMe, authError, callApi, setCsrfCookie, setSessionCookies } from "../../../../lib/auth-server";
import {
  isHttpsRequest,
  isSupabaseAuthEnabled,
} from "../../../../lib/session-cookies";
import { createRouteHandlerClient } from "../../../../lib/supabase-server";

export async function POST(request: NextRequest): Promise<NextResponse> {
  let body: { email?: unknown; password?: unknown };
  try {
    body = (await request.json()) as { email?: unknown; password?: unknown };
  } catch {
    return authError(400, "VALIDATION_ERROR", "Request body must be JSON.");
  }
  const email = typeof body.email === "string" ? body.email : "";
  const password = typeof body.password === "string" ? body.password : "";
  if (!email || !password) {
    return authError(400, "VALIDATION_ERROR", "Email and password are required.");
  }
  const secure = isHttpsRequest(request);

  if (!isSupabaseAuthEnabled()) {
    // Stub mode (local dev / E2E): the API mints the JWT.
    const { status, body: loginBody } = await callApi("/auth/login", "", {
      method: "POST",
      body: { email, password },
    }).catch(() => ({ status: 0, body: null }));
    if (status === 0) {
      return authError(502, "UNKNOWN", "The API did not answer the sign-in request.");
    }
    if (status !== 200 || loginBody === null || typeof loginBody !== "object") {
      const message =
        (loginBody as { error?: { message?: string } } | null)?.error?.message ??
        "Sign-in failed.";
      return authError(status === 401 ? 401 : status, "UNAUTHENTICATED", message);
    }
    const token = (loginBody as { access_token?: unknown }).access_token;
    if (typeof token !== "string" || !token) {
      return authError(502, "UNKNOWN", "The API did not return a session token.");
    }
    const me = await apiMe(token);
    if (me.status !== 200 || !me.body) {
      return authError(502, "UNKNOWN", "Sign-in succeeded but the session could not be read.");
    }
    const response = NextResponse.json({ user: me.body });
    setSessionCookies(response, token, secure);
    return response;
  }

  // Supabase mode (pilot): server-side sign-in, HttpOnly cookies.
  const supabase = await createRouteHandlerClient(secure);
  if (!supabase) {
    return authError(502, "UNKNOWN", "Supabase Auth is not configured.");
  }
  const { data, error } = await supabase.auth
    .signInWithPassword({ email, password })
    .catch(() => ({ data: null, error: { status: 0, message: "" } }));
  if (error?.status === 429) {
    return authError(429, "RATE_LIMITED", "Too many sign-in attempts. Wait a minute and try again.");
  }
  if (error && (!error.status || error.status >= 500)) {
    return authError(502, "UNKNOWN", "Sign-in is temporarily unavailable. Please try again.");
  }
  if (error || !data?.session) {
    return authError(401, "UNAUTHENTICATED", error?.message ?? "Sign-in failed.");
  }
  const token = data.session.access_token;
  const { data: aal } = await supabase.auth.mfa.getAuthenticatorAssuranceLevel();
  if (aal && aal.currentLevel === "aal1") {
    // AAL1: MFA may be required for this role — the API is the
    // authority (it 403s MFA_REQUIRED for approvers/admins).
    const me = await apiMe(token);
    if (me.status === 403) {
      const { data: factors } = await supabase.auth.mfa.listFactors();
      const enrolled = (factors?.totp ?? []).some((f: Factor) => f.status === "verified");
      return NextResponse.json({ mfa_required: true, enrolled });
    }
    if (me.status !== 200 || !me.body) {
      return authError(502, "UNKNOWN", "Sign-in succeeded but the session could not be read.");
    }
    const response = NextResponse.json({ user: me.body });
    setCsrfCookie(response, secure);
    return response;
  }
  const me = await apiMe(token);
  if (me.status !== 200 || !me.body) {
    if (me.status === 403) {
      const { data: factors } = await supabase.auth.mfa.listFactors();
      const enrolled = (factors?.totp ?? []).some((f: Factor) => f.status === "verified");
      return NextResponse.json({ mfa_required: true, enrolled });
    }
    return authError(502, "UNKNOWN", "Sign-in succeeded but the session could not be read.");
  }
  // Supabase mode keeps no ap_token cookie — the session lives in
  // the sb-...-auth-token cookies the server client set. The CSRF
  // cookie is still minted here (the BFF proxy needs it).
  const response = NextResponse.json({ user: me.body });
  setCsrfCookie(response, secure);
  return response;
}
