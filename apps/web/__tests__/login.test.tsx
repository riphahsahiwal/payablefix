import { fireEvent, screen, waitFor } from "@testing-library/react";
import { beforeEach, describe, expect, it, vi } from "vitest";

import { installFetchMock, navMocks, renderPage } from "./helpers";
import LoginPage from "../app/login/page";

describe("Login page", () => {
  beforeEach(() => {
    vi.clearAllMocks();
    navMocks.pathname = "/login";
    navMocks.params = {};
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

  it("shows the API error and request id on failure", async () => {
    const { ApiError } = await import("../lib/api");
    const login = vi
      .fn()
      .mockRejectedValue(new ApiError(401, "UNAUTHENTICATED", "Invalid credentials", "req_9"));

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
});
