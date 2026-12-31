import { test, expect } from "@playwright/test";
import { setTheme, resetTheme } from "./helpers";

test.describe("Keyboard navigation, focus visibility & traps (R1 H1, 2.4.7/2.4.11)", () => {
  test.beforeEach(async ({ page }) => {
    await page.goto("/");
  });

  test.afterEach(async ({ page }) => {
    await resetTheme(page);
  });

  test("first Tab reaches the skip link and makes it visible", async ({ page }) => {
    await page.keyboard.press("Tab");
    const skip = page.locator(".skip-link");
    await expect(skip).toBeFocused();
    const box = await skip.boundingBox();
    expect(box, "skip link is on-screen when focused (R1 L1)").not.toBeNull();
    expect(box!.y, "skip link visible at top when focused").toBeGreaterThanOrEqual(0);
    // unfocused it is shifted off-canvas:
    await page.keyboard.press("Shift+Tab"); // wrap-away keeps DOM order stable
  });

  test("focus-visible outline renders solid 2px on tabbed controls (R1 H1)", async ({ page }) => {
    await page.setViewportSize({ width: 390, height: 884 });
    await page.reload();
    await page.locator(".sessionSetup summary").click();
    for (const sel of ["#mode", "#startBtn", "#themeToggle", ".sessionSetup summary"]) {
      await page.locator(sel).focus();
      await page.keyboard.press("Shift"); // noop; ensure focus state settled
      const outline = await page.locator(sel).evaluate((el) => {
        const cs = getComputedStyle(el);
        return { style: cs.outlineStyle, width: cs.outlineWidth, color: cs.outlineColor };
      });
      expect(outline.style, `outline on ${sel}`).toBe("solid");
      expect(parseFloat(outline.width), `outline ≥2px on ${sel}`).toBeGreaterThanOrEqual(2);
      expect(outline.color, "outline color is not transparent").not.toMatch(/rgba\(0, 0, 0, 0\)/);
    }
  });

  test("focus is never obscured or clipped (2.4.11)", async ({ page }) => {
    const handles = await page
      .locator('select:not([disabled]), button:not([disabled])')
      .all();
    for (const h of handles) {
      await h.focus();
      const withinViewport = await h.evaluate((el) => {
        const r = el.getBoundingClientRect();
        return (
          r.top >= 0 &&
          r.left >= 0 &&
          r.right <= window.innerWidth + 1 &&
          r.bottom <= window.innerHeight + 1
        );
      });
      expect(withinViewport, `${await h.getAttribute("id")} focus stays in viewport`).toBe(true);
    }
  });

  test("no keyboard trap: two full Tab cycles revisit the same focus set", async ({ page }) => {
    const cycle = async () => {
      await page.reload();
      const visited: string[] = [];
      for (let i = 0; i < 12; i++) {
        await page.keyboard.press("Tab");
        const id = await page.evaluate(
          () => document.activeElement?.id || document.activeElement?.tagName || "?"
        );
        if (visited[0] === id) break;
        visited.push(id);
      }
      return visited;
    };
    const first = await cycle();
    const second = await cycle();
    expect(second.slice(0, first.length), "order is stable across cycles").toEqual(first);
    // Escape: the app has no modal/menus; assert none can trap Esc
    expect(await page.locator('[role="dialog"]').count()).toBe(0);
  });

  test("skip link jumps to #log (2.4.1)", async ({ page }) => {
    await page.keyboard.press("Tab");
    await page.keyboard.press("Enter");
    await expect(page).toHaveURL(/#log$/);
    await expect(page.locator("#log")).toBeInViewport();
  });

  test("focus states survive a theme switch (dark)", async ({ page }) => {
    await setTheme(page, "dark");
    await page.keyboard.press("Tab");
    const outline = await page.evaluate(() => {
      const el = document.activeElement as HTMLElement;
      const cs = getComputedStyle(el);
      return { id: el.id || el.tagName, style: cs.outlineStyle, color: cs.outlineColor };
    });
    expect(outline.style).toBe("solid");
    expect(outline.color).not.toMatch(/rgba\(0, 0, 0, 0\)/);
  });
});
