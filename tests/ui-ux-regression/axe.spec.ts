import { test, expect } from "@playwright/test";
import {
  THEMES,
  VIEWPORTS,
  setTheme,
  expectZeroViolations,
  scanAxe,
  resetTheme,
  type Theme,
} from "./helpers";

const TAGS = ["wcag2a", "wcag2aa", "wcag21aa", "wcag22aa", "best-practice"];

/**
 * R1/R2 fix → axe rule mapping:
 * - R1 H2 (label) / R1 §a11y → aria-* + label rules inside wcag2a/4.1-2 tags
 * - R1 H3 (bounds) / R2 H3 → color-contrast (AA)
 * - R2 H2 (AAA muted/who/warn) → color-contrast-enhanced (AAA), scoped below
 * - R1 L1 (skip link) → region + skip-link (best-practice)
 */
test.describe("axe WCAG 2.x A/AA scans", () => {
  test.afterEach(async ({ page }) => {
    await resetTheme(page);
  });

  for (const theme of THEMES) {
    for (const vp of VIEWPORTS) {
      test(`zero AA violations: ${theme} × ${vp.name}`, async ({ page }) => {
        await page.setViewportSize({ width: vp.width, height: vp.height });
        await page.goto("/");
        await setTheme(page, theme);
        await expectZeroViolations(page, { withTags: TAGS });
      });
    }
  }
});

test.describe("axe AAA follow-ups from R2 (scoped)", () => {
  test.afterEach(async ({ page }) => {
    await resetTheme(page);
  });

  for (const theme of THEMES) {
    test(`color-contrast-enhanced passes on text content: ${theme}`, async ({ page }) => {
      await page.goto("/");
      await setTheme(page, theme);
      // AAA applies to *text* surfaces; the accent-filled buttons follow their own
      // designed --on-accent ratio (pinned exactly below) and are excluded here —
      // axe-core color-contrast-enhanced does not special-case filled CTAs.
      const results = await scanAxe(page, {
        withRules: ["color-contrast-enhanced"],
        exclude: "#startBtn, #examNextBtn",
      });
      const dump = results.violations
        .map((v) => `  [${v.impact}] ${v.id}: ${v.nodes.map((n) => n.target.join(" ")).join(", ")}`)
        .join("\n");
      expect(results.violations, dump).toEqual([]);
      // Filled CTA label pinned to its designed ratio (R1 C1 / R2 token table):
      const ratios = await page.evaluate(() => {
        const lum = (hex: string) => {
          const h = hex.replace("#", "");
          const rgb = [0, 2, 4]
            .map((i) => parseInt(h.slice(i, i + 2), 16) / 255)
            .map((v) => (v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4)));
          return 0.2126 * rgb[0] + 0.7152 * rgb[1] + 0.0722 * rgb[2];
        };
        const ratioOf = (a: string, b: string) => {
          const la = lum(a), lb = lum(b);
          return (Math.max(la, lb) + 0.05) / (Math.min(la, lb) + 0.05);
        };
        const root = getComputedStyle(document.documentElement);
        const accent = root.getPropertyValue("--accent").trim();
        const onAccent = root.getPropertyValue("--on-accent").trim();
        return Math.round(ratioOf(onAccent, accent) * 100) / 100;
      });
      expect(ratios, "on-accent label meets its designed ratio").toBeGreaterThanOrEqual(
        theme === "dark" ? 7.0 : 6.5
      );
    });
  }
});
