import { expect, type Page, type Locator } from "@playwright/test";
import AxeBuilder from "@axe-core/playwright";

/** The viewports exercised by the responsive/overflow guards. */
export const VIEWPORTS = [
  { name: "desktop", width: 1440, height: 900 },
  { name: "tablet", width: 768, height: 1024 },
  { name: "mobile", width: 360, height: 800 },
] as const;

export const THEMES = ["light", "dark"] as const;
export type Theme = (typeof THEMES)[number];

/** Switch to the given theme through the user-facing toggle (not internals).
 * Always ends with an EXPLICIT data-theme so tests read deterministic state. */
export async function setTheme(page: Page, theme: Theme): Promise<void> {
  const toggle = page.getByRole("button", { name: /^Design: / });
  const derive = async () =>
    ((await toggle.getAttribute("aria-pressed")) === "true" ? "dark" : "light") as Theme;
  // Deterministic loop: the toggle simply flips on each press (≤2 presses needed).
  for (let i = 0; i < 3; i++) {
    if ((await derive()) === theme && (await currentTheme(page)) === theme) {
      return;
    }
    if ((await currentTheme(page)) === undefined && i === 0) {
      // No explicit theme yet: one press both establishes data-theme and may land
      // on the target (when the pressed theme equals the target).
      await toggle.click();
      if ((await currentTheme(page)) === theme) return;
      continue; // pressed theme was the opposite of the OS default: press again
    }
    await toggle.click();
  }
  await expectRootTheme(page, theme);
  expect(await currentTheme(page), "explicit data-theme applied").toBe(theme);
}

/** Read the effective dataset theme the stylesheet reacts to. */
export async function currentTheme(page: Page): Promise<string | undefined> {
  return page.evaluate(() => document.documentElement.dataset.theme || undefined);
}

export async function expectRootTheme(page: Page, theme: Theme): Promise<void> {
  const attr = await currentTheme(page);
  const prefersDark = await page.evaluate(
    () => window.matchMedia("(prefers-color-scheme: dark)").matches
  );
  // With no saved theme the app follows the OS; with a toggle press data-theme is set.
  if (attr === undefined) {
    expect(prefersDark ? "dark" : "light", "OS-followed theme").toBe(theme);
  } else {
    expect(attr, "explicit data-theme").toBe(theme);
  }
}

/** A saved theme must survive a reload (pre-paint snippet applies it before CSS). */
export async function reloadWithTheme(page: Page, theme: Theme): Promise<void> {
  await page.evaluate((t) => {
    try {
      localStorage.setItem("kerstin.theme", t);
    } catch {}
  }, theme);
  await page.reload();
}

/** Inject an unbreakable 300-char message + a 300-char hint term (data extremes). */
export async function injectDataExtremes(page: Page): Promise<void> {
  await page.evaluate(() => {
    const log = document.getElementById("log")!;
    const msg = document.createElement("div");
    msg.className = "msg me";
    msg.innerHTML = '<span class="who">Du</span><span class="t"></span>';
    msg.querySelector(".t")!.textContent =
      "x".repeat(120) + " https://example.com/" + "a".repeat(120);
    log.appendChild(msg);

    const list = document.getElementById("hintList")!;
    const item = document.createElement("div");
    item.className = "hint-item";
    item.innerHTML = '<div class="hint-query"><strong></strong></div>';
    item.querySelector("strong")!.textContent = "VeryLongTerm_without_spaces_".repeat(10) + "END";
    list.appendChild(item);
  });
}

/** The stylesheet-level declaration (62ch) that compute()-time resolves away. */
export async function declaredMaxWidth(page: Page, selector: string): Promise<string | null> {
  return page.evaluate((sel) => {
    let found: string | null = null;
    const walk = (rules: CSSRuleList) => {
      for (const r of rules) {
        if ("style" in r && (r as CSSStyleRule).selectorText === sel) {
          const v = (r as CSSStyleRule).style.getPropertyValue("max-width");
          if (v) found = v;
        }
        if ("cssRules" in r) walk((r as CSSMediaRule).cssRules);
      }
    };
    for (const sheet of document.styleSheets) {
      try {
        walk(sheet.cssRules);
      } catch {}
    }
    return found;
  }, selector);
}

/** Horizontal overflow of the document, in CSS pixels. */
export async function horizontalOverflow(page: Page): Promise<number> {
  return page.evaluate(
    () =>
      document.documentElement.scrollWidth -
      document.documentElement.clientWidth
  );
}

/** Axe scan against the enabled rules; `exclude` drops selectors (filled CTAs). */
export async function scanAxe(
  page: Page,
  opts?: { withTags?: string[]; withRules?: string[]; exclude?: string }
) {
  const builder = new AxeBuilder({ page });
  if (opts?.withTags) builder.withTags(opts.withTags);
  if (opts?.withRules) builder.withRules(opts.withRules);
  if (opts?.exclude) builder.exclude(opts.exclude);
  return builder.analyze();
}

/** Pretty assertion: zero violations, or a readable per-node diagnostics dump. */
export async function expectZeroViolations(
  page: Page,
  opts?: { withTags?: string[]; withRules?: string[]; exclude?: string }
): Promise<void> {
  const results = await scanAxe(page, opts);
  const failing = results.violations.map((v) => {
    const nodes = v.nodes
      .slice(0, 6)
      .map((n) => {
        const target = n.target.join(" ");
        const html = (n.html || "").slice(0, 160);
        return `    - ${target} :: ${html}`;
      })
      .join("\n");
    return `  [${v.impact ?? "?"}] ${v.id} (${v.help}) on ${v.nodes.length} node(s)\n${nodes}`;
  });
  if (failing.length) {
    throw new Error(
      `axe found ${results.violations.length} violations:\n${failing.join("\n")}`
    );
  }
  expect(results.violations).toEqual([]);
}

/** Clear the persisted theme so tests don't leak state into each other. */
export async function resetTheme(page: Page): Promise<void> {
  await page.evaluate(() => {
    try {
      localStorage.removeItem("kerstin.theme");
    } catch {}
    document.documentElement.removeAttribute("data-theme");
  });
}
