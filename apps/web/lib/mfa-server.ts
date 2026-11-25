/**
 * Shared helpers for the MFA route handlers (Phase 4a, FR-18).
 * SERVER ONLY.
 */

import type { SupabaseClient } from "@supabase/supabase-js";
import { NextResponse, type NextRequest } from "next/server";

import { authError } from "./auth-server";
import { isHttpsRequest, isSupabaseAuthEnabled } from "./session-cookies";
import { createRouteHandlerClient } from "./supabase-server";

/** Resolve the server Supabase client, or the 501/502 to return.
 *  MFA needs Supabase Auth: in stub mode there is no Auth to talk
 *  to, so the routes say so plainly instead of pretending. */
export async function supabaseOrError(
  request: NextRequest,
): Promise<{ response: NextResponse | null; supabase: SupabaseClient | null }> {
  if (!isSupabaseAuthEnabled()) {
    return {
      response: authError(
        501,
        "NOT_AVAILABLE",
        "Multi-factor authentication is unavailable in local mode: it needs Supabase Auth.",
      ),
      supabase: null,
    };
  }
  const supabase = await createRouteHandlerClient(isHttpsRequest(request));
  if (!supabase) {
    return {
      response: authError(502, "UNKNOWN", "Supabase Auth is not configured."),
      supabase: null,
    };
  }
  return { response: null, supabase };
}

/** Parse a JSON body, or null (bad JSON / non-object). */
export async function readJson(request: NextRequest): Promise<Record<string, unknown> | null> {
  try {
    const body = (await request.json()) as Record<string, unknown>;
    return body !== null && typeof body === "object" ? body : null;
  } catch {
    return null;
  }
}
