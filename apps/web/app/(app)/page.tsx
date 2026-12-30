"use client";

import { useQuery } from "@tanstack/react-query";
import Link from "next/link";
import { FileText, AlertTriangle, Receipt } from "lucide-react";

import { ApiError, formatMoney, getMetrics, listExceptions } from "../../lib/api";
import { useAuth } from "../../lib/auth";
import { activeMembership } from "../../lib/membership";
import { reasonLabel } from "../../lib/reasons";
import { formatVariance } from "../../lib/variance";
import { EmptyState } from "../../components/EmptyState";
import { LoadingSkeleton } from "../../components/LoadingSkeleton";
import { MetricCard } from "../../components/MetricCard";
import { PageHeader } from "../../components/PageHeader";
import { SeverityBadge } from "../../components/SeverityBadge";
import { StatusBadge } from "../../components/StatusBadge";

/** Dashboard (DESIGN.md §6, PRD F11): volume, exception rate, open
 *  exceptions by reason, flagged savings, and the queue of open
 *  exceptions that needs a human next. */
export default function DashboardPage() {
  const { user } = useAuth();
  const membership = user ? activeMembership(user) : undefined;
  // Task 7 (evaluation): an expired trial shows the expired state
  // and issues NO data queries (the API would 403 them all anyway —
  // the enabled flags stop the retry loop, not the enforcement).
  const trialExpired =
    !!membership?.is_trial &&
    !!membership.trial_expires_at &&
    new Date(membership.trial_expires_at) <= new Date();
  const { data, isPending, isError, error } = useQuery({
    queryKey: ["metrics"],
    queryFn: getMetrics,
    enabled: !trialExpired,
  });
  const attention = useQuery({
    queryKey: ["exceptions", "attention"],
    queryFn: () => listExceptions({ status: "open", limit: 5 }),
    enabled: !trialExpired,
  });

  const role = membership?.role;
  const subtitle = membership?.is_trial
    ? "Explore the samples. Approvals and payments are on hold."
    : role === "approver"
      ? "Open exceptions, decisions, and what has already been approved."
      : "Review what is waiting, upload new invoices, and prepare exceptions for approval.";

  if (trialExpired) {
    return (
      <div>
        <PageHeader title="Dashboard" subtitle={subtitle} />
        <div className="error-box" role="alert">
          This evaluation has expired
          {membership?.trial_expires_at
            ? ` on ${new Date(membership.trial_expires_at).toLocaleDateString(undefined, { year: "numeric", month: "long", day: "numeric" })}`
            : ""}
          . Contact us if you need more time.
        </div>
      </div>
    );
  }

  if (isPending) {
    return (
      <div>
        <PageHeader title="Dashboard" subtitle={subtitle} />
        <LoadingSkeleton />
      </div>
    );
  }

  if (isError) {
    return (
      <div>
        <PageHeader title="Dashboard" subtitle={subtitle} />
        <div className="error-box" role="alert">
          Metrics could not be loaded.
          {error instanceof ApiError && error.requestId
            ? ` Request ${error.requestId}.`
            : ""}{" "}
          <button type="button" className="button button-secondary" onClick={() => window.location.reload()}>
            Retry
          </button>
        </div>
      </div>
    );
  }

  const counts = data.counts_by_status ?? {};
  const reasons = data.open_by_reason ?? {};
  // The API's exception rate is invoices in "exception" status over
  // total invoices — NOT open exception rows over invoices. Name both
  // numbers, or the rate looks wrong (9 open rows / 24 invoices is
  // 37.5%, while the rate is 8 invoices in exception status / 24).
  const totalInvoices = data.total_invoices ?? Object.values(counts).reduce((a, b) => a + b, 0);
  const exceptionInvoices = counts.exception ?? 0;
  const exceptionRate =
    data.exception_rate !== undefined
      ? `${(data.exception_rate * 100).toFixed(1)}% of invoices are in exception status (${exceptionInvoices} of ${totalInvoices})`
      : "—";
  const openCount = data.open_exceptions ?? Object.values(reasons).reduce((a, b) => a + b, 0);

  return (
    <div aria-live="polite">
      <PageHeader title="Dashboard" subtitle={subtitle} />
      {membership?.is_trial && (
        <section className="card trial-start" aria-label="Your first invoice review">
          <div>
            <h2>Your first invoice review</h2>
            <ol>
              <li>Open a practice invoice, such as “Split quantity”.</li>
              <li>Select “Show Total on page 1” to check the highlighted amount.</li>
              <li>Review the matching results and open any flagged issue.</li>
            </ol>
            <p className="muted">Missing a sample? Contact your trial organizer.</p>
          </div>
          <Link className="button" href="/invoices">Open practice invoices</Link>
        </section>
      )}
      <div className="grid-3">
        <MetricCard
          icon={FileText}
          label="Total invoices"
          value={totalInvoices}
          sub="One invoice can have several exceptions."
        />
        <MetricCard
          icon={AlertTriangle}
          label="Open exceptions"
          value={openCount}
          sub={`Exception rate: ${exceptionRate}`}
        />
        <MetricCard
          icon={Receipt}
          label="Flagged overcharge"
          value={formatMoney(data.flagged_savings ?? null)}
          sub="Open contract overcharges. Currencies are not converted. Check each invoice before using this figure."
          tone="accent"
        />
      </div>

      <section className="card" aria-label={role === "approver" ? "Open exceptions" : "Needs your attention"}>
        <h2>
          {role === "approver" ? "Open exceptions" : "Needs your attention"}
          {openCount > 0 ? ` (${openCount} open)` : ""}
        </h2>
        {role === "approver" && !membership?.is_trial ? (
          <p className="muted">
            Segregation of duties: exceptions on invoices you uploaded or last edited
            need another approver — they are not yours to decide.
          </p>
        ) : null}
        {attention.isPending ? (
          <LoadingSkeleton />
        ) : attention.isError ? (
          <p className="muted">
            The attention queue could not be loaded. The figures above are still current;{" "}
            <Link href="/exceptions">open the exceptions queue</Link> to review them.
          </p>
        ) : attention.data.items.length === 0 ? (
          <EmptyState
            message={membership?.is_trial ? "No open exceptions. You can still review the samples." : "No open exceptions. Upload an invoice to begin."}
            action={
              <Link href="/invoices" className="button">
                Go to Invoices
              </Link>
            }
          />
        ) : (
          <div className="table-wrap">
            {attention.data.next_cursor && <p className="muted">Showing {attention.data.items.length} of {openCount} open exceptions.</p>}
            <table className="attention-list">
              <thead>
                <tr>
                  <th scope="col">Exception</th>
                  <th scope="col">Invoice</th>
                  <th scope="col">Severity</th>
                  <th scope="col" style={{ textAlign: "right" }}>
                    Variance
                  </th>
                </tr>
              </thead>
              <tbody>
                {attention.data.items.map((exception) => (
                  <tr key={exception.id}>
                    <td>
                      <Link href={`/exceptions/${exception.id}`}>
                        {reasonLabel(exception.reason_code)}
                      </Link>
                    </td>
                    <td>{exception.invoice_number ?? "—"}</td>
                    <td>
                      <SeverityBadge severity={exception.severity} />
                    </td>
                    <td className="amount" style={{ textAlign: "right" }}>
                      {formatVariance(exception.reason_code, exception.variance_amount, exception.invoice_currency)}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
        {attention.data && attention.data.items.length > 0 ? (
          <p style={{ marginTop: 12, marginBottom: 0 }}>
            <Link href="/exceptions">View all open exceptions</Link>
            {role === "approver" && !membership?.is_trial ? (
              <>
                {" · "}
                <Link href="/approvals">My pending approvals</Link>
              </>
            ) : null}
          </p>
        ) : null}
      </section>

      <div className="grid-2">
        <section className="card" aria-label="Invoices by status">
          <h2>Invoices by status</h2>
          {Object.keys(counts).length === 0 ? (
            <EmptyState
              message={membership?.is_trial ? "No samples available. Contact your trial organizer." : "No invoices yet. Upload an invoice to begin."}
              action={
                <Link href="/invoices" className="button">
                  Go to Invoices
                </Link>
              }
            />
          ) : (
            <div className="table-wrap">
              <table>
                <thead>
                  <tr>
                    <th scope="col">Status</th>
                    <th scope="col" style={{ textAlign: "right" }}>
                      Count
                    </th>
                  </tr>
                </thead>
                <tbody>
                  {Object.entries(counts).map(([status, count]) => (
                    <tr key={status}>
                      <td>
                        <StatusBadge status={status} />
                      </td>
                      <td className="amount" style={{ textAlign: "right" }}>
                        {count}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </section>
        <section className="card" aria-label="Open exceptions by reason">
          <h2>Open exceptions by reason</h2>
          {Object.keys(reasons).length === 0 ? (
            <p className="muted">No open exceptions.</p>
          ) : (
            <div className="table-wrap">
              <table>
                <thead>
                  <tr>
                    <th scope="col">Reason</th>
                    <th scope="col" style={{ textAlign: "right" }}>
                      Count
                    </th>
                  </tr>
                </thead>
                <tbody>
                  {Object.entries(reasons).map(([reason, count]) => (
                    <tr key={reason}>
                      <td>
                        <Link href={`/exceptions?reason_code=${encodeURIComponent(reason)}`}>
                          {reasonLabel(reason)}
                        </Link>
                      </td>
                      <td className="amount" style={{ textAlign: "right" }}>
                        {count}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </section>
      </div>
    </div>
  );
}
