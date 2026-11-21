import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

// Same cookie spy as cookies-secure.test.tsx, but this file runs on
// the default (http://localhost) jsdom URL: on plain HTTP the Secure
// flag must NOT be set, or the browser would refuse the cookie and
// local development / E2E (stub mode) would break.
vi.mock("@supabase/supabase-js", () => ({
  createClient: vi.fn(() => ({ auth: {} })),
}));

import { clearToken, setToken } from "../lib/api";
import { cookieStorage } from "../lib/supabase";

let recorded: string[] = [];

function installCookieSpy(): void {
  recorded = [];
  const jar = new Map<string, string>();
  Object.defineProperty(document, "cookie", {
    configurable: true,
    get() {
      return [...jar.entries()].map(([k, v]) => `${k}=${v}`).join("; ");
    },
    set(value: string) {
      recorded.push(value);
      const [pair] = value.split(";");
      const eq = pair.indexOf("=");
      const name = pair.slice(0, eq).trim();
      const val = pair.slice(eq + 1);
      if (/Max-Age=0/.test(value)) jar.delete(name);
      else jar.set(name, val);
    },
  });
}

beforeEach(() => {
  installCookieSpy();
});

afterEach(() => {
  delete (document as unknown as Record<string, unknown>).cookie;
  recorded = [];
});

describe("auth cookies on HTTP", () => {
  it("does not set the Secure flag on ap_token (local dev must keep working)", () => {
    expect(window.location.protocol).toBe("http:");
    setToken("tok-123");
    expect(recorded).toHaveLength(1);
    expect(recorded[0]).toContain("ap_token=tok-123");
    expect(recorded[0]).not.toContain("Secure");
    expect(document.cookie).toContain("ap_token=tok-123");
  });

  it("does not set the Secure flag when clearing ap_token", () => {
    clearToken();
    expect(recorded[0]).toContain("Max-Age=0");
    expect(recorded[0]).not.toContain("Secure");
  });

  it("does not set the Secure flag on the Supabase session cookie", () => {
    cookieStorage.setItem("sb-ap-invoice-auth-token", '{"access_token":"x"}');
    expect(recorded[0]).not.toContain("Secure");
    cookieStorage.removeItem("sb-ap-invoice-auth-token");
    expect(recorded[1]).not.toContain("Secure");
  });
});
