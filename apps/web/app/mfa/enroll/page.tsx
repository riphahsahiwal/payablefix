"use client";

import { useRouter } from "next/navigation";
import { useEffect, useState, type FormEvent } from "react";

import { QRCodeSVG } from "qrcode.react";

import {
  ApiError,
  challengeMfa,
  enrollMfa,
  getMfaStatus,
  verifyMfa,
} from "../../../lib/api";
import { useAuth } from "../../../lib/auth";
import { AuthLayout } from "../../../components/AuthLayout";
import { OtpInput } from "../../../components/OtpInput";

/** MFA enrolment screen (Phase 4a, FR-18). Enrols a TOTP factor:
 *  the server returns the secret + otpauth URI, the user adds it
 *  to their authenticator app, then verifies one code to activate
 *  the factor. Approvers and admins are required to enrol; clerks
 *  may enrol optionally. The secret is shown once, to this user
 *  only — it is never logged or stored in the browser. */
export default function MfaEnrollPage() {
  const router = useRouter();
  const { refresh } = useAuth();
  const [step, setStep] = useState<"loading" | "secret" | "error">("loading");
  const [factorId, setFactorId] = useState<string | null>(null);
  const [challengeId, setChallengeId] = useState<string | null>(null);
  const [secret, setSecret] = useState("");
  const [uri, setUri] = useState("");
  const [code, setCode] = useState("");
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
        if (statusRes.factors.some((f) => f.status === "verified")) {
          router.replace("/mfa/verify");
          return;
        }
        const enrolled = await enrollMfa();
        if (cancelled) return;
        const challenge = await challengeMfa(enrolled.id);
        if (cancelled) return;
        setFactorId(enrolled.id);
        setChallengeId(challenge.challenge_id);
        setSecret(enrolled.totp.secret);
        setUri(enrolled.totp.uri);
        setStep("secret");
      } catch (err) {
        if (cancelled) return;
        setError(
          err instanceof ApiError
            ? err.message
            : "Could not start enrolment. Try signing in again.",
        );
        setStep("error");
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
    <main>
      <AuthLayout>
        <h1 style={{ margin: 0 }}>Set up two-factor authentication</h1>
        <p className="muted" style={{ margin: 0, fontSize: 13 }}>
          Add the secret to your authenticator app, then verify one code.
        </p>
        <div className="card">
          {step === "loading" ? (
            <p role="status" style={{ margin: 0 }}>
              Starting enrolment…
            </p>
          ) : step === "error" ? (
            <p role="alert" className="field-error" style={{ margin: 0 }}>
              {error}
            </p>
          ) : (
            <>
              <p style={{ marginTop: 0 }}>
                Add this account to your authenticator app, then enter
                one code to activate it.
              </p>
              {uri ? (
                <div className="qr-code">
                  <p className="qr-code-label">
                    Scan with your authenticator app
                  </p>
                  <div className="qr-code-box">
                    <QRCodeSVG
                      value={uri}
                      size={192}
                      bgColor="#ffffff"
                      fgColor="#0a0a0c"
                      level="M"
                      role="img"
                      aria-label="QR code — scan with your authenticator app to add this account"
                    />
                  </div>
                </div>
              ) : null}
              <div className="field">
                <label htmlFor="secret">Secret (enter manually in your app)</label>
                <input id="secret" type="text" readOnly value={secret} />
              </div>
              <p>
                <small className="muted">
                  Or add it by URI:{" "}
                  <code className="mono" style={{ overflowWrap: "anywhere" }}>
                    {uri}
                  </code>
                </small>
              </p>
              <form onSubmit={handleSubmit} aria-label="Verify enrolment code">
                <fieldset
                  style={{ border: 0, padding: 0, margin: "0 0 12px" }}
                >
                  <legend className="muted" style={{ padding: "0 0 6px", fontWeight: 500 }}>
                    Authenticator code
                  </legend>
                  <OtpInput value={code} onChange={setCode} />
                </fieldset>
                {error ? (
                  <p className="field-error" role="alert">
                    {error}
                  </p>
                ) : null}
                <button type="submit" className="button" disabled={busy || code.length < 6}>
                  {busy ? "Verifying…" : "Activate"}
                </button>
              </form>
            </>
          )}
        </div>
      </AuthLayout>
    </main>
  );
}
