"use client";

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { useEffect, useState, type FormEvent } from "react";

import { ApiError, getSettings, updateSettings } from "../../../lib/api";
import { useAuth } from "../../../lib/auth";
import { activeMembership, roleLabel } from "../../../lib/membership";
import { LoadingSkeleton } from "../../../components/LoadingSkeleton";
import { PageHeader } from "../../../components/PageHeader";
import { useToast } from "../../../components/Toast";

/** Settings (API.md §4): match tolerances and confidence threshold.
 *  Admin only — other roles see an explanation instead of the form. */
export default function SettingsPage() {
  const { user } = useAuth();
  const queryClient = useQueryClient();
  const { showToast } = useToast();
  // The admin gate reads the role from the user's membership for the
  // active tenant (GET /auth/me nests it under `memberships`).
  const membership = activeMembership(user);
  const [price, setPrice] = useState("");
  const [qty, setQty] = useState("");
  const [amount, setAmount] = useState("");
  const [confidence, setConfidence] = useState("");
  const [error, setError] = useState<string | null>(null);

  const { data, isPending, isError, error: loadError } = useQuery({
    queryKey: ["settings"],
    queryFn: getSettings,
    enabled: membership?.role === "admin",
  });

  useEffect(() => {
    if (data) {
      setPrice(String(data.price_tolerance_pct ?? "0"));
      setQty(String(data.qty_tolerance_pct ?? "0.02"));
      setAmount(String(data.amount_tolerance ?? "0.01"));
      setConfidence(String(data.confidence_threshold ?? "0.70"));
    }
  }, [data]);

  const save = useMutation({
    mutationFn: () =>
      updateSettings({
        price_tolerance_pct: price,
        qty_tolerance_pct: qty,
        amount_tolerance: amount,
        confidence_threshold: confidence,
      }),
    onSuccess: () => {
      showToast("Settings saved.");
      void queryClient.invalidateQueries({ queryKey: ["settings"] });
    },
    onError: (err) => {
      setError(err instanceof ApiError ? err.message : "Saving settings failed.");
    },
  });

  if (user && membership?.role !== "admin") {
    return (
      <div>
        <PageHeader title="Settings" />
        <p>
          Settings are managed by an administrator. You are signed in as {user.email}
          {membership ? ` (${roleLabel(membership.role)})` : ""}.
        </p>
      </div>
    );
  }

  if (isPending) {
    return (
      <div>
        <PageHeader title="Settings" />
        <LoadingSkeleton />
      </div>
    );
  }
  if (isError) {
    return (
      <div>
        <PageHeader title="Settings" />
        <div className="error-box" role="alert">
          Settings could not be loaded.
          {loadError instanceof ApiError && loadError.requestId
            ? ` Request ${loadError.requestId}.`
            : ""}
        </div>
      </div>
    );
  }

  function handleSubmit(event: FormEvent) {
    event.preventDefault();
    setError(null);
    save.mutate();
  }

  return (
    <div>
      <PageHeader
        title="Settings"
        subtitle="Match tolerances and the confidence threshold. Defaults per PRD US-2: price tolerance 0, quantity tolerance 2%."
      />
      <form onSubmit={handleSubmit} className="card" aria-label="Match settings">
        <div className="field">
          <label htmlFor="set-price">Price tolerance (fraction, 0 = exact)</label>
          <input
            id="set-price"
            inputMode="decimal"
            value={price}
            onChange={(e) => setPrice(e.target.value)}
            aria-describedby="set-price-help"
          />
          <small id="set-price-help" className="muted">
            e.g. 0.02 allows a 2% overcharge before &ldquo;Price above contract&rdquo; fires.
          </small>
        </div>
        <div className="field">
          <label htmlFor="set-qty">Quantity tolerance (fraction)</label>
          <input
            id="set-qty"
            inputMode="decimal"
            value={qty}
            onChange={(e) => setQty(e.target.value)}
          />
        </div>
        <div className="field">
          <label htmlFor="set-amount">Amount tolerance (currency units)</label>
          <input
            id="set-amount"
            inputMode="decimal"
            value={amount}
            onChange={(e) => setAmount(e.target.value)}
          />
        </div>
        <div className="field">
          <label htmlFor="set-confidence">Confidence threshold (0–1)</label>
          <input
            id="set-confidence"
            inputMode="decimal"
            value={confidence}
            onChange={(e) => setConfidence(e.target.value)}
            aria-describedby="set-confidence-help"
          />
          <small id="set-confidence-help" className="muted">
            Extracted fields below this confidence raise a &ldquo;Low-confidence field&rdquo;
            exception.
          </small>
        </div>
        {error ? (
          <p className="field-error" role="alert">
            {error}
          </p>
        ) : null}
        <button type="submit" className="button" disabled={save.isPending}>
          Save settings
        </button>
      </form>
    </div>
  );
}
