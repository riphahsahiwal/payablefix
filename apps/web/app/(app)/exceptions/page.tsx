"use client";

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import Link from "next/link";
import { useEffect, useRef, useState, type FormEvent } from "react";

import {
  ApiError,
  decideException,
  formatMoney,
  listExceptions,
  newIdempotencyKey,
} from "../../../lib/api";
import { EmptyState } from "../../../components/EmptyState";
import { LoadingSkeleton } from "../../../components/LoadingSkeleton";
import { StatusBadge } from "../../../components/StatusBadge";
import { useToast } from "../../../components/Toast";

/** Exception queue (DESIGN.md §6, §8): exceptions first, keyboard-first.
 *  J/K move the selection, A approve, R reject, / focuses search.
 *  A/R set the decision on the selected row; the reason is entered in
 *  the inline decision panel before submitting. Decisions always send
 *  an Idempotency-Key and a reason; the API enforces segregation of
 *  duties and approval limits. */
export default function ExceptionsPage() {
  const queryClient = useQueryClient();
  const { showToast } = useToast();
  const searchRef = useRef<HTMLInputElement>(null);
  const reasonRef = useRef<HTMLTextAreaElement>(null);
  const [status, setStatus] = useState("open");
  const [reasonCode, setReasonCode] = useState("");
  const [query, setQuery] = useState("");
  const [selected, setSelected] = useState(0);
  const [decision, setDecision] = useState<"approve" | "reject" | null>(null);
  const [reason, setReason] = useState("");
  const [decisionError, setDecisionError] = useState<string | null>(null);

  const { data, isPending, isError, error } = useQuery({
    queryKey: ["exceptions", status, reasonCode],
    queryFn: () => listExceptions({ status: status || undefined, reason_code: reasonCode || undefined, limit: 25 }),
  });

  const items = (data?.items ?? []).filter(
    (exc) =>
      !query ||
      exc.reason_code.toLowerCase().includes(query.toLowerCase()) ||
      (exc.invoice_id ?? "").toLowerCase().includes(query.toLowerCase()),
  );
  const selectedExc = items[Math.max(0, Math.min(selected, items.length - 1))];

  useEffect(() => {
    setSelected(0);
    setDecision(null);
  }, [status, reasonCode]);

  useEffect(() => {
    function onKey(event: KeyboardEvent) {
      const target = event.target as HTMLElement | null;
      const typing =
        target && (target.tagName === "INPUT" || target.tagName === "TEXTAREA" || target.tagName === "SELECT");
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
      } else if (event.key === "a" || event.key === "A") {
        event.preventDefault();
        setDecision("approve");
        reasonRef.current?.focus();
      } else if (event.key === "r" || event.key === "R") {
        event.preventDefault();
        setDecision("reject");
        reasonRef.current?.focus();
      }
    }
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [items.length]);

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
    decide.mutate();
  }

  return (
    <div>
      <h1>Exceptions</h1>
      <p className="muted">
        Keyboard: J/K move · A approve · R reject · / search. Every decision needs a reason and
        is written to the audit log.
      </p>

      <section className="card" aria-label="Filters">
        <div className="grid-3">
          <div className="field">
            <label htmlFor="exc-status">Status</label>
            <select id="exc-status" value={status} onChange={(e) => setStatus(e.target.value)}>
              <option value="open">Open</option>
              <option value="">All</option>
              <option value="approved">Approved</option>
              <option value="rejected">Rejected</option>
            </select>
          </div>
          <div className="field">
            <label htmlFor="exc-reason">Reason code</label>
            <select id="exc-reason" value={reasonCode} onChange={(e) => setReasonCode(e.target.value)}>
              <option value="">All reasons</option>
              {[
                "DUPLICATE_INVOICE",
                "VENDOR_UNKNOWN",
                "PO_NOT_FOUND",
                "PO_CLOSED",
                "QTY_EXCEEDS_GRN",
                "PRICE_ABOVE_PO",
                "PRICE_ABOVE_CONTRACT",
                "TAX_MISMATCH",
                "TOTAL_MISMATCH",
                "CURRENCY_MISMATCH",
                "LOW_CONFIDENCE_FIELD",
              ].map((code) => (
                <option key={code} value={code}>
                  {code}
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
              placeholder="Reason code or invoice id…"
              value={query}
              onChange={(e) => setQuery(e.target.value)}
            />
          </div>
        </div>
      </section>

      {isPending ? (
        <LoadingSkeleton />
      ) : isError ? (
        <div className="error-box" role="alert">
          Exceptions could not be loaded. Nothing was posted.
          {error instanceof ApiError && error.requestId ? ` Request ${error.requestId}.` : ""}
        </div>
      ) : items.length === 0 ? (
        <EmptyState message="No exceptions. Upload an invoice to begin." />
      ) : (
        <section aria-live="polite">
          <div className="table-wrap"><table>
            <thead>
              <tr>
                <th scope="col">Reason</th>
                <th scope="col">Severity</th>
                <th scope="col">Invoice</th>
                <th scope="col">Variance</th>
                <th scope="col">Status</th>
              </tr>
            </thead>
            <tbody>
              {items.map((exc, index) => (
                <tr
                  key={exc.id}
                  aria-selected={index === selected}
                  onClick={() => setSelected(index)}
                  style={{ cursor: "pointer" }}
                >
                  <td>
                    <Link href={`/exceptions/${exc.id}`}>{exc.reason_code}</Link>
                  </td>
                  <td>{exc.severity}</td>
                  <td>
                    {exc.invoice_id ? (
                      <Link href={`/invoices/${exc.invoice_id}`}>
                        {exc.invoice_number ?? `${exc.invoice_id.slice(0, 12)}…`}
                      </Link>
                    ) : (
                      "—"
                    )}
                  </td>
                  <td className="amount">{formatMoney(exc.variance_amount)}</td>
                  <td>
                    <StatusBadge status={exc.status} />
                  </td>
                </tr>
              ))}
            </tbody>
          </table></div>

          {selectedExc ? (
            <form
              onSubmit={handleDecisionSubmit}
              className="card"
              aria-label="Decide selected exception"
              style={{ marginTop: 16 }}
            >
              <h2>
                Decide: {selectedExc.reason_code}{" "}
                <small className="muted">({selectedExc.id})</small>
              </h2>
              <p>{selectedExc.agent_explanation ?? "No explanation recorded."}</p>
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
                Submit decision
              </button>
            </form>
          ) : null}
        </section>
      )}
    </div>
  );
}
