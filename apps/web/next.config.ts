import type { NextConfig } from "next";

// Interim CSP (F2 hardening): Next.js needs 'unsafe-inline' for its
// own inline scripts and styles unless a nonce setup is added, so
// this policy does not stop XSS by itself — it pins object-src,
// base-uri and frame-ancestors, and it allows exactly the origins
// the app talks to: itself, the API (hosted + local dev) and
// Supabase Auth. A deployment with a different API origin must
// extend connect-src. The full nonce-based CSP is a follow-up, not
// this change.
const contentSecurityPolicy = [
  "default-src 'self'",
  "script-src 'self' 'unsafe-inline'",
  "style-src 'self' 'unsafe-inline'",
  "img-src 'self' data:",
  "font-src 'self'",
  "connect-src 'self' https://payablefix.onrender.com http://localhost:8000 https://*.supabase.co",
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
