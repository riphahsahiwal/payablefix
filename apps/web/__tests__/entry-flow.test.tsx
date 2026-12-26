import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";
import { NextRequest } from "next/server";
import { renderPage } from "./helpers";
import { ApiError } from "../lib/api";
import LoginPage from "../app/login/page";
import RegisterPage from "../app/register/page";
import RedeemPage from "../app/evaluation/redeem/page";
import ForgotPasswordPage from "../app/forgot-password/page";
import { POST as requestReset } from "../app/api/auth/reset-request/route";

afterEach(() => {
  vi.unstubAllGlobals();
  vi.unstubAllEnvs();
});

const change = (label: string, value: string) =>
  fireEvent.change(screen.getByLabelText(label), { target: { value } });
const submit = (name: string) =>
  fireEvent.click(screen.getByRole("button", { name }));

describe("Evaluation entry", () => {
  it.each([RegisterPage, RedeemPage])(
    "offers readable terms and privacy before redemption",
    (Page) => {
      render(<Page />);
      expect(screen.getByLabelText("Invite code")).toBeDefined();
      expect(screen.queryByRole("checkbox")).toBeNull();
      for (const [name, content] of [
        ["Evaluation terms", /synthetic/i],
        ["Privacy notice", /feedback/i],
      ] as const) {
        const link = screen.getByRole("link", { name });
        const target = document.querySelector(link.getAttribute("href")!);
        expect(target?.textContent).toMatch(content);
      }
      expect(
        screen.getByText(
          /30 days after expiry, then becomes eligible for administrator cleanup/i,
        ),
      ).toBeDefined();
    },
  );

  it("focuses the first problem and rechecks both password fields during corrections", () => {
    render(<RedeemPage />);
    submit("Redeem invite");
    expect(document.activeElement).toBe(screen.getByLabelText("Invite code"));
    change("Invite code", "synthetic");
    change("Work email", "member@demo.test");
    change("Password", "Synthetic-Code9!");
    expect(screen.getByText("Strong")).toBeDefined();
    expect(screen.queryByText(/Use at least 12/)).toBeNull();
    change("Confirm password", "Synthetic-Code9!");
    expect(screen.queryByRole("alert")).toBeNull();
    change("Password", "Synthetic-Code2!");
    expect(screen.getByRole("alert").textContent).toMatch(/do not match/);
    submit("Redeem invite");
    expect(document.activeElement).toBe(
      screen.getByLabelText("Confirm password"),
    );
    change("Confirm password", "Synthetic-Code2!");
    expect(screen.queryByRole("alert")).toBeNull();
  });

  it("keeps an unavailable service separate from invitation errors", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn().mockResolvedValue(new Response("offline", { status: 503 })),
    );
    render(<RedeemPage />);
    change("Invite code", "synthetic");
    change("Work email", "member@demo.test");
    change("Password", "Synthetic-Code9!");
    change("Confirm password", "Synthetic-Code9!");
    submit("Redeem invite");
    expect((await screen.findByRole("alert")).textContent).toMatch(
      /try again/i,
    );
    expect(document.querySelector("[aria-invalid=true]")).toBeNull();
    expect(
      (screen.getByLabelText("Invite code") as HTMLInputElement).value,
    ).toBe("synthetic");
  });
});

describe("Service failures and recovery", () => {
  it.each([502, 429, 0])(
    "keeps login fields valid when the service fails (%i)",
    async (status) => {
      const failure = status
        ? new ApiError(status, "UNKNOWN", "Provider failure", "req_4")
        : new TypeError("fetch failed");
      const login = vi
        .fn()
        .mockRejectedValueOnce(failure)
        .mockResolvedValue(undefined);
      renderPage(<LoginPage />, { user: undefined, login });
      change("Email", "member@demo.test");
      change("Password", "synthetic");
      submit("Sign in");
      expect((await screen.findByRole("alert")).textContent).toMatch(
        /try again/i,
      );
      expect(document.querySelector("[aria-invalid=true]")).toBeNull();
        if (status === 429)
          expect(screen.getByRole("alert").textContent).toMatch(/wait a minute/i);
      if (status)
        expect(screen.getByRole("alert").textContent).toContain("req_4");
      submit("Sign in");
      await waitFor(() => expect(screen.queryByRole("alert")).toBeNull());
      expect(login).toHaveBeenCalledTimes(2);
    },
  );

  it("clears the login warning as the field is corrected", () => {
    renderPage(<LoginPage />, { user: undefined, login: vi.fn() });
    submit("Sign in");
    change("Email", "member@demo.test");
    expect(screen.queryByRole("alert")).toBeNull();
  });

  it("does not send a reset for malformed input and focuses email", async () => {
    const fetcher = vi.fn().mockResolvedValue(new Response("{}"));
    vi.stubGlobal("fetch", fetcher);
    render(<ForgotPasswordPage />);
    for (const address of [
      "",
      "bad",
      "a@b",
      "a@.test",
      "a..b@demo.test",
      "a@foo..test",
    ]) {
      change("Email", address);
      submit("Send reset link");
      expect(document.activeElement).toBe(screen.getByLabelText("Email"));
      expect(screen.getByRole("alert")).toBeDefined();
    }
    expect(fetcher).not.toHaveBeenCalled();
    change("Email", "member+pilot@demo.test");
    expect(screen.queryByRole("alert")).toBeNull();
    submit("Send reset link");
    expect((await screen.findByRole("status")).textContent).toMatch(
      /if an account exists/i,
    );
  });

  it("rejects malformed reset addresses even without browser validation", async () => {
    vi.stubEnv("NEXT_PUBLIC_SUPABASE_URL", "");
    const request = new NextRequest("http://localhost/api/auth/reset-request", {
      method: "POST",
      body: JSON.stringify({ email: "invalid" }),
    });
    const res = await requestReset(request);
    expect(res.status).toBe(400);
    expect((await res.json()).error.code).toBe("VALIDATION_ERROR");
  });
});
