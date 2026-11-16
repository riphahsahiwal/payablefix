"use client";

import {
  AlertTriangle,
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
import { useEffect, type ReactNode } from "react";

import { useAuth } from "../lib/auth";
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

/** App shell (DESIGN.md §6): sidebar navigation + signed-in user footer.
 *  Redirects unauthenticated visitors to /login. */
export function Shell({ children }: { children: ReactNode }) {
  const { user, logout } = useAuth();
  const pathname = usePathname();
  const router = useRouter();

  useEffect(() => {
    if (user === undefined) router.replace("/login");
  }, [user, router]);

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
    <div className="shell">
      <aside className="sidebar" aria-label="Main navigation">
        <div className="sidebar-brand">AP Invoice Exception Agent</div>
        <nav>
          {NAV.map(({ href, label, Icon }) => {
            const active =
              href === "/" ? pathname === "/" : pathname === href || pathname.startsWith(`${href}/`);
            return (
              <Link key={href} href={href} aria-current={active ? "page" : undefined}>
                <Icon size={20} aria-hidden="true" />
                {label}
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
                  Approval limit: <span className="amount">{String(membership.approval_limit)}</span>
                </small>
              </div>
            ) : null}
          </div>
          <button
            type="button"
            className="button button-ghost"
            onClick={() => {
              logout();
              router.replace("/login");
            }}
          >
            <LogOut size={20} aria-hidden="true" />
            Sign out
          </button>
        </div>
      </aside>
      <main className="main">{children}</main>
    </div>
  );
}
