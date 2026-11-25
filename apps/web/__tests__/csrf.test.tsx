/**
 * Double-submit CSRF check (Phase 4a, FR-16 option (b)).
 *
 * Pins lib/auth-server.ts checkCsrf: a mutation is accepted only
 * when the X-CSRF-Token header equals the ap_csrf cookie. When the
 * cookie is absent entirely (a session predating this change), the
 * request is accepted only when its Origin matches this origin —
 * the Origin check alone still defeats a cross-site form/fetch.
 * GETs are not checked here (the route handlers skip them).
 */
import { describe, expect, it } from "vitest";

import { checkCsrf } from "../lib/auth-server";

function postRequest(opts: {
  cookie?: string;
  csrfHeader?: string;
  origin?: string;
}): Request {
  const headers: Record<string, string> = {};
  if (opts.cookie !== undefined) headers.cookie = opts.cookie;
  if (opts.csrfHeader !== undefined) headers["x-csrf-token"] = opts.csrfHeader;
  if (opts.origin !== undefined) headers.origin = opts.origin;
  return new Request("http://localhost:3000/api/bff/invoices", {
    method: "POST",
    headers,
  });
}

describe("checkCsrf", () => {
  it("accepts a matching header + cookie pair", () => {
    expect(
      checkCsrf(
        postRequest({ cookie: "ap_csrf=tok-123", csrfHeader: "tok-123" }),
      ),
    ).toBe(true);
  });

  it("rejects a mismatched header", () => {
    expect(
      checkCsrf(
        postRequest({ cookie: "ap_csrf=tok-123", csrfHeader: "tok-999" }),
      ),
    ).toBe(false);
  });

  it("rejects a missing header when the cookie is present", () => {
    expect(checkCsrf(postRequest({ cookie: "ap_csrf=tok-123" }))).toBe(false);
  });

  it("rejects an empty header when the cookie is present", () => {
    expect(
      checkCsrf(postRequest({ cookie: "ap_csrf=tok-123", csrfHeader: "" })),
    ).toBe(false);
  });

  it("falls back to the Origin check when the cookie is absent", () => {
    expect(
      checkCsrf(postRequest({ origin: "http://localhost:3000" })),
    ).toBe(true);
    expect(
      checkCsrf(postRequest({ origin: "https://evil.example" })),
    ).toBe(false);
    expect(checkCsrf(postRequest({}))).toBe(false);
  });
});
