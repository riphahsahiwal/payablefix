/** GET /api/auth/mfa/status — AAL + enrolled factors for the current session. */
import { NextResponse, type NextRequest } from "next/server";

import type { Factor } from "@supabase/supabase-js";

import { authError } from "../../../../../lib/auth-server";
import { supabaseOrError } from "../../../../../lib/mfa-server";

export async function GET(request: NextRequest): Promise<NextResponse> {
  const { response, supabase } = await supabaseOrError(request);
  if (response || !supabase) return response ?? authError(502, "UNKNOWN", "Supabase Auth is not configured.");
  const { data: sessionData } = await supabase.auth.getSession();
  if (!sessionData.session) {
    return authError(401, "UNAUTHENTICATED", "No session.");
  }
  const { data: aal } = await supabase.auth.mfa.getAuthenticatorAssuranceLevel();
  const { data: factors, error } = await supabase.auth.mfa.listFactors();
  if (error) return authError(502, "UNKNOWN", error.message);
  return NextResponse.json({
    aal: aal?.currentLevel ?? "aal1",
    next_aal: aal?.nextLevel ?? "aal1",
    factors: (factors?.totp ?? []).map((f: Factor) => ({
      id: f.id,
      friendly_name: f.friendly_name ?? null,
      factor_type: f.factor_type,
      status: f.status,
    })),
  });
}
