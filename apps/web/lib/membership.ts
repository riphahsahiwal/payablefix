import { formatMoney } from "./api";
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

/** Approval limit as a display value: the formatted amount, or
 *  "None" when the membership records no limit. Used where the label
 *  already names the limit ("Your approval limit: None"). */
export function approvalLimitText(limit: string | number | null | undefined): string {
  return limit ? formatMoney(limit, "PKR") : "None";
}

/** Approval limit as a full clause for a sentence. With a recorded
 *  limit: "Your approval limit is PKR 500,000.00". Without one, the
 *  wording depends on the role: an approver with no limit is
 *  unlimited (the backend only blocks when a limit is set), while
 *  anyone else has no approval authority. */
export function decisionLimitText(
  limit: string | number | null | undefined,
  role?: string | null,
): string {
  if (limit) return `Your approval limit is ${formatMoney(limit, "PKR")}`;
  return role === "approver"
    ? "You have no approval limit — you can approve any amount"
    : "You have no approval authority";
}
