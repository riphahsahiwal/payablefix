"use client";

import { useState } from "react";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { ApiError, apiFetch } from "../lib/api";

type Trial = {
  id: string;
  name: string;
  trial_retention_until: string;
  retention_due: boolean;
};

export function TrialRetention() {
  const client = useQueryClient();
  const [selected, setSelected] = useState("");
  const [confirmation, setConfirmation] = useState("");
  const [inventory, setInventory] = useState(false);
  const [receipt, setReceipt] = useState("");
  const trials = useQuery({
    queryKey: ["trial-retention"],
    queryFn: () => apiFetch<{ items: Trial[] }>("/evaluation/trials"),
    refetchInterval: 60 * 60 * 1000,
  });
  const due = trials.data?.items?.filter((t) => t.retention_due === true) ?? [];
  const active = due.find((t) => t.id === selected);
  const cleanup = useMutation({
    retry: false,
    mutationFn: async ({id, reconcile}: {id: string; reconcile: boolean}) => {
      const result = await apiFetch<{
        tenant_id: string;
        deleted_counts: Record<string, number>;
      }>("/evaluation/trials/" + encodeURIComponent(id) + (reconcile ? "/receipt" : ""), { method: reconcile ? "GET" : "DELETE" });
      if (result?.tenant_id !== id || !result.deleted_counts)
        throw new Error("Unconfirmed cleanup");
      return result;
    },
    onSuccess: async ({ tenant_id, deleted_counts }) => {
      setReceipt(
        `Removed trial records for ${tenant_id} including ${deleted_counts.memberships ?? 0} memberships and ${deleted_counts.extraction_runs ?? 0} source records. Verify external originals, identities, invitation history and backup expiry separately.`,
      );
      setSelected("");
      setInventory(false);
      setConfirmation("");
      await Promise.all(
        ["trial-retention", "evaluation-feedback-all"].map((key) =>
          client.invalidateQueries({ queryKey: [key] }),
        ),
      );
    },
  });
  function select(id: string) {
    setReceipt("");
    setInventory(false);
    setSelected(id);
    setConfirmation("");
    cleanup.reset();
  }
  return (
    <section className="card" aria-label="Trial retention">
      <h2>Trial cleanup</h2>
      {receipt && <p role="status">{receipt}</p>}
      {trials.isPending ? (
        <p>Checking retention dates…</p>
      ) : trials.isError ? (
        <p role="alert">
          Unable to verify retention dates.{" "}
          <button type="button" onClick={() => void trials.refetch()}>
            Retry
          </button>
        </p>
      ) : due.length === 0 ? (
        <p>No trials are due for cleanup.</p>
      ) : (
        due.map((t) => (
          <p key={t.id}>
            {t.name} · Due{" "}
            {new Date(t.trial_retention_until).toLocaleDateString()}{" "}
            <button
              className="button button-secondary"
              type="button"
              disabled={cleanup.isPending}
              aria-label={`Review cleanup for ${t.name}`}
              onClick={() => select(t.id)}
            >
              Review cleanup
            </button>
          </p>
        ))
      )}
      {active && !trials.isError && (
        <form
          onSubmit={(e) => {
            e.preventDefault();
            if (inventory && confirmation === active.id && !cleanup.isPending && !cleanup.isError)
              cleanup.mutate({id: active.id, reconcile: false});
          }}
        >
          <strong>Delete the trial records for {active.name}?</strong>
          <p>
            This permanently removes invoices, feedback, memberships and the
            trial audit history. Record the authorized file and identity cleanup
            checklist first. The program audit retains the deletion receipt.
          </p>
          <label>
            <input type="checkbox" checked={inventory} disabled={cleanup.isPending}
              onChange={(event) => setInventory(event.target.checked)} />
            I recorded the cleanup inventory and verified authorization, shared identities, stored files and backup retention.
          </label>
          <label>
            Type the trial ID to confirm <code>{active.id}</code>
            <input
              value={confirmation}
              disabled={cleanup.isPending}
              onChange={(e) => setConfirmation(e.target.value)}
              autoComplete="off"
            />
          </label>
          {cleanup.isError && (
            <p role="alert">
              {cleanup.error instanceof ApiError
                ? cleanup.error.message
                : "Could not confirm deletion. Refresh the trial list before retrying."}
            </p>
          )}
          {cleanup.isError ? (
            <button type="button" className="button button-secondary"
              onClick={() => cleanup.mutate({id: active.id, reconcile: true})}>
              Check deletion receipt
            </button>
          ) : <button
            type="submit"
            className="button"
            disabled={!inventory || confirmation !== active.id || cleanup.isPending}
          >
            Delete trial records
          </button>}{" "}
          <button
            type="button"
            className="button button-secondary"
            disabled={cleanup.isPending}
            onClick={() => select("")}
          >
            Cancel cleanup
          </button>
        </form>
      )}
    </section>
  );
}
