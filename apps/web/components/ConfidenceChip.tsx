import { AlertTriangle, CheckCircle2, Info } from "lucide-react";

/** Confidence chip per DESIGN.md §5: high ≥ 0.9, medium 0.7–0.9, low < 0.7.
 *  Always icon + text, never color alone. */
export function ConfidenceChip({ value }: { value: number | null | undefined }) {
  if (value === null || value === undefined) {
    return (
      <span className="chip">
        <Info size={12} aria-hidden="true" />
        no score
      </span>
    );
  }
  const percent = Math.round(value * 100);
  if (value >= 0.9) {
    return (
      <span className="chip" style={{ color: "var(--success)" }}>
        <CheckCircle2 size={12} aria-hidden="true" />
        {percent}% high
      </span>
    );
  }
  if (value >= 0.7) {
    return (
      <span className="chip" style={{ color: "var(--warning)" }}>
        <Info size={12} aria-hidden="true" />
        {percent}% medium
      </span>
    );
  }
  return (
    <span className="chip" style={{ color: "var(--danger)" }}>
      <AlertTriangle size={12} aria-hidden="true" />
      {percent}% low
    </span>
  );
}
