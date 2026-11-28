"use client";

import {
  AlertTriangle,
  ChevronsLeft,
  ChevronsRight,
  Database,
  FileText,
  LayoutDashboard,
  LogOut,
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
import { LoadingSkeleton } from "./LoadingSkeleton";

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

/** App shell (DESIGN.md §6): dark navy sidebar + signed-in user
 *  footer. Redirects unauthenticated visitors to /login. The role
 *  display is unchanged from the 2026-11-17 fix: it comes from the
 *  user's membership for the active tenant, and nothing is shown
 *  when no single membership is unambiguous. */
export function Shell({ children }: { children: ReactNode }) {
  const { user, mfaRequired, sessionEnded, logout } = useAuth();
  const pathname = usePathname();
  const router = useRouter();
  const [collapsed, setCollapsed] = useState(false);

  useEffect(() => {
    if (mfaRequired) router.replace("/mfa/verify");
    // A session that ended (expired / revoked) routes with
    // ?session=ended so the login page can say so; a fresh visit
    // with no session at all gets the bare sign-in form.
    else if (user === undefined)
      router.replace(sessionEnded ? "/login?session=ended" : "/login");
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

  return (
    <div className={`shell${collapsed ? " shell-collapsed" : ""}`}>
      <a className="skip-link" href="#main-content">
        Skip to main content
      </a>
      <aside className="sidebar" aria-label="Main navigation">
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
          Payable<span className="brand-mark">Fix</span>
        </div>
        <div className="sidebar-tagline">Invoice exception management</div>
        <nav>
          {NAV.map(({ href, label, Icon }) => {
            const active =
              href === "/" ? pathname === "/" : pathname === href || pathname.startsWith(`${href}/`);
            return (
              <Link key={href} href={href} aria-current={active ? "page" : undefined}>
                <Icon size={20} aria-hidden="true" />
                <span>{label}</span>
              </Link>
            );
          })}
        </nav>
        <div className="sidebar-footer">
          <div>
            <div>{user.email}</div>
            {membership ? (
              <small className="muted">Role: {roleLabel(membership.role)}</small>
            ) : null}
            {membership?.approval_limit ? (
              <div>
                <small className="muted">
                  Approval limit:{" "}
                  <span className="amount">
                    {formatMoney(membership.approval_limit, "PKR")}
                  </span>
                </small>
              </div>
            ) : null}
          </div>
          <span className="sidebar-demo">Restricted demo</span>
          <button
            type="button"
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
        {children}
      </main>
    </div>
  );
}
