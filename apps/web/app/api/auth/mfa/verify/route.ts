/** POST /api/auth/mfa/verify — verify a TOTP code against a challenge. On success the session is AAL2 and the API's MFA gate opens; the user is returned so the client can finish signing in. */
import { NextResponse, type NextRequest } from "next/server";

import { apiMe, authError } from "../../../../../lib/auth-server";
import { readJson, supabaseOrError } from "../../../../../lib/mfa-server";
import { getServerAccessToken } from "../../../../../lib/supabase-server";

export async function POST(request: NextRequest): Promise<NextResponse> {
  const { response, supabase } = await supabaseOrError(request);
  if (response || !supabase) return response ?? authError(502, "UNKNOWN", "Supabase Auth is not configured.");
  const body = await readJson(request);
  const factorId = body && typeof body.factor_id === "string" ? body.factor_id : "";
  const challengeId = body && typeof body.challenge_id === "string" ? body.challenge_id : "";
  const code = body && typeof body.code === "string" ? body.code.trim() : "";
  if (!factorId || !challengeId || !/^\d{6}$/.test(code)) {
    return authError(400, "VALIDATION_ERROR", "factor_id, challenge_id and a 6-digit code are required.");
  }
  const { data, error } = await supabase.auth.mfa.verify({
    factorId,
    challengeId,
    code,
  });
  if (error || !data) {
    return authError(401, "UNAUTHENTICATED", error?.message ?? "Verification failed.");
  }
  const token = await getServerAccessToken(supabase);
  if (!token) return authError(401, "UNAUTHENTICATED", "No session.");
  const me = await apiMe(token);
  if (me.status !== 200 || !me.body) {
    return authError(502, "UNKNOWN", "Verification succeeded but the session could not be read.");
  }
  return NextResponse.json({ user: me.body });
}
