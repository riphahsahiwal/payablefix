/**
 * POST /api/auth/mfa/unenroll — last-factor guard (Stream A finding).
 *
 * The guard must fail CLOSED: removing the last verified factor is
 * refused for approvers/admins, and refused for everyone when the
 * role lookup (or the factor list) cannot be established — an
 * unknown role is treated as if it could be privileged. These tests
 * pin the refusal paths by mocking the route's server-only deps;
 * the Supabase client itself is a stub holding the mocked MFA calls.
 */
import { NextRequest } from "next/server";
import { beforeEach, describe, expect, it, vi } from "vitest";

const mfaMocks = vi.hoisted(() => ({
  supabaseOrError: vi.fn(),
  readJson: vi.fn(),
}));
vi.mock("../lib/mfa-server", () => ({
  supabaseOrError: mfaMocks.supabaseOrError,
  readJson: mfaMocks.readJson,
}));

const authServerMocks = vi.hoisted(() => ({
  apiMe: vi.fn(),
}));
vi.mock("../lib/auth-server", async (importOriginal) => {
  const actual = await importOriginal<typeof import("../lib/auth-server")>();
  return { ...actual, apiMe: authServerMocks.apiMe };
});

const supabaseMocks = vi.hoisted(() => ({
  getServerAccessToken: vi.fn(),
}));
vi.mock("../lib/supabase-server", () => ({
  getServerAccessToken: supabaseMocks.getServerAccessToken,
}));

import { POST } from "../app/api/auth/mfa/unenroll/route";

function factor(id: string, status = "verified") {
  return { id, status, factor_type: "totp" };
}

function postRequest(factorId: string | undefined) {
  return new NextRequest("http://localhost:3000/api/auth/mfa/unenroll", {
    method: "POST",
    headers: { "content-type": "application/json" },
    body: JSON.stringify(factorId === undefined ? {} : { factor_id: factorId }),
  });
}

describe("POST /api/auth/mfa/unenroll last-factor guard", () => {
  const listFactors = vi.fn();
  const unenroll = vi.fn();

  beforeEach(() => {
    vi.clearAllMocks();
    listFactors.mockResolvedValue({
      data: { totp: [factor("f1")] },
      error: null,
    });
    unenroll.mockResolvedValue({ error: null });
    mfaMocks.supabaseOrError.mockResolvedValue({
      response: null,
      supabase: { auth: { mfa: { listFactors, unenroll } } },
    });
    mfaMocks.readJson.mockImplementation(async (request: Request) => {
      try {
        const body = (await request.json()) as Record<string, unknown>;
        return body !== null && typeof body === "object" ? body : null;
      } catch {
        return null;
      }
    });
    supabaseMocks.getServerAccessToken.mockResolvedValue("tok-1");
  });

  function meWithRoles(roles: string[]) {
    authServerMocks.apiMe.mockResolvedValue({
      status: 200,
      body: { memberships: roles.map((role) => ({ role })) },
    });
  }

  it("refuses an approver removing the last verified factor (403, unenroll not called)", async () => {
    meWithRoles(["approver"]);
    const res = await POST(postRequest("f1"));
    expect(res.status).toBe(403);
    const body = (await res.json()) as { error: { code: string } };
    expect(body.error.code).toBe("FORBIDDEN");
    expect(unenroll).not.toHaveBeenCalled();
  });

  it("refuses when the role lookup fails (502, unenroll not called)", async () => {
    authServerMocks.apiMe.mockResolvedValue({ status: 500, body: null });
    const res = await POST(postRequest("f1"));
    expect(res.status).toBe(502);
    const body = (await res.json()) as { error: { code: string; message: string } };
    expect(body.error.code).toBe("UNKNOWN");
    expect(body.error.message).toMatch(/Could not verify your role/);
    expect(unenroll).not.toHaveBeenCalled();
  });

  it("refuses when there is no session token for the role lookup (502)", async () => {
    supabaseMocks.getServerAccessToken.mockResolvedValue(null);
    const res = await POST(postRequest("f1"));
    expect(res.status).toBe(502);
    expect(authServerMocks.apiMe).not.toHaveBeenCalled();
    expect(unenroll).not.toHaveBeenCalled();
  });

  it("refuses when memberships are not an array (502)", async () => {
    authServerMocks.apiMe.mockResolvedValue({ status: 200, body: {} });
    const res = await POST(postRequest("f1"));
    expect(res.status).toBe(502);
    expect(unenroll).not.toHaveBeenCalled();
  });

  it("allows a clerk removing the last verified factor", async () => {
    meWithRoles(["ap_clerk"]);
    const res = await POST(postRequest("f1"));
    expect(res.status).toBe(200);
    expect(await res.json()).toEqual({ ok: true });
    expect(unenroll).toHaveBeenCalledWith({ factorId: "f1" });
  });

  it("does not consult roles when the factor is not the last one", async () => {
    listFactors.mockResolvedValue({
      data: { totp: [factor("f1"), factor("f2")] },
      error: null,
    });
    const res = await POST(postRequest("f1"));
    expect(res.status).toBe(200);
    expect(authServerMocks.apiMe).not.toHaveBeenCalled();
    expect(unenroll).toHaveBeenCalledWith({ factorId: "f1" });
  });

  it("refuses when the factor list cannot be read (502)", async () => {
    listFactors.mockResolvedValue({ data: null, error: { message: "boom" } });
    const res = await POST(postRequest("f1"));
    expect(res.status).toBe(502);
    expect(unenroll).not.toHaveBeenCalled();
  });

  it("requires factor_id", async () => {
    const res = await POST(postRequest(undefined));
    expect(res.status).toBe(400);
    expect(unenroll).not.toHaveBeenCalled();
  });
});
