/**
 * MFA enrolment QR code (Task 5) — value binding.
 *
 * Proves the QR component receives EXACTLY the otpauth URI the
 * enrolment endpoint returned (the same URI the page displays as
 * text), by stubbing qrcode.react and capturing the `value` prop.
 * The rendered SVG itself carries no readable copy of the URI, so
 * the prop is the load-bearing assertion. All values are synthetic.
 */
import { screen, waitFor } from "@testing-library/react";
import { beforeEach, describe, expect, it, vi } from "vitest";

import { navMocks, renderPage } from "./helpers";
import MfaEnrollPage from "../app/mfa/enroll/page";

const SYNTHETIC_URI =
  "otpauth://totp/PayableFix:test%40example.test?secret=SYNTHETICSECRET&issuer=PayableFix&period=30";

const qrProps = vi.hoisted(() => ({ value: "" as string | string[] }));
vi.mock("qrcode.react", () => ({
  QRCodeSVG: (props: { value: string | string[] }) => {
    qrProps.value = props.value;
    return (
      <svg data-testid="qr-stub" role="img" aria-label="QR code stub" />
    );
  },
}));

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

describe("MFA enrolment QR code value", () => {
  beforeEach(() => {
    vi.clearAllMocks();
    qrProps.value = "";
    navMocks.pathname = "/mfa/enroll";
    navMocks.params = {};
    navMocks.search = "";
    apiMocks.getMfaStatus.mockResolvedValue({
      aal: "aal1",
      next_aal: "aal2",
      factors: [],
    });
    apiMocks.enrollMfa.mockResolvedValue({
      id: "factor-synthetic",
      totp: { secret: "SYNTHETICSECRET", uri: SYNTHETIC_URI },
    });
    apiMocks.challengeMfa.mockResolvedValue({
      challenge_id: "challenge-synthetic",
    });
  });

  it("encodes exactly the otpauth URI returned by enrolment", async () => {
    renderPage(<MfaEnrollPage />);

    await waitFor(() => {
      expect(screen.getByTestId("qr-stub")).toBeTruthy();
    });
    expect(qrProps.value).toBe(SYNTHETIC_URI);
    // And it is the same URI the page shows as text.
    expect(screen.getByText(SYNTHETIC_URI)).toBeTruthy();
  });
});
