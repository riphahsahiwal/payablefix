import { afterEach, describe, expect, it, vi } from "vitest";
import { useState } from "react";
import { act, fireEvent, render, screen } from "@testing-library/react";
import { installFetchMock } from "./helpers";
import * as api from "../lib/api";
import { OtpInput } from "../components/OtpInput";
import { ThemeProvider, useTheme } from "../lib/theme";

afterEach(() => {
  document.cookie = "ap_csrf=; Max-Age=0";
  vi.unstubAllGlobals();
  vi.restoreAllMocks();
  window.localStorage.clear();
  delete document.documentElement.dataset.theme;
});

describe("Session and MFA contract", () => {
  const calls: [string, () => Promise<unknown>][] = [
    ["login", () => api.login("ap@example.test", "test password")],
    ["session", api.getMe],
    ["reset-request", () => api.requestPasswordReset("ap@example.test")],
    [
      "reset-confirm",
      () => api.confirmPasswordReset("access", "refresh", "test password"),
    ],
    ["mfa/status", api.getMfaStatus],
    ["mfa/enroll", api.enrollMfa],
    ["mfa/challenge", () => api.challengeMfa("factor")],
    ["mfa/verify", () => api.verifyMfa("factor", "challenge", "012345")],
  ];
  it.each(calls)(
    "propagates failures on %s including malformed errors",
    async (path, call) => {
      const http = installFetchMock();
      const route = {
        match: (url: string) => url === "/api/auth/" + path,
        status: 403,
        response: {
          error: {
            code: "EXPIRED",
            message: "Please sign in",
            request_id: "r1",
          },
        } as unknown,
      };
      http.routes.push(route);
      await expect(call()).rejects.toMatchObject({
        status: 403,
        code: "EXPIRED",
        requestId: "r1",
      });
      route.response = { error: null };
      await expect(call()).rejects.toMatchObject({
        status: 403,
        code: "UNKNOWN",
      });
      expect(http.calls).toHaveLength(2);
    },
  );
  it("sends challenge IDs and codes only in request bodies", async () => {
    const http = installFetchMock();
    const data = {
      user: { id: "user" },
      challenge_id: "challenge",
      factors: [],
      id: "factor",
    };
    http.routes.push({ match: () => true, response: data });
    for (const [path, call] of calls) {
      const result = await call();
      const request = http.calls.at(-1)!;
      expect(request.url).toBe("/api/auth/" + path);
      if (path === "session") expect(result).toEqual(data.user);
      if (path.startsWith("mfa/")) expect(result).toEqual(data);
      if (path === "mfa/verify")
        expect(JSON.parse(String(request.init?.body))).toEqual({
          factor_id: "factor",
          challenge_id: "challenge",
          code: "012345",
        });
      if (path === "reset-confirm")
        expect(JSON.parse(String(request.init?.body))).toMatchObject({
          access_token: "access",
          refresh_token: "refresh",
        });
    }
  });
  it("sends anti-forgery headers on mutations and logout", async () => {
    document.cookie = "ap_csrf=token%2F1";
    const http = installFetchMock();
    await api.disputeInvoice("one");
    await api.voidInvoice("two");
    await api.rematchInvoice("three");
    await api.logout();
    expect(http.calls.map((c) => c.url.split("/").pop())).toEqual([
      "dispute",
      "void",
      "rematch",
      "logout",
    ]);
    for (const call of http.calls) {
      expect(call.init?.method).toBe("POST");
      expect(new Headers(call.init?.headers).get("X-CSRF-Token")).toBe(
        "token/1",
      );
    }
  });
  it("retains API status on plain-text errors and handles empty success", async () => {
    const mock = vi
      .fn()
      .mockResolvedValueOnce(
        new Response("gateway unavailable", { status: 502 }),
      )
      .mockResolvedValueOnce(new Response(null, { status: 204 }));
    vi.stubGlobal("fetch", mock);
    await expect(api.apiFetch("/invoices")).rejects.toMatchObject({
      status: 502,
      code: "UNKNOWN",
    });
    await expect(api.apiFetch("/invoices")).resolves.toBeNull();
  });
  it("preserves the last cent beyond Number precision, including carries", () => {
    expect(api.formatMoney("99999999999999999.995", "PKR")).toBe(
      "PKR 100,000,000,000,000,000.00",
    );
    expect(api.formatMoney("-199.995")).toBe("-200.00");
    expect(api.formatMoney("-0.0049")).toBe("0.00");
    expect(api.formatMoney(-0.001, "PKR")).toBe("PKR 0.00");
    expect(api.formatMoney("n/a")).toBe("n/a");
  });
  it("accepts leading zeroes, keyboard navigation and formatted pasted codes", () => {
    function Entry() {
      const [value, setValue] = useState("");
      return <OtpInput value={value} onChange={setValue} />;
    }
    render(<Entry />);
    const digits = screen.getAllByRole("textbox") as HTMLInputElement[];
    fireEvent.change(digits[0], { target: { value: "0" } });
    expect(document.activeElement).toBe(digits[1]);
    fireEvent.keyDown(digits[1], { key: "Backspace" });
    expect(document.activeElement).toBe(digits[0]);
    fireEvent.keyDown(digits[0], { key: "ArrowRight" });
    expect(document.activeElement).toBe(digits[1]);
    fireEvent.keyDown(digits[1], { key: "ArrowLeft" });
    fireEvent.paste(digits[0], {
      clipboardData: { getData: () => "012 345-67" },
    });
    expect(digits.map((d) => d.value).join("")).toBe("012345");
    expect(document.activeElement).toBe(digits[5]);
  });
});

describe("Theme preference", () => {
  it("follows the OS until the user chooses and persists an override", () => {
    const media = {
      matches: false,
      addEventListener: vi.fn(),
      removeEventListener: vi.fn(),
    };
    vi.stubGlobal("matchMedia", () => media);
    function Toggle() {
      const { mode, resolved, setMode } = useTheme();
      return (
        <button onClick={() => setMode("dark")}>
          {mode}/{resolved}
        </button>
      );
    }
    const tree = (
      <ThemeProvider>
        <Toggle />
      </ThemeProvider>
    );
    const first = render(tree);
    expect(screen.getByText("system/dark")).toBeDefined();
    media.matches = true;
    act(() => {
      media.addEventListener.mock.calls[0][1]();
    });
    fireEvent.click(screen.getByText("system/light"));
    expect(media.removeEventListener).toHaveBeenCalled();
    expect(window.localStorage.getItem("pf-theme")).toBe("dark");
    first.unmount();
    render(tree);
    expect(screen.getByText("dark/dark")).toBeDefined();
    expect(document.documentElement.dataset.theme).toBe("dark");
  });
});
