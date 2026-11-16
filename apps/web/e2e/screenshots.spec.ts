// TEMPORARY screenshot spec for the UI redesign baseline (Phase 0).
// Captures before-screenshots of every route at desktop + mobile.
// NOT part of the committed suite — delete after the after-shots.
// Run: pnpm exec playwright test e2e/screenshots.spec.ts
import { test, type Page } from "@playwright/test";
import path from "node:path";

const OUT = path.resolve(__dirname, "..", "..", "..", "docs", "ui-redesign", "after");
const CLERK = path.resolve(__dirname, ".auth", "clerk.json");

test.use({ storageState: CLERK });

async function shot(page: Page, name: string, viewport: { width: number; height: number }) {
  await page.setViewportSize(viewport);
  await page.waitForTimeout(800);
  await page.screenshot({ path: path.join(OUT, viewport.width === 1440 ? "desktop" : "mobile", `${name}.png`), fullPage: true });
}

test("baseline screenshots", async ({ page }) => {
  const desktop = { width: 1440, height: 900 };
  const mobile = { width: 390, height: 844 };

  // Dashboard
  await page.goto("/");
  await page.waitForSelector("h1", { timeout: 30000 });
  await page.waitForTimeout(1500);
  await shot(page, "dashboard", desktop);
  await shot(page, "dashboard", mobile);

  // Invoices list
  await page.goto("/invoices");
  await page.waitForSelector("table tbody tr", { timeout: 30000 });
  await page.waitForTimeout(1000);
  await shot(page, "invoices", desktop);
  await shot(page, "invoices", mobile);

  // Invoice detail (first row)
  const invHref = await page.locator("table tbody tr td a").first().getAttribute("href");
  await page.goto(invHref!);
  await page.waitForSelector("h1", { timeout: 30000 });
  await page.waitForTimeout(1500);
  await shot(page, "invoice-detail", desktop);
  await shot(page, "invoice-detail", mobile);

  // Exceptions queue
  await page.goto("/exceptions");
  await page.waitForSelector("h1", { timeout: 30000 });
  await page.waitForTimeout(1000);
  await shot(page, "exceptions", desktop);
  await shot(page, "exceptions", mobile);

  // Exception detail (first row link, if any)
  const excLink = page.locator("table tbody tr td a").first();
  if (await excLink.count()) {
    const excHref = await excLink.getAttribute("href");
    if (excHref) {
      await page.goto(excHref);
      await page.waitForSelector("h1", { timeout: 30000 });
      await page.waitForTimeout(1500);
      await shot(page, "exception-detail", desktop);
      await shot(page, "exception-detail", mobile);
    }
  }

  // Approvals
  await page.goto("/approvals");
  await page.waitForSelector("h1", { timeout: 30000 });
  await page.waitForTimeout(1000);
  await shot(page, "approvals", desktop);
  await shot(page, "approvals", mobile);

  // Audit log
  await page.goto("/audit");
  await page.waitForSelector("h1", { timeout: 30000 });
  await page.waitForTimeout(1000);
  await shot(page, "audit", desktop);

  // Settings
  await page.goto("/settings");
  await page.waitForSelector("h1", { timeout: 30000 });
  await page.waitForTimeout(1000);
  await shot(page, "settings", desktop);

  // Master data
  await page.goto("/master-data");
  await page.waitForSelector("h1", { timeout: 30000 });
  await page.waitForTimeout(1000);
  await shot(page, "master-data", desktop);

  // Login (fresh unauthenticated context)
  const ctx = await page.context().browser()!.newContext();
  const loginPage = await ctx.newPage();
  await loginPage.goto("/login");
  await loginPage.waitForSelector("form", { timeout: 30000 });
  await loginPage.setViewportSize(desktop);
  await loginPage.waitForTimeout(800);
  await loginPage.screenshot({ path: path.join(OUT, "desktop", "login.png"), fullPage: true });
  await loginPage.setViewportSize(mobile);
  await loginPage.waitForTimeout(800);
  await loginPage.screenshot({ path: path.join(OUT, "mobile", "login.png"), fullPage: true });
  await ctx.close();
});
