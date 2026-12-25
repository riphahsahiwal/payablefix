import { NextRequest } from "next/server";
import { afterEach, expect, it, vi } from "vitest";
import { POST } from "../app/api/auth/login/route";

const { signInWithPassword } = vi.hoisted(() => ({ signInWithPassword: vi.fn() }));
vi.mock("../lib/supabase-server", () => ({
  createRouteHandlerClient: async () => ({ auth: { signInWithPassword } }),
}));
afterEach(() => {
  vi.unstubAllEnvs();
});

it.each([[503, 502], [0, 502], [429, 429], [400, 401]])(
  "distinguishes a provider response of %i from invalid credentials",
  async (providerStatus, expected) => {
    vi.stubEnv("NEXT_PUBLIC_SUPABASE_URL", "https://demo.invalid");
    vi.stubEnv("NEXT_PUBLIC_SUPABASE_ANON_KEY", "synthetic");
    signInWithPassword.mockResolvedValueOnce({
      data: { session: null },
      error: { status: providerStatus, message: "Internal upstream detail" },
    });
    const response = await POST(new NextRequest("http://localhost/api/auth/login", {
      method: "POST",
      body: JSON.stringify({ email: "member@demo.test", password: "synthetic" }),
    }));
    expect(response.status).toBe(expected);
    expect(response.headers.has("set-cookie")).toBe(false);
    if (expected !== 401) expect(await response.text()).not.toContain("Internal upstream detail");
  }
);
