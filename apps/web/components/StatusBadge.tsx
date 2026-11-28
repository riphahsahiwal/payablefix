import {
  AlertCircle,
  AlertTriangle,
  Ban,
  CheckCircle2,
  Clock,
  FileWarning,
  Hourglass,
  ShieldCheck,
  Upload,
  XCircle,
  type LucideIcon,
} from "lucide-react";

/** Status badge: always icon + text, never color alone (DESIGN.md §2, §9). */
const STATUS_MAP: Record<string, { label: string; className: string; Icon: LucideIcon }> = {
  matched: { label: "Matched", className: "badge-success", Icon: CheckCircle2 },
  cleared: { label: "Cleared", className: "badge-success", Icon: CheckCircle2 },
  exception: { label: "Exception", className: "badge-warning", Icon: AlertTriangle },
  approved: { label: "Approved", className: "badge-success", Icon: ShieldCheck },
  rejected: { label: "Rejected", className: "badge-danger", Icon: XCircle },
  failed: { label: "Failed", className: "badge-danger", Icon: FileWarning },
  posted: { label: "Posted", className: "badge-info", Icon: CheckCircle2 },
  uploaded: { label: "Uploaded", className: "badge-neutral", Icon: Upload },
  extracting: { label: "Extracting", className: "badge-info", Icon: Hourglass },
  open: { label: "Open", className: "badge-warning", Icon: Clock },
  pending: { label: "Pending approval", className: "badge-warning", Icon: Clock },
  // Phase 5 statuses (design system §badges): disputed is an outlined
  // warning, voided is muted.
  disputed: { label: "Disputed", className: "badge-warning badge-out", Icon: AlertCircle },
  voided: { label: "Void", className: "badge-neutral badge-out", Icon: Ban },
};

export function StatusBadge({ status }: { status: string }) {
  const entry = STATUS_MAP[status] ?? {
    label: status,
    className: "badge-neutral",
    Icon: Clock,
  };
  const { Icon } = entry;
  return (
    <span className={`badge ${entry.className}`}>
      <Icon size={14} aria-hidden="true" />
      {entry.label}
    </span>
  );
}
