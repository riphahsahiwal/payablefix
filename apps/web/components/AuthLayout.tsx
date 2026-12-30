import type { ReactNode } from "react";

import { BrandMark } from "./BrandMark";

/** Auth split layout (design system §"Login, register and profile"):
 *  the form column on the left, the brand moment — soft pink glow,
 *  line illustration, one sentence — on the right. Stacks to a single
 *  column under 900px (the brand panel hides). */
export function AuthLayout({ children }: { children: ReactNode }) {
  return (
    <div className="auth">
      <div className="ap">
        <div>
          <span className="auth-logo">
            <BrandMark size={28} />
            <span>Payable<b>Fix</b></span>
          </span>
          {children}
        </div>
      </div>
      <div className="auth-brand">
        <div>
          <svg
            viewBox="0 0 120 80"
            width="200"
            fill="none"
            stroke="var(--muted)"
            strokeWidth="1.75"
            strokeLinecap="round"
            aria-hidden="true"
          >
            <rect x="14" y="8" width="42" height="56" rx="5" />
            <path d="M23 22h24M23 32h16M23 42h20" />
            <rect x="64" y="16" width="42" height="56" rx="5" />
            <path d="M73 30h24M73 40h14" />
            <path d="M56 36h8" stroke="var(--pink)" strokeWidth="2.4" />
            <circle cx="94" cy="58" r="11" fill="var(--pink)" stroke="none" />
            <path d="m88.5 58 4 4 7-8" stroke="#0a0a0c" strokeWidth="2.4" />
          </svg>
          <h2 style={{ marginTop: 20 }}>Check each invoice against the order</h2>
          <p className="muted" style={{ maxWidth: "34ch", margin: "8px auto 0", fontSize: 13 }}>
            Compare prices, quantities and totals. Open a flagged item to see exactly where the figures differ.
          </p>
        </div>
      </div>
    </div>
  );
}
