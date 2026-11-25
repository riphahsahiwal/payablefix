/**
 * Content-Security-Policy builders (Phase 4a, FR-17 nonce-CSP spike).
 *
 * The ENFORCED interim policy still lives in next.config.ts
 * (script-src keeps 'unsafe-inline'; production connect-src has no
 * localhost origin — O-3). This module builds only the REPORT-ONLY
 * nonce policy the middleware attaches per request: it changes no
 * enforcement, it only measures what would break if the nonce
 * policy were enforced. The nonce is per-request and base64
 * (CSP nonce-source values are base64 — a UUID's hyphens are not
 * valid there).
 *
 * `strict-dynamic` is in the Report-Only policy: with it, a script
 * carrying the nonce may load further scripts, and 'self' is
 * ignored for scripts — so the report shows exactly which inline
 * scripts lack the nonce. `unsafe-eval` stays in development only
 * (next dev serves eval-based sourcemaps, as with the enforced
 * policy).
 */

const STYLE_SRC = "'self' 'unsafe-inline'";
const IMG_SRC = "'self' data:";
const FONT_SRC = "'self'";

function connectSrc(isDev: boolean): string {
  const base = "'self' https://payablefix.onrender.com https://*.supabase.co";
  return isDev ? `${base} http://localhost:8000` : base;
}

/** Per-request CSP nonce (16 random bytes, base64). Works in Node
 *  and in the Edge runtime (Web Crypto, no Node `crypto` import). */
export function newNonce(): string {
  const bytes = new Uint8Array(16);
  crypto.getRandomValues(bytes);
  let binary = "";
  for (const b of bytes) binary += String.fromCharCode(b);
  return btoa(binary);
}

/** The Report-Only nonce policy for one request. */
export function buildReportOnlyCsp(nonce: string, isDev: boolean): string {
  const scriptSrc = isDev
    ? `'self' 'nonce-${nonce}' 'strict-dynamic' 'unsafe-eval'`
    : `'self' 'nonce-${nonce}' 'strict-dynamic'`;
  return [
    "default-src 'self'",
    `script-src ${scriptSrc}`,
    `style-src ${STYLE_SRC}`,
    `img-src ${IMG_SRC}`,
    `font-src ${FONT_SRC}`,
    `connect-src ${connectSrc(isDev)}`,
    "object-src 'none'",
    "base-uri 'self'",
    "frame-ancestors 'none'",
    "form-action 'self'",
  ].join("; ");
}
