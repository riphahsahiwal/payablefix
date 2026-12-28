import AxeBuilder from "@axe-core/playwright";
import { expect, test, type Page } from "@playwright/test";
import path from "node:path";

async function press(page: Page, name: string) {
  const button = page.getByRole("button", { name, exact: true });
  await expect(button).toBeEnabled();
  await button.focus();
  await page.keyboard.press("Enter");
}

if (process.env.NEXT_PUBLIC_RESEARCH_ENABLED === "true") {
  test.use({ storageState: path.resolve(__dirname, ".auth", "admin.json") });
  test("C009 keeps its duplicate hold through a late receipt and a stale edit", async ({
    page,
  }) => {
    await page.goto("/");
    await page.getByRole("link", { name: "Evidence review" }).press("Enter");
    await expect(
      page.getByRole("heading", { name: "Evidence review" }),
    ).toBeVisible({ timeout: 30000 });
    await press(page, "Import CSV");
    await press(page, "Load synthetic example");
    await press(page, "Check export");
    await press(page, "Publish batch");
    const panel = page.getByRole("region", { name: "Evidence details" });
    await expect(panel).toContainText("Case C009");
    await expect(panel).toContainText("2026-12-11 02:00:00 UTC");
    await expect(panel).toContainText("PKR 20,000");
    await expect(panel).toContainText("Duplicate invoice");
    await press(page, "Preview receipt reference");
    await expect(panel).toContainText("No amounts change");
    await expect(panel).toContainText("20 EA on LOT9-1");
    await expect(panel).toContainText("Remaining holds · DUPLICATE");
    await expect(panel).toContainText("PKR 20,000");
    await expect(panel).toContainText("Duplicate review");
    await press(page, "Helpful for Duplicate review");
    await expect(page.getByLabel("Review note")).toHaveValue(
      "v1 DUPLICATE · helpful",
    );
    await page.getByLabel("Review note").fill("");
    await panel.getByRole("link", { name: "View source rows" }).press("Enter");
    await expect(
      page.getByRole("region", { name: "Source rows" }),
    ).toBeFocused();
    await panel
      .locator("summary")
      .filter({ hasText: "Delivery receipts" })
      .press("Enter");
    await expect(panel.getByText("IN9", { exact: true })).toBeVisible();

    const second = await page.context().newPage();
    await second.goto("/research");
    await press(second, "Review C009");
    const draft = "Confirm the duplicate reference with the reviewer.";
    await second.getByLabel("Review note").fill(draft);
    await page.bringToFront();
    await page.setViewportSize({ width: 320, height: 800 });
    await press(page, "Load receipt example");
    await press(page, "Check receipt");
    const check = page.getByRole("region", { name: "Receipt comparison" });
    await expect(check).toContainText("Duplicate invoice");
    await expect(check).toContainText("PKR 0");
    expect(
      await page.evaluate(
        () => document.documentElement.scrollWidth <= innerWidth,
      ),
    ).toBe(true);
    const scan = await new AxeBuilder({ page })
      .include('[data-testid="evidence-workspace"]')
      .analyze();
    expect(scan.violations).toEqual([]);
    await press(page, "Apply receipt");
    await expect(page.getByText("Removed Quantity gap")).toBeVisible();
    await expect(panel).toContainText("Duplicate invoice");
    await expect(panel).toContainText("Received 100");
    await expect(panel).toContainText("2026-12-12 02:00:00 UTC");
    await expect(panel).not.toContainText("PKR 20,000");
    await second.bringToFront();
    await press(second, "Save note");
    await expect(
      second
        .getByRole("region", { name: "Evidence details" })
        .getByRole("alert"),
    ).toContainText(/reload/i);
    await expect(
      second.getByRole("button", { name: "Save note" }),
    ).toBeDisabled();
    await press(second, "Reload case");
    await expect(
      second.getByRole("region", { name: "Evidence details" }),
    ).toContainText("2026-12-12 02:00:00 UTC");
    await expect(second.getByLabel("Review note")).toHaveValue(draft);
    const saved = second.waitForResponse(
      (response) =>
        response.request().method() === "POST" &&
        response.url().endsWith("/notes"),
    );
    await press(second, "Save note");
    const response = await saved;
    expect(response.request().postDataJSON().version).toBe(2);
    expect(response.status()).toBe(201);
    await expect(
      second.getByRole("region", { name: "Revision history" }),
    ).toContainText(draft);
    await second.close();
    await page.reload();
    await press(page, "Review C009");
    await expect(
      page.getByRole("region", { name: "Revision history" }),
    ).toContainText(draft);
    await press(page, "View version 1");
    await expect(panel).toContainText("Historical version");
    await expect(panel).toContainText("Received 80");
    await expect(page.getByRole("button", { name: "Save note" })).toHaveCount(
      0,
    );
    await press(page, "View version 3");
    await expect(panel).toContainText("Duplicate invoice");
    await expect(panel).toContainText("Received 100");
    await expect(
      page.getByRole("button", { name: /approve|pay invoice|post draft/i }),
    ).toHaveCount(0);
  });
}
