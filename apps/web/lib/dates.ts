/** Shared date/time formatting (Calm Finance): one place, one format,
 *  always with an explicit timezone, so a timestamp can never be read
 *  as local time by mistake. Timestamps arrive as ISO strings (UTC)
 *  and render in the viewer's local timezone, named by its
 *  abbreviation (e.g. PKT). Date-only values (invoice_date) render
 *  from their calendar parts, so no timezone shift can move the day. */

export function formatDateTime(iso: string | null | undefined): string {
  if (!iso) return "—";
  const date = new Date(iso);
  if (Number.isNaN(date.getTime())) return "—";
  return new Intl.DateTimeFormat("en-US", {
    // Explicit components, not dateStyle/timeStyle: this Node build
    // rejects timeZoneName combined with the style shorthands
    // ("Invalid option"), while the explicit form works.
    month: "short",
    day: "numeric",
    year: "numeric",
    hour: "numeric",
    minute: "2-digit",
    timeZoneName: "short",
  }).format(date);
}

export function formatDate(value: string | null | undefined): string {
  if (!value) return "—";
  // Date-only values (YYYY-MM-DD): build from parts in local time so
  // a UTC-midnight parse can never shift the day for negative offsets.
  const match = /^(\d{4})-(\d{2})-(\d{2})$/.exec(value.trim());
  if (match) {
    const year = Number(match[1]);
    const month = Number(match[2]);
    const day = Number(match[3]);
    const date = new Date(year, month - 1, day);
    // JS rolls invalid parts over (month 13 becomes next January),
    // so check the parts round-trip before trusting the date.
    if (
      date.getFullYear() !== year ||
      date.getMonth() !== month - 1 ||
      date.getDate() !== day
    ) {
      return "—";
    }
    return new Intl.DateTimeFormat("en-US", { dateStyle: "medium" }).format(date);
  }
  const date = new Date(value);
  if (Number.isNaN(date.getTime())) return "—";
  return new Intl.DateTimeFormat("en-US", { dateStyle: "medium" }).format(date);
}
