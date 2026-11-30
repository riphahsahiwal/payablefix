"use client";

import { Eye, EyeOff } from "lucide-react";
import Link from "next/link";
import { useRouter, useSearchParams } from "next/navigation";
import { Suspense, useState, type FormEvent } from "react";

import { ApiError } from "../../lib/api";
import { useAuth } from "../../lib/auth";
import { isSupabaseAuthEnabled } from "../../lib/session-cookies";
import { AuthLayout } from "../../components/AuthLayout";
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

/** Login screen (design system §"Login, register and profile"):
 *  split layout with the pink brand panel. All forms validate on
 *  submit, label above field, errors say what happened and what to
 *  do. Keyboard order is pinned by e2e/screen-reader.spec.ts:
 *  email → password → show password → Sign in → Forgot password →
 *  Create one.
 *
 *  Stub mode (local dev / E2E) — demo accounts (seeded locally,
 *  contract §1): clerk@demo.test, approver@demo.test,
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
    <main>
      <AuthLayout>
        <h1 style={{ margin: 0 }}>Sign in to PayableFix</h1>
        <p className="muted" style={{ margin: 0, fontSize: 13 }}>
          Use your work email to continue.
        </p>
        <form onSubmit={handleSubmit} aria-label="Sign in" noValidate>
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
            <div className="pw">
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
                className="button button-ghost"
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
        <p style={{ margin: 0 }}>
          <a href="/forgot-password">Forgot password?</a>
        </p>
        <p style={{ margin: 0 }}>
          <small className="muted">
            No account? <Link href="/register">Create one</Link>
            {" · "}
            Have an invite? <Link href="/evaluation/redeem">Redeem it</Link>
          </small>
        </p>
        <p style={{ margin: 0 }}>
          <small className="muted">
            {supabaseMode
              ? "Pilot sign-in — use the account created for you in Supabase."
              : "Demo accounts: clerk@demo.test, approver@demo.test, admin@demo.test, viewer@demo.test — password demo1234."}
          </small>
        </p>
      </AuthLayout>
    </main>
  );
}
