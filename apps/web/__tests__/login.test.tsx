import { fireEvent, screen, waitFor } from "@testing-library/react";
import { beforeEach, describe, expect, it, vi } from "vitest";

import { installFetchMock, navMocks, renderPage } from "./helpers";
import LoginPage from "../app/login/page";

describe("Login page", () => {
  beforeEach(() => {
    vi.clearAllMocks();
    navMocks.pathname = "/login";
    navMocks.params = {};
    navMocks.search = "";
    installFetchMock();
  });

  it("signs in and navigates home on success", async () => {
    const login = vi.fn().mockResolvedValue(undefined);
    renderPage(<LoginPage />, { user: undefined, login });

    fireEvent.change(screen.getByLabelText("Email"), {
      target: { value: "clerk@demo.test" },
    });
    fireEvent.change(screen.getByLabelText("Password"), {
      target: { value: "demo1234" },
    });
    fireEvent.click(screen.getByRole("button", { name: /Sign in/i }));

    await waitFor(() => {
      expect(login).toHaveBeenCalledWith("clerk@demo.test", "demo1234");
      expect(navMocks.push).toHaveBeenCalledWith("/");
    });
  });

  it("shows and hides the password", () => {
    renderPage(<LoginPage />, { user: undefined, login: vi.fn() });

    const password = screen.getByLabelText("Password") as HTMLInputElement;
    expect(password.type).toBe("password");
    fireEvent.click(screen.getByRole("button", { name: /Show password/i }));
    expect(password.type).toBe("text");
    fireEvent.click(screen.getByRole("button", { name: /Hide password/i }));
    expect(password.type).toBe("password");
  });

  it("focuses the first invalid field without spending a login attempt", async () => {
    const login = vi.fn().mockResolvedValue(undefined);
    renderPage(<LoginPage />, { user: undefined, login });
    const email = screen.getByLabelText("Email");
    const password = screen.getByLabelText("Password");
    const submit = screen.getByRole("button", { name: "Sign in" });
    fireEvent.change(email, { target: { value: "missing-domain" } });
    fireEvent.click(submit);
    expect(document.activeElement).toBe(email);
    expect(email.getAttribute("aria-describedby")).toBe("login-error");
    fireEvent.change(email, { target: { value: "member@demo.test" } });
    fireEvent.click(submit);
    expect(document.activeElement).toBe(password);
    expect(password.getAttribute("aria-invalid")).toBe("true");
    expect(screen.getByRole("alert").textContent).toMatch(
      /enter your password/i,
    );
    expect(login).not.toHaveBeenCalled();
  });

  it("ignores another form submission while waiting for authentication", () => {
    const login = vi.fn().mockReturnValue(new Promise(() => {}));
    renderPage(<LoginPage />, { user: undefined, login });
    fireEvent.change(screen.getByLabelText("Email"), {
      target: { value: "member@demo.test" },
    });
    fireEvent.change(screen.getByLabelText("Password"), {
      target: { value: "  abc  " },
    });
    const form = screen.getByRole("form", { name: "Sign in" });
    fireEvent.submit(form);
    fireEvent.submit(form);
    expect(login).toHaveBeenCalledTimes(1);
    expect(login).toHaveBeenCalledWith("member@demo.test", "  abc  ");
  });

  it("shows the API error and request id on failure", async () => {
    const { ApiError } = await import("../lib/api");
    const login = vi
      .fn()
      .mockRejectedValue(
        new ApiError(401, "UNAUTHENTICATED", "Invalid credentials", "req_9"),
      );

    renderPage(<LoginPage />, { user: undefined, login });

    fireEvent.change(screen.getByLabelText("Email"), {
      target: { value: "clerk@demo.test" },
    });
    fireEvent.change(screen.getByLabelText("Password"), {
      target: { value: "wrong" },
    });
    fireEvent.click(screen.getByRole("button", { name: /Sign in/i }));

    await waitFor(() => {
      expect(screen.getByText(/Invalid credentials/)).toBeDefined();
      expect(screen.getByText(/req_9/)).toBeDefined();
    });
  });

  it("says the session ended when redirected with ?session=ended", () => {
    navMocks.search = "session=ended";
    renderPage(<LoginPage />, { user: undefined, login: vi.fn() });

    expect(
      screen.getByText(/Your session ended\. Sign in again/),
    ).toBeDefined();
  });

  it("shows no session notice on a plain visit", () => {
    renderPage(<LoginPage />, { user: undefined, login: vi.fn() });

    expect(screen.queryByText(/Your session ended/)).toBeNull();
  });
});
