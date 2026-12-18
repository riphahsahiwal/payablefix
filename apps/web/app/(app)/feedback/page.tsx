"use client";

import { useQuery } from "@tanstack/react-query";
import { useState, type FormEvent } from "react";

import { apiFetch, ApiError } from "../../../lib/api";
import { PageHeader } from "../../../components/PageHeader";
import { LoadingSkeleton } from "../../../components/LoadingSkeleton";

interface FeedbackItem {
  id: string;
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

/** Evaluation feedback (Task 7 — evaluation experience).
 *
 * Trial tenants only (the API 403s everyone else, and the Shell
 * only links here for trial tenants). Every field is optional and
 * at least one answer is required; submitting feedback never blocks
 * using the evaluation, and no formal interview is required. */
export default function FeedbackPage() {
  const { data, isPending, isError, refetch } = useQuery({
    queryKey: ["evaluation-feedback"],
    queryFn: () => apiFetch<{ items: FeedbackItem[] }>("/evaluation/feedback"),
  });
  const [form, setForm] = useState({
    usability_rating: "",
    usability_notes: "",
    exception_workflow_notes: "",
    approx_invoice_volume: "",
    current_erp: "",
    decision_role: "",
    procurement_process: "",
    willingness_to_pay: "",
  });
  const [error, setError] = useState<string | null>(null);
  const [saved, setSaved] = useState(false);
  const [submitting, setSubmitting] = useState(false);

  function set<K extends keyof typeof form>(key: K, value: string) {
    setForm((prev) => ({ ...prev, [key]: value }));
    setSaved(false);
  }

  async function handleSubmit(event: FormEvent) {
    event.preventDefault();
    setError(null);
    const body: Record<string, string | number | null> = {
      usability_rating: form.usability_rating ? Number(form.usability_rating) : null,
      usability_notes: form.usability_notes.trim() || null,
      exception_workflow_notes: form.exception_workflow_notes.trim() || null,
      approx_invoice_volume: form.approx_invoice_volume.trim() || null,
      current_erp: form.current_erp.trim() || null,
      decision_role: form.decision_role.trim() || null,
      procurement_process: form.procurement_process.trim() || null,
      willingness_to_pay: form.willingness_to_pay.trim() || null,
    };
    if (Object.values(body).every((v) => v === null)) {
      setError("Answer at least one question — or skip this form entirely. Feedback is optional.");
      return;
    }
    setSubmitting(true);
    try {
      await apiFetch("/evaluation/feedback", {
        method: "POST",
        body: JSON.stringify(body),
      });
      setSaved(true);
      setForm({
        usability_rating: "",
        usability_notes: "",
        exception_workflow_notes: "",
        approx_invoice_volume: "",
        current_erp: "",
        decision_role: "",
        procurement_process: "",
        willingness_to_pay: "",
      });
      await refetch();
    } catch (e) {
      setError(
        e instanceof ApiError ? e.message : "Feedback could not be saved.",
      );
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <div>
      <PageHeader
        title="Evaluation feedback"
        subtitle="Optional — answer as much or as little as you like. Nothing here blocks using the evaluation, and no interview is required."
      />
      <p className="muted" style={{ fontSize: 13 }}>
        Evaluation only — this workspace uses synthetic data. Real
        financial records and live ERP connections are NOT supported in
        this evaluation.
      </p>
      <p className="muted" style={{ fontSize: 13 }}>
        The program administrator can see your feedback. It becomes eligible
        for cleanup with your trial data 30 days after the evaluation expires.
      </p>
      <form onSubmit={handleSubmit} noValidate>
        <div className="field">
          <label htmlFor="fb-rating">Usability (1–5)</label>
          <select
            id="fb-rating"
            value={form.usability_rating}
            onChange={(e) => set("usability_rating", e.target.value)}
          >
            <option value="">No rating</option>
            {[1, 2, 3, 4, 5].map((n) => (
              <option key={n} value={n}>
                {n}
              </option>
            ))}
          </select>
        </div>
        <div className="field">
          <label htmlFor="fb-usability">What was easy or hard to use?</label>
          <textarea
            id="fb-usability"
            rows={3}
            value={form.usability_notes}
            onChange={(e) => set("usability_notes", e.target.value)}
          />
        </div>
        <div className="field">
          <label htmlFor="fb-workflows">How did the invoice exception workflows feel?</label>
          <textarea
            id="fb-workflows"
            rows={3}
            value={form.exception_workflow_notes}
            onChange={(e) => set("exception_workflow_notes", e.target.value)}
          />
        </div>
        <div className="field">
          <label htmlFor="fb-volume">Approximate invoice volume</label>
          <input
            id="fb-volume"
            type="text"
            placeholder="e.g. 200 per month"
            value={form.approx_invoice_volume}
            onChange={(e) => set("approx_invoice_volume", e.target.value)}
          />
        </div>
        <div className="field">
          <label htmlFor="fb-erp">Current ERP</label>
          <input
            id="fb-erp"
            type="text"
            placeholder="e.g. Tally, SAP, QuickBooks, none"
            value={form.current_erp}
            onChange={(e) => set("current_erp", e.target.value)}
          />
        </div>
        <div className="field">
          <label htmlFor="fb-role">Your decision-making role</label>
          <input
            id="fb-role"
            type="text"
            placeholder="e.g. Finance manager"
            value={form.decision_role}
            onChange={(e) => set("decision_role", e.target.value)}
          />
        </div>
        <div className="field">
          <label htmlFor="fb-procurement">How does procurement work for you today?</label>
          <textarea
            id="fb-procurement"
            rows={3}
            value={form.procurement_process}
            onChange={(e) => set("procurement_process", e.target.value)}
          />
        </div>
        <div className="field">
          <label htmlFor="fb-pay">Willingness to pay</label>
          <textarea
            id="fb-pay"
            rows={3}
            placeholder="Would you pay for this, and under what terms?"
            value={form.willingness_to_pay}
            onChange={(e) => set("willingness_to_pay", e.target.value)}
          />
        </div>
        {error ? (
          <p className="field-error" role="alert">
            {error}
          </p>
        ) : null}
        {saved ? (
          <p role="status">Thanks — your feedback was saved.</p>
        ) : null}
        <button type="submit" className="button" disabled={submitting}>
          {submitting ? "Saving…" : "Submit feedback"}
        </button>
      </form>
      <section className="card" aria-label="Your feedback so far" style={{ marginTop: 24 }}>
        <h2>Your feedback so far</h2>
        {isPending ? (
          <LoadingSkeleton />
        ) : isError ? (
          <p className="muted">Previous feedback could not be loaded.</p>
        ) : data.items.length === 0 ? (
          <p className="muted">Nothing submitted yet.</p>
        ) : (
          <ul>
            {data.items.map((item) => (
              <li key={item.id}>
                {new Date(item.created_at).toLocaleString()}
                {item.current_erp ? ` — ERP: ${item.current_erp}` : ""}
                {item.usability_rating ? ` — usability: ${item.usability_rating}/5` : ""}
              </li>
            ))}
          </ul>
        )}
      </section>
    </div>
  );
}
