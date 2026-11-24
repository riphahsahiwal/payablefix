# ADR-007: Interim CSP + Secure cookies (F2 hardening)

**Status:** Accepted (interim policy, 2026-11-22)
**Date:** 2026-11-19 (implemented as PR #4, `security/f2-headers` @ `ea0015b`), 2026-11-22 (recorded here)

## Context

Before this change the web app set no Content-Security-Policy and no security headers at all (`apps/web/next.config.ts` set only `reactStrictMode: true`), and both auth cookies were set with `document.cookie` as `SameSite=Lax`, path-wide, session-lifetime, with neither `HttpOnly` nor `Secure`. That was the F2 finding (Medium): no XSS vector was found in the code (zero `dangerouslySetInnerHTML` / `innerHTML` / `eval`; React escapes rendered text), but a future XSS hole would have let a stolen refresh token mint fresh access tokens indefinitely.

## Decision

**Ship the two small hardening steps now; defer the real fix.**

1. **Security headers on every web route** via `next.config.ts` `headers()`: `Content-Security-Policy`, `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy: strict-origin-when-cross-origin`, `Permissions-Policy: camera=(), microphone=(), geolocation=()`.
2. **Interim CSP, not a nonce-based one.** The policy pins `default-src 'self'`, `object-src 'none'`, `base-uri 'self'`, `frame-ancestors 'none'`, `form-action 'self'`, and allows exactly the origins the app talks to (`connect-src 'self'`, the Render API, `https://*.supabase.co`). It allows `'unsafe-inline'` for scripts and styles because Next.js needs it for its own inline scripts/styles without a nonce setup — so the policy does **not** stop XSS by itself. `'unsafe-eval'` is allowed **in development only**: `next dev` serves eval-based sourcemaps, so a production-strict policy breaks hydration and the E2E suite (RC-3 candidate fix `c8f0544`, verified by a Playwright probe that reproduced the CSP eval page error, then a green E2E run). Production keeps the strict policy (no `'unsafe-eval'`).
3. **`Secure` on HTTPS only** for both auth cookies (`cookieSecureSuffix()` in `apps/web/lib/api.ts`, shared by `lib/supabase.ts`): a Secure cookie set over plain HTTP is never stored, so local dev over HTTP stays insecure by design. The `Secure` flag is added on clear as well as on set, or the browser keeps the old Secure cookie and the user stays signed in.
4. **No `HttpOnly` yet.** Tokens stay JavaScript-readable. The real fix — Supabase SSR HttpOnly cookies — is a deliberate architecture change with its own review, not a quick patch.

The API sets no security headers of its own (only `X-Request-ID` plus CORS); its responses are JSON consumed by the web app, not rendered as pages.

## Consequences

- The headers and the `Secure` flag are live on `main` @ `23d622d` (Netlify deploy `6b01eda00da4112d6b93b5c8`).
- The CSP must be extended (`connect-src`) if the app ever talks to a different API origin — a deployment with a different API origin must extend it; see the comment in `next.config.ts`.
- The follow-ups remain open and are **not** promised by this ADR: a nonce-based CSP (removes `'unsafe-inline'`) and Supabase SSR HttpOnly cookies (removes the token-theft consequence of any future XSS hole). Do not describe the interim CSP as XSS protection in public copy.
- `next.config.ts` is a security-relevant file: any change to `headers()` or to the CSP string needs a review of what it allows, and the E2E suite (which runs `next dev`) is the regression check for the development exception.
