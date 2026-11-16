import type { Me, Membership } from "./types";

/**
 * The membership whose role the UI displays for the signed-in user.
 *
 * The app has no tenant switcher, so there is no selected tenant to
 * prefer: with exactly one membership it is, by definition, the
 * active tenant's. With zero memberships there is no role to show,
 * and with several there is no safe choice — guessing would risk
 * displaying another tenant's role — so this returns `undefined`
 * and the UI shows no role at all. Pass a `tenantId` to select a
 * specific tenant's membership instead (used by callers that know
 * which tenant is active).
 */
export function activeMembership(
  me: Me | null | undefined,
  tenantId?: string,
): Membership | undefined {
  const memberships = me?.memberships ?? [];
  if (tenantId !== undefined) {
    return memberships.find((m) => m.tenant_id === tenantId);
  }
  return memberships.length === 1 ? memberships[0] : undefined;
}

/** Human-readable label for a role value from the API. Unknown values
 *  fall back to the raw value rather than rendering nothing. */
export function roleLabel(role: string): string {
  switch (role) {
    case "ap_clerk":
      return "AP Clerk";
    case "approver":
      return "Approver";
    case "admin":
      return "Admin";
    case "viewer":
      return "Viewer";
    default:
      return role;
  }
}
