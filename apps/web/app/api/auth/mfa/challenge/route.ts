/** POST /api/auth/mfa/challenge — start a verification challenge for a factor. */
import { NextResponse, type NextRequest } from "next/server";

import { authError } from "../../../../../lib/auth-server";
import { readJson, supabaseOrError } from "../../../../../lib/mfa-server";

export async function POST(request: NextRequest): Promise<NextResponse> {
  const { response, supabase } = await supabaseOrError(request);
  if (response || !supabase) return response ?? authError(502, "UNKNOWN", "Supabase Auth is not configured.");
  const body = await readJson(request);
  const factorId = body && typeof body.factor_id === "string" ? body.factor_id : "";
  if (!factorId) {
    return authError(400, "VALIDATION_ERROR", "factor_id is required.");
  }
  const { data, error } = await supabase.auth.mfa.challenge({ factorId });
  if (error || !data) {
    return authError(400, "VALIDATION_ERROR", error?.message ?? "Challenge failed.");
  }
  return NextResponse.json({ challenge_id: data.id });
}
