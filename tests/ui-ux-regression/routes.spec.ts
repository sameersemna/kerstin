import { test, expect } from "@playwright/test";
import {
  expectZeroViolations,
  horizontalOverflow,
  resetTheme,
} from "./helpers";

const TAGS = ["wcag2a", "wcag2aa", "wcag21aa", "wcag22aa", "best-practice"];
const ROUTES = [
  "/history.html",
  "/login.html",
  "/privacy.html",
  "/impressum.html",
  "/ai-disclosure.html",
  "/dashboard.html",
] as const;

test.describe("secondary-route accessibility at 320 px", () => {
  test.afterEach(async ({ page }) => {
    await resetTheme(page);
  });

  for (const route of ROUTES) {
    test(`${route} has zero WCAG A/AA violations and no horizontal overflow`, async ({ page }) => {
      await page.setViewportSize({ width: 320, height: 812 });
      await page.goto(route);
      await expect(page.locator("body")).toBeVisible();
      await expectZeroViolations(page, { withTags: TAGS });
      expect(await horizontalOverflow(page), `overflowX @320px ${route}`).toBe(0);
    });
  }
});
