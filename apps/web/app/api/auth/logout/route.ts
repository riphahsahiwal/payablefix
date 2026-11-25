/**
 * POST /api/auth/logout — server-side sign-out (Phase 4a, FR-16).
 *
 * - Stub mode: revoke the stub token through the API's
 *   POST /auth/logout (it lands in `public.revoked_tokens`, so the
 *   token 401s as TOKEN_REVOKED from then on), then clear the
 *   HttpOnly cookies.
 * - Supabase mode: sign out through the server client (global
 *   scope — revokes the refresh token), then revoke the access
 *   token through the API as well, then clear the cookies.
 *
 * Always returns `{ ok: true }`: a logout must never fail the UX —
 * the local session is cleared even if the API could not be
 * reached (the token still expires within the hour, and the
 * revocation is best-effort). CSRF-checked: a cross-site logout
 * is a nuisance, not a breach, but the check is free here.
 */

import { NextResponse, type NextRequest } from "next/server";

import {
  callApi,
  checkCsrf,
  clearSessionCookies,
} from "../../../../lib/auth-server";
import { isHttpsRequest, isSupabaseAuthEnabled, TOKEN_COOKIE } from "../../../../lib/session-cookies";
import { createRouteHandlerClient, getServerAccessToken } from "../../../../lib/supabase-server";

export async function POST(request: NextRequest): Promise<NextResponse> {
  const secure = isHttpsRequest(request);

  if (!checkCsrf(request)) {
    // No CSRF proof: refuse without touching anything — clearing
    // the cookies here would let a cross-site request log the
    // victim out (a nuisance, but avoidable for free).
    return NextResponse.json(
      { error: { code: "FORBIDDEN", message: "CSRF check failed.", request_id: null } },
      { status: 403 },
    );
  }

  const response = NextResponse.json({ ok: true });
  clearSessionCookies(response, secure);

  if (isSupabaseAuthEnabled()) {
    const supabase = await createRouteHandlerClient(secure);
    const token = await getServerAccessToken(supabase);
    if (supabase) {
      try {
        await supabase.auth.signOut();
      } catch {
        // Local sign-out continues: the cookies are cleared above
        // and the API revocation below still runs.
      }
    }
    if (token) {
      await callApi("/auth/logout", token, { method: "POST" }).catch(() => null);
    }
    return response;
  }

  const token = request.cookies.get(TOKEN_COOKIE)?.value;
  if (token) {
    await callApi("/auth/logout", token, { method: "POST" }).catch(() => null);
  }
  return response;
}
