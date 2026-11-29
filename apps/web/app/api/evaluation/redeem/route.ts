/** POST /api/evaluation/redeem — server-side invite redemption
 *  (Task 7 — evaluation experience).
 *
 * Public route (no session exists yet): like the login route, it
 * calls the API server-to-server with no Bearer token and returns
 * the API's status/body unchanged. No token is ever set here — the
 * user signs in afterwards through the normal login flow. No CSRF
 * check: there is no session cookie to double-submit against yet
 * (same as /api/auth/login).
 */

import { NextResponse, type NextRequest } from "next/server";

import { authError, callApi } from "../../../../lib/auth-server";

export async function POST(request: NextRequest): Promise<NextResponse> {
  let body: unknown;
  try {
    body = await request.json();
  } catch {
    return authError(400, "VALIDATION_ERROR", "Request body must be JSON.");
  }
  if (body === null || typeof body !== "object" || Array.isArray(body)) {
    return authError(400, "VALIDATION_ERROR", "Request body must be a JSON object.");
  }
  const { status, body: apiBody } = await callApi("/evaluation/redeem", "", {
    method: "POST",
    body,
  }).catch(() => ({ status: 0, body: null }));
  if (status === 0) {
    return authError(502, "UNKNOWN", "The API did not answer the request.");
  }
  return NextResponse.json(apiBody, { status });
}
