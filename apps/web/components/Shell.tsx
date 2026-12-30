"use client";

import {
  AlertTriangle,
  ChevronsLeft,
  ChevronsRight,
  Database,
  Files,
  FileText,
  LayoutDashboard,
  LogOut,
  Menu,
  X,
  MessageSquare,
  ScrollText,
  Settings,
  ShieldCheck,
} from "lucide-react";
import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import { useEffect, useState, type ReactNode } from "react";

import { useAuth } from "../lib/auth";
import { formatMoney } from "../lib/api";
import { activeMembership, roleLabel } from "../lib/membership";
import { useTheme, type ThemeMode } from "../lib/theme";
import { BrandMark } from "./BrandMark";
import { LoadingSkeleton } from "./LoadingSkeleton";
import { TrialBanner } from "./TrialBanner";

const NAV = [
  { href: "/", label: "Dashboard", Icon: LayoutDashboard },
  { href: "/invoices", label: "Invoices", Icon: FileText },
  { href: "/exceptions", label: "Exceptions", Icon: AlertTriangle },
  { href: "/approvals", label: "Approvals", Icon: ShieldCheck },
  { href: "/master-data", label: "Master data", Icon: Database },
  { href: "/audit", label: "Audit log", Icon: ScrollText },
  { href: "/settings", label: "Settings", Icon: Settings },
];

const COLLAPSE_KEY = "payablefix-sidebar-collapsed";

const THEME_OPTIONS: { mode: ThemeMode; label: string }[] = [
  { mode: "light", label: "Light" },
  { mode: "dark", label: "Dark" },
  { mode: "system", label: "System" },
];

/** App shell (design system §"Live prototype" sidebar + signed-in
 *  user footer). The sidebar follows the theme (--nav) instead of the
 *  old hardcoded navy; the active link carries the pink left bar.
 *  Redirects unauthenticated visitors to /login. The role display is
 *  unchanged from the 2026-11-17 fix: it comes from the user's
 *  membership for the active tenant, and nothing is shown when no
 *  single membership is unambiguous. */
export function Shell({ children }: { children: ReactNode }) {
  const { user, mfaRequired, sessionEnded, logout } = useAuth();
  const { mode, setMode } = useTheme();
  const pathname = usePathname();
  const router = useRouter();
  const [menuOpen, setMenuOpen] = useState(false);
  const [collapsed, setCollapsed] = useState(false);

  useEffect(() => {
    if (mfaRequired) router.replace("/mfa/verify");
    // A session that ended (expired / revoked) routes with
    // ?session=ended so the login page can say so; a fresh visit
    // with no session at all gets the bare sign-in form.
    else if (user === undefined) router.replace(sessionEnded ? "/login?session=ended" : "/login");
  }, [user, mfaRequired, sessionEnded, router]);

  useEffect(() => {
    try {
      setCollapsed(window.localStorage.getItem(COLLAPSE_KEY) === "1");
    } catch {
      // Private mode: the sidebar simply stays expanded.
    }
  }, []);

  function toggleCollapsed() {
    setCollapsed((prev) => {
      const next = !prev;
      try {
        window.localStorage.setItem(COLLAPSE_KEY, next ? "1" : "0");
      } catch {
        // Private mode: the preference is not persisted.
      }
      return next;
    });
  }

  if (user === null) {
    return (
      <main className="main">
        <LoadingSkeleton />
      </main>
    );
  }
  if (user === undefined) return null;

  // The role comes from the user's membership for the active tenant
  // (GET /auth/me nests it under `memberships`); with no unambiguous
  // membership, no role is shown rather than another tenant's.
  const membership = activeMembership(user);
  const initials = user.email.slice(0, 2).toUpperCase();

  return (
    <div className={`shell${collapsed ? " shell-collapsed" : ""}`}>
      <a className="skip-link" href="#main-content">
        Skip to main content
      </a>
      <aside
        className={menuOpen ? "sidebar menu-open" : "sidebar"}
        aria-label="Main navigation"
        onKeyDown={(event) => {
          if (event.key === "Escape" && menuOpen) {
            setMenuOpen(false);
            document.getElementById("menu-trigger")?.focus();
          }
        }}
        onClick={(event) => {
          if ((event.target as HTMLElement).closest("a")) setMenuOpen(false);
        }}
      >
        <button
          id="menu-trigger"
          type="button"
          className="button button-secondary menu-trigger"
          aria-controls="site-nav account-tools"
          aria-expanded={menuOpen}
          onClick={() => setMenuOpen(!menuOpen)}
        >
          {menuOpen ? <X size={18} aria-hidden /> : <Menu size={18} aria-hidden />} Menu
        </button>
        <button
          type="button"
          className="sidebar-collapse-btn"
          onClick={toggleCollapsed}
          aria-expanded={!collapsed}
          aria-label={collapsed ? "Expand sidebar" : "Collapse sidebar"}
        >
          {collapsed ? (
            <ChevronsRight size={20} aria-hidden="true" />
          ) : (
            <ChevronsLeft size={20} aria-hidden="true" />
          )}
        </button>
        <div className="sidebar-brand" aria-label="PayableFix">
          <BrandMark size={22} />
          <span>
            Payable<span className="brand-mark">Fix</span>
          </span>
        </div>
        <div className="sidebar-tagline">Invoice exception management</div>
        <nav id="site-nav">
          {NAV.map(({ href, label, Icon }) => {
            const active =
              href === "/"
                ? pathname === "/"
                : pathname === href || pathname.startsWith(`${href}/`);
            return (
              <Link
                key={href}
                href={href}
                aria-label={label}
                title={collapsed ? label : undefined}
                aria-current={active ? "page" : undefined}
              >
                <Icon size={20} aria-hidden="true" />
                <span>{label}</span>
              </Link>
            );
          })}
          {process.env.NEXT_PUBLIC_RESEARCH_ENABLED === "true" &&
          membership &&
          !membership.is_trial &&
          ["admin", "ap_clerk", "approver"].includes(membership.role) ? (
            <Link
              href="/research"
              aria-label="Evidence review"
              title={collapsed ? "Evidence review" : undefined}
              aria-current={pathname === "/research" ? "page" : undefined}
            >
              <Files size={20} aria-hidden="true" />
              <span>Evidence review</span>
            </Link>
          ) : null}
          {/* Task 7 (evaluation): trial tenants get a Feedback link;
              it is never shown for non-trial tenants. */}
          {membership?.is_trial ? (
            <Link
              href="/feedback"
              aria-label="Feedback"
              title={collapsed ? "Feedback" : undefined}
              aria-current={pathname === "/feedback" ? "page" : undefined}
            >
              <MessageSquare size={20} aria-hidden="true" />
              <span>Feedback</span>
            </Link>
          ) : null}
          {/* Task 14 (evaluation): the program admin's feedback
              dashboard — admins of non-trial tenants only; trial
              tenants never see it (they have no admin, and the API
              403s them on the dashboard endpoint). */}
          {(membership?.role === "admin" || membership?.role === "evaluation_operator") &&
          !membership.is_trial ? (
            <Link
              href="/admin/feedback"
              aria-label="Feedback (admin)"
              title={collapsed ? "Feedback (admin)" : undefined}
              aria-current={pathname === "/admin/feedback" ? "page" : undefined}
            >
              <ScrollText size={20} aria-hidden="true" />
              <span>Feedback (admin)</span>
            </Link>
          ) : null}
        </nav>
        <div className="sidebar-footer" id="account-tools">
          <div className="sidebar-theme">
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
          <div>
            <div className="sidebar-who">
              <Link href="/profile">
                <span className="av" aria-hidden="true">
                  {initials}
                </span>
                <span>{user.email}</span>
              </Link>
              {membership ? (
                <small className="muted">Role: {roleLabel(membership.role)}</small>
              ) : null}
              {membership?.approval_limit &&
              (membership.role === "approver" || membership.role === "admin") ? (
                <small className="muted">
                  Approval limit:{" "}
                  <span className="amount">{formatMoney(membership.approval_limit, "PKR")}</span>
                </small>
              ) : null}
            </div>
          </div>

          <button
            type="button"
            aria-label="Sign out"
            title="Sign out"
            className="button button-ghost"
            onClick={() => {
              logout();
              router.replace("/login");
            }}
          >
            <LogOut size={20} aria-hidden="true" />
            <span>Sign out</span>
          </button>
        </div>
      </aside>
      <main className="main" id="main-content" tabIndex={-1}>
        <TrialBanner membership={membership} />
        {children}
      </main>
    </div>
  );
}
