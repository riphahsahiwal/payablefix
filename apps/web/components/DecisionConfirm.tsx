"use client";

import { useEffect, useRef } from "react";

/** Confirmation step for exception decisions (DESIGN.md §8).
 *  A decision is consequential — it writes to the audit log and,
 *  for approvals, can lead to an ERP posting — so the reviewer
 *  sees the decision, the invoice, the amount, their own approval
 *  limit, and the reason they entered, and confirms explicitly.
 *  The server still enforces segregation of duties and limits;
 *  this panel is a human check, not authorization.
 *
 *  Focus: the panel takes focus when it opens (its heading), and
 *  returns focus to whatever opened it — the Review decision
 *  button — when it closes, so keyboard users are not left at the
 *  top of the page. */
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
  const headingRef = useRef<HTMLHeadingElement | null>(null);
  const returnFocusRef = useRef<Element | null>(null);
  useEffect(() => {
    // The element focused when the panel opened is the Review
    // decision button; focus returns to it when the panel closes.
    returnFocusRef.current = document.activeElement;
    headingRef.current?.focus();
    return () => {
      (returnFocusRef.current as HTMLElement | null)?.focus?.();
    };
  }, []);
  return (
    <div className="card" role="group" aria-label={`Confirm ${verb}`} style={{ marginTop: 16 }}>
      <h3 ref={headingRef} tabIndex={-1}>
        Confirm {verb}
      </h3>
      <p>
        You are about to <strong>{decision}</strong> this exception.
      </p>
      <dl className="kv">
        <dt>Invoice</dt>
        <dd>{invoiceText}</dd>
        <dt>Invoice total</dt>
        <dd className="amount">{amountText}</dd>
        {varianceText ? (
          <>
            <dt>Variance</dt>
            <dd className="amount">{varianceText}</dd>
          </>
        ) : null}
        <dt>Your approval limit</dt>
        <dd className="amount">{limitText}</dd>
        <dt>Reason</dt>
        <dd>{reason}</dd>
      </dl>
      <p className="muted" style={{ fontSize: 13, marginTop: 12 }}>
        This is recorded in the audit trail and cannot be undone.
      </p>
      <div style={{ display: "flex", gap: 8, marginTop: 12, justifyContent: "flex-end" }}>
        <button type="button" className="button button-secondary" disabled={pending} onClick={onCancel}>
          Back
        </button>
        <button
          type="button"
          className={
            decision === "reject" ? "button button-danger button-fill" : "button"
          }
          disabled={pending}
          onClick={onConfirm}
        >
          {pending ? "Submitting…" : `Confirm ${verb}`}
        </button>
      </div>
    </div>
  );
}
