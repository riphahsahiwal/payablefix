import { afterEach, describe, expect, it, vi } from "vitest";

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

async function loadSupabase() {
  vi.resetModules();
  return import("../lib/supabase");
}

afterEach(() => {
  vi.clearAllMocks();
  vi.unstubAllEnvs();
  // Expire every cookie these tests may have set (assigning "" is a no-op).
  for (const key of ["ap_token", "sb-test", "sb-ap-invoice-auth-token"]) {
    document.cookie = `${key}=; Max-Age=0; path=/`;
  }
});

describe("isSupabaseAuthEnabled", () => {
  it("is false when neither variable is set (stub mode)", async () => {
    const mod = await loadSupabase();
    expect(mod.isSupabaseAuthEnabled()).toBe(false);
    expect(mod.getSupabaseClient()).toBeNull();
  });

  it("is false when only one variable is set", async () => {
    vi.stubEnv("NEXT_PUBLIC_SUPABASE_URL", URL);
    const mod = await loadSupabase();
    expect(mod.isSupabaseAuthEnabled()).toBe(false);
  });

  it("is true when both variables are set", async () => {
    vi.stubEnv("NEXT_PUBLIC_SUPABASE_URL", URL);
    vi.stubEnv("NEXT_PUBLIC_SUPABASE_ANON_KEY", ANON);
    const mod = await loadSupabase();
    expect(mod.isSupabaseAuthEnabled()).toBe(true);
  });
});

describe("getSupabaseClient", () => {
  it("creates the client with cookie storage, no localStorage", async () => {
    vi.stubEnv("NEXT_PUBLIC_SUPABASE_URL", URL);
    vi.stubEnv("NEXT_PUBLIC_SUPABASE_ANON_KEY", ANON);
    const mod = await loadSupabase();
    const client = mod.getSupabaseClient();
    expect(client).not.toBeNull();
    expect(sbMocks.createClient).toHaveBeenCalledWith(
      URL,
      ANON,
      expect.objectContaining({
        auth: expect.objectContaining({
          storage: mod.cookieStorage,
          autoRefreshToken: true,
          persistSession: true,
          detectSessionInUrl: false,
        }),
      }),
    );
    // Same instance on the second call (singleton).
    expect(mod.getSupabaseClient()).toBe(client);
  });
});

describe("cookieStorage", () => {
  it("round-trips a value through document.cookie", async () => {
    const mod = await loadSupabase();
    mod.cookieStorage.setItem("sb-test", "hello world");
    expect(mod.cookieStorage.getItem("sb-test")).toBe("hello world");
    mod.cookieStorage.removeItem("sb-test");
    expect(mod.cookieStorage.getItem("sb-test")).toBeNull();
  });

  it("returns null for a missing key", async () => {
    const mod = await loadSupabase();
    expect(mod.cookieStorage.getItem("sb-nope")).toBeNull();
  });
});

describe("mirrorSessionToApiToken", () => {
  it("writes the session access token into the ap_token cookie", async () => {
    const mod = await loadSupabase();
    mod.mirrorSessionToApiToken({
      access_token: "sb-access-123",
    } as never);
    expect(document.cookie).toContain("ap_token=sb-access-123");
  });

  it("clears the ap_token cookie when the session is null", async () => {
    const mod = await loadSupabase();
    mod.mirrorSessionToApiToken({ access_token: "sb-access-123" } as never);
    mod.mirrorSessionToApiToken(null);
    expect(document.cookie).not.toContain("ap_token=sb-access-123");
  });
});

describe("startTokenSync", () => {
  it("is a no-op in stub mode", async () => {
    const mod = await loadSupabase();
    const stop = mod.startTokenSync();
    expect(() => stop()).not.toThrow();
    expect(sbMocks.auth.onAuthStateChange).not.toHaveBeenCalled();
  });
});
