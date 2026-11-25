/** POST /api/auth/mfa/unenroll — remove a factor. An approver/admin cannot remove their LAST verified factor (that would silently drop them below the required AAL on next sign-in). */
import { NextResponse, type NextRequest } from "next/server";

import type { Factor } from "@supabase/supabase-js";

import { apiMe, authError } from "../../../../../lib/auth-server";
import { readJson, supabaseOrError } from "../../../../../lib/mfa-server";
import { getServerAccessToken } from "../../../../../lib/supabase-server";

export async function POST(request: NextRequest): Promise<NextResponse> {
  const { response, supabase } = await supabaseOrError(request);
  if (response || !supabase) return response ?? authError(502, "UNKNOWN", "Supabase Auth is not configured.");
  const body = await readJson(request);
  const factorId = body && typeof body.factor_id === "string" ? body.factor_id : "";
  if (!factorId) {
    return authError(400, "VALIDATION_ERROR", "factor_id is required.");
  }
  const { data: factors } = await supabase.auth.mfa.listFactors();
  const verified = (factors?.totp ?? []).filter((f: Factor) => f.status === "verified");
  if (verified.length <= 1 && verified.some((f: Factor) => f.id === factorId)) {
    const token = await getServerAccessToken(supabase);
    if (token) {
      const me = await apiMe(token);
      const memberships = me.body?.memberships;
      const roles = Array.isArray(memberships)
        ? (memberships as { role?: unknown }[]).map((m) => m.role)
        : [];
      if (roles.includes("approver") || roles.includes("admin")) {
        return authError(
          403,
          "FORBIDDEN",
          "Approvers and admins must keep at least one verified factor. Enrol a replacement first.",
        );
      }
    }
  }
  const { error } = await supabase.auth.mfa.unenroll({ factorId });
  if (error) {
    return authError(400, "VALIDATION_ERROR", error.message);
  }
  return NextResponse.json({ ok: true });
}
