import { act, render, waitFor } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";

import type { AuthContextValue } from "../lib/auth";
import type { Me } from "../lib/types";

const apiMocks = vi.hoisted(() => ({
  login: vi.fn(),
  getMe: vi.fn(),
  getToken: vi.fn(),
  setToken: vi.fn(),
  clearToken: vi.fn(),
}));
vi.mock("../lib/api", () => apiMocks);

const sbMocks = vi.hoisted(() => {
  const auth = {
    signInWithPassword: vi.fn(),
    signOut: vi.fn(),
    getSession: vi.fn(),
    onAuthStateChange: vi.fn(() => ({
      data: { subscription: { unsubscribe: vi.fn() } },
    })),
  };
  return { auth, createClient: vi.fn(() => ({ auth })) };
});
vi.mock("@supabase/supabase-js", () => sbMocks);

const URL = "https://xyzcompany.supabase.co";
const ANON = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.test";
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
  vi.unstubAllEnvs();
});

describe("AuthProvider login", () => {
  it("stub mode: uses the demo password login and stores its token", async () => {
    apiMocks.login.mockResolvedValue({ access_token: "stub-token" });
    apiMocks.getMe.mockResolvedValue(CLERK);
    const provider = await renderProvider();

    await act(async () => {
      await provider.auth.login("clerk@demo.test", "demo1234");
    });

    expect(apiMocks.login).toHaveBeenCalledWith("clerk@demo.test", "demo1234");
    expect(apiMocks.setToken).toHaveBeenCalledWith("stub-token");
    expect(sbMocks.createClient).not.toHaveBeenCalled();
    expect(provider.auth.user).toEqual(CLERK);
  });

  it("Supabase mode: signs in via supabase-js and mirrors the session token", async () => {
    vi.stubEnv("NEXT_PUBLIC_SUPABASE_URL", URL);
    vi.stubEnv("NEXT_PUBLIC_SUPABASE_ANON_KEY", ANON);
    sbMocks.auth.signInWithPassword.mockResolvedValue({
      data: { session: { access_token: "sb-access-123" } },
      error: null,
    });
    apiMocks.getMe.mockResolvedValue(CLERK);
    const provider = await renderProvider();

    await act(async () => {
      await provider.auth.login("pilot@example.com", "secret");
    });

    expect(sbMocks.auth.signInWithPassword).toHaveBeenCalledWith({
      email: "pilot@example.com",
      password: "secret",
    });
    expect(apiMocks.login).not.toHaveBeenCalled();
    expect(apiMocks.setToken).toHaveBeenCalledWith("sb-access-123");
    expect(provider.auth.user).toEqual(CLERK);
  });

  it("Supabase mode: surfaces the Supabase error and stores no token", async () => {
    vi.stubEnv("NEXT_PUBLIC_SUPABASE_URL", URL);
    vi.stubEnv("NEXT_PUBLIC_SUPABASE_ANON_KEY", ANON);
    sbMocks.auth.signInWithPassword.mockResolvedValue({
      data: { session: null },
      error: { message: "Invalid login credentials" },
    });
    const provider = await renderProvider();

    await expect(
      act(async () => {
        await provider.auth.login("pilot@example.com", "wrong");
      }),
    ).rejects.toThrow("Invalid login credentials");
    expect(apiMocks.setToken).not.toHaveBeenCalled();
    expect(apiMocks.getMe).not.toHaveBeenCalled();
  });
});

describe("AuthProvider mount + logout", () => {
  it("Supabase mode: restores a stored session into the API token", async () => {
    vi.stubEnv("NEXT_PUBLIC_SUPABASE_URL", URL);
    vi.stubEnv("NEXT_PUBLIC_SUPABASE_ANON_KEY", ANON);
    sbMocks.auth.getSession.mockResolvedValue({
      data: { session: { access_token: "sb-access-123" } },
    });
    apiMocks.getToken.mockReturnValue("sb-access-123");
    apiMocks.getMe.mockResolvedValue(CLERK);
    const provider = await renderProvider();

    await waitFor(() => {
      expect(apiMocks.setToken).toHaveBeenCalledWith("sb-access-123");
      expect(provider.auth.user).toEqual(CLERK);
    });
  });

  it("Supabase mode: logout clears local state and signs out of Supabase", async () => {
    vi.stubEnv("NEXT_PUBLIC_SUPABASE_URL", URL);
    vi.stubEnv("NEXT_PUBLIC_SUPABASE_ANON_KEY", ANON);
    apiMocks.getToken.mockReturnValue(null);
    sbMocks.auth.getSession.mockResolvedValue({ data: { session: null } });
    sbMocks.auth.signOut.mockResolvedValue({ error: null });
    const provider = await renderProvider();

    await waitFor(() => expect(provider.auth.user).toBeUndefined());
    act(() => {
      provider.auth.logout();
    });

    expect(apiMocks.clearToken).toHaveBeenCalled();
    expect(sbMocks.auth.signOut).toHaveBeenCalled();
    expect(provider.auth.user).toBeUndefined();
  });

  it("stub mode: logout clears the token and does not touch Supabase", async () => {
    apiMocks.getToken.mockReturnValue(null);
    const provider = await renderProvider();

    await waitFor(() => expect(provider.auth.user).toBeUndefined());
    act(() => {
      provider.auth.logout();
    });

    expect(apiMocks.clearToken).toHaveBeenCalled();
    expect(sbMocks.createClient).not.toHaveBeenCalled();
    expect(sbMocks.auth.signOut).not.toHaveBeenCalled();
  });
});
