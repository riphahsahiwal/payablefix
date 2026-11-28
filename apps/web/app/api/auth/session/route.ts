/**
 * GET /api/auth/session — current user for the AuthProvider
 * (Phase 4a, FR-16 (b)). The browser calls this instead of reading
 * a token: the server reads the HttpOnly session cookie, verifies
 * it against the API's /auth/me, and returns the user — or 401 when
 * there is no session.
 *
 * A 403 with code MFA_REQUIRED is passed through (the API's FR-18
 * gate): the client routes to /mfa/verify instead of /login. The
 * CSRF cookie is minted here when missing, so a session restored
 * from storageState can make mutations afterwards.
 */

import { NextResponse, type NextRequest } from "next/server";

import {
  apiMe,
  authError,
  clearSessionCookies,
  ensureCsrfCookie,
} from "../../../../lib/auth-server";
import { isHttpsRequest, isSupabaseAuthEnabled, TOKEN_COOKIE } from "../../../../lib/session-cookies";
import { createRouteHandlerClient, getServerAccessToken } from "../../../../lib/supabase-server";

export async function GET(request: NextRequest): Promise<NextResponse> {
  const secure = isHttpsRequest(request);

  if (!isSupabaseAuthEnabled()) {
    const token = request.cookies.get(TOKEN_COOKIE)?.value;
    if (!token) return authError(401, "UNAUTHENTICATED", "No session.");
    const me = await apiMe(token);
    if (me.status !== 200 || !me.body) {
      if (me.status === 403) {
        return authError(403, "FORBIDDEN", "User has no tenant membership.");
      }
      // Expired / revoked / membership-removed token: clear the
      // session cookies so the browser stops sending a dead token
      // on every load. (MFA_REQUIRED is 403 and must NOT clear —
      // that session is valid, only the second factor is owed.)
      // The code is SESSION_ENDED, not UNAUTHENTICATED: a token
      // was presented and refused, so the user had a session that
      // ended — the login page says so instead of silently
      // redirecting to a bare sign-in form.
      const res = authError(401, "SESSION_ENDED", "Session ended. Sign in again.");
      clearSessionCookies(res, secure);
      return res;
    }
    const response = NextResponse.json({ user: me.body });
    ensureCsrfCookie(request, response, secure);
    return response;
  }

  const supabase = await createRouteHandlerClient(secure);
  const token = await getServerAccessToken(supabase);
  if (!token) return authError(401, "UNAUTHENTICATED", "No session.");
  const me = await apiMe(token);
  if (me.status !== 200 || !me.body) {
    if (me.status === 403) {
      const code =
        (me.body as { error?: { code?: string } } | null)?.error?.code ?? "FORBIDDEN";
      if (code === "MFA_REQUIRED") {
        return authError(403, "MFA_REQUIRED", "Multi-factor authentication is required for this role.");
      }
      return authError(403, "FORBIDDEN", "User has no tenant membership.");
    }
    // A token was presented and refused: the session ended (expired,
    // revoked, or membership removed) — SESSION_ENDED, not
    // UNAUTHENTICATED, so the login page can say so.
    return authError(401, "SESSION_ENDED", "Session ended. Sign in again.");
  }
  const response = NextResponse.json({ user: me.body });
  ensureCsrfCookie(request, response, secure);
  return response;
}
