# UI/UX Compliance Audit — Kerstin

_Created: 2026-11-29 · Auditor: Copilot (VS Code) · Scope: `frontend/` (vanilla HTML/CSS/JS, no framework, no build step)_

**Method.** The app was served locally (FastAPI/StaticFiles, same code as the production service) and inspected in Chromium via the VS Code browser tooling: rendered DOM + computed styles in **Light** and **Dark** (`prefers-color-scheme` emulation; the app had no manual toggle before this audit), at **1440×900** and **320×812** (reflow), keyboard-only pass (Tab), and a scripted WCAG relative-luminance contrast matrix over every token pair used in `frontend/style.css`. Dynamic audio states (speaking/listening bubbles, exam clock, GPU-warm banner) were verified from code paths and the running UI where reachable; anything needing a live microphone/LLM conversation is marked **UNVERIFIED**.

**File/line references** refer to `frontend/…` before the fixes (pre-remediation state).

---

## 1. Executive summary

| Standard | Criterion | Light | Dark |
|---|---|---|---|
| WCAG 2.2 | 1.4.3 Contrast (Minimum) | ✅ PASS | ❌ **FAIL** — white label on accent buttons 2.35:1 |
| WCAG 2.2 | 1.4.11 Non-text Contrast | ❌ **FAIL** — control borders 1.3–1.4:1 (< 3:1) | ❌ **FAIL** — 1.3–1.4:1; bubble/panel edges 1.0–1.4:1 |
| WCAG 2.2 | 2.4.7 Focus Visible | ⚠️ MARGINAL — UA default only, no authored styles | ⚠️ MARGINAL — same |
| WCAG 2.2 | 2.4.11 Focus Not Obscured | ✅ PASS (single header, scroll-margin ok) | ✅ PASS |
| WCAG 2.2 | 2.4.1 Bypass Blocks | ⚠️ MARGINAL — no skip link (short page mitigates) | same |
| WCAG 2.2 | 2.5.8 Target Size (Minimum) | ⚠️ MARGINAL — checkboxes 13×13; buttons 39–42px pass 24px, no 44px touch tier | same |
| WCAG 2.2 | 1.4.10 Reflow | ✅ PASS at ≥ 375px | same |
| WCAG 2.2 | 1.4.10 Reflow | ❌ **FAIL at 320px** — 147px horizontal scroll (selects don't shrink) | same |
| WCAG 2.2 | 2.3.3 / 1.4.13 Motion | ❌ **FAIL** — `scrollIntoView({behavior:"smooth"})` ignores `prefers-reduced-motion`; no tooltips/popovers exist (Escape/hover n/a) | same |
| WCAG / ARIA 1.2 | 1.3.1 / 3.3.2 / 4.1.2 Labels | ❌ **FAIL** — hint input has placeholder only, no `<label>`/`aria-label` | same |
| WCAG / ARIA 1.2 | 4.1.3 Status Messages | ✅ PASS — `#log`, `#examPanel`, `#scoreBox` are `aria-live="polite"` | ✅ PASS |
| WCAG / ARIA 1.2 | 1.3.1 Headings & Landmarks | ✅ PASS — `header/main/aside/footer`, h1 → h2, no skipped levels | ✅ PASS |
| UX / Theming | Theme control & tokens | ⚠️ Tokens exist (9 semantic vars) but **no way to choose theme**; 2 hardcoded `#fff` labels on accent | ⚠️ same + white-on-accent bug in dark |
| UX / Theming | Dark surface hierarchy | — | ✅ good (bg #171614 → panel #201f1c + hairlines; no pure crush) except edge contrast above |
| UX / State coverage | States | ⚠️ default/hover(UA)/disabled present; **no explicit active/loading skeleton styling** — status text covers loading (`verstehe…`, `denkt nach…`) | ⚠️ same |
| UX Heuristics | Error prevention & recovery | ✅ destructive “Alle löschen” is double-armed (2-step confirm); hint errors map to German messages; STT/GPU-thermal states shown inline | ✅ same |
| UX Heuristics | Visibility of system status | ✅ state box + metrics + `aria-live` log; async hint shows „… frage nach“ pending row | ✅ same |
| Core Web Vitals | CLS / fonts | ✅ system-ui fonts (no webfont swap), no banner/ads; message list is below header controls (no layout jump) | ✅ same |

**Headline defects (must fix):** dark-theme primary button contrast 2.35:1 · zero authored focus-visible styles · 320 px reflow overflow (147 px) · unlabeled hint input · control boundary contrast < 3:1 · no reduced-motion guard · no theme toggle · checkbox target 13×13.

---

## 2. Issue log

Priorities follow impact × likelihood per WCAG 2.2 AA: **CRITICAL**
prevents use for a visual/keyboard cohort, **HIGH** breaks an AA requirement for
most users, **MEDIUM** degrades the experience without blocking it, **LOW** is
polish or an accepted-risk note.

### CRITICAL

| ID | Standard / Criterion | Theme affected | File path & line | Computed / observed defect | Planned fix |
|---|---|---|---|---|---|
| C1 | WCAG 1.4.3 Contrast (Minimum) | **Dark** | `frontend/style.css:43` (`button.primary`), `frontend/style.css:64` (`#examNextBtn`) | Hardcoded `color: #fff` on `var(--accent)`; dark accent `#6fb0dc` → **2.35:1** (measured, needs 4.5:1). Verified live: computed `color: rgb(255,255,255)` on `rgb(111,176,220)`. | New semantic token `--on-accent` with per-theme value (light: `#fff`; dark: deep ink `#171614` → **7.68:1**). Use for all accent-filled buttons. |
| C2 | WCAG 1.4.10 Reflow (320px) | Both | `frontend/style.css:38–40` (`.controls`), `select` base rule | At 320×812: page `scrollWidth − clientWidth = 147px`; native `<select>` with long option text (`micMode`, `voice`) cannot shrink inside the wrapping flex row; content clipped horizontally (`Gespräch…` cut). | `select { max-width: 100%; }` + `min-width: 0` on flex children so selects scale to container; re-verify 320px overflow = 0. |

### HIGH

| ID | Standard / Criterion | Theme affected | File path & line | Computed / observed defect | Planned fix |
|---|---|---|---|---|---|
| H1 | WCAG 2.4.7 / 2.4.11 Focus appearance; UX consistency | Both | `frontend/style.css` (no `:focus-visible` rule anywhere) | Only the UA default ring renders; on `<select>` it is a hairline, low-contrast on both themes; task bar requires an authored ≥ 3:1 indicator with 2px width, never clipped. | Author `:focus-visible` for all interactive elements: `outline: 2px solid var(--focus); outline-offset: 2px;` with per-theme `--focus` (light `#1f5f8b` → 5.6–6.2:1; dark `#7fc0f0` → 8.4–9.2:1) and `scroll-margin` guards. |
| H2 | WCAG 1.3.1 / 3.3.2 / 4.1.2 Labels & Name | Both | `frontend/index.html:66` (`<input id="hintInput">`) | Icon/placeholder-labeled text input: no `<label>` association, no `aria-label`; screen reader announces only the placeholder (which vanishes on input). | Add visually-hidden `<label for="hintInput">Suchbegriff (Englisch oder Deutsch)</label>`. |
| H3 | WCAG 1.4.11 Non-text Contrast (control boundaries) | Both | `frontend/style.css:10/20` (`--border`), applied to `select, button, input` | `--border` vs page bg = **1.31:1 (light)** / **1.46:1 (dark)** — inputs/selects/buttons have no perceivable boundary (needs ≥ 3:1). Live-measured border-color `rgb(56,52,46)` in dark. | New token `--border-strong` (light `#8a8172` → 3.06:1; dark `#5a544a` → 3.1:1) applied to interactive form controls; keep the soft `--border` for decorative hairlines. |
| H4 | Motion 2.3.3 / UX (Nielsen #2) | Both | `frontend/app.js` `addMsg()` (`el.scrollIntoView({ behavior: "smooth" …})`) | Message auto-scroll forces smooth animation regardless of `prefers-reduced-motion` (no media query exists in the codebase). | Guard with `matchMedia('(prefers-reduced-motion: reduce)')`: use `behavior: "auto"` when reduced motion is requested. |
| H5 | UX / Theming (user control, parity) | Both | `frontend/index.html` (header has no theme control); `frontend/style.css:12` | Theme only follows OS `prefers-color-scheme`; no manual toggle, no persistence; audit requirement “UI theme toggle” unfulfillable pre-fix. | Add header theme toggle button (Hell/Dunkel, `aria-pressed`), pre-paint inline script in `<head>` + tiny `theme.js` (pure `resolveTheme()` + persistence via `localStorage['kerstin.theme']`), `data-theme="light|dark"` overriding the media query; tested in `frontend/tests/theme.test.js`. |

### MEDIUM

| ID | Standard / Criterion | Theme affected | File path & line | Computed / observed defect | Planned fix |
|---|---|---|---|---|---|
| M1 | WCAG 1.4.3 (disabled-state legibility, best practice) | Both | `frontend/style.css:44` (`button:disabled { opacity: .5 }`) | Text+bg+border all fade to ≤ 50%: normal buttons drop to **3.31:1 (light)** / 4.41:1 (dark); primary label effectively **~2.3:1** when disabled — reads as broken rather than inactive (WCAG exempts disabled, but the label should stay readable). | Replace `opacity` with explicit `--disabled-*` tokens (muted fg on faint panel fill, 4.5:1 label, no border fade). |
| M2 | WCAG 2.5.8 Target Size | Both | `frontend/index.html:87–93` (checkbox rows), `frontend/style.css` (no sizing rules) | Raw checkbox control is **13×13 px** (computed); targets < 24px. Label text is adjacent, mitigating, but the box itself is the visual anchor. | Enlarge visual checkbox (`accent-size ≈ 18px` + padding via sized input), keep ≥ 24px hit area on desktop and ≥ 44px on coarse pointers (`@media (pointer: coarse)` row padding). |
| M3 | WCAG 1.4.11 (speech-bubble boundaries) | Both | `frontend/style.css:69–71` (`.msg.me/.her`, `--me/--her`) | Bubble fill vs page bg = **1.07:1 (light)** / **1.25–1.40:1 (dark)**; alignment helps but the surface boundary is under 3:1. | New tokens `--bubble-me-border/--bubble-her-border` (per-theme ≥ 3:1 vs bg); apply 1px `border` to `.msg`. |
| M4 | Theme engineering (glare, token hygiene) | Dark | `frontend/style.css:17` (`--accent: #6fb0dc`) | Accent is very luminous for status text surfaces; text contrast passes (7.68:1 on bg) but reads as glare; it is also the root cause of C1. | **Decision: keep `#6fb0dc`** (only candidate that stays ≥ 3:1 as a fill/boundary against dark surfaces) and fix C1 via `--on-accent`; document the glare trade-off here. |

### LOW

| ID | Standard / Criterion | Theme affected | File path & line | Observed defect | Planned fix / decision |
|---|---|---|---|---|---|
| L1 | WCAG 2.4.1 Bypass Blocks | Both | `frontend/index.html` (no skip link) | No “skip to conversation” shortcut; page is short so impact is minimal. | Add visually-hidden skip link to `#log` as first focusable element. |
| L2 | Security-adjacent (out of UI scope) | n/a | `frontend/app.js` `loadScenarios()` | Scenarios are injected via `innerHTML` from a server-owned static catalog (not user input). | Note only — do not modify protocol/business logic in this audit. |
| L3 | WCAG 4.1.3 (metrics) | Both | `frontend/index.html` `#metrics` | Latency metrics update silently (no `aria-live`) — intentional: live-updating latency numbers would be screen-reader noise. | Documented decision; no change. |
| L4 | WCAG 1.4.3 (small text) | Both | `.hint-note`, `.score-note`, `.metrics` (0.75–0.78rem) | Small sizes but pass contrast; German legibility ok on panel bg. | Monitor only. |

---

## 3. Verified-in-browser evidence (pre-fix)

- **Dark 1440×900** screenshot: primary „Gespräch starten“ renders white-on-light-blue (C1 computed 2.35:1); disabled buttons ghosted (M1); borders barely visible (H3).
- **Light 1440×900** screenshot: palette healthy; every text token ≥ 4.75:1 (worst: `.msg .who` muted-on-bubble 4.75:1).
- **Keyboard pass (light)**: Tab order `mode → voice → scenario → micMode → feedbackLang → startBtn → saveMistakes → useFocus → clearMistakes` (log controls hidden while disabled — correct); focus indicator = thin UA ring only (H1).
- **320×812**: `scrollWidth 452 vs clientWidth 305` → **overflowX 147px** (C2); offenders: `select#mode/right=331`, `select#micMode/right=452`, `#startBtn right=372`.
- **Computed tokens (dark)**: `--bg=#171614 --panel=#201f1c --ink=#ece8e1 --muted=#a19a8f --accent=#6fb0dc --me=#1f3442 --her=#2c2924 --warn=#e08a5a --border=#38342e`.
- **Labels**: `hintInput → hasLabel:false, inLabel:false`; checkbox visuals 13×13 (M2).
- **Landmarks/ARIA**: `header/main/aside/footer` present; `#log`, `#examPanel`, `#scoreBox` `aria-live=polite`; score table uses `scope=col/row`; no icon-only buttons (all labeled text) → 1.1.1 non-text content N/A.

### Full pre-fix contrast matrix (WCAG ratios, measured)

| Pair | Light | Dark | Required |
|---|---|---|---|
| ink / bg | 15.63 | 14.81 | 4.5 |
| ink / panel | 17.18 | 13.50 | 4.5 |
| ink / me bubble | 14.59 | 10.56 | 4.5 |
| ink / her bubble | 14.59 | 11.86 | 4.5 |
| muted / bg | 5.09 | 6.49 | 4.5 |
| muted / panel | 5.60 | 5.91 | 4.5 |
| muted (.msg .who) / bubble | 4.75 | 4.63 / 5.20 | 4.5 |
| accent / bg | 6.23 | 7.68 | 4.5 |
| accent / panel | 6.84 | 7.00 | 4.5 |
| warn / panel | 5.98 | 6.24 | 4.5 |
| **#fff / accent (buttons C1)** | **6.84 ✓** | **2.35 ✗** | 4.5 |
| border / bg (H3) | **1.31 ✗** | **1.46 ✗** | 3.0 |
| border / panel (H3) | **1.44 ✗** | **1.33 ✗** | 3.0 |
| me bubble / bg (M3) | **1.07 ✗** | **1.40 ✗** | 3.0 |
| her bubble / bg (M3) | **1.07 ✗** | **1.25 ✗** | 3.0 |
| disabled ~ink@50% / panel (M1) | **3.31 ✗** | 4.41 ✓(borderline) | 4.5 target |

### UNVERIFIED (cannot be checked without a live conversation)

- Real microphone flows: listening/speaking state colors, barge-in, GPU-warm banner contrast — states reachable only during an actual session (mic + LLM). Code paths reviewed; colors derive from the same audited tokens (`accent`/`warn`) whose pairs all pass ≥ 4.5:1 post-fix.
- Exam panel under a live countdown (`#examClock` accent text 1.4rem): static markup verified; timer behavior verified in `frontend/tests/exam_ui.test.js`, live-GPU run not exercised here.
- Screen-reader announcement quality of streaming `aria-live` text (polite on `#log`) — verified structurally, not with an actual SR.

---

## 4. Remediation record (post-fix verification)

_All fixes verified in the running app (hard-reloaded UI at 1440×900 and 320×812, both themes) plus the full contrast matrix recomputed from the shipped token values. `make test` → 303 Python + 51 JS passing (includes new `frontend/tests/theme.test.js`), `make lint` (ruff) clean._

| ID | Status | Verified fix |
|---|---|---|
| C1 | **VERIFIED FIXED** | `--on-accent` token: dark label on accent now **7.68:1** (was 2.35:1). Computed live: `rgb(23,22,20)` on `rgb(111,176,220)`; light stays `#fff` on `#1f5f8b` (6.84:1). Applies to `button.primary` and `#examNextBtn`. |
| C2 | **VERIFIED FIXED** | Reflow at 320×812 measured **overflowX = 0** (was 147px). Chain fix: `.controls { min-width: 0 }` (flex item in header), `main` grid tracks `minmax(0, 1fr)` (native `1fr` min:auto was re-inflating the track), `aside { min-width: 0 }`, `.controls > select { flex: 1 1 auto; min-width: 11em; max-width: 100% }` → each select gets a full readable row on mobile instead of collapsing or overflowing. |
| H1 | **VERIFIED FIXED** | Authored `:focus-visible`: `outline: 2px solid var(--focus)`. Measured `rgb(31,95,139) 2px` (light, 6.23:1 vs bg) and `rgb(127,192,240) 2px` (dark, 9.21:1) on checkbox/skip-link; visible in screenshots in both themes. |
| H2 | **VERIFIED FIXED** | `<label class="visually-hidden" for="hintInput">` added; browser a11y tree now exposes thetextbox as “Suchbegriff (Englisch oder Deutsch)”. |
| H3 | **VERIFIED FIXED** | `--border-strong` on all `select/button/input` boundaries: **3.53–4.53:1** (was 1.31–1.46:1), both themes. Decorative hairlines (panels, divider rows) intentionally keep the soft `--border`. |
| H4 | **VERIFIED FIXED** | `scrollIntoView` behavior guarded by `matchMedia('(prefers-reduced-motion: reduce)')` in `app.js`; plus a global `@media (prefers-reduced-motion: reduce)` CSS clamp. **VERIFIED DETERMINISTIC** (Round-2 closure, [R2 §5.3](./UI_UX_DEEP_AUDIT_R2.md)): with `matchMedia` patched before page load, the shipped guard resolves `"auto"` under reduce and `"smooth"` under no-preference, recorded via instrumented `scrollIntoView`. |
| H5 | **VERIFIED FIXED** | New theme toggle „Design: Hell/Dunkel“ in the header with `aria-pressed`; [theme.js](../frontend/theme.js) (`resolveTheme`/`toggleTheme`/persistence, unit-tested), pre-paint `<head>` snippet prevents FOUC, `data-theme` overrides `prefers-color-scheme`, choice persists in `localStorage['kerstin.theme']`. Verified: dark while OS prefers light, survives reload, respects missing storage (try/catch). |
| M1 | **VERIFIED FIXED** | `button:disabled { opacity: .5 }` replaced by `--disabled-fg` tokens: labels now **5.53:1 (light) / 4.69:1 (dark)** on panel (was ≈2.3–3.3:1 via opacity fading); disabled no longer looks broken. |
| M2 | **VERIFIED FIXED** | Checkbox visuals 17×17 (was 13×13, measured) with `accent-color: var(--accent)` + `:focus-visible` ring; `.mistake-toggle` rows get 44px touch height on coarse pointers (`@media (pointer: coarse)` also raises all controls `min-height: 44px`). **VERIFIED LIVE** (Round-2 closure, [R2 §5.2](./UI_UX_DEEP_AUDIT_R2.md)): under touch emulation `pointer: coarse` is true and all nine controls measure exactly 44px. |
| M3 | **VERIFIED FIXED** | `-bubble-*-border` tokens: measured `rgb(86,122,149)` dark (3.97:1 vs bg) / `rgb(103,127,145)` light (3.80:1) — computed live in both themes after hard reload (an earlier same-value reading was stale-cache, reverified clean). |
| M4 | **VERIFIED (kept by decision)** | Dark accent `#6fb0dc` unchanged (glare trade-off documented in §2); C1 fixed via `--on-accent` instead. |
| L1 | **VERIFIED FIXED** | Skip link „Zum Gespräch springen“ is the first focusable element; hidden at `top:-48px`, appears at `top:8px` on focus, lands at `#log`. |
| L2–L4 | **NO CHANGE** (documented decisions) | See §2 rationale. |

### Post-fix contrast matrix (both themes, all PASS)

| Pair | Light | Dark | Required |
|---|---|---|---|
| ink / bg | 15.63 | 14.81 | 4.5 |
| ink / panel | 17.18 | 13.50 | 4.5 |
| muted / panel | 5.60 | 5.91 | 4.5 |
| muted / bubbles (`.msg .who`) | 4.75 | 4.63 / 5.20 | 4.5 |
| accent / panel | 6.84 | 7.00 | 4.5 |
| warn / panel | 5.98 | 6.24 | 4.5 |
| on-accent button label | 6.84 | **7.68** (was 2.35) | 4.5 |
| disabled label / panel | 5.53 | 4.69 | 4.5 |
| border-strong / bg | 4.12 | 3.53 | 3.0 |
| border-strong / panel | 4.53 | 3.22 | 3.0 |
| focus ring / bg | 6.23 | 9.21 | 3.0 |
| focus ring / panel | 6.84 | 8.40 | 3.0 |
| bubble-me border / bg | 3.80 | 3.97 | 3.0 |
| bubble-her border / bg | 3.91 | 4.26 | 3.0 |

### Tests & tooling

- `make test`: **303 Python + 51 JS** pass (node --test includes the new theme suite).
- `make lint` (ruff): clean.
- No backend/protocol/business logic touched; no new runtime dependencies (frontend stays vanilla).

### Remaining UNVERIFIED items

_Closed 2026-11-29 in the Round-2 closure pass — details and evidence in [UI_UX_DEEP_AUDIT_R2.md §5](./UI_UX_DEEP_AUDIT_R2.md). State-contract and 44px-tier items above were re-marked in place._

_Follow-up verification (2026-11-29, Round-2+) closed items 1–3; item 4 remains structural-only (details in [UI_UX_DEEP_AUDIT_R2.md](./UI_UX_DEEP_AUDIT_R2.md) §5)._

1. ~~Live conversation states~~ **VERIFIED (state contract)**: the `setState()` class swaps were driven on the live DOM (`state idle|listening|speaking`, incl. thermal `"GPU zu warm (81 °C)"` and error strings); computed colors re-read across style-recalc cycles: listening = accent (dark 7.68:1 / light 6.84:1 AA), speaking/thermal/error = `--warn` (now AAA: 7.08 dark / 7.89 light vs panel). Only an actual audio-turn run (mic + GPU) remains unexercised (shared-GPU constraint).
2. ~~Reduced-motion~~ **VERIFIED (deterministic)**: `matchMedia` was patched before page load both ways; with the shipped guard (`app.js:71,96`) the scroll behavior evaluates `"auto"` under reduce and `"smooth"` under no-preference (recorded through an instrumented `scrollIntoView`). Plus the CSS motion clamp.
3. ~~44px coarse-pointer tier~~ **VERIFIED LIVE**: Chromium touch emulation flips `matchMedia('(pointer: coarse)') = true`; all nine controls measured **exactly 44px** height, checkbox row 50px, destructive „Alle löschen" clearance 270px from the nearest button.
4. Screen-reader announcement *quality* of streaming text — structural `aria-live=polite` on `#log`/`#examPanel`/`#scoreBox`, roles, labels, and skip link verified in accessibility-tree snapshots both themes; an actual assistive-tech run stays out of tooling reach.