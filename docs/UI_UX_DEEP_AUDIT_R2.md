# UI/UX Deep Audit — Round 2 (Aggressive Hardening)

_Created: 2026-11-29 · Auditor: Copilot (VS Code) · Scope: `frontend/` · Builds on [UI_UX_COMPLIANCE_AUDIT.md](./UI_UX_COMPLIANCE_AUDIT.md) (Round 1)_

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

- `window.matchMedia` was patched *before* page load in two runs; the app captured the state at startup and the shipped expression ([app.js:96](../frontend/app.js)) resolved to:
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
