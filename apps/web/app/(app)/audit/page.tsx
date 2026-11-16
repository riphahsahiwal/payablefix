"use client";

import { useMutation, useQuery } from "@tanstack/react-query";
import { useState } from "react";

import { ApiError, listAudit, verifyAuditChain } from "../../../lib/api";
import { AuditTimeline } from "../../../components/AuditTimeline";
import { EmptyState } from "../../../components/EmptyState";
import { LoadingSkeleton } from "../../../components/LoadingSkeleton";
import { PageHeader } from "../../../components/PageHeader";

/** Audit log (PRD US-7): append-only hash-chained events + Verify chain.
 *  Verify reports "intact" or the first broken link — tamper detection. */
export default function AuditPage() {
  const [verifyResult, setVerifyResult] = useState<string | null>(null);
  const { data, isPending, isError, error } = useQuery({
    queryKey: ["audit"],
    queryFn: () => listAudit(100),
  });

  const verify = useMutation({
    mutationFn: verifyAuditChain,
    onSuccess: (result) => {
      setVerifyResult(
        result.intact
          ? `Chain intact — ${result.checked} events checked, no broken link.`
          : `Chain broken at event ${result.first_broken_id ?? "unknown"} (${result.checked} events checked).`,
      );
    },
    onError: (err) => {
      setVerifyResult(
        err instanceof ApiError
          ? `Verification failed: ${err.message}`
          : "Verification failed. Try again.",
      );
    },
  });

  return (
    <div>
      <PageHeader
        title="Audit log"
        subtitle="Every state change writes an audit event in the same transaction. Events are append-only and hash-chained; the chain can be verified at any time."
        actions={
          <button
            type="button"
            className="button"
            disabled={verify.isPending}
            onClick={() => verify.mutate()}
          >
            {verify.isPending ? "Verifying…" : "Verify chain"}
          </button>
        }
      />
      {verifyResult ? (
        <p role="status" className="card">
          {verifyResult}
        </p>
      ) : null}
      {isPending ? (
        <LoadingSkeleton />
      ) : isError ? (
        <div className="error-box" role="alert">
          Audit events could not be loaded.
          {error instanceof ApiError && error.requestId ? ` Request ${error.requestId}.` : ""}
        </div>
      ) : data.items.length === 0 ? (
        <EmptyState message="No audit events yet." />
      ) : (
        <section className="card" aria-label="Audit events">
          <AuditTimeline events={data.items} />
        </section>
      )}
    </div>
  );
}
