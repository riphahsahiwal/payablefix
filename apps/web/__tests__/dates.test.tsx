import { describe, expect, it } from "vitest";

import { formatDate, formatDateTime } from "../lib/dates";

describe("formatDateTime", () => {
  it("renders an ISO timestamp with an explicit timezone", () => {
    const text = formatDateTime("2026-11-16T18:12:27Z");
    // Zone renders as an abbreviation (PKT) or an explicit offset
    // (GMT+5) depending on the runtime's locale data — either is explicit.
    expect(text).toMatch(/Nov 16, 2026, \d{1,2}:\d{2} [AP]M (GMT[+-]\d+|[A-Z]{3,5})/);
  });

  it("returns an em dash for missing or invalid input", () => {
    expect(formatDateTime(null)).toBe("—");
    expect(formatDateTime(undefined)).toBe("—");
    expect(formatDateTime("not-a-date")).toBe("—");
  });
});

describe("formatDate", () => {
  it("renders a date-only value without a timezone shift", () => {
    expect(formatDate("2026-11-16")).toBe("Nov 16, 2026");
  });

  it("returns an em dash for missing or invalid input", () => {
    expect(formatDate(null)).toBe("—");
    expect(formatDate("")).toBe("—");
    expect(formatDate("2026-13-40")).toBe("—");
  });
});
