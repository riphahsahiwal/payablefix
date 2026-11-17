import { describe, expect, it } from "vitest";

import {
  canDecide,
  lastFieldEditorFromAudit,
  sodBlockFor,
  sodMessage,
} from "../lib/sod";
import type { AuditEvent } from "../lib/types";

const EVENTS: AuditEvent[] = [
  {
    id: 3,
    event_type: "invoice_uploaded",
    actor_id: "user-clerk",
    entity_type: "invoice",
    entity_id: "inv-1",
  },
  {
    id: 2,
    event_type: "invoice_fields_updated",
    actor_id: "user-approver",
    entity_type: "invoice",
    entity_id: "inv-1",
  },
  {
    id: 1,
    event_type: "invoice_fields_updated",
    actor_id: "user-clerk",
    entity_type: "invoice",
    entity_id: "inv-1",
  },
];

describe("segregation-of-duties helpers", () => {
  it("only approvers and admins may decide", () => {
    expect(canDecide("approver")).toBe(true);
    expect(canDecide("admin")).toBe(true);
    expect(canDecide("ap_clerk")).toBe(false);
    expect(canDecide("viewer")).toBe(false);
    expect(canDecide(undefined)).toBe(false);
  });

  it("blocks the uploader before the last editor", () => {
    expect(sodBlockFor("u1", "u1", "u2")).toBe("uploaded");
    expect(sodBlockFor("u1", "u2", "u1")).toBe("edited");
    expect(sodBlockFor("u1", "u2", "u3")).toBeNull();
    expect(sodBlockFor(undefined, "u1", "u1")).toBeNull();
  });

  it("explains the block in plain language", () => {
    expect(sodMessage("uploaded")).toMatch(/You uploaded this invoice/);
    expect(sodMessage("uploaded")).toMatch(/another approver must decide/);
    expect(sodMessage("edited")).toMatch(/You last edited this invoice/);
    expect(sodMessage("edited")).toMatch(/another approver must decide/);
  });

  it("takes the latest fields-update event for the invoice", () => {
    // Newest first: event id 2 (approver) is the latest fields update
    // for inv-1; the older clerk edit (id 1) does not block.
    expect(lastFieldEditorFromAudit(EVENTS, "inv-1", true)).toBe("user-approver");
    expect(lastFieldEditorFromAudit(EVENTS, "inv-2", true)).toBeNull();
  });

  it("refuses to guess when the audit window is paginated", () => {
    // The latest edit may sit beyond the fetched window, so an
    // incomplete list yields no answer — the server stays authoritative.
    expect(lastFieldEditorFromAudit(EVENTS, "inv-1", false)).toBeNull();
    expect(lastFieldEditorFromAudit(undefined, "inv-1", true)).toBeNull();
  });
});
