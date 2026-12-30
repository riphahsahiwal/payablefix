"use client";

import { useQuery } from "@tanstack/react-query";
import Link from "next/link";

import { ApiError, listExceptions } from "../../../lib/api";
import { useAuth } from "../../../lib/auth";
import { activeMembership, decisionLimitText, roleLabel } from "../../../lib/membership";
import { reasonLabel } from "../../../lib/reasons";
import { formatVariance } from "../../../lib/variance";
import { EmptyState } from "../../../components/EmptyState";
import { LoadingSkeleton } from "../../../components/LoadingSkeleton";
import { Pagination, usePages } from "../../../components/Pagination";
import { PageHeader } from "../../../components/PageHeader";
import { SeverityBadge } from "../../../components/SeverityBadge";
import { StatusBadge } from "../../../components/StatusBadge";

/** Approvals — my pending decisions (DESIGN.md §6). Open exceptions
 *  awaiting an approver, with the signed-in user's approval limit shown
 *  so it is clear which items they can decide. */
export default function ApprovalsPage() {
  const { user } = useAuth();
  const pages = usePages();
  const { data, isPending, isError, error, refetch } = useQuery({
    queryKey: ["exceptions", "open", pages.cursor],
    queryFn: () => listExceptions({ status: "open", limit: 100, cursor: pages.cursor }),
  });

  if (isPending) {
    return (
      <div>
        <PageHeader title="Approvals" />
        <LoadingSkeleton />
      </div>
    );
  }
  if (isError) {
    return (
      <div>
        <PageHeader title="Approvals" />
        <div className="error-box" role="alert">
          Pending approvals could not be loaded.
          {error instanceof ApiError && error.requestId ? ` Request ${error.requestId}.` : ""} <button className="button button-secondary" onClick={() => void refetch()}>Retry</button>
        </div>
      </div>
    );
  }

  const items = data.items;
  const membership = activeMembership(user);
  const role = membership?.role;
  return (
    <div>
      <PageHeader
        title="Approvals"
        subtitle={
          user?.financial_action_hold || membership?.is_trial ? "Decisions are on hold. Open an exception to review its evidence." : user
            ? `Signed in as ${user.email}${membership ? ` (${roleLabel(membership.role)})` : ""}. ` +
              (role === "approver"
                ? `${decisionLimitText(membership?.approval_limit, role)}. Approving an exception you uploaded or edited is blocked by segregation of duties.`
                : role === "ap_clerk"
                  ? "You cannot approve exceptions. This list shows open exceptions awaiting an approver."
                  : "Open exceptions awaiting an approver.")
            : "Open exceptions awaiting an approver."
        }
      />
      {items.length === 0 ? (
        <EmptyState
          message={
            role === "ap_clerk"
              ? "No open exceptions are waiting for an approver."
              : "Nothing is waiting for your decision."
          }
        />
      ) : (
        <>
        <div className="table-wrap"><table className="queue-list" aria-live="polite">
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
            {items.map((exc) => (
              <tr key={exc.id}>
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
        </table></div>
        </>
      )}
      <Pagination pages={pages} next={data.next_cursor} />
    </div>
  );
}
