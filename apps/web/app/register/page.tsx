"use client";

import { useMemo, useState, type FormEvent } from "react";
import Link from "next/link";

import { AuthLayout } from "../../components/AuthLayout";

/** Registration (design system §auth) — STATIC UI ONLY.
 *  The backend has no sign-up endpoint yet, so this page validates
 *  the form and then explains what would happen: new accounts start
 *  as Viewer until an administrator assigns a role. Nothing is
 *  submitted; no API call is made from this page. */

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

export default function RegisterPage() {
  const [name, setName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [confirm, setConfirm] = useState("");
  const [accepted, setAccepted] = useState(false);
  const [errors, setErrors] = useState<Record<string, string | null>>({});
  const [submitted, setSubmitted] = useState(false);

  const strength = useMemo(() => strengthOf(password), [password]);

  function handleSubmit(event: FormEvent) {
    event.preventDefault();
    const next: Record<string, string | null> = {};
    if (!name.trim()) next.name = "Enter your full name.";
    if (!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(email.trim()))
      next.email = "Enter a valid work email.";
    if (strength.score < 3)
      next.password =
        "Use at least 12 characters with a mix of case, numbers or symbols.";
    if (!confirm || confirm !== password) next.confirm = "Passwords do not match.";
    if (!accepted) next.terms = "Accept the terms to continue.";
    setErrors(next);
    if (Object.keys(next).length === 0) setSubmitted(true);
  }

  return (
    <main>
      <AuthLayout>
        <h1 style={{ margin: 0 }}>Create your account</h1>
        <p className="muted" style={{ margin: 0, fontSize: 13 }}>
          New accounts start as Viewer. An administrator assigns your role.
        </p>
        {submitted ? (
          <div className="note note-success" role="status">
            <div>
              <b>Check your email</b>
              <div className="muted" style={{ fontSize: 13 }}>
                We sent a confirmation link to <strong>{email}</strong>. Your
                role will be Viewer until an administrator changes it.
              </div>
              <p className="muted" style={{ fontSize: 13, marginTop: 8 }}>
                Registration is not wired to a backend yet — this page is
                design-system reference UI only. Nothing was submitted.
              </p>
              <p style={{ marginBottom: 0 }}>
                <Link href="/login">Back to sign in</Link>
              </p>
            </div>
          </div>
        ) : (
          <form onSubmit={handleSubmit} aria-label="Create account" noValidate>
            <div className="field">
              <label htmlFor="name">Full name</label>
              <input
                id="name"
                autoComplete="name"
                value={name}
                onChange={(e) => setName(e.target.value)}
                aria-invalid={errors.name ? true : undefined}
                aria-describedby={errors.name ? "name-error" : undefined}
              />
              {errors.name ? (
                <p id="name-error" className="field-error" role="alert">
                  {errors.name}
                </p>
              ) : null}
            </div>
            <div className="field">
              <label htmlFor="email">Work email</label>
              <input
                id="email"
                type="email"
                autoComplete="email"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                aria-invalid={errors.email ? true : undefined}
                aria-describedby={errors.email ? "email-error" : undefined}
              />
              {errors.email ? (
                <p id="email-error" className="field-error" role="alert">
                  {errors.email}
                </p>
              ) : null}
            </div>
            <div className="field">
              <label htmlFor="password">Password</label>
              <input
                id="password"
                type="password"
                autoComplete="new-password"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                aria-invalid={errors.password ? true : undefined}
                aria-describedby={errors.password ? "password-error" : undefined}
              />
              <div
                className="str"
                style={{ marginTop: 8 }}
                aria-hidden="true"
              >
                {Array.from({ length: 4 }, (_, i) => (
                  <i
                    key={i}
                    className={i < strength.score ? "on" : ""}
                    style={{ ["--sc" as string]: STRENGTH_COLORS[strength.score] }}
                  />
                ))}
              </div>
              <div className="chk" style={{ marginTop: 6 }}>
                {strength.checks.map(([ok, label]) => (
                  <span key={label} className={ok ? "y" : ""}>
                    {label}
                  </span>
                ))}
              </div>
              <p
                className="muted"
                style={{ fontSize: 13, margin: "6px 0 0" }}
                aria-live="polite"
              >
                Strength: {password ? STRENGTH_LABELS[strength.score] : "enter a password"}
              </p>
              {errors.password ? (
                <p id="password-error" className="field-error" role="alert">
                  {errors.password}
                </p>
              ) : null}
            </div>
            <div className="field">
              <label htmlFor="confirm">Confirm password</label>
              <input
                id="confirm"
                type="password"
                autoComplete="new-password"
                value={confirm}
                onChange={(e) => setConfirm(e.target.value)}
                aria-invalid={errors.confirm ? true : undefined}
                aria-describedby={errors.confirm ? "confirm-error" : undefined}
              />
              {errors.confirm ? (
                <p id="confirm-error" className="field-error" role="alert">
                  {errors.confirm}
                </p>
              ) : null}
            </div>
            <div className="field">
              <label
                style={{ display: "flex", gap: 8, alignItems: "flex-start", fontWeight: 400 }}
              >
                <input
                  type="checkbox"
                  checked={accepted}
                  onChange={(e) => setAccepted(e.target.checked)}
                  style={{ marginTop: 2 }}
                />
                <span>I accept the terms and the privacy policy</span>
              </label>
              {errors.terms ? (
                <p className="field-error" role="alert">
                  {errors.terms}
                </p>
              ) : null}
            </div>
            <button type="submit" className="button">
              Create account
            </button>
          </form>
        )}
        <p style={{ margin: 0 }}>
          <small className="muted">
            Already registered? <Link href="/login">Sign in</Link>
          </small>
        </p>
      </AuthLayout>
    </main>
  );
}
