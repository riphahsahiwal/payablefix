"use client";

import { useState, type FormEvent } from "react";

import { ApiError, requestPasswordReset } from "../../lib/api";
import { useEntryField } from "../../lib/use-entry-field";
import { isWorkEmail } from "../../lib/work-email";
import { AuthLayout } from "../../components/AuthLayout";

/** Forgot-password screen (Phase 4a, FR-18). Sends a Supabase-native
 *  reset link. The response is the same whether or not the email has
 *  an account — the page says so, so it cannot be used to probe for
 *  accounts. In local stub mode the route answers 501 and the page
 *  shows that honestly. */
export default function ForgotPasswordPage() {
  const [email, setEmail, emailInput] = useEntryField();
  const [sent, setSent] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);
  const invalid = Boolean(error && !isWorkEmail(email));

  async function handleSubmit(event: FormEvent) {
    event.preventDefault();
    if (busy) return;
    if (!isWorkEmail(email)) {
      setError("Enter a valid email address.");
      emailInput.current?.focus();
      return;
    }
    setError(null);
    setBusy(true);
    try {
      await requestPasswordReset(email.trim());
      setSent(true);
    } catch (err) {
      setError(
        err instanceof ApiError && err.status === 501
          ? err.message
          : "Could not send the reset email. Try again.",
      );
    } finally {
      setBusy(false);
    }
  }

  return (
    <main>
      <AuthLayout>
        <h1 style={{ margin: 0 }}>Reset your password</h1>
        <p className="muted" style={{ margin: 0, fontSize: 13 }}>
          Enter your email and we will send a reset link.
        </p>
        {sent ? (
          <div className="card" role="status">
            <p style={{ marginTop: 0 }}>
              If an account exists for <strong>{email}</strong>, a reset link
              is on its way. The link expires — use it promptly, and check
              spam if it does not arrive.
            </p>
            <p style={{ marginBottom: 0 }}>
              <a href="/login">Back to sign in</a>
            </p>
          </div>
        ) : (
          <form onSubmit={handleSubmit} aria-label="Request password reset" noValidate>
            <div className="field">
              <label htmlFor="email">Email</label>
              <input
                ref={emailInput}
                id="email"
                type="email"
                autoComplete="username"
                value={email}
                readOnly={busy}
                onChange={(e) => {
                  setEmail(e.target.value);
                  setError(null);
                }}
                required
                aria-invalid={invalid || undefined}
                aria-describedby={invalid ? "reset-error" : undefined}
              />
            </div>
            {error ? (
              <p id="reset-error" className="field-error" role="alert">
                {error}
              </p>
            ) : null}
            <button type="submit" className="button" disabled={busy}>
              {busy ? "Sending…" : "Send reset link"}
            </button>
          </form>
        )}
        <p style={{ margin: 0 }}>
          <a href="/login">Back to sign in</a>
        </p>
      </AuthLayout>
    </main>
  );
}
