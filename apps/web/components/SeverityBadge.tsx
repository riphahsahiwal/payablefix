import { AlertCircle, AlertTriangle, Info, type LucideIcon } from "lucide-react";

/** Severity badge: always icon + text, never color alone. The
 *  severity comes from the API (`matching.py` SEVERITY map); this
 *  component only presents it. */
const SEVERITY_MAP: Record<string, { label: string; className: string; Icon: LucideIcon }> = {
  high: { label: "High", className: "badge-danger", Icon: AlertTriangle },
  medium: { label: "Medium", className: "badge-warning", Icon: AlertCircle },
  low: { label: "Low", className: "badge-neutral", Icon: Info },
};

export function SeverityBadge({ severity }: { severity: string }) {
  const entry = SEVERITY_MAP[severity] ?? {
    label: severity,
    className: "badge-neutral",
    Icon: Info,
  };
  const { Icon } = entry;
  return (
    <span className={`badge ${entry.className}`}>
      <Icon size={14} aria-hidden="true" />
      {entry.label}
    </span>
  );
}
