/**
 * POST /api/auth/reset-confirm — complete a password reset
 * (Phase 4a, FR-18). The reset page reads the recovery tokens from
 * the URL hash (#access_token=...&refresh_token=...&type=recovery)
 * — the hash never leaves the browser except in this same-origin
 * POST body — and this route exchanges them for a server session
 * and sets the new password. The tokens are never written to JS
 * storage; the session lands in HttpOnly cookies as usual.
 *
 * Stub mode: 501 (no Supabase Auth locally).
 */

import { NextResponse, type NextRequest } from "next/server";

import { authError } from "../../../../lib/auth-server";
import { isHttpsRequest, isSupabaseAuthEnabled } from "../../../../lib/session-cookies";
import { createRouteHandlerClient } from "../../../../lib/supabase-server";

export async function POST(request: NextRequest): Promise<NextResponse> {
  let body: { access_token?: unknown; refresh_token?: unknown; password?: unknown };
  try {
    body = (await request.json()) as {
      access_token?: unknown;
      refresh_token?: unknown;
      password?: unknown;
    };
  } catch {
    return authError(400, "VALIDATION_ERROR", "Request body must be JSON.");
  }
  const accessToken = typeof body.access_token === "string" ? body.access_token : "";
  const refreshToken = typeof body.refresh_token === "string" ? body.refresh_token : "";
  const password = typeof body.password === "string" ? body.password : "";
  if (!accessToken || !refreshToken) {
    return authError(400, "VALIDATION_ERROR", "The reset link is incomplete or expired.");
  }
  if (password.length < 8) {
    return authError(400, "VALIDATION_ERROR", "Password must be at least 8 characters.");
  }
  if (!isSupabaseAuthEnabled()) {
    return authError(501, "NOT_AVAILABLE", "Password reset is unavailable in local mode.");
  }
  const supabase = await createRouteHandlerClient(isHttpsRequest(request));
  if (!supabase) {
    return authError(502, "UNKNOWN", "Supabase Auth is not configured.");
  }
  const { error: sessionError } = await supabase.auth.setSession({
    access_token: accessToken,
    refresh_token: refreshToken,
  });
  if (sessionError) {
    return authError(401, "UNAUTHENTICATED", "The reset link is invalid or expired.");
  }
  const { error } = await supabase.auth.updateUser({ password });
  if (error) {
    return authError(400, "VALIDATION_ERROR", error.message);
  }
  return NextResponse.json({ ok: true });
}
