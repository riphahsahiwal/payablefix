import { formatDateTime } from "../lib/dates";
import type { AuditEvent } from "../lib/types";

/** Audit timeline (DESIGN.md §5): event, actor, time, hash chip. */
export function AuditTimeline({ events }: { events: AuditEvent[] }) {
  if (events.length === 0) {
    return <p className="muted">No audit events yet.</p>;
  }
  return (
    <ol style={{ listStyle: "none", padding: 0, margin: 0 }}>
      {events.map((event) => (
        <li
          key={event.id}
          style={{ borderLeft: "2px solid var(--border)", padding: "0 0 16px 16px" }}
        >
          <div>
            <strong>
              {event.event_type.includes("_")
                ? event.event_type.charAt(0).toUpperCase() +
                  event.event_type.slice(1).replaceAll("_", " ")
                : event.event_type}
            </strong>
            {event.actor ? <span className="muted"> · {event.actor}</span> : null}
          </div>
          <div>
            <small className="muted">
              {event.occurred_at || event.created_at ? (
                <time dateTime={event.occurred_at ?? event.created_at ?? undefined}>
                  {formatDateTime(event.occurred_at ?? event.created_at)}
                </time>
              ) : (
                "Time unavailable"
              )}
              {event.entity_type && event.entity_id
                ? ` · ${event.entity_type} ${event.entity_id}`
                : ""}
            </small>
          </div>
          {event.hash ? (
            <div>
              <span className="chip mono" title={event.hash}>
                hash {event.hash.slice(0, 12)}…
              </span>
            </div>
          ) : null}
        </li>
      ))}
    </ol>
  );
}
