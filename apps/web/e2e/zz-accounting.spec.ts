import AxeBuilder from "@axe-core/playwright";
import { expect, test } from "@playwright/test";
import path from "node:path";

if (process.env.NEXT_PUBLIC_RESEARCH_ENABLED === "true") {
  test.use({ storageState: path.resolve(__dirname, ".auth", "admin.json") });
  test("synthetic accounting holds remain advisory across all reports", async ({
    page,
  }) => {
    await page.setViewportSize({ width: 320, height: 800 });
    await page.goto("/research");
    const press = async (name: string) =>
      page.getByRole("button", { name, exact: true }).press("Enter");
    await press("Accounting review");
    const grid = page.getByRole("table");
    await expect(grid).toContainText("3750.00", { timeout: 20000 });
    for (const [tab, text] of [
      ["Reconciliation", "Cash difference"],
      ["Billing", "Draft review"],
      ["Receivables", "15000.00"],
      ["Cash allocation", "Ambiguous"],
      ["Settlements", "500.00"],
      ["Journals", "Balanced"],
      ["Account balances", "Balance agrees"],
      ["Account suggestions", "Service income"],
      ["Scan review", "Inspect original"],
      ["Credit exposure", "Largest share %"],
      ["Customer aging", "24000.00"],
      ["Review signals", "Repeated amount and due date"],
      ["Language and FX", "۱۲٬۳۴۵٫۶۷"],
    ]) {
      await press(tab);
      await expect(grid).toContainText(text);
      expect(
        await page.evaluate(
          () => document.documentElement.scrollWidth <= innerWidth,
        ),
      ).toBeTruthy();
    }
    const search = page.getByLabel("Find a row");
    await search.fill("١٢٣٤٥٫٦٧");
    await expect(grid).toContainText("۱۲٬۳۴۵٫۶۷");
    await expect(grid).not.toContainText("Freight");
    await search.fill("not-a-real-reference");
    await expect(page.getByText("No rows match these filters.")).toBeVisible();
    await press("Clear filters");
    await expect(search).toHaveValue("");
    await expect(search).toBeFocused();
    await expect(grid).toContainText("۱۲٬۳۴۵٫۶۷");
    for (const width of [375, 768, 1280]) {
      await page.setViewportSize({ width, height: 800 });
      await press("Customer aging");
      await expect(grid).toContainText("24000.00");
      expect(
        await page.evaluate(
          () => document.documentElement.scrollWidth <= innerWidth,
        ),
      ).toBeTruthy();
    }
    await page.setViewportSize({ width: 320, height: 800 });
    await press("Language and FX");
    for (const [label, extension] of [
      ["Download Excel", "xlsx"],
      ["Download PDF", "pdf"],
    ]) {
      const downloaded = page.waitForEvent("download", { timeout: 15000 });
      await press(label);
      const file = await downloaded;
      expect(file.suggestedFilename()).toBe(
        "PayableFix-synthetic-language-2026-12-21." + extension,
      );
      expect(await file.failure()).toBeNull();
    }
    await page.getByLabel("Holds only").check();
    await expect(grid).toContainText("Missing FX");
    await expect(grid).not.toContainText("12345.67");
    await page
      .locator("summary")
      .filter({ hasText: "Review CSV inputs" })
      .press("Enter");
    const audit = await new AxeBuilder({ page })
      .include('[data-testid="evidence-workspace"]')
      .analyze();
    expect(audit.violations).toEqual([]);
    const source = page.getByLabel("Sales CSV");
    const original = await source.inputValue();
    await source.fill("invalid");
    await expect(grid).toHaveCount(0);
    await press("Recalculate");
    await expect(
      page
        .getByRole("region", { name: "Accounting review", exact: true })
        .getByRole("alert"),
    ).toContainText("header");
    await source.fill(original.replace("D1:60", "D1:61"));
    await press("Recalculate");
    await expect(grid).toContainText("4000.00");
    await press("Billing");
    await expect(grid).toContainText("4000.00");
    await expect(
      page.getByRole("button", {
        name: /post journal|send reminder|issue invoice|approve payment/i,
      }),
    ).toHaveCount(0);
    await press("Back to queue");
    await expect(
      page.getByRole("button", { name: "Accounting review" }),
    ).toBeVisible();
  });
}
