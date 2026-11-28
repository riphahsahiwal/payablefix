/** POST /api/auth/mfa/unenroll — remove a factor. An approver/admin cannot remove their LAST verified factor (that would silently drop them below the required AAL on next sign-in). Fail closed: when the factor list or the role lookup cannot be established, the unenroll is refused instead of proceeding on an unknown role. */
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
  const { data: factors, error: listError } = await supabase.auth.mfa.listFactors();
  if (listError) {
    // The factor state cannot be established, so this request cannot
    // be proven NOT to remove the last verified factor — refuse
    // rather than proceed blind.
    return authError(502, "UNKNOWN", "Could not list your factors. Try again.");
  }
  const verified = (factors?.totp ?? []).filter((f: Factor) => f.status === "verified");
  if (verified.length <= 1 && verified.some((f: Factor) => f.id === factorId)) {
    // Last verified factor: the role lookup MUST succeed, or the
    // unenroll is refused. An approver/admin may not drop below the
    // required AAL, and an unknown role must be treated as if it
    // could be one — failing open here would silently strip the
    // second factor from a privileged account.
    const token = await getServerAccessToken(supabase);
    if (!token) {
      return authError(
        502,
        "UNKNOWN",
        "Could not verify your role, so the last verified factor cannot be removed. Try again, or enrol a replacement first.",
      );
    }
    const me = await apiMe(token);
    const memberships = me.status === 200 ? me.body?.memberships : undefined;
    if (!Array.isArray(memberships)) {
      return authError(
        502,
        "UNKNOWN",
        "Could not verify your role, so the last verified factor cannot be removed. Try again, or enrol a replacement first.",
      );
    }
    const roles = (memberships as { role?: unknown }[]).map((m) => m.role);
    if (roles.includes("approver") || roles.includes("admin")) {
      return authError(
        403,
        "FORBIDDEN",
        "Approvers and admins must keep at least one verified factor. Enrol a replacement first.",
      );
    }
  }
  const { error } = await supabase.auth.mfa.unenroll({ factorId });
  if (error) {
    return authError(400, "VALIDATION_ERROR", error.message);
  }
  return NextResponse.json({ ok: true });
}
