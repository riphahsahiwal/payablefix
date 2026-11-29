"use client";

import { useQuery } from "@tanstack/react-query";

import { apiFetch } from "../../../../lib/api";
import { PageHeader } from "../../../../components/PageHeader";
import { LoadingSkeleton } from "../../../../components/LoadingSkeleton";

interface FeedbackAllItem {
  id: string;
  tenant_id: string;
  tenant_name: string;
  trial_expires_at: string | null;
  trial_retention_until: string | null;
  usability_rating: number | null;
  usability_notes: string | null;
  exception_workflow_notes: string | null;
  approx_invoice_volume: string | null;
  current_erp: string | null;
  decision_role: string | null;
  procurement_process: string | null;
  willingness_to_pay: string | null;
  created_at: string;
}

/** Feedback dashboard (Task 14 — evaluation completion).
 *
 * Program-admin view: feedback across ALL trials, with the tenant
 * name + trial expiry + retention date attached so the
 * retention-driven deletion workflow can find it. Admin of a
 * non-trial tenant only — the API 403s everyone else (and the Shell
 * only links here for non-trial admins). Trial users keep their own
 * per-tenant feedback page. Feedback is deleted with the trial's
 * data 30 days after the evaluation expires. */
export default function AdminFeedbackPage() {
  const { data, isPending, isError } = useQuery({
    queryKey: ["evaluation-feedback-all"],
    queryFn: () =>
      apiFetch<{ items: FeedbackAllItem[] }>("/evaluation/feedback/all"),
  });

  return (
    <div>
      <PageHeader
        title="Evaluation feedback"
        subtitle="All trials — program admin only. Feedback is deleted with each trial's data 30 days after its evaluation expires."
      />
      <p className="muted" style={{ fontSize: 13 }}>
        Evaluation only — every trial uses synthetic data. Real
        financial records and live ERP connections are NOT supported in
        the evaluation.
      </p>
      {isPending ? (
        <LoadingSkeleton />
      ) : isError ? (
        <p className="muted">Feedback could not be loaded.</p>
      ) : data.items.length === 0 ? (
        <p className="muted">No feedback submitted yet.</p>
      ) : (
        <section className="card" aria-label="Feedback from all trials">
          <ul>
            {data.items.map((item) => (
              <li key={item.id}>
                <strong>{item.tenant_name}</strong> —{" "}
                {new Date(item.created_at).toLocaleString()}
                {item.usability_rating
                  ? ` — usability: ${item.usability_rating}/5`
                  : ""}
                {item.current_erp ? ` — ERP: ${item.current_erp}` : ""}
                {item.approx_invoice_volume
                  ? ` — volume: ${item.approx_invoice_volume}`
                  : ""}
                {item.decision_role ? ` — role: ${item.decision_role}` : ""}
                {item.trial_expires_at
                  ? ` — trial expires ${new Date(item.trial_expires_at).toLocaleDateString()}`
                  : ""}
                {item.trial_retention_until
                  ? ` — data deleted after ${new Date(item.trial_retention_until).toLocaleDateString()}`
                  : ""}
                {item.usability_notes ? (
                  <div>Usability: {item.usability_notes}</div>
                ) : null}
                {item.exception_workflow_notes ? (
                  <div>Workflows: {item.exception_workflow_notes}</div>
                ) : null}
                {item.procurement_process ? (
                  <div>Procurement: {item.procurement_process}</div>
                ) : null}
                {item.willingness_to_pay ? (
                  <div>Willingness to pay: {item.willingness_to_pay}</div>
                ) : null}
              </li>
            ))}
          </ul>
        </section>
      )}
    </div>
  );
}
