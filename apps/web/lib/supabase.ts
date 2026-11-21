/**
 * Supabase Auth for the web app (Phase 3, item 1).
 *
 * Two modes, selected by environment — the API's AUTH_PROVIDER and this
 * file agree by construction (both read the same deployment's env):
 *
 * - **Supabase mode** — `NEXT_PUBLIC_SUPABASE_URL` and
 *   `NEXT_PUBLIC_SUPABASE_ANON_KEY` are both set (pilot / hosted).
 *   Sign-in/out goes through `@supabase/supabase-js`
 *   (`signInWithPassword` / `signOut`); the session's access token is
 *   mirrored into the existing `ap_token` cookie, so the API client in
 *   `./api` (Bearer token, `apiFetch`) works unchanged. The API
 *   verifies the Supabase JWT itself (Phase 2 P2).
 * - **Stub mode** — either variable is missing (local dev / E2E).
 *   No Supabase client is created; `lib/auth` keeps using the stub
 *   `/auth/login` endpoint and the demo accounts.
 *
 * Session storage: supabase-js needs somewhere to persist the session
 * (access + refresh tokens) for auto-refresh. Its default is
 * `localStorage`, which this project forbids (see `./api` — "Never
 * store the token in localStorage"). The client below uses a
 * **cookie-backed storage adapter** instead: the session JSON lives in
 * a `SameSite=Lax`, path-wide, session-lifetime cookie — the same
 * exposure class as the existing `ap_token` cookie (JavaScript can
 * read it). That is the accepted trade-off of the existing
 * token/cookie architecture this wiring was ordered to keep. The
 * planned hardening is HttpOnly SSR cookies (implementation-contract
 * §6); it is a separate change, not done here.
 *
 * The anon key is public by design (Supabase): it identifies the
 * project to the Auth API and is safe to ship in the client bundle.
 * It grants nothing by itself — Row Level Security and the API's
 * token verification decide what a signed-in user can do.
 */

import { createClient, type Session, type SupabaseClient } from "@supabase/supabase-js";

import { clearToken, cookieSecureSuffix, setToken } from "./api";

/** Cookie holding the supabase-js session JSON (access + refresh tokens). */
export const SUPABASE_SESSION_COOKIE = "sb-ap-invoice-auth-token";

/** Supabase Auth is in use when both public project variables are set. */
export function isSupabaseAuthEnabled(): boolean {
  return Boolean(
    process.env.NEXT_PUBLIC_SUPABASE_URL && process.env.NEXT_PUBLIC_SUPABASE_ANON_KEY,
  );
}

/** Cookie-backed storage adapter for supabase-js (no localStorage). */
export const cookieStorage = {
  getItem(key: string): string | null {
    if (typeof document === "undefined") return null;
    const match = document.cookie
      .split(";")
      .map((c) => c.trim())
      .find((c) => c.startsWith(`${key}=`));
    return match ? decodeURIComponent(match.slice(key.length + 1)) : null;
  },
  setItem(key: string, value: string): void {
    if (typeof document === "undefined") return;
    // Session-lifetime cookie (no Max-Age): closing the browser signs
    // out, matching the existing `ap_token` session cookie. Secure on
    // HTTPS only (see `cookieSecureSuffix` in ./api).
    document.cookie = `${key}=${encodeURIComponent(value)}; path=/; SameSite=Lax${cookieSecureSuffix()}`;
  },
  removeItem(key: string): void {
    if (typeof document === "undefined") return;
    // Same attributes as setItem, including Secure on HTTPS, or the
    // browser keeps the Secure cookie.
    document.cookie = `${key}=; path=/; SameSite=Lax; Max-Age=0${cookieSecureSuffix()}`;
  },
};

let client: SupabaseClient | null | undefined;

/** Lazily create the (single) Supabase browser client, or `null` in stub mode. */
export function getSupabaseClient(): SupabaseClient | null {
  if (client !== undefined) return client;
  if (!isSupabaseAuthEnabled()) {
    client = null;
    return client;
  }
  client = createClient(
    process.env.NEXT_PUBLIC_SUPABASE_URL as string,
    process.env.NEXT_PUBLIC_SUPABASE_ANON_KEY as string,
    {
      auth: {
        storage: cookieStorage,
        storageKey: SUPABASE_SESSION_COOKIE,
        autoRefreshToken: true,
        persistSession: true,
        // No magic-link / OAuth redirect flows in this app.
        detectSessionInUrl: false,
      },
    },
  );
  return client;
}

/** Mirror a Supabase session's access token into the API's `ap_token` cookie. */
export function mirrorSessionToApiToken(session: Session | null): void {
  if (session?.access_token) {
    setToken(session.access_token);
  } else {
    clearToken();
  }
}

/**
 * Keep `ap_token` in step with the Supabase session: sign-in and token
 * refresh write the fresh access token; sign-out clears it. Returns an
 * unsubscribe function. No-op in stub mode.
 */
export function startTokenSync(): () => void {
  const sb = getSupabaseClient();
  if (!sb) return () => {};
  const { data } = sb.auth.onAuthStateChange((event, session) => {
    if (event === "SIGNED_IN" || event === "TOKEN_REFRESHED" || event === "INITIAL_SESSION") {
      mirrorSessionToApiToken(session);
    } else if (event === "SIGNED_OUT") {
      clearToken();
    }
  });
  return () => data.subscription.unsubscribe();
}
