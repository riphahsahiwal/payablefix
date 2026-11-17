import { useQuery } from "@tanstack/react-query";

import { listAudit } from "./api";
import type { AuditEvent } from "./types";

/** Segregation of duties (RULES.md §7): the decider must not be the
 *  invoice uploader or the last field editor. The server enforces
 *  this with a 403 SEGREGATION_OF_DUTIES; the UI mirrors it from data
 *  it already has, so a blocked decision is explained before it is
 *  attempted instead of failing after a submit. The server remains
 *  the authority — the UI never grants a decision, it only withholds
 *  the form when it knows the server would refuse. */

export type SodBlock = "uploaded" | "edited";

/** Which roles may decide an exception at all (API.md §5). */
export function canDecide(role: string | undefined): boolean {
  return role === "approver" || role === "admin";
}

/** Which SoD rule blocks this user, if any. The uploader check is
 *  exact (same comparison as the server). The last-editor check is
 *  exact only while the audit window is complete — see
 *  lastFieldEditorFromAudit. */
export function sodBlockFor(
  userId: string | undefined,
  uploadedBy: string | null | undefined,
  lastEditor: string | null | undefined,
): SodBlock | null {
  if (!userId) return null;
  if (uploadedBy && userId === uploadedBy) return "uploaded";
  if (lastEditor && userId === lastEditor) return "edited";
  return null;
}

export function sodMessage(block: SodBlock): string {
  return block === "uploaded"
    ? "You uploaded this invoice, so another approver must decide this exception."
    : "You last edited this invoice's fields, so another approver must decide this exception.";
}

/** Actor of the most recent fields-update audit event for an invoice,
 *  from a newest-first audit list. Returns null when there is no such
 *  event — and also when the list is paginated (next_cursor set): the
 *  latest edit may sit beyond the fetched window, so the UI must not
 *  claim to know. In that case the server still refuses with a 403
 *  and the UI shows its message. */
export function lastFieldEditorFromAudit(
  events: AuditEvent[] | undefined,
  invoiceId: string,
  complete: boolean,
): string | null {
  if (!complete || !events) return null;
  const event = events.find(
    (e) =>
      e.entity_type === "invoice" &&
      e.entity_id === invoiceId &&
      e.event_type === "invoice_fields_updated",
  );
  return event?.actor_id ?? null;
}

/** The SoD block for the signed-in user on one invoice, if any.
 *  Shares the audit-list query with the Audit log page (same key),
 *  so no extra fetch happens when both are visited. */
export function useSodBlock(
  userId: string | undefined,
  invoiceId: string | null | undefined,
  uploadedBy: string | null | undefined,
): SodBlock | null {
  const { data } = useQuery({
    queryKey: ["audit"],
    queryFn: () => listAudit(100),
    enabled: !!invoiceId,
  });
  const complete = !!data && data.next_cursor === null;
  const lastEditor = invoiceId
    ? lastFieldEditorFromAudit(data?.items, invoiceId, complete)
    : null;
  return sodBlockFor(userId, uploadedBy, lastEditor);
}
