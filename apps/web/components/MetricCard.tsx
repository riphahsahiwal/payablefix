import type { ReactNode } from "react";

/** Summary metric card: a label, one large tabular value, and an
 *  optional sub-line. The value is the only large number on the
 *  card; the label and sub-line are muted 13px text. */
export function MetricCard({
  label,
  value,
  sub,
  tone,
}: {
  label: string;
  value: ReactNode;
  sub?: ReactNode;
  tone?: "default" | "accent";
}) {
  return (
    <section className={`card metric${tone === "accent" ? " metric-accent" : ""}`} aria-label={label}>
      <p className="metric-label">{label}</p>
      <p className="metric-value">{value}</p>
      {sub ? <p className="metric-sub">{sub}</p> : null}
    </section>
  );
}
