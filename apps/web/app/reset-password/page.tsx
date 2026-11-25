"use client";

import { useEffect, useState, type FormEvent } from "react";

import { ApiError, confirmPasswordReset } from "../../lib/api";

/** Reset-password screen (Phase 4a, FR-18). The Supabase recovery
 *  link lands here with the tokens in the URL hash
 *  (#access_token=...&refresh_token=...&type=recovery). The hash
 *  never leaves the browser except in the same-origin POST to
 *  /api/auth/reset-confirm — the tokens are never written to
 *  storage, and the new session lands in HttpOnly cookies. */
export default function ResetPasswordPage() {
  const [tokens, setTokens] = useState<{ access: string; refresh: string } | null>(null);
  const [linkError, setLinkError] = useState<string | null>(null);
  const [password, setPassword] = useState("");
  const [confirm, setConfirm] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [done, setDone] = useState(false);
  const [busy, setBusy] = useState(false);

  useEffect(() => {
    const hash = new URLSearchParams(window.location.hash.slice(1));
    const access = hash.get("access_token") ?? "";
    const refresh = hash.get("refresh_token") ?? "";
    const type = hash.get("type") ?? "";
    if (type === "recovery" && access && refresh) {
      setTokens({ access, refresh });
      // Clear the hash so the tokens do not linger in the URL (and
      // are not copied with it).
      window.history.replaceState(null, "", window.location.pathname);
    } else {
      setLinkError(
        "This reset link is incomplete or expired. Request a new one from the sign-in page.",
      );
    }
  }, []);

  async function handleSubmit(event: FormEvent) {
    event.preventDefault();
    setError(null);
    if (!tokens) return;
    if (password.length < 8) {
      setError("Password must be at least 8 characters.");
      return;
    }
    if (password !== confirm) {
      setError("The two passwords do not match.");
      return;
    }
    setBusy(true);
    try {
      await confirmPasswordReset(tokens.access, tokens.refresh, password);
      setDone(true);
    } catch (err) {
      setError(
        err instanceof ApiError
          ? err.message
          : "Could not reset the password. The link may have expired — request a new one.",
      );
    } finally {
      setBusy(false);
    }
  }

  return (
    <main className="main" style={{ maxWidth: 480 }}>
      <div style={{ textAlign: "center", marginBottom: 24 }}>
        <h1
          style={{ fontSize: 28, lineHeight: "36px", fontWeight: 700, letterSpacing: "-0.01em", margin: 0 }}
        >
          Payable<span className="brand-mark">Fix</span>
        </h1>
        <p className="muted" style={{ marginTop: 4, marginBottom: 0 }}>
          Choose a new password
        </p>
      </div>
      {done ? (
        <div className="card" role="status">
          <p style={{ marginTop: 0 }}>Your password has been reset.</p>
          <p style={{ marginBottom: 0 }}>
            <a href="/login">Sign in with your new password</a>
          </p>
        </div>
      ) : linkError ? (
        <div className="card" role="alert">
          <p style={{ marginTop: 0 }}>{linkError}</p>
          <p style={{ marginBottom: 0 }}>
            <a href="/forgot-password">Request a new reset link</a>
          </p>
        </div>
      ) : (
        <form onSubmit={handleSubmit} className="card" aria-label="Choose a new password">
          <div className="field">
            <label htmlFor="password">New password</label>
            <input
              id="password"
              type="password"
              autoComplete="new-password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              required
              minLength={8}
            />
          </div>
          <div className="field">
            <label htmlFor="confirm">Confirm new password</label>
            <input
              id="confirm"
              type="password"
              autoComplete="new-password"
              value={confirm}
              onChange={(e) => setConfirm(e.target.value)}
              required
              minLength={8}
            />
          </div>
          {error ? (
            <p className="field-error" role="alert">
              {error}
            </p>
          ) : null}
          <button type="submit" className="button" disabled={busy}>
            {busy ? "Resetting…" : "Reset password"}
          </button>
        </form>
      )}
    </main>
  );
}
