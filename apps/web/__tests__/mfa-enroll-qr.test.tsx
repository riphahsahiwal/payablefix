/**
 * MFA enrolment QR code (Task 5) — render behaviour.
 *
 * The enrolment page shows a scannable QR code for the same otpauth
 * URI it already displays as text. The QR is generated locally in
 * the browser by qrcode.react — the secret/URI never leaves the
 * client. All values below are synthetic; no real secret is used.
 *
 * - QR renders (as an <svg role="img">) when the enrolment URI is
 *   present, next to the unchanged manual-secret fallback.
 * - No QR renders when the URI is absent; the manual fallback stays.
 * - No QR renders on the enrolment error state.
 */
import { screen, waitFor } from "@testing-library/react";
import { beforeEach, describe, expect, it, vi } from "vitest";

import { navMocks, renderPage } from "./helpers";
import MfaEnrollPage from "../app/mfa/enroll/page";

const SYNTHETIC_URI =
  "otpauth://totp/PayableFix:test%40example.test?secret=SYNTHETICSECRET&issuer=PayableFix&period=30";

const apiMocks = vi.hoisted(() => ({
  getMfaStatus: vi.fn(),
  enrollMfa: vi.fn(),
  challengeMfa: vi.fn(),
  verifyMfa: vi.fn(),
}));
vi.mock("../lib/api", async (importOriginal) => {
  const actual = await importOriginal<typeof import("../lib/api")>();
  return { ...actual, ...apiMocks };
});

function mockEnrolment(uri: string) {
  apiMocks.getMfaStatus.mockResolvedValue({
    aal: "aal1",
    next_aal: "aal2",
    factors: [],
  });
  apiMocks.enrollMfa.mockResolvedValue({
    id: "factor-synthetic",
    totp: { secret: "SYNTHETICSECRET", uri },
  });
  apiMocks.challengeMfa.mockResolvedValue({
    challenge_id: "challenge-synthetic",
  });
}

describe("MFA enrolment QR code", () => {
  beforeEach(() => {
    vi.clearAllMocks();
    navMocks.pathname = "/mfa/enroll";
    navMocks.params = {};
    navMocks.search = "";
  });

  it("renders a scannable QR code next to the manual secret fallback", async () => {
    mockEnrolment(SYNTHETIC_URI);
    renderPage(<MfaEnrollPage />);

    const qr = await screen.findByRole("img", {
      name: /scan with your authenticator app/i,
    });
    expect(qr.tagName).toBe("svg");
    expect(screen.getByText(/scan with your authenticator app/i)).toBeTruthy();

    // Manual fallback is unchanged: secret input + URI text still shown.
    const secret = screen.getByLabelText(
      /secret \(enter manually in your app\)/i,
    ) as HTMLInputElement;
    expect(secret.value).toBe("SYNTHETICSECRET");
    expect(screen.getByText(SYNTHETIC_URI)).toBeTruthy();
    expect(
      screen.getByRole("button", { name: /activate/i }),
    ).toBeTruthy();
  });

  it("renders no QR code when the enrolment URI is absent", async () => {
    mockEnrolment("");
    renderPage(<MfaEnrollPage />);

    await waitFor(() => {
      expect(
        screen.getByLabelText(/secret \(enter manually in your app\)/i),
      ).toBeTruthy();
    });
    expect(
      screen.queryByRole("img", { name: /scan with your authenticator app/i }),
    ).toBeNull();
  });

  it("renders no QR code on the enrolment error state", async () => {
    apiMocks.getMfaStatus.mockRejectedValue(new Error("enrolment failed"));
    renderPage(<MfaEnrollPage />);

    await waitFor(() => {
      expect(screen.getByRole("alert")).toBeTruthy();
    });
    expect(
      screen.queryByRole("img", { name: /scan with your authenticator app/i }),
    ).toBeNull();
  });
});
