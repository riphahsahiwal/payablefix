/**
 * AuthProvider (Phase 4a, FR-16 option (b) — SSR HttpOnly cookies).
 *
 * The browser never sees a token: login / logout / session restore
 * all go through the server routes in lib/api (POST /api/auth/login,
 * POST /api/auth/logout, GET /api/auth/session). This file pins the
 * provider's behaviour on those calls:
 *
 * - login({ user }) sets the user; login({ mfa_required }) sets
 *   mfaRequired and leaves the user unset (the /mfa/verify step).
 * - a login error propagates and changes nothing.
 * - on mount, getMe restores the user; a 403 MFA_REQUIRED from
 *   getMe sets mfaRequired (a live session at AAL1), a 401
 *   SESSION_ENDED sets sessionEnded (a session was presented and
 *   refused — expired / revoked), any other failure leaves the
 *   user unset with sessionEnded false.
 * - logout clears local state synchronously and calls the server.
 * - refresh() re-reads the session (used after MFA verify).
 */
import { act, render, waitFor } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";

import { ApiError } from "../lib/api";
import type { AuthContextValue } from "../lib/auth";
import type { Me } from "../lib/types";

const apiMocks = vi.hoisted(() => ({
  login: vi.fn(),
  getMe: vi.fn(),
  logout: vi.fn(),
}));
vi.mock("../lib/api", async (importOriginal) => {
  const actual = await importOriginal<typeof import("../lib/api")>();
  return { ...actual, ...apiMocks };
});

const CLERK: Me = {
  id: "user-clerk",
  email: "clerk@demo.test",
  memberships: [
    {
      tenant_id: "11111111-1111-4111-8111-111111111111",
      role: "ap_clerk",
      approval_limit: null,
    },
  ],
};

async function loadAuth() {
  vi.resetModules();
  return import("../lib/auth");
}

async function renderProvider() {
  const mod = await loadAuth();
  let captured: AuthContextValue | undefined;
  render(
    <mod.AuthProvider>
      <mod.AuthContext.Consumer>
        {(value) => {
          captured = value;
          return null;
        }}
      </mod.AuthContext.Consumer>
    </mod.AuthProvider>,
  );
  return {
    get auth() {
      if (!captured) throw new Error("AuthContext not captured");
      return captured;
    },
  };
}

afterEach(() => {
  vi.clearAllMocks();
});

describe("AuthProvider login", () => {
  it("login with a user sets the user and clears mfaRequired", async () => {
    apiMocks.getMe.mockRejectedValue(
      new ApiError(401, "UNAUTHENTICATED", "No session.", null),
    );
    apiMocks.login.mockResolvedValue({ user: CLERK });
    const provider = await renderProvider();
    await waitFor(() => expect(provider.auth.user).toBeUndefined());

    const result = await act(async () =>
      provider.auth.login("clerk@demo.test", "demo1234"),
    );

    expect(apiMocks.login).toHaveBeenCalledWith("clerk@demo.test", "demo1234");
    expect(result).toEqual({ user: CLERK });
    expect(provider.auth.user).toEqual(CLERK);
    expect(provider.auth.mfaRequired).toBe(false);
  });

  it("login with mfa_required sets mfaRequired and leaves the user unset", async () => {
    apiMocks.getMe.mockRejectedValue(
      new ApiError(401, "UNAUTHENTICATED", "No session.", null),
    );
    apiMocks.login.mockResolvedValue({ mfa_required: true, enrolled: true });
    const provider = await renderProvider();
    await waitFor(() => expect(provider.auth.user).toBeUndefined());

    const result = await act(async () =>
      provider.auth.login("approver@demo.test", "demo1234"),
    );

    expect(result).toEqual({ mfa_required: true, enrolled: true });
    expect(provider.auth.mfaRequired).toBe(true);
    expect(provider.auth.user).toBeUndefined();
  });

  it("login error propagates and changes nothing", async () => {
    apiMocks.getMe.mockRejectedValue(
      new ApiError(401, "UNAUTHENTICATED", "No session.", null),
    );
    apiMocks.login.mockRejectedValue(
      new ApiError(401, "INVALID_CREDENTIALS", "Invalid email or password.", null),
    );
    const provider = await renderProvider();
    await waitFor(() => expect(provider.auth.user).toBeUndefined());

    await expect(
      act(async () => provider.auth.login("clerk@demo.test", "wrong")),
    ).rejects.toThrow("Invalid email or password.");
    expect(provider.auth.user).toBeUndefined();
    expect(provider.auth.mfaRequired).toBe(false);
  });
});

describe("AuthProvider mount + logout + refresh", () => {
  it("mount restores the user from the session route", async () => {
    apiMocks.getMe.mockResolvedValue(CLERK);
    const provider = await renderProvider();

    await waitFor(() => expect(provider.auth.user).toEqual(CLERK));
    expect(apiMocks.getMe).toHaveBeenCalledTimes(1);
    expect(provider.auth.mfaRequired).toBe(false);
    expect(provider.auth.sessionEnded).toBe(false);
  });

  it("mount with SESSION_ENDED marks the session ended, not just signed-out", async () => {
    apiMocks.getMe.mockRejectedValue(
      new ApiError(401, "SESSION_ENDED", "Session ended. Sign in again.", null),
    );
    const provider = await renderProvider();

    await waitFor(() => expect(provider.auth.user).toBeUndefined());
    expect(provider.auth.mfaRequired).toBe(false);
    expect(provider.auth.sessionEnded).toBe(true);
  });

  it("mount with MFA_REQUIRED sets mfaRequired, not signed-out", async () => {
    apiMocks.getMe.mockRejectedValue(
      new ApiError(
        403,
        "MFA_REQUIRED",
        "Multi-factor authentication is required for this role.",
        null,
      ),
    );
    const provider = await renderProvider();

    await waitFor(() => expect(provider.auth.user).toBeUndefined());
    expect(provider.auth.mfaRequired).toBe(true);
  });

  it("mount with any other failure leaves the user unset", async () => {
    apiMocks.getMe.mockRejectedValue(
      new ApiError(401, "UNAUTHENTICATED", "No session.", null),
    );
    const provider = await renderProvider();

    await waitFor(() => expect(provider.auth.user).toBeUndefined());
    expect(provider.auth.mfaRequired).toBe(false);
    expect(provider.auth.sessionEnded).toBe(false);
  });

  it("logout clears local state synchronously and calls the server", async () => {
    apiMocks.getMe.mockResolvedValue(CLERK);
    const provider = await renderProvider();
    await waitFor(() => expect(provider.auth.user).toEqual(CLERK));

    act(() => {
      provider.auth.logout();
    });

    expect(provider.auth.user).toBeUndefined();
    expect(provider.auth.mfaRequired).toBe(false);
    expect(apiMocks.logout).toHaveBeenCalledTimes(1);
  });

  it("refresh re-reads the session (after MFA verify)", async () => {
    apiMocks.getMe.mockRejectedValueOnce(
      new ApiError(
        403,
        "MFA_REQUIRED",
        "Multi-factor authentication is required for this role.",
        null,
      ),
    );
    const provider = await renderProvider();
    await waitFor(() => expect(provider.auth.mfaRequired).toBe(true));

    apiMocks.getMe.mockResolvedValue(CLERK);
    await act(async () => {
      await provider.auth.refresh();
    });

    expect(provider.auth.user).toEqual(CLERK);
    expect(provider.auth.mfaRequired).toBe(false);
    expect(apiMocks.getMe).toHaveBeenCalledTimes(2);
  });
});
