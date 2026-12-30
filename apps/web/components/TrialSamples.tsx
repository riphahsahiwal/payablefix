"use client";

import { useQuery } from "@tanstack/react-query";
import Link from "next/link";
import { apiFetch } from "../lib/api";

interface Sample {
  id: string;
  label: string;
}

export function useTrialSamples(tenant?: string) {
  return useQuery({
    enabled: !!tenant,
    queryKey: ["trial-samples", tenant],
    queryFn: () => apiFetch<{ items: Sample[] }>("/evaluation/samples"),
  });
}

export function TrialSamples({ samples }: { samples: ReturnType<typeof useTrialSamples> }) {
  return (
    <section className="card sample-kit" aria-labelledby="sample-heading">
      <h2 id="sample-heading">Practice invoices</h2>
      <p>
        Choose an example to compare the PDF with the results. Keep personal or financial
        information out of this workspace.
      </p>
      {samples.isPending ? (
        <p role="status">Loading examples…</p>
      ) : samples.isError ? (
        <p role="alert">
          Could not load examples.{" "}
          <button
            type="button"
            className="button button-secondary"
            onClick={() => void samples.refetch()}
          >
            Retry
          </button>
        </p>
      ) : samples.data?.items?.length ? (
        <ul className="trial-samples">
          {samples.data.items.map(({ id, label }) => (
            <li key={id}>
              <Link href={`/invoices/${encodeURIComponent(id)}`}>{label}</Link>
            </li>
          ))}
        </ul>
      ) : (
        <p role="status">This trial has no practice PDFs. Contact your evaluation organizer.</p>
      )}
    </section>
  );
}
