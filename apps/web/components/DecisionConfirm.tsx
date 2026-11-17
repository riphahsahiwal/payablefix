/** Confirmation step for exception decisions (DESIGN.md §8).
 *  A decision is consequential — it writes to the audit log and,
 *  for approvals, can lead to an ERP posting — so the reviewer
 *  sees the decision, the invoice, the amount, their own approval
 *  limit, and the reason they entered, and confirms explicitly.
 *  The server still enforces segregation of duties and limits;
 *  this panel is a human check, not authorization. */
export function DecisionConfirm({
  decision,
  invoiceText,
  amountText,
  varianceText,
  limitText,
  reason,
  pending,
  onConfirm,
  onCancel,
}: {
  decision: "approve" | "reject";
  invoiceText: string;
  amountText: string;
  varianceText?: string;
  limitText: string;
  reason: string;
  pending: boolean;
  onConfirm: () => void;
  onCancel: () => void;
}) {
  const verb = decision === "approve" ? "approval" : "rejection";
  return (
    <div className="card" role="group" aria-label={`Confirm ${verb}`} style={{ marginTop: 16 }}>
      <h3>Confirm {verb}</h3>
      <p>
        You are about to <strong>{decision}</strong> this exception.
      </p>
      <dl>
        <div style={{ display: "flex", gap: 8 }}>
          <dt className="muted" style={{ minWidth: 120 }}>
            Invoice
          </dt>
          <dd style={{ margin: 0 }}>{invoiceText}</dd>
        </div>
        <div style={{ display: "flex", gap: 8 }}>
          <dt className="muted" style={{ minWidth: 120 }}>
            Invoice total
          </dt>
          <dd style={{ margin: 0 }} className="amount">
            {amountText}
          </dd>
        </div>
        {varianceText ? (
          <div style={{ display: "flex", gap: 8 }}>
            <dt className="muted" style={{ minWidth: 120 }}>
              Variance
            </dt>
            <dd style={{ margin: 0 }} className="amount">
              {varianceText}
            </dd>
          </div>
        ) : null}
        <div style={{ display: "flex", gap: 8 }}>
          <dt className="muted" style={{ minWidth: 120 }}>
            Your approval limit
          </dt>
          <dd style={{ margin: 0 }} className="amount">
            {limitText}
          </dd>
        </div>
        <div style={{ display: "flex", gap: 8 }}>
          <dt className="muted" style={{ minWidth: 120 }}>
            Reason
          </dt>
          <dd style={{ margin: 0 }}>{reason}</dd>
        </div>
      </dl>
      <div style={{ display: "flex", gap: 8, marginTop: 12 }}>
        <button
          type="button"
          className={decision === "reject" ? "button button-danger" : "button"}
          disabled={pending}
          onClick={onConfirm}
        >
          {pending ? "Submitting…" : `Confirm ${verb}`}
        </button>
        <button type="button" className="button button-secondary" disabled={pending} onClick={onCancel}>
          Back
        </button>
      </div>
    </div>
  );
}
