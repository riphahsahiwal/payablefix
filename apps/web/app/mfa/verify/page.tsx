"use client";

import { useRouter } from "next/navigation";
import { useEffect, useState, type FormEvent } from "react";

import {
  ApiError,
  challengeMfa,
  getMfaStatus,
  verifyMfa,
} from "../../../lib/api";
import { useAuth } from "../../../lib/auth";

/** MFA verify screen (Phase 4a, FR-18). Reached after sign-in when
 *  the API answers MFA_REQUIRED: the session exists at AAL1, and
 *  this page completes the second factor. If the user has no
 *  verified factor yet, they are sent to /mfa/enroll instead. */
export default function MfaVerifyPage() {
  const router = useRouter();
  const { refresh } = useAuth();
  const [factorId, setFactorId] = useState<string | null>(null);
  const [challengeId, setChallengeId] = useState<string | null>(null);
  const [code, setCode] = useState("");
  const [status, setStatus] = useState<"loading" | "ready" | "error">("loading");
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  useEffect(() => {
    let cancelled = false;
    void (async () => {
      try {
        const statusRes = await getMfaStatus();
        if (cancelled) return;
        if (statusRes.aal === "aal2") {
          await refresh();
          router.replace("/");
          return;
        }
        const verified = statusRes.factors.find((f) => f.status === "verified");
        if (!verified) {
          router.replace("/mfa/enroll");
          return;
        }
        const challenge = await challengeMfa(verified.id);
        if (cancelled) return;
        setFactorId(verified.id);
        setChallengeId(challenge.challenge_id);
        setStatus("ready");
      } catch (err) {
        if (cancelled) return;
        setError(
          err instanceof ApiError
            ? err.message
            : "Could not start the verification. Try signing in again.",
        );
        setStatus("error");
      }
    })();
    return () => {
      cancelled = true;
    };
  }, [refresh, router]);

  async function handleSubmit(event: FormEvent) {
    event.preventDefault();
    if (!factorId || !challengeId) return;
    setError(null);
    setBusy(true);
    try {
      await verifyMfa(factorId, challengeId, code);
      await refresh();
      router.push("/");
    } catch (err) {
      setError(
        err instanceof ApiError
          ? err.message
          : "Verification failed. Check the code and try again.",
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
          Two-factor verification
        </p>
      </div>
      <div className="card">
        {status === "loading" ? (
          <p role="status" style={{ margin: 0 }}>
            Starting verification…
          </p>
        ) : status === "error" ? (
          <p role="alert" className="field-error" style={{ margin: 0 }}>
            {error}
          </p>
        ) : (
          <form onSubmit={handleSubmit} aria-label="Verify authenticator code">
            <p style={{ marginTop: 0 }}>
              Enter the 6-digit code from your authenticator app.
            </p>
            <div className="field">
              <label htmlFor="code">Authenticator code</label>
              <input
                id="code"
                type="text"
                inputMode="numeric"
                autoComplete="one-time-code"
                value={code}
                onChange={(e) => setCode(e.target.value.replace(/\D/g, "").slice(0, 6))}
                required
                pattern="[0-9]{6}"
                maxLength={6}
              />
            </div>
            {error ? (
              <p className="field-error" role="alert">
                {error}
              </p>
            ) : null}
            <button type="submit" className="button" disabled={busy}>
              {busy ? "Verifying…" : "Verify"}
            </button>
          </form>
        )}
        <p style={{ marginBottom: 0 }}>
          <small className="muted">
            Lost your authenticator? Contact the founder — only a
            Supabase dashboard reset can recover a lost second factor
            (see the lost-device note in the security docs).
          </small>
        </p>
      </div>
    </main>
  );
}
