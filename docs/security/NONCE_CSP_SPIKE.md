# Nonce-based CSP spike (FR-17)

**Phase 4a, branch `work/final-p4a-session`. Report-Only verification
first; enforcement is a separate, later decision.**

## What exists

- **Enforced policy (unchanged):** `apps/web/next.config.ts` sets
  `Content-Security-Policy` on every route. It is interim:
  script-src keeps `'unsafe-inline'` (Next.js needs it for its own
  inline scripts/styles without a nonce setup) and `'unsafe-eval'`
  in development only (next dev serves eval-based sourcemaps).
  Production connect-src has no localhost origin.
- **Report-Only policy (new):** the middleware
  (`apps/web/middleware.ts`) attaches a per-request
  `Content-Security-Policy-Report-Only` header built by
  `apps/web/lib/csp.ts`:
  - nonce: `newNonce()` — 16 random bytes, base64 (a UUID's
    hyphens are not valid in a CSP nonce-source).
  - `script-src 'self' 'nonce-<nonce>' 'strict-dynamic'` (+
    `'unsafe-eval'` in dev only).
  - No `'unsafe-inline'` in script-src. Style-src keeps
    `'unsafe-inline'` (the app uses inline styles, which the
    nonce policy does not cover).
  - `default-src 'self'`, `object-src 'none'`, `base-uri 'self'`,
    `frame-ancestors 'none'`, `form-action 'self'`; connect-src
    mirrors the enforced policy (production: no localhost).
  - The nonce is fresh per request and is also set as the
    `x-nonce` request header for server components.

## What the spike measures

The Report-Only header changes **no enforcement** — it only
measures what would break if the nonce policy were enforced. The
violation reports (if a `report-uri`/`report-to` endpoint is ever
added — none exists yet) would show exactly which inline scripts
lack the nonce. `strict-dynamic` is in the policy deliberately:
with it, a script carrying the nonce may load further scripts and
`'self'` is ignored for scripts, so the report shows the true
nonce coverage rather than a `'self'`-masked picture.

## Verification

- Unit: `apps/web/__tests__/csp.test.tsx` — nonce shape and
  uniqueness, prod/dev policy contents (no `unsafe-inline` in
  script-src, no `unsafe-eval` in prod, no localhost in prod).
- E2E: `apps/web/e2e/csp-report-only.spec.ts` — the header is
  present on document responses with a fresh nonce per request,
  the page still loads and hydrates, and the enforced policy is
  untouched.

## What is NOT decided

- **Enforcement is not on.** Moving the nonce policy from
  Report-Only to enforced requires: a `report-uri`/`report-to`
  endpoint (or a review of the browser reports), a pass over the
  reported violations, and a founder decision. Do not flip it by
  editing the middleware alone.
- Next.js's own inline scripts are the known gap: the enforced
  policy keeps `'unsafe-inline'` precisely because the framework
  emits inline scripts without a nonce. Closing that gap means
  wiring the per-request nonce into the framework's script
  emission (Next.js `nonce` support), not just the header.
