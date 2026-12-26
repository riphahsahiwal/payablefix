/**
 * POST /api/auth/reset-request — request a password-reset email
 * (Phase 4a, FR-18). Supabase-native: `resetPasswordForEmail` sends
 * the link; the link lands on /reset-password, which completes the
 * flow without the token ever touching JS storage.
 *
 * Always returns `{ ok: true }` on success — Supabase does not
 * reveal whether the email exists, and neither do we. In stub mode
 * (local dev / E2E) there is no Supabase Auth to send the email:
 * a 501 says so plainly instead of pretending.
 *
 * Hosted note: the email template + redirect URL allowlist live in
 * the Supabase dashboard (founder-only) — see
 * docs/security/PASSWORD_RESET_MFA.md. The redirect target below
 * must be allowlisted there or Supabase refuses the link.
 */

import { NextResponse, type NextRequest } from "next/server";

import { authError } from "../../../../lib/auth-server";
import { isWorkEmail } from "../../../../lib/work-email";
import { isHttpsRequest, isSupabaseAuthEnabled } from "../../../../lib/session-cookies";
import { createRouteHandlerClient } from "../../../../lib/supabase-server";

export async function POST(request: NextRequest): Promise<NextResponse> {
  let body: { email?: unknown };
  try {
    body = (await request.json()) as { email?: unknown };
  } catch {
    return authError(400, "VALIDATION_ERROR", "Request body must be JSON.");
  }
  const email = typeof body.email === "string" ? body.email.trim() : "";
  if (!isWorkEmail(email)) {
    return authError(400, "VALIDATION_ERROR", "Enter a valid email address.");
  }
  if (!isSupabaseAuthEnabled()) {
    return authError(
      501,
      "NOT_AVAILABLE",
      "Password reset is unavailable in local mode: accounts here are demo accounts. On the pilot, reset emails come from Supabase Auth.",
    );
  }
  const supabase = await createRouteHandlerClient(isHttpsRequest(request));
  if (!supabase) {
    return authError(502, "UNKNOWN", "Supabase Auth is not configured.");
  }
  const redirectTo = `${new URL(request.url).origin}/reset-password`;
  const { error } = await supabase.auth.resetPasswordForEmail(email, { redirectTo });
  if (error) {
    return authError(502, "UNKNOWN", error.message);
  }
  return NextResponse.json({ ok: true });
}
