/**
 * Server-side auth helpers for the route handlers (Phase 4a, FR-16).
 * SERVER ONLY — never imported by client components.
 *
 * - `callApi` — server-to-server fetch to the API with a Bearer token.
 * - `setSessionCookies` / `clearSessionCookies` — stub-mode HttpOnly
 *   `ap_token` + CSRF cookie handling on a NextResponse.
 * - `checkCsrf` — double-submit CSRF check for cookie-authenticated
 *   mutations (BFF proxy, logout): the `X-CSRF-Token` header must
 *   equal the `ap_csrf` cookie. When the cookie is absent entirely
 *   (a session predating this change), the request is accepted only
 *   when its Origin header matches this origin — the Origin check
 *   alone still defeats a cross-site form/fetch. GETs skip the check
 *   (reads only; SameSite=Lax keeps them out of cross-site reach).
 */

import { NextResponse } from "next/server";

import { getApiBase } from "./api-server";
import {
  CSRF_COOKIE,
  TOKEN_COOKIE,
  csrfCookieAttributes,
  newCsrfToken,
  sessionCookieAttributes,
} from "./session-cookies";

export type ApiResult = { status: number; body: unknown };

/** Server-to-server API call with a Bearer token. */
export async function callApi(
  path: string,
  token: string,
  init: { method?: string; body?: unknown } = {},
): Promise<ApiResult> {
  const res = await fetch(`${getApiBase()}/api/v1${path}`, {
    method: init.method ?? "GET",
    headers: {
      ...(token ? { Authorization: `Bearer ${token}` } : {}),
      ...(init.body !== undefined ? { "Content-Type": "application/json" } : {}),
    },
    body: init.body !== undefined ? JSON.stringify(init.body) : undefined,
  });
  let body: unknown = null;
  try {
    body = await res.json();
  } catch {
    body = null;
  }
  return { status: res.status, body };
}

/** `GET /auth/me` for a token; null when the API does not answer 200. */
export async function apiMe(token: string): Promise<{
  status: number;
  body: Record<string, unknown> | null;
}> {
  const { status, body } = await callApi("/auth/me", token);
  return {
    status,
    body: body !== null && typeof body === "object" ? (body as Record<string, unknown>) : null,
  };
}

/** Set the stub-mode session cookies on a response (login). The
 *  CSRF token is minted fresh at every login. */
export function setSessionCookies(
  response: NextResponse,
  token: string,
  secure: boolean,
): string {
  response.cookies.set(TOKEN_COOKIE, token, sessionCookieAttributes(secure));
  const csrf = newCsrfToken();
  response.cookies.set(CSRF_COOKIE, csrf, csrfCookieAttributes(secure));
  return csrf;
}

/** Mint a fresh CSRF cookie on a response (Supabase mode, where
 *  there is no ap_token cookie to set alongside it). */
export function setCsrfCookie(response: NextResponse, secure: boolean): string {
  const csrf = newCsrfToken();
  response.cookies.set(CSRF_COOKIE, csrf, csrfCookieAttributes(secure));
  return csrf;
}

/** Clear the session cookies on a response (logout). The deletion
 *  carries the same attributes as the cookie itself, including
 *  Secure on HTTPS — otherwise the browser keeps the Secure cookie. */
export function clearSessionCookies(response: NextResponse, secure: boolean): void {
  response.cookies.set(TOKEN_COOKIE, "", { ...sessionCookieAttributes(secure), maxAge: 0 });
  response.cookies.set(CSRF_COOKIE, "", { ...csrfCookieAttributes(secure), maxAge: 0 });
}

/** Mint a CSRF cookie on a response when the request has none (a
 *  session restored from storageState, or predating this change). */
export function ensureCsrfCookie(
  request: Request,
  response: NextResponse,
  secure: boolean,
): void {
  const existing = request.headers
    .get("cookie")
    ?.split(";")
    .map((c) => c.trim())
    .find((c) => c.startsWith(`${CSRF_COOKIE}=`));
  if (!existing) {
    response.cookies.set(CSRF_COOKIE, newCsrfToken(), csrfCookieAttributes(secure));
  }
}

/** Double-submit CSRF check for cookie-authenticated mutations. */
export function checkCsrf(request: Request): boolean {
  const cookieHeader = request.headers.get("cookie") ?? "";
  const cookie = cookieHeader
    .split(";")
    .map((c) => c.trim())
    .find((c) => c.startsWith(`${CSRF_COOKIE}=`));
  const header = request.headers.get("x-csrf-token");
  if (cookie) {
    const value = decodeURIComponent(cookie.slice(CSRF_COOKIE.length + 1));
    return header !== null && header !== "" && header === value;
  }
  // No CSRF cookie (session predating this change): fall back to the
  // Origin check — a cross-site request carries a foreign Origin.
  const origin = request.headers.get("origin");
  if (!origin) return false;
  try {
    return new URL(origin).origin === new URL(request.url).origin;
  } catch {
    return false;
  }
}

/** Standard error envelope for the auth routes (API.md §6 shape). */
export function authError(
  status: number,
  code: string,
  message: string,
): NextResponse {
  return NextResponse.json(
    { error: { code, message, request_id: null } },
    { status },
  );
}
