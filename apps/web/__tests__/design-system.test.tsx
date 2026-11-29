import { readFileSync } from "node:fs";
import path from "node:path";
import { fireEvent, render, screen, within } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";
import { useState } from "react";

import { DecisionConfirm } from "../components/DecisionConfirm";
import { MetricCard } from "../components/MetricCard";
import { PageHeader } from "../components/PageHeader";
import { SeverityBadge } from "../components/SeverityBadge";
import { REASON_LABELS, reasonLabel } from "../lib/reasons";

describe("PageHeader", () => {
  it("renders the title, subtitle and actions", () => {
    render(
      <PageHeader
        title="Invoices"
        subtitle="Review and upload supplier invoices."
        actions={<button type="button">Upload</button>}
      />,
    );
    expect(screen.getByRole("heading", { level: 1, name: "Invoices" })).toBeTruthy();
    expect(screen.getByText("Review and upload supplier invoices.")).toBeTruthy();
    expect(screen.getByRole("button", { name: "Upload" })).toBeTruthy();
  });

  it("renders without subtitle or actions", () => {
    render(<PageHeader title="Dashboard" />);
    expect(screen.getByRole("heading", { level: 1, name: "Dashboard" })).toBeTruthy();
  });
});

describe("MetricCard", () => {
  it("renders label, value and sub-line", () => {
    render(<MetricCard label="Open exceptions" value={10} sub="Exception rate: 40.9%" />);
    expect(screen.getByLabelText("Open exceptions")).toBeTruthy();
    expect(screen.getByText("10")).toBeTruthy();
    expect(screen.getByText("Exception rate: 40.9%")).toBeTruthy();
  });

  it("applies the accent tone to the value", () => {
    const { container } = render(<MetricCard label="Flagged overcharge" value="PKR 0.00" tone="accent" />);
    expect(container.querySelector(".metric-accent")).toBeTruthy();
  });
});

describe("SeverityBadge", () => {
  it.each([
    ["high", "High"],
    ["medium", "Medium"],
    ["low", "Low"],
  ])("renders %s as %s", (severity, label) => {
    render(<SeverityBadge severity={severity} />);
    expect(screen.getByText(label)).toBeTruthy();
  });

  it("falls back to the raw severity for unknown values", () => {
    render(<SeverityBadge severity="critical" />);
    expect(screen.getByText("critical")).toBeTruthy();
  });
});

describe("DecisionConfirm", () => {
  it("restates the decision, amount, limit and reason before confirming", () => {
    const onConfirm = vi.fn();
    const onCancel = vi.fn();
    render(
      <DecisionConfirm
        decision="approve"
        invoiceText="INV-2026-209"
        amountText="PKR 638,641.72"
        limitText="PKR 500,000.00"
        reason="Credit note agreed with vendor."
        pending={false}
        onConfirm={onConfirm}
        onCancel={onCancel}
      />,
    );
    expect(screen.getByRole("heading", { name: /Confirm approval/i })).toBeDefined();
    expect(screen.getByText("INV-2026-209")).toBeDefined();
    expect(screen.getByText("PKR 638,641.72")).toBeDefined();
    expect(screen.getByText("PKR 500,000.00")).toBeDefined();
    expect(screen.getByText("Credit note agreed with vendor.")).toBeDefined();
    fireEvent.click(screen.getByRole("button", { name: /Confirm approval/i }));
    expect(onConfirm).toHaveBeenCalledTimes(1);
    fireEvent.click(screen.getByRole("button", { name: /Back/i }));
    expect(onCancel).toHaveBeenCalledTimes(1);
  });

  it("labels a rejection as a rejection", () => {
    render(
      <DecisionConfirm
        decision="reject"
        invoiceText="INV-2026-202"
        amountText="PKR 12,000.00"
        varianceText="PKR -1,000.00"
        limitText="None"
        reason="Total does not add up."
        pending={false}
        onConfirm={vi.fn()}
        onCancel={vi.fn()}
      />,
    );
    expect(screen.getByRole("heading", { name: /Confirm rejection/i })).toBeDefined();
    expect(screen.getByRole("button", { name: /Confirm rejection/i })).toBeDefined();
  });

  it("takes focus when it opens and returns it when it closes", () => {
    const onCancel = vi.fn();
    function Wrapper() {
      const [open, setOpen] = useState(false);
      return (
        <div>
          <button type="button" onClick={() => setOpen(true)}>
            Review decision
          </button>
          {open ? (
            <DecisionConfirm
              decision="approve"
              invoiceText="INV-2026-209"
              amountText="PKR 638,641.72"
              limitText="PKR 500,000.00"
              reason="Credit note agreed with vendor."
              pending={false}
              onConfirm={vi.fn()}
              onCancel={() => {
                onCancel();
                setOpen(false);
              }}
            />
          ) : null}
        </div>
      );
    }
    // Earlier tests in this file render DecisionConfirm directly
    // without unmounting, so scope every query to this render's
    // container rather than the shared document.
    const { container } = render(<Wrapper />);
    const scope = within(container);
    const reviewButton = scope.getByRole("button", { name: /Review decision/i });
    reviewButton.focus();
    fireEvent.click(reviewButton);
    const heading = scope.getByRole("heading", { name: /Confirm approval/i });
    expect(document.activeElement).toBe(heading);
    fireEvent.click(scope.getByRole("button", { name: /Back/i }));
    expect(onCancel).toHaveBeenCalledTimes(1);
    expect(document.activeElement).toBe(reviewButton);
  });
});

describe("badge contrast tokens (T3-F1)", () => {
  // WCAG 2.2 relative luminance + contrast ratio, implemented here
  // from the spec. The test reads the token values out of
  // app/globals.css and computes the ratios — never a hardcoded
  // pass value — so a future token change that re-breaks contrast
  // fails loudly instead of waiting for the next E2E run.
  function channelLuminance(c: number): number {
    const s = c / 255;
    return s <= 0.03928 ? s / 12.92 : ((s + 0.055) / 1.055) ** 2.4;
  }
  function luminance(hex: string): number {
    const r = parseInt(hex.slice(1, 3), 16);
    const g = parseInt(hex.slice(3, 5), 16);
    const b = parseInt(hex.slice(5, 7), 16);
    return (
      0.2126 * channelLuminance(r) +
      0.7152 * channelLuminance(g) +
      0.0722 * channelLuminance(b)
    );
  }
  function contrastRatio(fg: string, bg: string): number {
    const [hi, lo] = [luminance(fg), luminance(bg)].sort((a, b) => b - a);
    return (hi + 0.05) / (lo + 0.05);
  }
  function mixOver(fg: string, bg: string, amount: number): string {
    // color-mix(in srgb, fg amount%, bg) — srgb-space blend.
    const ch = (hex: string, i: number) => parseInt(hex.slice(i, i + 2), 16);
    const out = [1, 3, 5].map((i) =>
      Math.round(amount * ch(fg, i) + (1 - amount) * ch(bg, i)),
    );
    return `#${out.map((v) => v.toString(16).padStart(2, "0")).join("")}`;
  }
  type Theme = "dark" | "light";
  function themeTokens(css: string, theme: Theme): Record<string, string> {
    // Collect every top-level rule in file order; a definition
    // applies to a theme only if its selector list mentions that
    // theme, and later rules override earlier ones at equal
    // specificity — the same resolution the browser performs.
    // Comments are stripped first: they may quote token
    // definitions as prose (e.g. "no `--info: var(--info)` here")
    // that must never be parsed as real declarations.
    const clean = css.replace(/\/\*[\s\S]*?\*\//g, "");
    const tokens: Record<string, string> = {};
    const ruleRe = /([^{]+)\{([\s\S]*?)\n\}/g;
    let m: RegExpExecArray | null;
    while ((m = ruleRe.exec(clean)) !== null) {
      const selectors = m[1];
      const applies =
        theme === "dark"
          ? selectors.includes(":root")
          : selectors.includes('[data-theme="light"]');
      if (!applies) continue;
      for (const dm of m[2].matchAll(/--([\w-]+):\s*([^;]+);/g)) {
        tokens[dm[1]] = dm[2].trim();
      }
    }
    return tokens;
  }
  function resolveToken(tokens: Record<string, string>, name: string, seen = new Set<string>()): string {
    if (seen.has(name)) {
      throw new Error(`token --${name} is cyclic (self-referential alias)`);
    }
    seen.add(name);
    const raw = tokens[name];
    if (raw === undefined) throw new Error(`token --${name} not defined`);
    const varMatch = raw.match(/^var\(--([\w-]+)\)$/);
    if (varMatch) return resolveToken(tokens, varMatch[1], seen);
    if (!/^#[0-9a-fA-F]{6}$/.test(raw)) {
      throw new Error(`token --${name} is not a hex color: ${raw}`);
    }
    return raw.toLowerCase();
  }

  const css = readFileSync(path.join(__dirname, "../app/globals.css"), "utf8");

  it.each([
    ["ok", "success-text"],
    ["warn", "warning-text"],
    ["bad", "danger-text"],
    ["info", "info-text"],
  ] as const)(
    "badge %s label meets 4.5:1 on its 14%% tint in both themes and on both card surfaces",
    (base, text) => {
      for (const theme of ["dark", "light"] as const) {
        const tokens = themeTokens(css, theme);
        const textColor = resolveToken(tokens, text);
        const baseColor = resolveToken(tokens, base);
        for (const surface of ["card", "card-h"]) {
          const surfaceColor = resolveToken(tokens, surface);
          const tint = mixOver(baseColor, surfaceColor, 0.14);
          const ratio = contrastRatio(textColor, tint);
          expect(ratio).toBeGreaterThanOrEqual(4.5);
        }
      }
    },
  );

  it("light badge text tokens are darker than the base state colors (guards aliasing back)", () => {
    const tokens = themeTokens(css, "light");
    for (const [base, text] of [
      ["ok", "success-text"],
      ["warn", "warning-text"],
      ["bad", "danger-text"],
      ["info", "info-text"],
    ] as const) {
      expect(luminance(resolveToken(tokens, text))).toBeLessThan(
        luminance(resolveToken(tokens, base)),
      );
    }
  });

  it("accent metric value meets 4.5:1 on the plain card in both themes", () => {
    // T3-F1 follow-up: .metric-accent .metric-value is 36px text on
    // the bare card (no tint), so it needs 3:1 as large text — this
    // asserts the stricter 4.5:1. The pale --accent (#f5b8d0) was
    // 1.66:1 in light mode; --accent-text is the deep pink there.
    for (const theme of ["dark", "light"] as const) {
      const tokens = themeTokens(css, theme);
      const textColor = resolveToken(tokens, "accent-text");
      for (const surface of ["card", "card-h"]) {
        const surfaceColor = resolveToken(tokens, surface);
        expect(contrastRatio(textColor, surfaceColor)).toBeGreaterThanOrEqual(4.5);
      }
    }
  });
});

describe("reasonLabel", () => {
  it("maps every engine reason code to a readable label", () => {
    expect(Object.keys(REASON_LABELS)).toHaveLength(13);
    expect(reasonLabel("PRICE_ABOVE_PO")).toBe("Price above PO");
    expect(reasonLabel("PRICE_ABOVE_CONTRACT")).toBe("Price above contract");
    expect(reasonLabel("QTY_EXCEEDS_GRN")).toBe("Quantity exceeds GRN");
    expect(reasonLabel("DUPLICATE_INVOICE")).toBe("Duplicate invoice");
    expect(reasonLabel("LOW_CONFIDENCE_FIELD")).toBe("Low-confidence field");
    expect(reasonLabel("TAX_MISMATCH")).toBe("Tax mismatch");
    expect(reasonLabel("TOTAL_MISMATCH")).toBe("Total mismatch");
    expect(reasonLabel("CURRENCY_MISMATCH")).toBe("Currency mismatch");
    expect(reasonLabel("VENDOR_UNKNOWN")).toBe("Vendor unknown");
    expect(reasonLabel("PO_NOT_FOUND")).toBe("PO not found");
    expect(reasonLabel("PO_CLOSED")).toBe("PO closed");
    expect(reasonLabel("VENDOR_MISMATCH")).toBe("Vendor mismatch");
    expect(reasonLabel("CREDIT_NOTE_REVIEW")).toBe("Credit note review");
  });

  it("title-cases unknown codes instead of showing raw SCREAMING_SNAKE", () => {
    expect(reasonLabel("SOME_NEW_CODE")).toBe("Some New Code");
  });
});
