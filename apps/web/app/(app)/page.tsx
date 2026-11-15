"use client";

import { useQuery } from "@tanstack/react-query";
import Link from "next/link";

import { ApiError, formatMoney, getMetrics } from "../../lib/api";
import { EmptyState } from "../../components/EmptyState";
import { LoadingSkeleton } from "../../components/LoadingSkeleton";

/** Dashboard (DESIGN.md §6, PRD F11): volume, exception rate, open
 *  exceptions by reason, flagged savings. */
export default function DashboardPage() {
  const { data, isPending, isError, error } = useQuery({
    queryKey: ["metrics"],
    queryFn: getMetrics,
  });

  if (isPending) {
    return (
      <div>
        <h1>Dashboard</h1>
        <LoadingSkeleton />
      </div>
    );
  }

  if (isError) {
    return (
      <div>
        <h1>Dashboard</h1>
        <div className="error-box" role="alert">
          Metrics could not be loaded. Nothing was posted.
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
  const exceptionRate =
    data.exception_rate !== undefined
      ? `${(data.exception_rate * 100).toFixed(1)}%`
      : "—";

  return (
    <div aria-live="polite">
      <h1>Dashboard</h1>
      <div className="grid-3">
        <section className="card" aria-label="Total invoices">
          <h2>Total invoices</h2>
          <p style={{ fontSize: 30, lineHeight: "38px", fontWeight: 600 }}>
            {data.total_invoices ?? Object.values(counts).reduce((a, b) => a + b, 0)}
          </p>
        </section>
        <section className="card" aria-label="Open exceptions">
          <h2>Open exceptions</h2>
          <p style={{ fontSize: 30, lineHeight: "38px", fontWeight: 600 }}>
            {data.open_exceptions ?? Object.values(reasons).reduce((a, b) => a + b, 0)}
          </p>
          <p className="muted">Exception rate: {exceptionRate}</p>
        </section>
        <section className="card" aria-label="Flagged savings">
          <h2>Flagged savings</h2>
          <p style={{ fontSize: 30, lineHeight: "38px", fontWeight: 600 }}>
            <span className="amount">{formatMoney(data.flagged_savings ?? null)}</span>
          </p>
          <p className="muted">Sum of price-above-contract variances on open exceptions.</p>
        </section>
      </div>

      <div className="grid-2">
        <section className="card" aria-label="Invoices by status">
          <h2>Invoices by status</h2>
          {Object.keys(counts).length === 0 ? (
            <EmptyState
              message="No invoices yet. Upload an invoice to begin."
              action={
                <Link href="/invoices" className="button">
                  Go to Invoices
                </Link>
              }
            />
          ) : (
            <div className="table-wrap"><table>
              <thead>
                <tr>
                  <th scope="col">Status</th>
                  <th scope="col">Count</th>
                </tr>
              </thead>
              <tbody>
                {Object.entries(counts).map(([status, count]) => (
                  <tr key={status}>
                    <td>{status}</td>
                    <td className="amount">{count}</td>
                  </tr>
                ))}
              </tbody>
            </table></div>
          )}
        </section>
        <section className="card" aria-label="Open exceptions by reason">
          <h2>Open exceptions by reason</h2>
          {Object.keys(reasons).length === 0 ? (
            <p className="muted">No open exceptions.</p>
          ) : (
            <div className="table-wrap"><table>
              <thead>
                <tr>
                  <th scope="col">Reason</th>
                  <th scope="col">Count</th>
                </tr>
              </thead>
              <tbody>
                {Object.entries(reasons).map(([reason, count]) => (
                  <tr key={reason}>
                    <td>
                      <Link href={`/exceptions?reason_code=${encodeURIComponent(reason)}`}>
                        {reason}
                      </Link>
                    </td>
                    <td className="amount">{count}</td>
                  </tr>
                ))}
              </tbody>
            </table></div>
          )}
        </section>
      </div>
    </div>
  );
}
