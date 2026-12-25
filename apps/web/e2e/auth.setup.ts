import { randomBytes } from "node:crypto";
import { test as setup } from "@playwright/test";
import fs from "node:fs";
import path from "node:path";

const AUTH_DIR = path.resolve(__dirname, ".auth");
const API = "http://localhost:8000/api/v1";

const ROLES = {
  clerk: "clerk@demo.test",
  approver: "approver@demo.test",
  viewer: "viewer@demo.test",
  ...(process.env.NEXT_PUBLIC_RESEARCH_ENABLED === "true"
    ? { admin: "admin@demo.test" }
    : {}),
} as const;

/**
 * Log in once per role via the API and save the cookie state.
 * The API rate-limits login attempts (5 per 60s per IP), so the suite
 * must NOT log in from the UI in every test — one POST per role here,
 * then every test reuses the saved session. The UI login journey itself
 * is covered separately in login.spec.ts.
 *
 * Phase 4a (FR-16 option (b)): the session is an HttpOnly `ap_token`
 * cookie the server sets — the setup writes it directly, exactly as
 * the login route would. A matching `ap_csrf` double-submit cookie
 * is also written (random value; the BFF only checks header == cookie),
 * because UI mutations send it as the X-CSRF-Token header.
 */
setup("authenticate roles", async ({ request }) => {
  fs.mkdirSync(AUTH_DIR, { recursive: true });
  for (const [role, email] of Object.entries(ROLES)) {
    const res = await request.post(`${API}/auth/login`, {
      data: { email, password: "demo1234" },
    });
    if (!res.ok()) {
      throw new Error(`auth.setup: login failed for ${email}: ${res.status()}`);
    }
    const { access_token } = await res.json();
    // Build a storageState with the session cookies the app reads.
    // NOTE: storageState cookies need `domain` + `path` — the `url`
    // field is only accepted by context.addCookies(), and a cookie
    // written here without a domain is silently dropped on load, so
    // every pageAs test would land on /login with no session.
    const state = {
      cookies: [
        {
          name: "ap_token",
          value: access_token,
          domain: "localhost",
          path: "/",
          expires: -1,
          httpOnly: true,
          sameSite: "Lax" as const,
        },
        {
          name: "ap_csrf",
          value: randomBytes(16).toString("hex"),
          domain: "localhost",
          path: "/",
          expires: -1,
          sameSite: "Lax" as const,
        },
      ],
      origins: [],
    };
    fs.writeFileSync(path.join(AUTH_DIR, `${role}.json`), JSON.stringify(state));
  }
});
