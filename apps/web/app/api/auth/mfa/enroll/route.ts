/** POST /api/auth/mfa/enroll — start TOTP enrolment. Returns the factor id + TOTP secret/URI for the authenticator app. */
import { NextResponse, type NextRequest } from "next/server";

import { authError } from "../../../../../lib/auth-server";
import { readJson, supabaseOrError } from "../../../../../lib/mfa-server";

export async function POST(request: NextRequest): Promise<NextResponse> {
  const { response, supabase } = await supabaseOrError(request);
  if (response || !supabase) return response ?? authError(502, "UNKNOWN", "Supabase Auth is not configured.");
  const body = await readJson(request);
  const friendlyName =
    body && typeof body.friendly_name === "string" && body.friendly_name.trim()
      ? body.friendly_name.trim()
      : "PayableFix";
  const { data, error } = await supabase.auth.mfa.enroll({
    factorType: "totp",
    friendlyName,
  });
  if (error || !data) {
    return authError(400, "VALIDATION_ERROR", error?.message ?? "Enrolment failed.");
  }
  return NextResponse.json({
    id: data.id,
    totp: { secret: data.totp.secret, uri: data.totp.uri },
  });
}
