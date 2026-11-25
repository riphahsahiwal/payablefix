/**
 * Server-side Supabase client (Phase 4a, FR-16 option (b) — SSR
 * HttpOnly cookies). SERVER ONLY — never imported by client
 * components. There is no browser Supabase client any more: the
 * browser never sees a token. All auth goes through Next.js route
 * handlers, which use this client; the session lives in HttpOnly
 * cookies the server sets (see ./session-cookies).
 *
 * Two adapters, one factory:
 * - Route handlers / server components: `createRouteHandlerClient`
 *   (next/headers cookies — setAll writes Set-Cookie on the
 *   response, so sign-in / refresh / sign-out persist).
 * - Middleware: `createMiddlewareClient(request, response)` (reads
 *   the request cookies, writes refreshed cookies onto the
 *   response).
 *
 * Cookie attributes (HttpOnly, Secure on HTTPS only, SameSite=Lax,
 * path-wide) come from ./session-cookies and are passed as the
 * client's global `cookieOptions`, so every cookie the library
 * writes — including the chunked `sb-...-auth-token.0` parts and
 * the code-verifier cookie — carries them. A new client is created
 * per request; never share one across requests.
 *
 * Returns `null` in stub mode (no Supabase env vars): callers fall
 * back to the stub `ap_token` cookie path.
 */

import { createServerClient, type CookieMethodsServer } from "@supabase/ssr";
import type { SupabaseClient } from "@supabase/supabase-js";
import { cookies } from "next/headers";
import type { NextRequest, NextResponse } from "next/server";

import {
  isSupabaseAuthEnabled,
  sessionCookieAttributes,
} from "./session-cookies";

function createClient(
  cookieMethods: CookieMethodsServer,
  secure: boolean,
): SupabaseClient | null {
  if (!isSupabaseAuthEnabled()) return null;
  return createServerClient(
    process.env.NEXT_PUBLIC_SUPABASE_URL as string,
    process.env.NEXT_PUBLIC_SUPABASE_ANON_KEY as string,
    {
      cookies: cookieMethods,
      cookieOptions: sessionCookieAttributes(secure),
      auth: {
        detectSessionInUrl: false,
        autoRefreshToken: true,
        persistSession: true,
      },
    },
  );
}

/** Server client for route handlers (next/headers cookie store). */
export async function createRouteHandlerClient(
  secure: boolean,
): Promise<SupabaseClient | null> {
  const store = await cookies();
  return createClient(
    {
      getAll: () => store.getAll(),
      setAll: (cookiesToSet) => {
        for (const { name, value, options } of cookiesToSet) {
          store.set(name, value, options);
        }
      },
    },
    secure,
  );
}

/** Server client for middleware (request/response cookie jars). */
export function createMiddlewareClient(
  request: NextRequest,
  response: NextResponse,
  secure: boolean,
): SupabaseClient | null {
  return createClient(
    {
      getAll: () => request.cookies.getAll(),
      // The library also passes response headers that must accompany
      // any cookie write (Cache-Control: private, no-cache, …) so a
      // CDN cannot serve one user's session token to another user.
      setAll: (cookiesToSet, headers) => {
        for (const { name, value, options } of cookiesToSet) {
          request.cookies.set(name, value);
          response.cookies.set(name, value, options);
        }
        for (const [name, value] of Object.entries(headers)) {
          response.headers.set(name, value);
        }
      },
    },
    secure,
  );
}

/** The current Supabase session (refreshing it if expired), or null. */
export async function getServerSession(
  client: SupabaseClient | null,
): Promise<{ access_token: string } | null> {
  if (!client) return null;
  const { data, error } = await client.auth.getSession();
  if (error || !data.session) return null;
  return data.session;
}

/** The current access token for Bearer-forwarding, or null. */
export async function getServerAccessToken(
  client: SupabaseClient | null,
): Promise<string | null> {
  const session = await getServerSession(client);
  return session?.access_token ?? null;
}
