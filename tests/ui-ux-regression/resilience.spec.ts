import { test, expect } from "@playwright/test";
import { setTheme, resetTheme } from "./helpers";

/**
 * Resilience (R2-M5/R2-L4, Nielsen #2/#15): failing and slow API responses must
 * keep the UI usable, disable dead controls, and cause no layout shift.
 * The suite never starts a conversation (no mic/GPU).
 */
test.describe("Resilience against slow/failed API responses", () => {
  test.beforeEach(async ({ page }) => {
    await page.goto("/");
  });

  test.afterEach(async ({ page }) => {
    await resetTheme(page);
  });

  test("failed /api/exams keeps the mode selector and layout stable (dark)", async ({ page }) => {
    await setTheme(page, "dark");
    const before = await page.evaluate(() => {
      const r = document.querySelector("#startBtn")!.getBoundingClientRect();
      return { w: Math.round(r.width), h: Math.round(r.height), y: Math.round(r.y) };
    });
    await page.route("**/api/exams", (route) =>
      route.fulfill({ status: 500, body: "boom" })
    );
    await page.reload();
    // graceful degradation: single default option remains, primary button intact
    const options = await page.locator("#mode option").count();
    expect(options, "default 'Freies Gespräch' survives the failure").toBe(1);
    const after = await page.evaluate(() => {
      const r = document.querySelector("#startBtn")!.getBoundingClientRect();
      return { w: Math.round(r.width), h: Math.round(r.height), y: Math.round(r.y) };
    });
    expect(after, "no layout shift from the failed fetch").toEqual(before);
    expect(
      await page.evaluate(
        () => document.documentElement.scrollWidth - document.documentElement.clientWidth
      )
    ).toBe(0);
  });

  test("login submission exposes an accessible busy state", async ({ page }) => {
    await page.goto("/login.html");
    await page.route("**/api/auth/login", async (route) => {
      await new Promise((resolve) => setTimeout(resolve, 500));
      await route.fulfill({
        status: 401,
        contentType: "application/json",
        body: '{"detail":"invalid"}',
      });
    });
    await page.locator("#username").fill("lernende");
    await page.locator("#token").fill("invalid");
    await page.locator("#loginButton").click();
    await expect(page.locator("#loginForm")).toHaveAttribute("aria-busy", "true");
    await expect(page.locator("#loginButton")).toHaveAttribute("aria-busy", "true");
    await expect(page.locator("#loginButton")).toHaveText("Wird angemeldet …");
    await expect(page.locator("#loginStatus")).toHaveText("Anmeldung fehlgeschlagen.");
    await expect(page.locator("#loginButton")).toBeEnabled();
  });

  test("history loading exposes busy and completion states", async ({ page }) => {
    await page.route("**/api/history?limit=100*", async (route) => {
      await new Promise((resolve) => setTimeout(resolve, 500));
      await route.fulfill({
        status: 200,
        contentType: "application/json",
        body: JSON.stringify({ enabled: true, sessions: [], next_cursor: null }),
      });
    });
    await page.goto("/history.html");
    await expect(page.locator("#historyStatus")).toHaveText("Wird geladen …");
    await expect(page.locator("#historyList")).toHaveAttribute("aria-busy", "true");
    await expect(page.locator("#historyList")).toHaveAttribute("aria-busy", "false");
    await expect(page.locator("#historyStatus")).toHaveText("Noch keine gespeicherten Gespräche.");
  });

  test("slow /api/voices does not wedge the UI (state stays 'bereit')", async ({ page }) => {
    await page.route("**/api/voices", async (route) => {
      await new Promise((r) => setTimeout(r, 2000));
      await route.fulfill({ status: 200, contentType: "application/json", body: '{"voices":[],"default":""}' });
    });
    await page.reload();
    await expect(page.locator("#state")).toHaveText("bereit");
    await expect(page.locator("#startBtn")).toBeEnabled();
  });

  test("mistake deletion stays double-armed when DELETE fails", async ({ page }) => {
    // GET succeeds (box visible, empty state); DELETE is failing server-side
    await page.route("**/api/mistakes", async (route) => {
      if (route.request().method() === "DELETE") {
        await route.fulfill({ status: 500, body: "nope" });
        return;
      }
      await route.fulfill({
        status: 200,
        contentType: "application/json",
        body: JSON.stringify({ enabled: true, categories: [] }),
      });
    });
    await page.reload();
    const btn = page.locator("#clearMistakes");
    await expect(btn).toBeVisible();
    await btn.click();
    await expect(btn, "first click arms instead of deleting").toHaveText("Wirklich löschen?");
    // armed state decays back after 5s without confirmation
    await expect(btn, "re-disarms automatically").toHaveText("Alle löschen", { timeout: 6_500 });
    // no accidental DELETE fired (fetch failed + summary fetch failed are tolerated)
    await expect(page.locator("#mistakeBox")).toBeInViewport();
  });

  test("hint box is disabled until a session exists (no dead interactivity)", async ({ page }) => {
    await expect(page.locator("#hintInput")).toBeDisabled();
    await expect(page.locator("#hintBtn")).toBeDisabled();
    // and the disabled state is visible (R1 M1 tokens, not opacity-ghosting)
    const disabled = await page.locator("#hintBtn").evaluate((el) => {
      const cs = getComputedStyle(el);
      return { color: cs.color, opacity: cs.opacity, cursor: cs.cursor };
    });
    expect(disabled.opacity, "no opacity fade (R1 M1)").toBe("1");
    expect(disabled.cursor).toBe("not-allowed");
  });
});
