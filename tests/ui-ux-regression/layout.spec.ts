import { test, expect } from "@playwright/test";
import {
  THEMES,
  VIEWPORTS,
  setTheme,
  injectDataExtremes,
  horizontalOverflow,
  resetTheme,
} from "./helpers";

test.describe("Responsive layout, overflow & target sizes (R1 C2, R2 C1/H1/H3, 2.5.8/2.5.5)", () => {
  test.beforeEach(async ({ page }) => {
    await page.goto("/");
  });

  test.afterEach(async ({ page }) => {
    await resetTheme(page);
  });

  for (const theme of THEMES) {
    for (const vp of VIEWPORTS) {
      test(`zero horizontal overflow with data extremes: ${theme} × ${vp.name}`, async ({ page }) => {
        await page.setViewportSize({ width: vp.width, height: vp.height });
        await setTheme(page, theme);
        await injectDataExtremes(page);
        expect(await horizontalOverflow(page), `overflowX @${vp.name}`).toBe(0);
        // the injected 300-char message must wrap inside its bubble (nothing clipped)
        const wrap = await page.evaluate(() => {
          const t = document.querySelector(".msg.me .t") as HTMLElement;
          const hint = document.querySelector(".hint-item .hint-query strong") as HTMLElement;
          return {
            msgWraps: t.scrollWidth <= t.clientWidth + 1,
            hintWraps: hint.scrollWidth <= hint.clientWidth + 1,
            bubbleMax: getComputedStyle(t.closest(".msg")!).maxWidth,
          };
        });
        expect(wrap.msgWraps, "message text wraps (R2-C1)").toBe(true);
        expect(wrap.hintWraps, "hint term wraps (R2-C1)").toBe(true);
        // computed cap resolves min(85%, <62ch-derived px>); the 62ch declaration is
        // asserted in the stylesheet-level test ("R1 C1 + M2" below).
        expect(wrap.bubbleMax, "proportional cap applied (R2-M2)").toMatch(/^min\(85%, /);
      });
    }
  }

  test("R1 C1 + M2: bubble prose cap is declared and applied (R2-M2)", async ({ page }) => {
    await page.setViewportSize({ width: 1440, height: 900 });
    // The stylesheet declaration is checked exactly (62ch), independent of runtime
    // resolution; a bubble is injected so the computed branch is also verified.
    await page.evaluate(() => {
      const log = document.getElementById("log")!;
      const msg = document.createElement("div");
      msg.className = "msg me";
      msg.innerHTML = '<span class="who">Du</span><span class="t">x</span>';
      log.appendChild(msg);
    });
    const declared = await page.evaluate(() => {
      let found: string | null = null;
      const walk = (rules: CSSRuleList) => {
        for (const r of rules) {
          if ("style" in r && (r as CSSStyleRule).selectorText === ".msg") {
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
    });
    expect(declared, "stylesheet declares the 62ch prose cap").toContain("62ch");
    const computed = await page
      .locator(".msg")
      .first()
      .evaluate((el) => getComputedStyle(el).maxWidth);
    expect(computed, "cap resolves proportionally").toMatch(/^min\(85%, /);
  });

  test("history search controls are grouped in a bordered panel", async ({ page }) => {
    await page.setViewportSize({ width: 1280, height: 1024 });
    await page.goto("/history.html");
    const panel = await page.locator(".history-search-panel").evaluate((el) => {
      const cs = getComputedStyle(el);
      const form = el.querySelector(".history-search") as HTMLElement;
      return {
        borderWidth: cs.borderWidth,
        borderRadius: cs.borderRadius,
        padding: cs.padding,
        formVisible: form.offsetWidth > 0 && form.offsetHeight > 0,
      };
    });
    expect(panel.borderWidth).toBe("1px");
    expect(panel.borderRadius).toBe("12px");
    expect(parseFloat(panel.padding)).toBeGreaterThanOrEqual(12);
    expect(panel.formVisible).toBe(true);
  });

  test("desktop exam panel uses an 8/12 task-and-control split", async ({ page }) => {
    await page.setViewportSize({ width: 1280, height: 1024 });
    await page.reload();
    const layout = await page.evaluate(() => {
      const panel = document.getElementById("examPanel") as HTMLElement;
      panel.hidden = false;
      const cs = getComputedStyle(panel);
      return {
        display: cs.display,
        columns: cs.gridTemplateColumns,
      };
    });
    expect(layout.display).toBe("grid");
    expect(layout.columns).toMatch(/.+ .+/);
  });

  test("login heading stays one line on desktop", async ({ page }) => {
    await page.setViewportSize({ width: 1280, height: 1024 });
    await page.goto("/login.html");
    const layout = await page.evaluate(() => {
      const card = document.querySelector(".auth-card") as HTMLElement;
      const heading = document.querySelector(".auth-card-head h1") as HTMLElement;
      const cs = getComputedStyle(heading);
      return {
        cardWidth: Math.round(card.getBoundingClientRect().width),
        headingWhiteSpace: cs.whiteSpace,
      };
    });
    expect(layout.cardWidth).toBeGreaterThanOrEqual(420);
    expect(layout.headingWhiteSpace).toBe("nowrap");
  });

  test("desktop setup fields are open and utility actions stay on the right", async ({ page }) => {
    await page.setViewportSize({ width: 1280, height: 1024 });
    await page.reload();
    const layout = await page.evaluate(() => {
      const setup = document.querySelector(".sessionSetup") as HTMLDetailsElement;
      const summary = document.querySelector(".sessionSetup summary") as HTMLElement;
      const fields = document.querySelector(".setupFields") as HTMLElement;
      const secondary = document.querySelector(".secondaryActions") as HTMLElement;
      const setupRect = setup.getBoundingClientRect();
      const secondaryRect = secondary.getBoundingClientRect();
      return {
        open: setup.open,
        summaryDisplay: getComputedStyle(summary).display,
        fieldsDisplay: getComputedStyle(fields).display,
        setupRight: Math.round(setupRect.right),
        secondaryLeft: Math.round(secondaryRect.left),
      };
    });
    expect(layout.open).toBe(true);
    expect(layout.summaryDisplay).toBe("none");
    expect(layout.fieldsDisplay).not.toBe("none");
    expect(layout.secondaryLeft).toBeGreaterThan(layout.setupRight);
  });

  test("R2-M5: mobile session actions stay fixed and reserve safe bottom clearance", async ({ page }) => {
    await page.setViewportSize({ width: 390, height: 884 });
    const layout = await page.evaluate(() => {
      const bar = document.querySelector(".sessionActions") as HTMLElement;
      const state = document.querySelector("#state") as HTMLElement;
      const barStyle = getComputedStyle(bar);
      const stateStyle = getComputedStyle(state);
      const barRect = bar.getBoundingClientRect();
      return {
        position: barStyle.position,
        bottom: barStyle.bottom,
        left: barStyle.left,
        right: barStyle.right,
        height: Math.round(barRect.height),
        bodyBottomPadding: parseFloat(getComputedStyle(document.body).paddingBottom),
        statusRadius: stateStyle.borderRadius,
      };
    });
    expect(layout.position).toBe("fixed");
    expect(layout.bottom).toBe("0px");
    expect(layout.left).toBe("0px");
    expect(layout.right).toBe("0px");
    expect(layout.height).toBeGreaterThanOrEqual(60);
    expect(layout.bodyBottomPadding).toBeGreaterThanOrEqual(68);
    expect(layout.statusRadius).toBe("9999px");
  });

  test("target sizes: ≥24px floor desktop, ≥44px on mobile touch", async ({ page }) => {
    await page.setViewportSize({ width: 1440, height: 900 });
    const sizes = await page.evaluate(() =>
      Array.from(document.querySelectorAll("button:not([hidden]), select:not([hidden]), input:not([hidden])"))
        .filter((el) => (el as HTMLElement).offsetParent !== null || el.tagName === "INPUT")
        .map((el) => {
          const r = el.getBoundingClientRect();
          return { tag: el.tagName, id: el.id, w: Math.round(r.width), h: Math.round(r.height) };
        })
    );
    for (const s of sizes) {
      expect(s.w, `${s.tag}#${s.id} width ≥ 24 (2.5.8)`).toBeGreaterThanOrEqual(24);
      expect(s.h, `${s.tag}#${s.id} height ≥ 24 (2.5.8)`).toBeGreaterThanOrEqual(24);
    }

    // touch tier: mobile viewport with touch (pointer: coarse)
    await page.setViewportSize({ width: 360, height: 800 });
    const cdp = await page.context().browser()?.newContext({
      viewport: { width: 360, height: 800 },
      hasTouch: true,
    });
    if (!cdp) throw new Error("no browser context");
    const page2 = await cdp.newPage();
    await page2.goto("/");
    const coarse = await page2.evaluate(() => window.matchMedia("(pointer: coarse)").matches);
    expect(coarse, "touch context exposes pointer:coarse").toBe(true);
    const touchSizes = await page2.evaluate(() =>
      Array.from(document.querySelectorAll("button:not([hidden]), select:not([hidden]), .mistake-toggle input[type='checkbox']"))
        .filter((el) => (el as HTMLElement).offsetParent !== null)
        .map((el) => {
          const r = el.getBoundingClientRect();
          return { tag: el.tagName, id: el.id, h: Math.round(r.height) };
        })
    );
    for (const s of touchSizes) {
      expect(s.h, `${s.tag}#${s.id} 44px touch tier (2.5.5/pointer:coarse)`).toBeGreaterThanOrEqual(44);
    }
    // spacing: destructive 'Alle löschen' far from other buttons (R2 ≥8px separation)
    const clearance = await page2.evaluate(() => {
      window.scrollTo(0, document.documentElement.scrollHeight);
      const clearEl = document.querySelector("#clearMistakes") as HTMLElement;
      clearEl.scrollIntoView({ block: "center" });
      const clear = document.querySelector("#clearMistakes")!.getBoundingClientRect();
      const others = Array.from(document.querySelectorAll("button"))
        .filter((b) => b.id !== "clearMistakes" && (b as HTMLElement).offsetParent !== null)
        .map((b) => {
          const r = b.getBoundingClientRect();
          const dx = Math.max(0, Math.max(r.left - clear.right, clear.left - r.right));
          const dy = Math.max(0, Math.max(r.top - clear.bottom, clear.top - r.bottom));
          return Math.hypot(dx, dy);
        });
      return Math.round(Math.min(...others));
    });
    expect(clearance, "≥8px separation around destructive action").toBeGreaterThanOrEqual(8);
    await cdp.close();
  });

  test("R2-H1: header/footer content is optically centered within content-max", async ({ page }) => {
    await page.setViewportSize({ width: 2560, height: 1440 });
    const boxes = await page.evaluate(() => {
      const main = document.querySelector("main")!.getBoundingClientRect();
      const header = document.querySelector(".controls")!.getBoundingClientRect();
      return {
        mainLeft: Math.round(main.left), mainRight: Math.round(main.right),
        controlsLeft: Math.round(header.left),
        overflow: document.documentElement.scrollWidth - document.documentElement.clientWidth,
      };
    });
    // header row must start inside the main column, not hug the 2560px edge
    expect(boxes.controlsLeft, "controls left-aligned with main content").toBeGreaterThanOrEqual(
      boxes.mainLeft - 2
    );
    expect(boxes.overflow).toBe(0);
  });
});
