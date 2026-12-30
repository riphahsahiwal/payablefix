"use client";

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import Link from "next/link";
import { useEffect, useRef, useState, type FormEvent } from "react";

import {
  ApiError,
  decideException,
  formatMoney,
  getException,
  listExceptions,
  newIdempotencyKey,
} from "../../../lib/api";
import { useAuth } from "../../../lib/auth";
import {
  activeMembership,
  approvalLimitText,
  decisionLimitText,
  roleLabel,
} from "../../../lib/membership";
import { REASON_LABELS, reasonLabel } from "../../../lib/reasons";
import { canDecide, sodMessage, useSodBlock } from "../../../lib/sod";
import { formatVariance } from "../../../lib/variance";
import { Pagination, usePages } from "../../../components/Pagination";
import type { ApiException } from "../../../lib/types";
import { DecisionConfirm } from "../../../components/DecisionConfirm";
import { EmptyState } from "../../../components/EmptyState";
import { LoadingSkeleton } from "../../../components/LoadingSkeleton";
import { PageHeader } from "../../../components/PageHeader";
import { SeverityBadge } from "../../../components/SeverityBadge";
import { StatusBadge } from "../../../components/StatusBadge";
import { useToast } from "../../../components/Toast";

/** Exception queue (DESIGN.md §6, §8): exceptions first, keyboard-first.
 *  J/K move the selection, A approve, R reject, / focuses search.
 *  A/R set the decision on the selected row; the reason is entered in
 *  the inline decision panel before submitting. Decisions always send
 *  an Idempotency-Key and a reason; the API enforces segregation of
 *  duties and approval limits. */
export default function ExceptionsPage() {
  const { user } = useAuth();
  const held = user?.financial_action_hold || activeMembership(user)?.is_trial;
  const searchRef = useRef<HTMLInputElement>(null);
  const pages = usePages();
  const [status, setStatus] = useState("open");
  const [reasonCode, setReasonCode] = useState("");
  const [query, setQuery] = useState("");
  const [selected, setSelected] = useState(0);
  const filters = {
    status: status || undefined,
    reason_code: reasonCode || undefined,
    q: query.trim() || undefined,
    limit: 25,
    cursor: pages.cursor,
  };
  const { data, isPending, isError, error, refetch } = useQuery({
    queryKey: ["exceptions", "queue", filters],
    queryFn: () => listExceptions(filters),
  });
  const items = data?.items ?? [];
  const selectedExc = items[selected] ?? items[0];
  const resetPage = () => {
    setSelected(0);
    pages.reset();
  };

  useEffect(() => {
    setSelected(0);
  }, [pages.cursor]);

  useEffect(() => {
    function onKey(event: KeyboardEvent) {
      if (event.metaKey || event.ctrlKey || event.altKey || event.defaultPrevented) return;
      const target = event.target as HTMLElement | null;
      const typing =
        target &&
        (target.tagName === "INPUT" ||
          target.tagName === "TEXTAREA" ||
          target.tagName === "SELECT");
      if (event.key === "/" && !typing) {
        event.preventDefault();
        searchRef.current?.focus();
        return;
      }
      if (typing) return;
      if (event.key === "j" || event.key === "J") {
        event.preventDefault();
        setSelected((s) => Math.max(0, Math.min(s + 1, items.length - 1)));
      } else if (event.key === "k" || event.key === "K") {
        event.preventDefault();
        setSelected((s) => Math.max(s - 1, 0));
      }
    }
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [items.length]);

  return (
    <div>
      <PageHeader
        title="Exceptions"
        subtitle={
          held
            ? "Choose a reason to see the evidence. This queue is read-only."
            : "Open a reason to review the evidence. Approvers can use A to approve or R to reject after review."
        }
      />

      <section className="card filters" aria-label="Filters">
        <div className="grid-3">
          <div className="field">
            <label htmlFor="exc-status">Status</label>
            <select
              id="exc-status"
              value={status}
              onChange={(e) => {
                resetPage();
                setStatus(e.target.value);
              }}
            >
              <option value="open">Open</option>
              <option value="">All</option>
              <option value="approved">Approved</option>
              <option value="rejected">Rejected</option>
            </select>
          </div>
          <div className="field">
            <label htmlFor="exc-reason">Reason</label>
            <select
              id="exc-reason"
              value={reasonCode}
              onChange={(e) => {
                resetPage();
                setReasonCode(e.target.value);
              }}
            >
              <option value="">All reasons</option>
              {Object.keys(REASON_LABELS).map((code) => (
                <option key={code} value={code}>
                  {reasonLabel(code)}
                </option>
              ))}
            </select>
          </div>
          <div className="field">
            <label htmlFor="exc-search">Search ( / )</label>
            <input
              id="exc-search"
              ref={searchRef}
              type="search"
              placeholder="Reason or invoice number…"
              value={query}
              maxLength={200}
              onChange={(e) => {
                resetPage();
                setQuery(e.target.value);
              }}
            />
          </div>
        </div>
        {(query || reasonCode || status !== "open") && (
          <button
            className="button button-ghost"
            type="button"
            onClick={() => {
              resetPage();
              setStatus("open");
              setReasonCode("");
              setQuery("");
            }}
          >
            Clear filters
          </button>
        )}
      </section>

      {isPending ? (
        <LoadingSkeleton />
      ) : isError ? (
        <div className="error-box" role="alert">
          Exceptions could not be loaded.{" "}
          <button className="button button-secondary" type="button" onClick={() => void refetch()}>
            Retry
          </button>
          {error instanceof ApiError && error.requestId ? ` Request ${error.requestId}.` : ""}
        </div>
      ) : items.length === 0 ? (
        <EmptyState
          message={
            query || reasonCode || status !== "open"
              ? "No exceptions match these filters. Clear filters to see open items."
              : "No open exceptions to review."
          }
        />
      ) : (
        <section aria-live="polite">
          <p className="muted">
            Showing {items.length} {status ? `${status} ` : ""}exception
            {items.length === 1 ? "" : "s"} on this page. Use J and K to select a row or / to
            search.
          </p>
          <div className="table-wrap">
            <table className="queue-list">
              <thead>
                <tr>
                  <th scope="col">Reason</th>
                  <th scope="col">Severity</th>
                  <th scope="col">Invoice</th>
                  <th scope="col" style={{ textAlign: "right" }}>
                    Variance
                  </th>
                  <th scope="col">Status</th>
                </tr>
              </thead>
              <tbody>
                {items.map((exc, index) => (
                  <tr
                    key={exc.id}
                    aria-selected={selectedExc?.id === exc.id}
                    onClick={() => setSelected(index)}
                    style={{ cursor: "pointer" }}
                  >
                    <td>
                      <Link href={`/exceptions/${exc.id}`}>{reasonLabel(exc.reason_code)}</Link>
                    </td>
                    <td>
                      <SeverityBadge severity={exc.severity} />
                    </td>
                    <td>
                      {exc.invoice_id ? (
                        <Link href={`/invoices/${exc.invoice_id}`}>
                          {exc.invoice_number ?? `${exc.invoice_id.slice(0, 12)}…`}
                        </Link>
                      ) : (
                        "—"
                      )}
                    </td>
                    <td className="amount" style={{ textAlign: "right" }}>
                      {formatVariance(exc.reason_code, exc.variance_amount, exc.invoice_currency)}
                    </td>
                    <td>
                      <StatusBadge status={exc.status} />
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          {selectedExc && <SelectedException key={selectedExc.id} selectedExc={selectedExc} />}
        </section>
      )}
      {!isPending && <Pagination pages={pages} next={data?.next_cursor} />}
    </div>
  );
}

/** Key all approval state to one exception, even during a list refetch. */
function SelectedException({ selectedExc }: { selectedExc: ApiException }) {
  const { user } = useAuth();
  const held = user?.financial_action_hold || activeMembership(user)?.is_trial;
  const queryClient = useQueryClient();
  const { showToast } = useToast();
  const reasonRef = useRef<HTMLTextAreaElement>(null);
  const [decision, setDecision] = useState<"approve" | "reject" | null>(null);
  const [reason, setReason] = useState("");
  const [decisionError, setDecisionError] = useState<string | null>(null);
  const [confirming, setConfirming] = useState(false);

  // The queue list does not carry the invoice uploader, so the selected
  // exception's detail is fetched for the segregation-of-duties check
  // (same query key as the detail page — the fetch is shared).
  const { data: selectedDetail } = useQuery({
    queryKey: ["exception", selectedExc?.id],
    queryFn: () => getException(selectedExc?.id ?? ""),
    enabled: !held && canDecide(activeMembership(user)?.role),
  });
  const role = user ? activeMembership(user)?.role : undefined;
  const limit = user ? activeMembership(user)?.approval_limit : undefined;
  const sodBlock = useSodBlock(
    user?.id,
    held || !canDecide(role) ? undefined : selectedExc.invoice_id,
    selectedDetail?.uploaded_by,
  );

  useEffect(() => {
    if (held || !canDecide(role) || sodBlock || confirming || selectedExc.status !== "open") return;
    function onKey(event: KeyboardEvent) {
      if (event.ctrlKey || event.metaKey || event.altKey || event.defaultPrevented) return;
      if ((event.target as HTMLElement)?.matches?.("input, textarea, select, [contenteditable]"))
        return;
      const key = event.key.toLowerCase();
      if (key !== "a" && key !== "r") return;
      event.preventDefault();
      setDecision(key === "a" ? "approve" : "reject");
      reasonRef.current?.focus();
    }
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [held, role, sodBlock, confirming, selectedExc.status]);

  const decide = useMutation({
    mutationFn: () => {
      if (!selectedExc || !decision) throw new Error("Nothing selected");
      return decideException(selectedExc.id, decision, reason, newIdempotencyKey());
    },
    onSuccess: (result) => {
      showToast(`Exception ${result.status}.`);
      setDecision(null);
      setReason("");
      setDecisionError(null);
      void queryClient.invalidateQueries({ queryKey: ["exceptions"] });
      void queryClient.invalidateQueries({ queryKey: ["invoice", selectedExc.invoice_id] });
      void queryClient.invalidateQueries({ queryKey: ["metrics"] });
    },
    onError: (err) => {
      if (err instanceof ApiError) {
        if (err.code === "SEGREGATION_OF_DUTIES") {
          setDecisionError(
            "You cannot decide this exception — you uploaded or edited the invoice.",
          );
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

  function handleDecisionSubmit(event: FormEvent) {
    event.preventDefault();
    if (!decision) {
      setDecisionError("Choose Approve or Reject first.");
      return;
    }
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

  if (selectedExc.status !== "open") {
    return (
      <p>
        <Link href={`/exceptions/${selectedExc.id}`}>View decision</Link>
      </p>
    );
  }
  return held ? (
    <div className="card" style={{ marginTop: 16 }}>
      <h2>{reasonLabel(selectedExc.reason_code)}</h2>
      <p role="status">Decisions are on hold. You can still review the evidence.</p>
      <Link href={`/exceptions/${selectedExc.id}`}>Full detail</Link>
    </div>
  ) : !canDecide(role) ? (
    <div className="card" aria-label="Decide selected exception" style={{ marginTop: 16 }}>
      <h2>Decide: {reasonLabel(selectedExc.reason_code)}</h2>
      <div className="banner" role="status">
        {role
          ? `Your role (${roleLabel(role)}) cannot decide exceptions — an approver must decide this exception.`
          : "Your account has no role in this tenant, so you cannot decide exceptions."}
      </div>
      <p className="muted">
        Invoice {selectedExc.invoice_number ?? "—"}
        {selectedExc.variance_amount
          ? ` · Variance ${formatVariance(selectedExc.reason_code, selectedExc.variance_amount, selectedExc.invoice_currency)}`
          : ""}
        {` · ${decisionLimitText(limit, role)}.`}
      </p>
      <p>
        <Link href={`/exceptions/${selectedExc.id}`}>Full detail</Link>
      </p>
    </div>
  ) : sodBlock ? (
    <div className="card" aria-label="Decide selected exception" style={{ marginTop: 16 }}>
      <h2>Decide: {reasonLabel(selectedExc.reason_code)}</h2>
      <div className="banner" role="status">
        {sodMessage(sodBlock)}
      </div>
      <p className="muted">
        Invoice {selectedExc.invoice_number ?? "—"}
        {selectedExc.variance_amount
          ? ` · Variance ${formatVariance(selectedExc.reason_code, selectedExc.variance_amount, selectedExc.invoice_currency)}`
          : ""}
        {` · ${decisionLimitText(limit, role)}.`}
      </p>
      <p>
        <Link href={`/exceptions/${selectedExc.id}`}>Full detail</Link>
      </p>
    </div>
  ) : confirming && decision ? (
    <DecisionConfirm
      decision={decision}
      invoiceText={selectedExc.invoice_number ?? "—"}
      // The approval limit is checked against the invoice
      // total, not the variance — the confirmation must show
      // the total as the amount, with the variance alongside.
      amountText={formatMoney(selectedExc.invoice_total, selectedExc.invoice_currency)}
      varianceText={
        selectedExc.variance_amount
          ? formatVariance(
              selectedExc.reason_code,
              selectedExc.variance_amount,
              selectedExc.invoice_currency,
            )
          : undefined
      }
      limitText={approvalLimitText(limit)}
      reason={reason}
      pending={decide.isPending}
      onConfirm={confirmDecision}
      onCancel={() => setConfirming(false)}
    />
  ) : (
    <form
      onSubmit={handleDecisionSubmit}
      className="card"
      aria-label="Decide selected exception"
      style={{ marginTop: 16 }}
    >
      <h2>Decide: {reasonLabel(selectedExc.reason_code)}</h2>
      <p className="muted">
        Invoice {selectedExc.invoice_number ?? "—"}
        {selectedExc.variance_amount
          ? ` · Variance ${formatVariance(selectedExc.reason_code, selectedExc.variance_amount, selectedExc.invoice_currency)}`
          : ""}
        {` · ${decisionLimitText(limit, role)}.`}
      </p>
      <h3>
        {selectedExc.explanation_source === "template"
          ? "Rule-based explanation"
          : "AI-generated explanation"}
      </h3>
      <p>{selectedExc.agent_explanation ?? "No explanation recorded."}</p>
      <p className="muted">
        <small>
          {selectedExc.explanation_source === "template"
            ? "Source: rule-based template — no AI model ran."
            : `Source: ${selectedExc.explanation_source ?? "unknown"}.`}
        </small>
      </p>
      <div style={{ display: "flex", gap: 8, marginBottom: 12 }} role="group" aria-label="Decision">
        <button
          type="button"
          className={`button${decision === "approve" ? "" : " button-secondary"}`}
          aria-pressed={decision === "approve"}
          onClick={() => setDecision("approve")}
        >
          Approve (A)
        </button>
        <button
          type="button"
          className={`button${decision === "reject" ? " button-danger" : " button-secondary"}`}
          aria-pressed={decision === "reject"}
          onClick={() => setDecision("reject")}
        >
          Reject (R)
        </button>
        <Link href={`/exceptions/${selectedExc.id}`} className="button button-ghost">
          Full detail
        </Link>
      </div>
      <div className="field">
        <label htmlFor="decision-reason">Reason (required)</label>
        <textarea
          id="decision-reason"
          ref={reasonRef}
          value={reason}
          onChange={(e) => setReason(e.target.value)}
          aria-describedby={decisionError ? "decision-error" : undefined}
          aria-invalid={decisionError ? true : undefined}
        />
      </div>
      {decisionError ? (
        <p id="decision-error" className="field-error" role="alert">
          {decisionError}
        </p>
      ) : null}
      <button type="submit" className="button" disabled={decide.isPending || !decision}>
        Review decision
      </button>
    </form>
  );
}
