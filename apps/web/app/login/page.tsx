"use client";

import { Eye, EyeOff } from "lucide-react";
import { useRouter, useSearchParams } from "next/navigation";
import { Suspense, useState, type FormEvent } from "react";

import { ApiError } from "../../lib/api";
import { useAuth } from "../../lib/auth";
import { isSupabaseAuthEnabled } from "../../lib/session-cookies";
import { useToast } from "../../components/Toast";

/** Shown when the user arrives here because a session ended
 *  (expired / revoked): without it the redirect looks like a bare
 *  sign-in form and the user cannot tell whether they were signed
 *  out. `useSearchParams` needs a Suspense boundary (Next 15). */
function SessionEndedNotice() {
  const params = useSearchParams();
  if (params.get("session") !== "ended") return null;
  return (
    <p className="banner" role="status">
      Your session ended. Sign in again to continue.
    </p>
  );
}

/** Login screen. Stub mode (local dev / E2E) — demo accounts (seeded
 *  locally, contract §1): clerk@demo.test, approver@demo.test,
 *  admin@demo.test, viewer@demo.test — password `demo1234`.
 *  Supabase mode (pilot) — the account created for the pilot user in
 *  Supabase; no demo accounts exist there. */
export default function LoginPage() {
  const router = useRouter();
  const { login } = useAuth();
  const { showToast } = useToast();
  const supabaseMode = isSupabaseAuthEnabled();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [showPassword, setShowPassword] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [requestId, setRequestId] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  async function handleSubmit(event: FormEvent) {
    event.preventDefault();
    setError(null);
    setRequestId(null);
    setBusy(true);
    try {
      const result = await login(email, password);
      if (result?.mfa_required) {
        // Approver/admin at AAL1: the second factor is still owed.
        showToast("Enter your authenticator code to finish signing in.");
        router.push(result.enrolled ? "/mfa/verify" : "/mfa/enroll");
        return;
      }
      showToast("Signed in.");
      router.push("/");
    } catch (err) {
      if (err instanceof ApiError) {
        setError(err.message);
        setRequestId(err.requestId);
      } else if (err instanceof Error && err.message) {
        // Supabase sign-in errors carry a user-safe message
        // ("Invalid login credentials"); network failures surface as
        // "Failed to fetch". Either is honest to show.
        setError(err.message);
      } else {
        setError("Sign-in failed. Check the API is running and try again.");
      }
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
          AI reads and explains. Deterministic code decides. Humans approve.
        </p>
      </div>
      <form onSubmit={handleSubmit} className="card" aria-label="Sign in">
        <Suspense>
          <SessionEndedNotice />
        </Suspense>
        <div className="field">
          <label htmlFor="email">Email</label>
          <input
            id="email"
            type="email"
            autoComplete="username"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            required
            aria-invalid={error ? true : undefined}
            aria-describedby={error ? "login-error" : undefined}
          />
        </div>
        <div className="field">
          <label htmlFor="password">Password</label>
          <div style={{ display: "flex", gap: 8 }}>
            <input
              id="password"
              type={showPassword ? "text" : "password"}
              autoComplete="current-password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              required
            />
            <button
              type="button"
              className="button button-secondary"
              aria-label={showPassword ? "Hide password" : "Show password"}
              aria-pressed={showPassword}
              onClick={() => setShowPassword((v) => !v)}
            >
              {showPassword ? (
                <EyeOff size={18} aria-hidden="true" />
              ) : (
                <Eye size={18} aria-hidden="true" />
              )}
            </button>
          </div>
        </div>
        {error ? (
          <p id="login-error" className="field-error" role="alert">
            {error}
            {requestId ? ` (request ${requestId})` : ""}
          </p>
        ) : null}
        <button type="submit" className="button" disabled={busy}>
          {busy ? "Signing in…" : "Sign in"}
        </button>
      </form>
      <p style={{ textAlign: "center" }}>
        <a href="/forgot-password">Forgot password?</a>
      </p>
      <p>
        <small className="muted">
          {supabaseMode
            ? "Pilot sign-in — use the account created for you in Supabase."
            : "Demo accounts: clerk@demo.test, approver@demo.test, admin@demo.test, viewer@demo.test — password demo1234."}
        </small>
      </p>
    </main>
  );
}
