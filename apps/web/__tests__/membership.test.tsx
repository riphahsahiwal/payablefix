import { describe, expect, it } from "vitest";

import { activeMembership, approvalLimitText, decisionLimitText, roleLabel } from "../lib/membership";
import type { Me } from "../lib/types";

const PILOT_TENANT = "11111111-1111-4111-8111-111111111111";
const OTHER_TENANT = "22222222-2222-4222-8222-222222222222";

function userWith(
  memberships: Me["memberships"],
  email = "user@demo.test",
): Me {
  return { id: "user-1", email, memberships };
}

describe("activeMembership", () => {
  it("returns the single membership (clerk)", () => {
    const me = userWith([
      { tenant_id: PILOT_TENANT, role: "ap_clerk", approval_limit: null },
    ]);
    expect(activeMembership(me)).toEqual({
      tenant_id: PILOT_TENANT,
      role: "ap_clerk",
      approval_limit: null,
    });
  });

  it("returns the single membership (approver) with its approval limit", () => {
    const me = userWith([
      {
        tenant_id: PILOT_TENANT,
        role: "approver",
        approval_limit: "500000.0000",
      },
    ]);
    const membership = activeMembership(me);
    expect(membership?.role).toBe("approver");
    expect(membership?.approval_limit).toBe("500000.0000");
  });

  it("returns undefined when the user has no memberships", () => {
    expect(activeMembership(userWith([]))).toBeUndefined();
  });

  it("returns undefined when the user has several memberships (never guesses another tenant's role)", () => {
    const me = userWith([
      {
        tenant_id: PILOT_TENANT,
        role: "approver",
        approval_limit: "500000.0000",
      },
      { tenant_id: OTHER_TENANT, role: "viewer", approval_limit: null },
    ]);
    expect(activeMembership(me)).toBeUndefined();
  });

  it("selects the membership for the given tenant when one is specified", () => {
    const me = userWith([
      {
        tenant_id: PILOT_TENANT,
        role: "approver",
        approval_limit: "500000.0000",
      },
      { tenant_id: OTHER_TENANT, role: "viewer", approval_limit: null },
    ]);
    expect(activeMembership(me, OTHER_TENANT)?.role).toBe("viewer");
    expect(
      activeMembership(me, "33333333-3333-4333-8333-333333333333"),
    ).toBeUndefined();
  });
});

describe("roleLabel", () => {
  it.each([
    ["ap_clerk", "AP Clerk"],
    ["approver", "Approver"],
    ["admin", "Admin"],
    ["viewer", "Viewer"],
  ])("labels %s as %s", (role, label) => {
    expect(roleLabel(role)).toBe(label);
  });

  it("falls back to the raw value for an unknown role", () => {
    expect(roleLabel("super_user")).toBe("super_user");
  });
});

describe("approvalLimitText", () => {
  it("formats a limit in PKR to two decimals", () => {
    expect(approvalLimitText("500000.0000")).toBe("PKR 500,000.00");
  });

  it("says None when no limit is recorded", () => {
    expect(approvalLimitText(null)).toBe("None");
    expect(approvalLimitText(undefined)).toBe("None");
  });
});

describe("decisionLimitText", () => {
  it("states the limit as a full clause", () => {
    expect(decisionLimitText("500000.0000")).toBe("Your approval limit is PKR 500,000.00");
  });

  it("states the lack of authority as a full clause, not a dangling noun", () => {
    expect(decisionLimitText(null)).toBe("You have no approval authority");
  });

  it("says an approver with no recorded limit is unlimited, not unauthorised", () => {
    expect(decisionLimitText(null, "approver")).toBe(
      "You have no approval limit — you can approve any amount",
    );
  });
});
