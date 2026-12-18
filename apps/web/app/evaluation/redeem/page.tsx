"use client";

import { useMemo, useState, type FormEvent } from "react";
import Link from "next/link";

import { AuthLayout } from "../../../components/AuthLayout";

/** Redeem an evaluation invite (Task 7 — evaluation experience).
 *
 * Public page: the founder issues an invite code out of band, and
 * the prospect redeems it here to create their trial workspace.
 * The API also enforces the password rules.
 * On success the page says to sign in — it never signs the user in
 * itself and never receives a token. */

interface RedeemResponse {
  tenant_id?: string;
  error?: { message?: string };
  email?: string;
  trial_expires_at?: string | null;
}

const STRENGTH_LABELS = ["Too weak", "Weak", "Fair", "Good", "Strong"];
const STRENGTH_COLORS = ["var(--bad)", "var(--bad)", "var(--warn)", "var(--info)", "var(--ok)"];

function strengthOf(password: string) {
  const checks: [boolean, string][] = [
    [password.length >= 12, "At least 12 characters"],
    [/[a-z]/.test(password) && /[A-Z]/.test(password), "Upper and lower case"],
    [/\d/.test(password), "A number"],
    [/[^A-Za-z0-9]/.test(password), "A symbol"],
  ];
  return { checks, score: checks.filter(([ok]) => ok).length };
}

export default function RedeemPage() {
  const [code, setCode] = useState("");
  const [name, setName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [confirm, setConfirm] = useState("");
  const [errors, setErrors] = useState<Record<string, string | null>>({});
  const [serverError, setServerError] = useState<string | null>(null);
  const [submitting, setSubmitting] = useState(false);
  const [redeemed, setRedeemed] = useState<{ email: string; expires: string | null } | null>(null);

  const strength = useMemo(() => strengthOf(password), [password]);

  async function handleSubmit(event: FormEvent) {
    event.preventDefault();
    setServerError(null);
    const next: Record<string, string | null> = {};
    if (!code.trim()) next.code = "Enter your invite code.";
    if (!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(email.trim()))
      next.email = "Enter a valid work email.";
    if (strength.score < 4)
      next.password =
        "Use at least 12 characters with upper and lower case, a number and a symbol.";
    if (!confirm || confirm !== password) next.confirm = "Passwords do not match.";
    setErrors(next);
    if (Object.keys(next).length > 0) return;
    setSubmitting(true);
    try {
      const res = await fetch("/api/evaluation/redeem", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          code: code.trim(),
          contact_name: name.trim() || undefined,
          email: email.trim(),
          password,
        }),
      });
      const text = await res.text();
      let body: RedeemResponse | null = null;
      try {
        body = JSON.parse(text) as RedeemResponse;
      } catch {
        body = null;
      }
      if (!res.ok) {
        setServerError(body?.error?.message ?? "The invite could not be redeemed.");
        return;
      }
      if (
        typeof body?.tenant_id !== "string" ||
        !body.tenant_id.trim() ||
        typeof body.email !== "string" ||
        body.email.toLowerCase() !== email.trim().toLowerCase()
      ) {
        setServerError("We could not confirm your evaluation. Contact the person who invited you.");
        return;
      }
      setRedeemed({
        email: body.email,
        expires: body.trial_expires_at ?? null,
      });
    } catch {
      setServerError("The API did not answer the request.");
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <main>
      <AuthLayout>
        <h1 style={{ margin: 0 }}>Redeem your evaluation invite</h1>
        <p className="muted" style={{ margin: 0, fontSize: 13 }}>
          Evaluation only — this workspace uses synthetic data. Real
          financial records and live ERP connections are NOT supported
          in this evaluation.
        </p>
        <p className="muted" style={{ margin: 0, fontSize: 13 }}>
          Each company gets two seats — an AP Clerk and an Approver —
          each with their own invite. The evaluation runs 14 days from
          redemption. Your data is kept for 30 days after expiry, then
          becomes eligible for administrator cleanup.
        </p>
        {redeemed ? (
          <div role="status">
            <p>
              Your evaluation workspace is ready. Sign in with{" "}
              <strong>{redeemed.email}</strong>
              {redeemed.expires ? (
                <>
                  {" "}
                  — this evaluation expires on{" "}
                  {new Date(redeemed.expires).toLocaleDateString(undefined, {
                    year: "numeric",
                    month: "long",
                    day: "numeric",
                  })}
                </>
              ) : null}
              .
            </p>
            <Link href="/login" className="button">
              Sign in
            </Link>
          </div>
        ) : (
          <form onSubmit={handleSubmit} noValidate>
            <div className="field">
              <label htmlFor="redeem-code">Invite code</label>
              <input
                id="redeem-code"
                type="text"
                autoComplete="off"
                value={code}
                onChange={(e) => setCode(e.target.value)}
                aria-invalid={errors.code ? true : undefined}
                aria-describedby={errors.code ? "redeem-code-error" : undefined}
              />
              {errors.code ? (
                <p className="field-error" id="redeem-code-error" role="alert">
                  {errors.code}
                </p>
              ) : null}
            </div>
            <div className="field">
              <label htmlFor="redeem-name">Your name</label>
              <input
                id="redeem-name"
                type="text"
                autoComplete="name"
                value={name}
                onChange={(e) => setName(e.target.value)}
              />
            </div>
            <div className="field">
              <label htmlFor="redeem-email">Work email</label>
              <input
                id="redeem-email"
                type="email"
                autoComplete="email"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                aria-invalid={errors.email ? true : undefined}
                aria-describedby={errors.email ? "redeem-email-error" : undefined}
              />
              {errors.email ? (
                <p className="field-error" id="redeem-email-error" role="alert">
                  {errors.email}
                </p>
              ) : null}
            </div>
            <div className="field">
              <label htmlFor="redeem-password">Password</label>
              <input
                id="redeem-password"
                type="password"
                autoComplete="new-password"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                aria-invalid={errors.password ? true : undefined}
                aria-describedby={errors.password ? "redeem-password-error" : undefined}
              />
              {password ? (
                <p className="muted" style={{ fontSize: 12, margin: "4px 0 0" }}>
                  Password strength:{" "}
                  <span style={{ color: STRENGTH_COLORS[strength.score] }}>
                    {STRENGTH_LABELS[strength.score]}
                  </span>
                </p>
              ) : null}
              {errors.password ? (
                <p className="field-error" id="redeem-password-error" role="alert">
                  {errors.password}
                </p>
              ) : null}
            </div>
            <div className="field">
              <label htmlFor="redeem-confirm">Confirm password</label>
              <input
                id="redeem-confirm"
                type="password"
                autoComplete="new-password"
                value={confirm}
                onChange={(e) => setConfirm(e.target.value)}
                aria-invalid={errors.confirm ? true : undefined}
                aria-describedby={errors.confirm ? "redeem-confirm-error" : undefined}
              />
              {errors.confirm ? (
                <p className="field-error" id="redeem-confirm-error" role="alert">
                  {errors.confirm}
                </p>
              ) : null}
            </div>
            {serverError ? (
              <p className="field-error" role="alert">
                {serverError}
              </p>
            ) : null}
            <button type="submit" className="button" disabled={submitting}>
              {submitting ? "Redeeming…" : "Redeem invite"}
            </button>
            <p className="muted" style={{ fontSize: 13 }}>
              Already have an account? <Link href="/login">Sign in</Link>
            </p>
          </form>
        )}
      </AuthLayout>
    </main>
  );
}
