/**
 * Same-origin BFF proxy (Phase 4a, FR-16 option (b)).
 *
 * The browser never calls the API directly and never holds a token:
 * every `apiFetch` call goes to `/api/bff/<api-path>`, and this
 * route handler reads the access token from the HttpOnly session
 * cookie (server side) and forwards the call to the API with a
 * Bearer token. The response streams back unchanged (status, body,
 * Content-Disposition for downloads, X-Request-ID).
 *
 * - Supabase mode: the token comes from the server Supabase
 *   client's session (refreshing it first when expired).
 * - Stub mode: the token is the HttpOnly `ap_token` cookie.
 * - Mutations are CSRF-checked (double-submit `X-CSRF-Token`
 *   header vs the `ap_csrf` cookie; Origin fallback when the cookie
 *   is absent — see lib/auth-server). GETs are reads; SameSite=Lax
 *   keeps them out of cross-site reach.
 * - The target is fixed: `${API_BASE}/api/v1/<path>`. This is not
 *   an open proxy — the path is re-encoded segment by segment, and
 *   no caller-controlled host ever reaches fetch.
 */

import { NextResponse, type NextRequest } from "next/server";

import { getApiBase } from "../../../../lib/api-server";
import { authError, checkCsrf } from "../../../../lib/auth-server";
import { isHttpsRequest, isSupabaseAuthEnabled, TOKEN_COOKIE } from "../../../../lib/session-cookies";
import { createRouteHandlerClient, getServerAccessToken } from "../../../../lib/supabase-server";

export const dynamic = "force-dynamic";

type RouteParams = { params: Promise<{ path: string[] }> };

async function resolveToken(request: NextRequest): Promise<string | null> {
  if (isSupabaseAuthEnabled()) {
    const supabase = await createRouteHandlerClient(isHttpsRequest(request));
    return getServerAccessToken(supabase);
  }
  return request.cookies.get(TOKEN_COOKIE)?.value ?? null;
}

async function proxy(request: NextRequest, params: RouteParams): Promise<NextResponse> {
  const method = request.method;
  if (method !== "GET" && method !== "HEAD" && !checkCsrf(request)) {
    return authError(403, "FORBIDDEN", "CSRF check failed.");
  }
  const token = await resolveToken(request);
  if (!token) {
    return authError(401, "UNAUTHENTICATED", "No session.");
  }
  const { path } = await params.params;
  if (!path || path.length === 0) {
    return authError(404, "NOT_FOUND", "No API path.");
  }
  const target =
    `${getApiBase()}/api/v1/${path.map((s) => encodeURIComponent(s)).join("/")}` +
    (request.nextUrl.search ? request.nextUrl.search : "");

  const headers = new Headers();
  headers.set("Authorization", `Bearer ${token}`);
  if (path[0] === "research") {
    const company = request.headers.get("X-Company-ID");
    if (company) {
      headers.set("X-Company-ID", company);
      headers.set("X-Tenant-ID", company);
    }
  }
  const contentType = request.headers.get("content-type");
  if (contentType) headers.set("Content-Type", contentType);
  const idempotencyKey = request.headers.get("idempotency-key");
  if (idempotencyKey) headers.set("Idempotency-Key", idempotencyKey);

  let res: Response;
  try {
    res = await fetch(target, {
      method,
      headers,
      body: method === "GET" || method === "HEAD" ? undefined : await request.arrayBuffer(),
    });
  } catch {
    return authError(502, "UNKNOWN", "The API did not answer the request.");
  }
  const body = await res.arrayBuffer();
  const out = new NextResponse(body, { status: res.status });
  out.headers.set("Cache-Control", "private, no-store");
  for (const name of ["content-type", "content-disposition", "x-request-id"]) {
    const value = res.headers.get(name);
    if (value) out.headers.set(name, value);
  }
  return out;
}

export async function GET(request: NextRequest, params: RouteParams): Promise<NextResponse> {
  return proxy(request, params);
}

export async function POST(request: NextRequest, params: RouteParams): Promise<NextResponse> {
  return proxy(request, params);
}

export async function PUT(request: NextRequest, params: RouteParams): Promise<NextResponse> {
  return proxy(request, params);
}

export async function PATCH(request: NextRequest, params: RouteParams): Promise<NextResponse> {
  return proxy(request, params);
}

export async function DELETE(request: NextRequest, params: RouteParams): Promise<NextResponse> {
  return proxy(request, params);
}
