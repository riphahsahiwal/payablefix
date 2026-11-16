"use client";

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import Link from "next/link";
import { useParams } from "next/navigation";
import { useState, type FormEvent } from "react";

import {
  ApiError,
  decideException,
  formatMoney,
  getException,
  getInvoice,
  newIdempotencyKey,
} from "../../../../lib/api";
import { useAuth } from "../../../../lib/auth";
import { activeMembership } from "../../../../lib/membership";
import { reasonLabel } from "../../../../lib/reasons";
import { DecisionConfirm } from "../../../../components/DecisionConfirm";
import { EvidencePanel } from "../../../../components/EvidencePanel";
import { LoadingSkeleton } from "../../../../components/LoadingSkeleton";
import { PageHeader } from "../../../../components/PageHeader";
import { SeverityBadge } from "../../../../components/SeverityBadge";
import { StatusBadge } from "../../../../components/StatusBadge";
import { useToast } from "../../../../components/Toast";

/** Exception detail (DESIGN.md §6): evidence panel, agent explanation
 *  with proposed action, decision form. When the explanation source is
 *  "template" the LLM was unavailable — the banner says so (DESIGN §11)
 *  and only rule-based details are shown. */
export default function ExceptionDetailPage() {
  const params = useParams();
  const id = String(params.id);
  const queryClient = useQueryClient();
  const { showToast } = useToast();
  const { user } = useAuth();
  const [decision, setDecision] = useState<"approve" | "reject">("approve");
  const [reason, setReason] = useState("");
  const [decisionError, setDecisionError] = useState<string | null>(null);
  const [decided, setDecided] = useState<string | null>(null);
  const [confirming, setConfirming] = useState(false);

  const { data: exception, isPending, isError, error } = useQuery({
    queryKey: ["exception", id],
    queryFn: () => getException(id),
  });

  const { data: invoice } = useQuery({
    queryKey: ["invoice", exception?.invoice_id],
    queryFn: () => getInvoice(exception?.invoice_id ?? ""),
    enabled: !!exception?.invoice_id,
  });

  const decide = useMutation({
    mutationFn: () => decideException(id, decision, reason, newIdempotencyKey()),
    onSuccess: (result) => {
      setDecided(`Exception ${result.status}. Audit event ${result.audit_event_id ?? "—"}.`);
      showToast(`Exception ${result.status}.`);
      void queryClient.invalidateQueries({ queryKey: ["exception", id] });
      void queryClient.invalidateQueries({ queryKey: ["exceptions"] });
    },
    onError: (err) => {
      if (err instanceof ApiError) {
        if (err.code === "SEGREGATION_OF_DUTIES") {
          setDecisionError("You cannot decide this exception — you uploaded or edited the invoice.");
        } else if (err.code === "APPROVAL_LIMIT_EXCEEDED") {
          setDecisionError("The amount exceeds your approval limit. A higher role must decide.");
        } else {
          setDecisionError(`${err.message}${err.requestId ? ` (request ${err.requestId})` : ""}`);
        }
      } else {
        setDecisionError("Decision failed. Try again.");
      }
    },
  });

  function handleSubmit(event: FormEvent) {
    event.preventDefault();
    if (!reason.trim()) {
      setDecisionError("A reason is required for every decision.");
      return;
    }
    setDecisionError(null);
    setConfirming(true);
  }

  function confirmDecision() {
    setConfirming(false);
    decide.mutate();
  }

  if (isPending) {
    return (
      <div>
        <PageHeader title="Exception" />
        <LoadingSkeleton />
      </div>
    );
  }
  if (isError || !exception) {
    return (
      <div>
        <PageHeader title="Exception" />
        <div className="error-box" role="alert">
          Exception could not be loaded.
          {error instanceof ApiError && error.requestId ? ` Request ${error.requestId}.` : ""}
        </div>
      </div>
    );
  }

  const isTemplate = exception.explanation_source === "template";
  const limit = user ? activeMembership(user)?.approval_limit : undefined;
  const limitText = limit ? formatMoney(limit, "PKR") : "No approval authority";

  return (
    <div>
      <p>
        <Link href="/exceptions">← Exceptions</Link>
      </p>
      <PageHeader
        title={
          <>
            {reasonLabel(exception.reason_code)} <StatusBadge status={exception.status} />
          </>
        }
        subtitle={`${invoice?.invoice_number ?? exception.invoice_number ?? "—"} · ${invoice?.vendor?.name ?? "—"} · Variance ${formatMoney(exception.variance_amount, invoice?.currency)}`}
      />
      {isTemplate ? (
        <div className="banner" role="status">
          AI explanations are unavailable; rule-based details are shown.
        </div>
      ) : null}
      {decided ? (
        <p role="status" className="card">
          {decided}
        </p>
      ) : null}

      <div className="grid-2">
        <section className="card" aria-label="Summary">
          <h2>Summary</h2>
          <div className="table-wrap"><table>
            <tbody>
              <tr>
                <td>Severity</td>
                <td>
                  <SeverityBadge severity={exception.severity} />
                </td>
              </tr>
              <tr>
                <td>Variance</td>
                <td className="amount">
                  {formatMoney(exception.variance_amount, invoice?.currency)}
                </td>
              </tr>
              <tr>
                <td>Invoice</td>
                <td>
                  {exception.invoice_id ? (
                    <Link href={`/invoices/${exception.invoice_id}`}>
                      {invoice?.invoice_number ?? exception.invoice_id}
                    </Link>
                  ) : (
                    "—"
                  )}
                </td>
              </tr>
              <tr>
                <td>Vendor</td>
                <td>{invoice?.vendor?.name ?? "—"}</td>
              </tr>
              <tr>
                <td>Created</td>
                <td>
                  {exception.created_at ? new Date(exception.created_at).toLocaleString() : "—"}
                </td>
              </tr>
            </tbody>
          </table></div>

          <h3>Agent explanation</h3>
          <p>{exception.agent_explanation ?? "No explanation recorded."}</p>
          <p className="muted">
            <small>
              Source: {exception.explanation_source ?? "unknown"} — the explanation cites only
              values from the evidence below.
            </small>
          </p>
          {exception.proposed_action ? (
            <>
              <h3>Proposed action</h3>
              <p>{exception.proposed_action}</p>
            </>
          ) : null}
        </section>

        <section className="card" aria-label="Evidence">
          <h2>Evidence</h2>
          <EvidencePanel evidence={exception.evidence ?? {}} currency={invoice?.currency} />
        </section>
      </div>

      <section className="card" aria-label="Decision">
        <h2>Decision</h2>
        {exception.status !== "open" ? (
          <p>
            This exception is already <strong>{exception.status}</strong>. Decisions are final;
            a new decision is not possible here.
          </p>
        ) : confirming ? (
          <DecisionConfirm
            decision={decision}
            invoiceText={invoice?.invoice_number ?? exception.invoice_number ?? "—"}
            amountText={formatMoney(invoice?.total, invoice?.currency)}
            limitText={limitText}
            reason={reason}
            pending={decide.isPending}
            onConfirm={confirmDecision}
            onCancel={() => setConfirming(false)}
          />
        ) : (
          <form onSubmit={handleSubmit}>
            <p className="muted">
              Invoice total {formatMoney(invoice?.total, invoice?.currency)} · Your approval
              limit {limitText}.
            </p>
            <div style={{ display: "flex", gap: 8, marginBottom: 12 }} role="group" aria-label="Decision">
              <button
                type="button"
                className={`button${decision === "approve" ? "" : " button-secondary"}`}
                aria-pressed={decision === "approve"}
                onClick={() => setDecision("approve")}
              >
                Approve
              </button>
              <button
                type="button"
                className={`button${decision === "reject" ? " button-danger" : " button-secondary"}`}
                aria-pressed={decision === "reject"}
                onClick={() => setDecision("reject")}
              >
                Reject
              </button>
            </div>
            <div className="field">
              <label htmlFor="exc-decision-reason">Reason (required)</label>
              <textarea
                id="exc-decision-reason"
                value={reason}
                onChange={(e) => setReason(e.target.value)}
                aria-describedby={decisionError ? "exc-decision-error" : undefined}
                aria-invalid={decisionError ? true : undefined}
              />
            </div>
            {decisionError ? (
              <p id="exc-decision-error" className="field-error" role="alert">
                {decisionError}
              </p>
            ) : null}
            <button type="submit" className="button" disabled={decide.isPending}>
              Review decision
            </button>
          </form>
        )}
      </section>
    </div>
  );
}
