import { test, expect } from "@playwright/test";
import { THEMES, setTheme, reloadWithTheme, resetTheme, type Theme } from "./helpers";

test.describe("Theme engine (R1 H5, R2 dark purity, R1 C1/M4 tokens)", () => {
  test.beforeEach(async ({ page }) => {
    await page.goto("/");
    await resetTheme(page);
  });

  for (const theme of THEMES satisfies Theme[]) {
    test(`toggle switches to ${theme} and sets aria-pressed (${theme})`, async ({ page }) => {
      const toggle = page.getByRole("button", { name: /^Design: / });
      await setTheme(page, theme);
      const pressed = (await toggle.getAttribute("aria-pressed")) === "true" ? "dark" : "light";
      expect(pressed, "aria-pressed reflects active theme").toBe(theme);
      await expect(toggle).toHaveText(theme === "dark" ? "Design: Dunkel" : "Design: Hell");
      expect(await page.evaluate(() => document.documentElement.dataset.theme)).toBe(theme);
    });
  }

  test("theme choice persists across reload (pre-paint, no FOUC flash)", async ({ page }) => {
    await setTheme(page, "dark");
    await reloadWithTheme(page, "dark");
    // data-theme must already be present right after load, before any user action
    expect(await page.evaluate(() => document.documentElement.dataset.theme)).toBe("dark");
    // and the persisted choice is readable
    expect(await page.evaluate(() => localStorage.getItem("kerstin.theme"))).toBe("dark");
    // toggle reflects the restored state
    await expect(page.getByRole("button", { name: /^Design: / })).toHaveText("Design: Dunkel");

    await setTheme(page, "light");
    await reloadWithTheme(page, "light");
    expect(await page.evaluate(() => document.documentElement.dataset.theme)).toBe("light");
  });

  test("R1 C1 + M4: semantic colors in dark mode (no white glare, AAA accents)", async ({ page }) => {
    await setTheme(page, "dark");
    const tokens = await page.evaluate(() => {
      const root = getComputedStyle(document.documentElement);
      return {
        bg: root.getPropertyValue("--bg").trim(),
        panel: root.getPropertyValue("--panel").trim(),
        onAccent: root.getPropertyValue("--on-accent").trim(),
        muted: root.getPropertyValue("--muted").trim(),
        whoFg: root.getPropertyValue("--who-fg").trim(),
        warn: root.getPropertyValue("--warn").trim(),
      };
    });
    expect(tokens.bg, "dark bg is not pure black (#000) neither white").toBe("#171614");
    expect(tokens.panel, "dark panel avoids #FFFFFF glare").toBe("#201f1c");
    // R1 C1: label on accent buttons is dark ink on the light-blue accent (7.68:1)
    expect(tokens.onAccent).toBe("#171614");
    // R2 H2/M2: AAA tokens
    expect(tokens.muted).toBe("#b1a99d");
    expect(tokens.whoFg).toBe("#cdc4b6");
    expect(tokens.warn).toBe("#e4986e");
    const primary = await page.locator("#startBtn").evaluate((el) => getComputedStyle(el));
    expect(primary.color, "dark: computed on-accent label color").toBe("rgb(23, 22, 20)");
    // no visible opaque element painted pure white in dark mode
    const whitePainted = await page.evaluate(() =>
      Array.from(document.querySelectorAll("body *"))
        .filter((el) => {
          const cs = getComputedStyle(el);
          if (cs.visibility === "hidden" || cs.opacity === "0") return false;
          return cs.backgroundColor === "rgb(255, 255, 255)";
        })
        .length
    );
    expect(whitePainted, "no #FFFFFF background surfaces in dark mode").toBe(0);
  });

  test("R1 C1: light keeps white-on-accent primary (6.84:1)", async ({ page }) => {
    await setTheme(page, "light");
    const primary = await page.locator("#startBtn").evaluate((el) => getComputedStyle(el));
    expect(primary.color).toBe("rgb(255, 255, 255)");
    expect(primary.backgroundColor).toBe("rgb(31, 95, 139)");
  });
});
