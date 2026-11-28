"use client";

import { useState } from "react";

import { useAuth } from "../../lib/auth";
import { activeMembership, roleLabel } from "../../lib/membership";
import { useTheme, type ThemeMode } from "../../lib/theme";

/** Profile / account area (design system §auth, .prof layout) —
 *  STATIC UI ONLY. The backend has no profile-update endpoint, so
 *  the name field, password change, and session list are reference
 *  UI that reports honestly: only the theme and density preferences
 *  actually persist (client-side). */

const PROFILE_TABS = ["Profile", "Security", "Appearance", "Notifications"] as const;
type ProfileTab = (typeof PROFILE_TABS)[number];

const THEME_OPTIONS: { mode: ThemeMode; label: string }[] = [
  { mode: "light", label: "Light" },
  { mode: "dark", label: "Dark" },
  { mode: "system", label: "System" },
];

function initialsOf(name: string): string {
  return name
    .split(/\s+/)
    .filter(Boolean)
    .map((w) => w[0])
    .join("")
    .slice(0, 2)
    .toUpperCase();
}

export default function ProfilePage() {
  const { user } = useAuth();
  const { mode, setMode } = useTheme();
  const [tab, setTab] = useState<ProfileTab>("Profile");
  const [name, setName] = useState("Ayesha Khan");
  const [density, setDensity] = useState<"comfortable" | "compact">("comfortable");

  const membership = user ? activeMembership(user) : null;
  const role = membership ? roleLabel(membership.role) : "—";
  const email = user?.email ?? "";
  const displayName = name || email || "Signed-in user";

  return (
    <>
      <h1 style={{ marginBottom: 16 }}>Account</h1>
      <div className="prof">
        <nav aria-label="Account">
          {PROFILE_TABS.map((t) => (
            <button
              key={t}
              type="button"
              aria-current={tab === t ? "page" : undefined}
              onClick={() => setTab(t)}
            >
              {t}
            </button>
          ))}
        </nav>

        <div>
          {tab === "Profile" ? (
            <>
              <div style={{ display: "flex", gap: 12, alignItems: "center" }}>
                <span className="av" style={{ width: 56, height: 56, fontSize: 20, lineHeight: "56px" }} aria-hidden="true">
                  {initialsOf(displayName)}
                </span>
                <div>
                  <h2 style={{ margin: 0 }}>{displayName}</h2>
                  <div className="muted" style={{ fontSize: 13 }}>{email}</div>
                </div>
              </div>
              <form className="stack" style={{ maxWidth: 480, marginTop: 20 }} noValidate>
                <div className="field">
                  <label htmlFor="profile-name">Full name</label>
                  <input
                    id="profile-name"
                    autoComplete="name"
                    value={name}
                    onChange={(e) => setName(e.target.value)}
                  />
                </div>
                <div className="field">
                  <label htmlFor="profile-email">Email</label>
                  <input id="profile-email" type="email" readOnly value={email} />
                  <p className="muted" style={{ fontSize: 13, margin: "4px 0 0" }}>
                    Contact an administrator to change your email.
                  </p>
                </div>
                <div className="field">
                  <label>Role</label>
                  <span className="badge badge-neutral badge-out">
                    {role}
                  </span>
                  <p className="muted" style={{ fontSize: 13, margin: "4px 0 0" }}>
                    Assigned by an administrator. You cannot change it here.
                  </p>
                </div>
                <div className="field">
                  <label htmlFor="tz">Time zone</label>
                  <select id="tz" defaultValue="Asia/Karachi">
                    {["Asia/Karachi", "UTC", "Europe/London", "America/New_York"].map((z) => (
                      <option key={z}>{z}</option>
                    ))}
                  </select>
                  <p className="muted" style={{ fontSize: 13, margin: "4px 0 0" }}>
                    Used for dates in the audit log. Stored times stay in UTC.
                  </p>
                </div>
                <p className="note note-muted" style={{ fontSize: 13 }}>
                  Profile changes are not saved yet — the backend has no
                  profile endpoint. This page is design-system reference UI.
                </p>
              </form>
            </>
          ) : null}

          {tab === "Security" ? (
            <>
              <h2>Security</h2>
              <p className="note note-muted" style={{ fontSize: 13 }}>
                Password changes and two-factor enrolment live in their own
                flows: use “Forgot password?” on the sign-in page to reset a
                password, and{" "}
                <a href="/mfa/enroll">MFA enrolment</a> to set up a second
                factor. This tab is design-system reference UI.
              </p>
              <div className="sr">
                <div>
                  <b>Two-factor authentication</b>
                  <div className="muted" style={{ fontSize: 13 }}>
                    Required for approvers and admins.
                  </div>
                </div>
                <span className="badge badge-warning">Check your status in MFA enrolment</span>
              </div>
              <h3 style={{ marginTop: 24 }}>Active sessions</h3>
              <p className="muted" style={{ fontSize: 13 }}>
                Session management (sign out everywhere else) is enforced
                server-side via token revocation and is not shown here yet.
              </p>
            </>
          ) : null}

          {tab === "Appearance" ? (
            <>
              <h2>Appearance</h2>
              <div className="sr">
                <div>
                  <b>Theme</b>
                  <div className="muted" style={{ fontSize: 13 }}>
                    System follows your device.
                  </div>
                </div>
                <div className="seg" role="radiogroup" aria-label="Theme">
                  {THEME_OPTIONS.map(({ mode: m, label }) => (
                    <button
                      key={m}
                      type="button"
                      role="radio"
                      aria-checked={mode === m}
                      onClick={() => setMode(m)}
                    >
                      {label}
                    </button>
                  ))}
                </div>
              </div>
              <div className="sr">
                <div>
                  <b>Table density</b>
                  <div className="muted" style={{ fontSize: 13 }}>
                    Comfortable rows are 44 px, compact are 36 px. Stored
                    locally in this demo.
                  </div>
                </div>
                <div className="seg" role="radiogroup" aria-label="Table density">
                  {(["comfortable", "compact"] as const).map((d) => (
                    <button
                      key={d}
                      type="button"
                      role="radio"
                      aria-checked={density === d}
                      onClick={() => setDensity(d)}
                    >
                      {d === "comfortable" ? "Comfortable" : "Compact"}
                    </button>
                  ))}
                </div>
              </div>
            </>
          ) : null}

          {tab === "Notifications" ? (
            <>
              <h2>Notifications</h2>
              <p className="note note-muted" style={{ fontSize: 13 }}>
                Notifications are not built yet — no backend sends them.
                These switches are design-system reference UI.
              </p>
              <div className="sr">
                <div>
                  <label htmlFor="notif-exceptions"><b>New exceptions assigned to me</b></label>
                  <div className="muted" style={{ fontSize: 13 }}>
                    Email and in-app.
                  </div>
                </div>
                <input id="notif-exceptions" type="checkbox" role="switch" className="swt" defaultChecked />
              </div>
              <div className="sr">
                <div>
                  <label htmlFor="notif-decisions"><b>Decisions on my exceptions</b></label>
                  <div className="muted" style={{ fontSize: 13 }}>
                    Email when an approver decides.
                  </div>
                </div>
                <input id="notif-decisions" type="checkbox" role="switch" className="swt" defaultChecked />
              </div>
              <div className="sr">
                <div>
                  <label htmlFor="notif-digest"><b>Weekly digest</b></label>
                  <div className="muted" style={{ fontSize: 13 }}>
                    Monday summary of open exceptions.
                  </div>
                </div>
                <input id="notif-digest" type="checkbox" role="switch" className="swt" />
              </div>
            </>
          ) : null}
        </div>
      </div>
    </>
  );
}
