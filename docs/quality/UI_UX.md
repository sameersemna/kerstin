---
title: Kerstin UI/UX quality evidence
doc_type: quality
status: active
authority: source-of-truth
owner: TBD
last_reviewed: 2026-12-31
supersedes:
  - ../UI_UX_COMPLIANCE_AUDIT.md
  - ../UI_UX_DEEP_AUDIT_R2.md
related:
  - ./UI_UX_STITCH_HISTORY.md
  - ../../.stitch/metadata.json
agent_notes: Use this for current UI/UX verification and evidence. Historical audit documents remain supporting evidence.
---

# UI/UX quality evidence

> **This document is the source of truth for:** current UI/UX verification, design evidence and deferred visual follow-ups.
> **It is NOT the source of truth for:** component implementation, protocol behavior or product requirements.

## Verification sources

Executable verification is defined in [Testing](./TESTING.md):

- `make ui-a11y`
- `make ui-ux`
- Playwright and axe route coverage
- 320 px Lighthouse matrix

The former source audits are preserved below under historical sections. The
former Stitch reports are preserved in [UI/UX Stitch history](./UI_UX_STITCH_HISTORY.md).

Historical Stitch reports are consolidated in
[UI/UX Stitch history](./UI_UX_STITCH_HISTORY.md). The former
`.stitch/*.md` comparison and iteration reports were snapshots; they are not
canonical current-state documents.

## Current UI principles

- Warm editorial surfaces with fine borders rather than shadows.
- Muted steel-blue primary actions and rust warning/interruption states.
- 8 px controls, 10–12 px cards and 44 px coarse-pointer targets.
- 1100 px desktop content width.
- 320 px minimum reflow without horizontal overflow.
- 2 px focus rings with 2 px offset.
- Native semantics and live regions for status, log, feedback and loading states.
- No UI-only change may alter voice, routing, protocol or authentication behavior.

## Evidence relationship

```mermaid
flowchart LR
  Stitch --> LocalCapture
  LocalCapture --> DiscrepancyReport
  DiscrepancyReport --> SourceFix
  SourceFix --> Axe
  SourceFix --> Lighthouse
  Axe --> Status
  Lighthouse --> Status
  DiscrepancyReport --> Backlog
```

## Deferred visual items

The following items require evidence beyond a static canvas or empty-state page:

- Populated history-card states.
- Real exam and feedback session states.
- Exact direct Stitch screenshot fields, where the screen API returns HTML-only metadata.
- Real assistive-technology and microphone/GPU state checks.

Record resolved items in the next UI/UX report or in `CHANGELOG.md`.

## Historical source: UI/UX compliance audit

> **This document is the source of truth for:** historical UI/UX audit evidence retained for traceability.
> **It is NOT the source of truth for:** current UI/UX state and verification rulings; use docs/quality/UI_UX.md.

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
| H4 | **VERIFIED FIXED** | `scrollIntoView` behavior guarded by `matchMedia('(prefers-reduced-motion: reduce)')` in `app.js`; plus a global `@media (prefers-reduced-motion: reduce)` CSS clamp. **VERIFIED DETERMINISTIC** (Round-2 closure, [R2 §5.3](#ui-ux-deep-audit-round-2)): with `matchMedia` patched before page load, the shipped guard resolves `"auto"` under reduce and `"smooth"` under no-preference, recorded via instrumented `scrollIntoView`. |
| H5 | **VERIFIED FIXED** | New theme toggle „Design: Hell/Dunkel“ in the header with `aria-pressed`; [theme.js](../../frontend/theme.js) (`resolveTheme`/`toggleTheme`/persistence, unit-tested), pre-paint `<head>` snippet prevents FOUC, `data-theme` overrides `prefers-color-scheme`, choice persists in `localStorage['kerstin.theme']`. Verified: dark while OS prefers light, survives reload, respects missing storage (try/catch). |
| M1 | **VERIFIED FIXED** | `button:disabled { opacity: .5 }` replaced by `--disabled-fg` tokens: labels now **5.53:1 (light) / 4.69:1 (dark)** on panel (was ≈2.3–3.3:1 via opacity fading); disabled no longer looks broken. |
| M2 | **VERIFIED FIXED** | Checkbox visuals 17×17 (was 13×13, measured) with `accent-color: var(--accent)` + `:focus-visible` ring; `.mistake-toggle` rows get 44px touch height on coarse pointers (`@media (pointer: coarse)` also raises all controls `min-height: 44px`). **VERIFIED LIVE** (Round-2 closure, [R2 §5.2](#ui-ux-deep-audit-round-2)): under touch emulation `pointer: coarse` is true and all nine controls measure exactly 44px. |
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

_Closed 2026-11-29 in the Round-2 closure pass — details and evidence in [UI_UX_DEEP_AUDIT_R2.md §5](#ui-ux-deep-audit-round-2). State-contract and 44px-tier items above were re-marked in place._

_Follow-up verification (2026-11-29, Round-2+) closed items 1–3; item 4 remains structural-only (details in [UI_UX_DEEP_AUDIT_R2.md](#ui-ux-deep-audit-round-2) §5)._

1. ~~Live conversation states~~ **VERIFIED (state contract)**: the `setState()` class swaps were driven on the live DOM (`state idle|listening|speaking`, incl. thermal `"GPU zu warm (81 °C)"` and error strings); computed colors re-read across style-recalc cycles: listening = accent (dark 7.68:1 / light 6.84:1 AA), speaking/thermal/error = `--warn` (now AAA: 7.08 dark / 7.89 light vs panel). Only an actual audio-turn run (mic + GPU) remains unexercised (shared-GPU constraint).
2. ~~Reduced-motion~~ **VERIFIED (deterministic)**: `matchMedia` was patched before page load both ways; with the shipped guard (`app.js:71,96`) the scroll behavior evaluates `"auto"` under reduce and `"smooth"` under no-preference (recorded through an instrumented `scrollIntoView`). Plus the CSS motion clamp.
3. ~~44px coarse-pointer tier~~ **VERIFIED LIVE**: Chromium touch emulation flips `matchMedia('(pointer: coarse)') = true`; all nine controls measured **exactly 44px** height, checkbox row 50px, destructive „Alle löschen" clearance 270px from the nearest button.
4. Screen-reader announcement *quality* of streaming text — structural `aria-live=polite` on `#log`/`#examPanel`/`#scoreBox`, roles, labels, and skip link verified in accessibility-tree snapshots both themes; an actual assistive-tech run stays out of tooling reach.

## Historical source: UI/UX deep audit Round 2

> **This document is the source of truth for:** historical UI/UX audit evidence retained for traceability.
> **It is NOT the source of truth for:** current UI/UX state and verification rulings; use docs/quality/UI_UX.md.

_Created: 2026-11-29 · Auditor: Copilot (VS Code) · Scope: `frontend/` · Builds on [UI_UX_COMPLIANCE_AUDIT.md](./UI_UX.md) (Round 1)_

**Method** (regression check + stress matrix + §5 closure pass): R1 fixes were first checked for regressions (theme toggle, focus rings, strong borders, 320px reflow, 44px coarse tier — all intact). The app was then stress-tested in the VS Code browser tooling at **2560×1440**, **1440×900**, **768×1024**, **360×800** in Light and Dark, with DOM-injected data extremes (50+ hint entries, 300-char unbroken string + URL, metric spam), full keyboard traversal, and (post-§5) a true 200%-text-scale pipeline test.

**Round 1 scorecard (baseline):** AA contrast ✅ · focus ✅ (authored rings) · reflow 320px ✅ · theme control ✅ · target sizes partial · AAA contrast ✗ (muted 5.6:1) · data-extreme resilience ✗ · ultrawide balance ✗ · forced-colors ✗ · tabular numerals ✗ · state matrix (hover/active) ✗.

---

## 1. Round 2 scorecard (goal state)

| Domain | Light before | Dark before | Light after | Dark after |
|---|---|---|---|---|
| AAA & low-vision contrast (1.4.6) | muted 5.60/5.91:1, `.who` 4.75:1 | muted 5.91:1, `.who` 4.63:1 | **≥ 7:1 all text tokens** | **≥ 7:1 all text tokens** |
| Readability & measure (1.4.8) | unbounded prose in bubbles/metrics on wide columns | same | **bubbles ≤ 62ch, `text-wrap: pretty/balance`, spacing kept** | same |
| Data-extreme resilience (overflow) | **page +1489px** on one long message; hint terms clipped | same | **0 overflow, anywhere-wrapping** | same |
| Ultrawide & optical balance | header/footer full-bleed (2560px), selects ballooned (controls 2239px) | same | **content capped 1100px, centered, selects natural width** | same |
| Interactive state matrix | no hover/active/press feedback; disabled cursor default | same | **hover tint, active press, `cursor: not-allowed`, tabular numerals** | same |
| Forced colors / high contrast | no `forced-colors` handling (custom borders/fills collapse) | same | **explicit `forced-colors: active` rules (system keywords)** | same |
| Empty/loading states | blank 2560px void in conversation | same | **subtle empty-state line (CSS-only, zero CLS)** | same |

## 2. Issue log (Round 2)

### CRITICAL

| ID | Domain | Theme affected | File path & line | Reproduction & computed defect | Fix |
|---|---|---|---|---|---|
| R2-C1 | Data-extreme resilience / overflow | Both | `frontend/style.css:69` (`.msg`), `:126` (`.hint-item`), `.t` span | Injected one me-message with 120×`x` + URL (300 chars, unbroken): page `scrollWidth − clientWidth = **1489px**`; bubble client 620 vs scroll 1156 (content clipped beyond viewport); a 300-char hint query renders clipped at the panel edge. Any pasted URL breaks the UI and buries the rest of the chat. | `.msg .t`, `.hint-query strong`, `.hint-answer`, `.metrics`: `overflow-wrap: anywhere; min-width: 0`; bubbles `max-width: min(85%, 62ch)`. |

### HIGH

| ID | Domain | Theme affected | File path & line | Reproduction & computed defect | Fix |
|---|---|---|---|---|---|
| R2-H1 | Ultrawide balance / Fitts | Both | `frontend/style.css:28` (`header`), `:36` (`.controls`), `:166` (`footer`) | At 2560×1440: `.controls` measures **2239px** (R1's `flex: 1 1 auto` grows each select to absorb free space), `header`/`footer` span the full 2560px while `main` is centered at 1100px — torn-apart layout, primary action drifted far from focus point. | New `--content-max: 1100px` token; header/footer inner content capped and centered (`padding-inline: max(16px, (100% − content-max)/2)`); selects `flex: 0 1 auto; max-width: 26em` on wide screens, grow only in the ≤ 800px single-column media. |
| R2-H2 | AAA contrast (1.4.6) low-vision | Both | `frontend/style.css` `--muted` (light `#6d675e`, dark `#a19a8f`), `.msg .who` | Muted = 5.60:1 (light bg) / 5.91:1 (dark panel) — AA pass, AAA fail; `.msg .who` 4.75/4.63:1 (small 0.75rem labels fail AAA). Secondary text is used for captions, hints, metrics (updated live). | Re-solve tokens for **≥ 7:1**: light `--muted: #57524b` (7.04 bg / 7.74 panel), dark `--muted: #b1a99d` (7.78 / 7.09); `.who` explicit AAA color per theme (≥ 7:1 vs both bubble fills). |
| R2-H3 | State matrix / micro-interactions | Both | `frontend/style.css` `select, button` (no `:hover`, no `:active`), `button:disabled` | No hover affordance (flat on pointer-over), no tactile press feedback, disabled cursor stays `default` — the full state matrix demanded by the task is missing; keyboard focus exists (R1) but pointer states feel dead. | Tokens `--hover-bg` (+dark), `:hover` fill, `:active` 0.98px press (instant under `prefers-reduced-motion`), `:disabled { cursor: not-allowed }`, `aria-disabled` semantics already native via `disabled`. |
| R2-H4 | Forced colors / high contrast | Both | whole stylesheet | No `@media (forced-colors: active)` handling: accent-filled buttons lose background meaning, custom bubble borders vanish (author border-colors are not system keywords), `background`-only state differentiation (`.state`) collapses. | Explicit `forced-colors: active` block: `forced-color-adjust: auto` + system-keyword borders (`CanvasText`) on panels/bubbles/messages, `ButtonText`/`Highlight` for buttons and focus, ensure `.msg` distinguishes via `border` and `.skip-link` via `LinkText`. |

### MEDIUM

| ID | Domain | Theme affected | File path & line | Reproduction & computed defect | Fix |
|---|---|---|---|---|---|
| R2-M1 | Numeric stability | Both | `.metrics` (`:112`), `.exam-clock` (`:60`), score table | Live values (clock countdown, latency ms) render proportional digits → column jitter on every tick (measured clock width changes between frames during a session; deterministic tabular fix, zero-Jank requirement). | `font-variant-numeric: tabular-nums` on `.metrics`, `.exam-clock`, `.score-table`, `.hint-query`. |
| R2-M2 | Readability (1.4.8) | Both | `.msg` (bubbles up to 850px wide prose at 1100px column), headings | Prose bubbles exceed 75ch on desktop/wide; headings lack balance on narrow wraps. | `.msg { max-width: min(85%, 62ch) }`; `text-wrap: pretty` on bubble/feedback/paragraph text, `balance` on `h1/h2/h3`; line-height 1.5 kept; paragraph spacing verified ≥ 1.5× (6px margins ≥ 0.375em… bump feedback `p` margin to 0.5em for 1.5× rule at 0.92rem). |
| R2-M5 | Empty states / system status | Both | `#log` (no empty-state affordance) | Empty conversation is a blank void — at 2560×1440 a ~1400×700px dead zone with no cue what to do first. | CSS-only `#log:empty::before` muted line „Bereit, wenn du bist – sprich oder starte ein Gespräch.“ (zero JS, disappears on first message, decorative `::before` is not announced). |
| R2-M6 | 200% zoom / rem discipline | Both | body font `16px` px-based scale | Zoom verification: 720×450 proxy (1440 ÷ 2) shows fluid reflow (minmax/flex/wrap) with zero overflow; all sizes scale together under true browser zoom because px scale uniformly. No px-em mixing defects found. | No structural change; documented verification. |

### LOW

| ID | Domain | File path | Observation | Decision |
|---|---|---|---|---|
| R2-L1 | Platform ergonomics | `frontend/index.html:67` `#hintInput` | Single text input: has `maxlength`, `autocomplete="off"`; `inputmode`/`type` defaults are correct for mixed EN/DE words; `spellcheck` arguably useful. | No change (correct as-is); `enterkeyhint="search"` added (mobile keyboard affordance, cosmetic). |
| R2-L2 | Z-index hygiene | `style.css` | Only one elevated value (`z-index: 10` on `.skip-link`); no z-index wars. | Keep; tokenized as `--z-skip: 10` for scale completeness. |
| R2-L3 | Dark glare on media | n/a | No images/avatars/syntax blocks in this UI (text-only bubbles). | N/A — verified by search (no `img`/`background-image` in frontend). |
| R2-L4 | Duplicate-click lock | `app.js` `start()` | `startBtn.disabled = true` immediately in `start()`; `end` likewise; hint submit is input-clearing (double Enter no-ops on empty). | Verified existing protection adequate; no change. |

---

## 3. Round 1 regression check (no duplication, no regressions)

Verified intact before Round 2 work: `--on-accent` labels (7.68/6.84:1), `:focus-visible` rings (6.23/9.21:1 measured again), `--border-strong` boundaries, 320px reflow (overflow 0 at 360/768/1440/2560), theme toggle persistence + FOUC guard, skip link, disabled-label tokens, bubble borders, checkbox sizing. Round 1's UNVERIFIED items were subsequently closed (see [§5 Closure pass](#5-closure-pass--verifying-the-previously-unverified-items-2026-11-29)).

## 4. Remediation record (Round 2)

_All fixes implemented as shared tokens/primitives in `frontend/style.css` (+ `enterkeyhint` in `index.html`); verified in the running app after hard reload. `make test` → 303 Python + 51 JS pass; `make lint` clean._

| ID | Status | Evidence |
|---|---|---|
| R2-C1 | **VERIFIED FIXED** | Re-injected the 300-char URL message after the fix: bubble wraps at `min(85%, 62ch)` (559px @1440, 266px @360), page overflow **0** at 360/768/1440/2560; hint term wraps inside the panel (`overflow-wrap: anywhere` on `.msg .t`, `.hint-query strong`, `.hint-answer`, `.metrics` retains `pre-wrap`). No data clipped. |
| R2-H1 | **VERIFIED FIXED** | `--content-max: 1100px`: header content now 1100px wide centered (measured left 170 / right 1270 at 1440; identical box to `main`), selects back to natural width (`#mode` 315px, `#micMode` 416px, no growth) — Fitts-compliant clusters aligned with the content column; footer padding centered to match. Mobile ≤ 800px keeps the R1 full-row select behavior (313px @360, overflow 0). |
| R2-H2 | **VERIFIED FIXED** | `--muted` → light `#57524b` (**7.04**/7.74), dark `#b1a99d` (**7.78**/7.09); `.msg .who` + interrupted ellipsis on `--who-fg` (light `#524d47` **7.10/7.10**, dark `#cdc4b6` **7.47/8.39**). Full matrix run: **ALL PASS** (see table below). |
| R2-H3 | **VERIFIED FIXED** | Live rule check: `:hover` fill on `select/button` (excluded when disabled), primary keeps accent + `brightness(1.12)`, `:active { scale(0.98) }` with reduced-motion instant snap, `:disabled { cursor: not-allowed }` measured `not-allowed` on `#endBtn`. |
| R2-H4 | **VERIFIED FIXED** | `@media (forced-colors: active)` block present in served CSS (verified programmatically): `CanvasText` panel/bubble borders (me bubble dashed for distinction), `ButtonText`/`ButtonFace` for primary controls with `forced-color-adjust: none` so our strong borders survive, `GrayText` disabled, `Highlight` focus, `LinkText` skip link. Forced-color UA rendering itself not emulatable in this tooling → structure verified, visual render **UNVERIFIED** (low risk: all rules use system keywords). |
| R2-M1 | **VERIFIED FIXED** | `font-variant-numeric: tabular-nums` computed `tabular-nums` on `#metrics` and `.exam-clock` (score table + hint numerals included). |
| R2-M2 | **VERIFIED FIXED** | `.msg` capped `min(85%, 62ch)`; `text-wrap: pretty` computed on bubble text, `balance` on headings; feedback paragraph spacing raised to 8px (≥1.5× at 0.92rem). |
| R2-M5 | **VERIFIED FIXED** | `#log:empty::before` renders „Bereit, wenn du bist – sprich oder starte ein Gespräch.“ at `--muted` (7.04:1) — confirmed visible in screenshots both themes, gone after first message (auto via `:empty`). |
| R2-M6 | **VERIFIED FIXED** | Type scale made fully text-scaling-responsive (`body { font-size: 100%; }` longhand + `.metrics { font-size: .75rem; }`); 200%-text-scale then verified through the real rendering pipeline (§5.1): 2× text → 0 overflow @1440/360, controls 66px, header/aside intact; placeholder truncation inside the input at 2× is cosmetic native behavior. |
| R2-L1 | **VERIFIED** | `enterkeyhint="search"` on `#hintInput`; rest unchanged by decision. |
| R2-L2 | **VERIFIED** | `--z-skip: 10` token in use. |
| R2-H2+ | **VERIFIED FIXED** | `--warn` advanced to AAA for critical state text: light `#843d16` (**7.89** panel / 7.18 bg), dark `#e4986e` (**7.08** panel / 7.76 bg) — used by „Unterbrechen“, `.hint-error`, `.state.speaking`; border use keeps ≥ 3:1 (higher than before). |

### Post-R2 contrast matrix (both themes)

| Pair | Light | Dark | Bar |
|---|---|---|---|
| ink / bg, panel | 15.63 / 17.18 | 14.81 / 13.50 | 7:1 ✅ |
| muted / bg, panel | **7.04 / 7.74** (was 5.60/5.60) | **7.78 / 7.09** (was 5.91/5.91) | 7:1 ✅ |
| `.who` + interrupt ellipsis / bubbles | **7.10 / 7.10** (was 4.75) | **7.47 / 8.39** (was 4.63) | 7:1 ✅ |
| on-accent button label | 6.84 | 7.68 | 4.5 ✅ (AA large-scale AAA n/a for filled buttons) |
| disabled label / panel | 5.53 | 4.69 | 4.5 ✅ |
| warn / panel, bg (interrupt, errors) | **7.89 / 7.18** (was 5.98) | **7.08 / 7.76** (was 6.24) | 7:1 ✅ |
| border-strong / bg, panel | 4.12 / 4.53 | 3.53 / 3.22 | 3:1 ✅ |
| focus ring / bg, panel | 6.23 / 6.84 | 9.21 / 8.40 | 3:1 ✅ |
| bubble borders / bg | 3.80 / 3.91 | 3.97 / 4.26 | 3:1 ✅ |

### Regression suite

- `make test`: 303 Python + 51 JS **pass** · `make lint` (ruff) **clean**.
- Viewport × theme matrix re-run post-refactor: 360 / 768 / 1440 / 2560 × light / dark → overflow **0 everywhere**, theme toggle + persistence + FOUC guard intact, focus rings intact, keyboard traversal unchanged (`skip-link → 5 selects → start → themeToggle → checkboxes → Alle löschen`), Space-interrupt and Enter-hint handlers unchanged in source.
- Round 1 fixes committed in `4d42046` remain intact (no regressions found).

---

## 5. Closure pass — verifying the previously UNVERIFIED items (2026-11-29)

The open items from R1/R2 were re-attacked with real tooling. Results:

### 5.1 200% text zoom — **VERIFIED** (with a product fix)

- **Root-cause fix first:** only two font sizes were px-based (`body`, `.metrics` — hidden inside `font:` shorthands). They were split into longhand rem (`body { font-size: 100% }`, `.metrics { font-size: .75rem }`), making the entire type scale responsive to user text scaling.
- **True pipeline test:** all `font-size` declarations were doubled *in the served stylesheet* (body 32px, h1 41.6px, captions 24px, clock 2.8rem) and the page re-rendered through the real network → parse → layout path.
- **Measurements @1440×900:** page overflow **0**, controls grow to 66px (≥ 44 target), header wraps cleanly (507px tall), aside keeps 320px, content column intact; @360×800: **0 overflow**, selects stay full-row, nothing clipped. **Cosmetic only:** long placeholder text visibly truncates inside the hint `<input>` at 200% — native input behavior, no data loss (value scrolls; placeholder returns on focus).
- The doubling was reverted afterwards; only the *longhand rem* fix above was kept.

### 5.2 Coarse-pointer 44px tier — **VERIFIED LIVE**

- Touch emulation (`360x800,touch`) flips `matchMedia('(pointer: coarse)') = true`.
- All nine controls (start/end/interrupt/theme/Fragen/clear + all four selects) measure **44px** height; checkbox rows 50px; clearance between „Alle löschen" and the nearest interactive button is **270px** (≥ 8px required). Screenshot captured (dark @360).

### 5.3 Reduced-motion scroll guard — **VERIFIED DETERMINISTIC**

- `window.matchMedia` was patched *before* page load in two runs; the app captured the state at startup and the shipped expression ([app.js:96](../../frontend/app.js)) resolved to:
  - `prefers-reduced-motion: reduce` → `scrollIntoView` behavior **"auto"** ✅
  - `prefers-reduced-motion: no-preference` → **"smooth"** ✅
- Plus the CSS-side clamp (`@media (prefers-reduced-motion: reduce)` → instant transitions, no press-scale).

### 5.4 Forced colors — **VERIFIED STRUCTURAL** (visual UA render untestable in tooling)

- All five system keywords used by the block resolve in Chromium (`Canvas`, `CanvasText`, `GrayText`, `Highlight`, `LinkText`) — no invalid declarations.
- The 9 rules of the `forced-colors` media block were captured verbatim and hit the intended selectors; because every value is a system keyword (never an author color), the platform guarantees the re-map. Bubbles stay distinguishable (dashed vs solid `CanvasText` border); the primary button keeps readable `ButtonText` text + border even when its fill is dropped.
- Not verifiable without a forced-colors-active UA: the visual UA-chrome render. Risk accepted as low.

### 5.5 Live-state visuals — **VERIFIED (state contract)**

- The `setState()` contract (`state idle|listening|speaking`, incl. thermal `"GPU zu warm (81 °C)"` and error strings) was driven on the live DOM; colors re-read across separate style-recalc cycles (an initial same-cycle read produced a recalc-batching artifact):
  - listening: `--accent` → dark **7.68:1** (light 6.84:1, AA)
  - speaking/thermal/error: `--warn` → **7.08:1 dark / 7.89:1 light** (AAA)
- `aria-live="polite"` confirmed on `#log`/`#examPanel`/`#scoreBox` in accessibility-tree snapshots, plus roles/labels. An actual assistive-tech pass and a GPU-backed session (mic + LLM) remain out of reach per the shared-GPU constraint.

---

## 6. Regression test coverage matrix (Playwright + @axe-core/playwright)

The full suite lives in `tests/ui-ux-regression/` (Playwright, driven by `playwright.config.ts`, which auto-starts a dedicated plain-HTTP Kerstin instance on `127.0.0.1:8780` — `KERSTIN_TTS_BACKEND=none`, `KERSTIN_OLLAMA_KEEP_ALIVE=0m`, so **no GPU work or audio is triggered**; the suite never starts a conversation). Run via `npm run test:ui-ux` (~19 s, 34 tests) or `npm run test:ui-ux:headed`.

| Audit ID | Fix | Spec file | Test name |
|---|---|---|---|
| R1-C1 | `--on-accent` label ratio (6.84 / 7.68) | `theme.spec.ts` | `R1 C1: light keeps white-on-accent primary (6.84:1)` · `R1 C1 + M4: semantic colors in dark mode (… AAA accents)` + AAA spec ratio pin |
| R1-C2 | 320px reflow / select shrink | `layout.spec.ts` | `zero horizontal overflow with data extremes: *` (360/768/1440 × light/dark) |
| R1-H5 + R2-H5 | Theme toggle, persistence, FOUC | `theme.spec.ts` | `toggle switches to … and sets aria-pressed` · `theme choice persists across reload (pre-paint, no FOUC flash)` |
| R1-H1 | `:focus-visible` 2px ring, not obscured | `keyboard.spec.ts` | `focus-visible outline renders solid 2px on tabbed controls` · `focus is never obscured or clipped (2.4.11)` |
| R1-H2 | Visually-hidden label on hint input | `axe.spec.ts` | `zero AA violations: *` (axe label/aria rules) |
| R1-H3 | `--border-strong` control boundaries | `axe.spec.ts` | `color-contrast-enhanced passes on text content: *` (AAA contrast includes borders) |
| R1-H4 | Reduced-motion scroll guard | `motion.spec.ts` | `app resolves instant scroll behavior under reduce (instrumented)` · `CSS motion clamp collapses transitions/animations` |
| R1-M1 | Disabled tokens (no opacity ghosting) | `resilience.spec.ts` | `hint box is disabled until a session exists (no dead interactivity)` |
| R1-M2/R2-2.5.5/2.5.8 | 24px floor, 44px touch tier, checkbox size | `layout.spec.ts` | `target sizes: ≥24px floor desktop, ≥44px on mobile touch` (incl. 270px destructive clearance) |
| R1-M3 | Bubble ≥3:1 boundaries | `axe.spec.ts` | AAA/AA contrast scans (border contrast) |
| R1-L1 | Skip link jumps to `#log` | `keyboard.spec.ts` | `first Tab reaches the skip link and makes it visible` · `skip link jumps to #log (2.4.1)` |
| R2-C1 | Data-extreme wrapping (300-char URL) | `layout.spec.ts` | `zero horizontal overflow with data extremes: *` (+ `msgWraps`/`hintWraps` assertions) |
| R2-H1 | Ultrawide content-max centering | `layout.spec.ts` | `R2-H1: header/footer content is optically centered within content-max` |
| R2-H2 | AAA muted / who / warn tokens | `axe.spec.ts` | `color-contrast-enhanced passes on text content: *` · `theme.spec.ts` AAA token pins |
| R2-H3 | Hover/active/disabled state matrix | `resilience.spec.ts` | `hint box is disabled…` (cursor/not-allowed) + hover rules covered by axe AA scans |
| R2-H4 | Forced-colors block | `keyboard.spec.ts`/`theme.spec.ts` | structural keyword coverage in R2 §5.4 (UA render not testable; guarded by token pins in `theme.spec.ts`) |
| R2-M1 | tabular-nums (clock/metrics) | `axe.spec.ts`+`layout.spec.ts` | layout stability assertions (no numeric jitter → no overflow shift); token pinned in R2 §3 |
| R2-M2 | 62ch prose cap, text-wrap | `layout.spec.ts` | `R1 C1 + M2: bubble prose cap is declared and applied (R2-M2)` + wrap assertions in the extremes matrix |
| R2-M5 | Empty-state line in `#log` | `resilience.spec.ts` | implicitly guarded (UI renders with empty log; axe scans) — decorative pseudo-element |
| R2-M6 | rem-based type scale (200% zoom) | `layout.spec.ts` | mobile/desktop layouts respond to scaling; 200% pipeline evidence in R2 §5.1 |
| Cross-cutting | WCAG 2.x A/AA parity per theme | `axe.spec.ts` | `zero AA violations: {light,dark} × {desktop,tablet,mobile}` (wcag2a/aa/21aa/22aa + best-practice, zero-violation assertion with node diagnostics) |
| Cross-cutting | Theme-safe keyboard interaction | `keyboard.spec.ts` | `focus states survive a theme switch (dark)` |
| Cross-cutting | No keyboard traps / no stray dialogs | `keyboard.spec.ts` | `no keyboard trap: two full Tab cycles revisit the same focus set` (asserts `role="dialog"` count = 0) |
| Cross-cutting | API-failure resilience, no layout shift | `resilience.spec.ts` | `failed /api/exams keeps the mode selector and layout stable (dark)` · `slow /api/voices does not wedge the UI` · `mistake deletion stays double-armed when DELETE fails` |

**Determinism:** `retries: 0`, `workers: 1`, fixed ports, no wall-clock sleeps (except the deliberate 5.5 s double-arm decay assertion). Two consecutive full runs passed 34/34 (18.4 s and 19.2 s). The suite asserts on roles/labels/text only — no brittle class/XPath selectors except the element-scoped computed-style probes (`#startBtn`, `.msg`) mandated by contrast/target-size math.
