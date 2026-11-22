import type { NextConfig } from "next";

// Interim CSP (F2 hardening): Next.js needs 'unsafe-inline' for its
// own inline scripts and styles unless a nonce setup is added, so
// this policy does not stop XSS by itself — it pins object-src,
// base-uri and frame-ancestors, and it allows exactly the origins
// the app talks to: itself, the API (hosted; local dev adds
// http://localhost:8000 in development only, O-3) and Supabase Auth. A deployment with a different API origin must
// extend connect-src. The full nonce-based CSP is a follow-up, not
// this change.
//
// Development exception: `next dev` serves webpack bundles with
// eval-based sourcemaps, so a script-src without 'unsafe-eval' makes
// client JS throw a CSP error and never execute — no hydration, no
// sign-in, and the E2E suite (which runs `next dev`) fails 33/39.
// 'unsafe-eval' is allowed in development ONLY; production keeps the
// strict policy. (Candidate fix, RC-3: verified by a Playwright
// probe that reproduced the CSP eval page error, then a green E2E.)
const scriptSrc =
  process.env.NODE_ENV === "development"
    ? "'self' 'unsafe-inline' 'unsafe-eval'"
    : "'self' 'unsafe-inline'";

// O-3: the local dev API origin is allowed in development ONLY.
// Production must not list http://localhost:8000 in connect-src: a
// production policy that allowed it would let any site that can
// reach a developer's localhost call it with the user's credentials.
const connectSrc =
  process.env.NODE_ENV === "development"
    ? "'self' https://payablefix.onrender.com http://localhost:8000 https://*.supabase.co"
    : "'self' https://payablefix.onrender.com https://*.supabase.co";

const contentSecurityPolicy = [
  "default-src 'self'",
  `script-src ${scriptSrc}`,
  "style-src 'self' 'unsafe-inline'",
  "img-src 'self' data:",
  "font-src 'self'",
  `connect-src ${connectSrc}`,
  "object-src 'none'",
  "base-uri 'self'",
  "frame-ancestors 'none'",
  "form-action 'self'",
].join("; ");

const securityHeaders = [
  { key: "X-Content-Type-Options", value: "nosniff" },
  { key: "X-Frame-Options", value: "DENY" },
  { key: "Referrer-Policy", value: "strict-origin-when-cross-origin" },
  {
    key: "Permissions-Policy",
    value: "camera=(), microphone=(), geolocation=()",
  },
  { key: "Content-Security-Policy", value: contentSecurityPolicy },
];

const nextConfig: NextConfig = {
  reactStrictMode: true,
  async headers() {
    return [{ source: "/(.*)", headers: securityHeaders }];
  },
};

export default nextConfig;
