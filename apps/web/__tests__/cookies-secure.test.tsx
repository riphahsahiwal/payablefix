/**
 * @vitest-environment jsdom
 * @vitest-environment-options { "url": "https://localhost/" }
 */
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

// The supabase-js package is mocked so importing lib/supabase never
// touches the network; only the cookie storage adapter is exercised.
vi.mock("@supabase/supabase-js", () => ({
  createClient: vi.fn(() => ({ auth: {} })),
}));

import { clearToken, setToken } from "../lib/api";
import { cookieStorage } from "../lib/supabase";

/** Intercepts document.cookie assignments so the test can see the
 * attributes (jsdom's document.cookie only returns name=value pairs). */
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

describe("auth cookies on HTTPS", () => {
  it("sets the Secure flag on ap_token", () => {
    setToken("tok-123");
    expect(recorded).toHaveLength(1);
    expect(recorded[0]).toContain("ap_token=tok-123");
    expect(recorded[0]).toContain("; Secure");
    expect(recorded[0]).toContain("SameSite=Lax");
    expect(document.cookie).toContain("ap_token=tok-123");
  });

  it("sets the Secure flag when clearing ap_token, so the browser actually removes the Secure cookie", () => {
    setToken("tok-123");
    clearToken();
    const deletion = recorded[recorded.length - 1];
    expect(deletion).toContain("Max-Age=0");
    expect(deletion).toContain("; Secure");
    expect(document.cookie).not.toContain("ap_token=tok-123");
  });

  it("sets the Secure flag on the Supabase session cookie", () => {
    cookieStorage.setItem("sb-ap-invoice-auth-token", '{"access_token":"x"}');
    expect(recorded).toHaveLength(1);
    expect(recorded[0]).toContain("; Secure");
    expect(recorded[0]).toContain("SameSite=Lax");
  });

  it("sets the Secure flag when removing the Supabase session cookie", () => {
    cookieStorage.setItem("sb-ap-invoice-auth-token", '{"access_token":"x"}');
    cookieStorage.removeItem("sb-ap-invoice-auth-token");
    const deletion = recorded[recorded.length - 1];
    expect(deletion).toContain("Max-Age=0");
    expect(deletion).toContain("; Secure");
  });
});
