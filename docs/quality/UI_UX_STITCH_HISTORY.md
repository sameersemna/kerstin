---
title: Stitch UI/UX history
doc_type: quality
status: deprecated
authority: supporting
owner: TBD
last_reviewed: 2026-12-31
supersedes:
  - ../../.stitch/comparison-report-2026-12-30-round-2.md
  - ../../.stitch/comparison-report-2026-12-30.md
  - ../../.stitch/iteration-10-long-horizon-report.md
  - ../../.stitch/iteration-10b-long-horizon-report-2026-12-31.md
  - ../../.stitch/iteration-10c-long-horizon-report-2026-12-31.md
  - ../../.stitch/visual-comparison-2026-12-31-d2.md
  - ../../.stitch/visual-comparison-2026-12-31.md
related:
  - ./UI_UX.md
  - ../../.stitch/metadata.json
agent_notes: Supporting snapshot history. Use docs/quality/UI_UX.md for current UI/UX rulings.
---

# Stitch UI/UX history

> **This document is the source of truth for:** consolidated historical Stitch comparison and redesign reports.
> **It is NOT the source of truth for:** current UI/UX verification status or source-of-truth implementation decisions.

This file preserves the text of the former `.stitch/*.md` comparison and iteration reports.
PNG and JSON assets remain under `.stitch/`.


## Source: comparison-report-2026-12-30-round-2.md

> **This document is the source of truth for:** the historical Stitch or visual-comparison evidence: Stitch vs local visual comparison — round 2.
> **It is NOT the source of truth for:** current canonical UI/UX verification and decisions; use docs/quality/UI_UX.md.

## Summary

Local implementation and available Stitch canvas fallbacks are close in structure.
The remaining differences are mostly header density, mobile action placement,
history card density and the lack of individual screenshot URLs for several
Stitch screens.

| Feature | Dimension | Local value | Stitch reference value | Severity |
|---|---|---|---|---|
| Main desktop | Header layout | Full setup/select row plus action/secondary groups | Compact session summary with fewer visible controls | Medium |
| Main desktop | Sidebar | State, hint, mistake, history and local status cards | Status, hint and optional settings cards in an 8/12 split | Low |
| Main mobile | Action placement | Action buttons are in the header/group flow | Bottom-safe action area with start/end/interrupt actions | Medium |
| Main mobile | Setup density | Open/collapsible setup details at 320 px | Compact one-line session summary with expandable setup | Low |
| History desktop | Card hierarchy | Existing bordered cards, search and detail/actions | Search panel and clearly grouped session/export/delete actions | Low |
| History mobile | Card/actions | Existing card and 44 px controls | Structured search/card/action hierarchy with safe separation | Low |
| Login desktop | Card/fields | Existing centered card and theme toggle | Similar centered card with cleaner header/status hierarchy | Low |
| Metrics desktop | Status/table | Status strip plus counter table | Status summary and real counter table | Low |
| Exam desktop | Phase/task layout | Existing exam panel and countdown | 8/12 task card plus phase sidebar and countdown | Medium |
| Feedback desktop | Layout | Feedback/score content moved into conversation column | Separate observations/estimate surfaces | Medium |
| Privacy/Impressum/AI | Reference availability | Local screenshots match local copy and structure | Individual Stitch screenshot fields unavailable; canvas/HTML fallback used | Low/deferred |

## Verification notes

- Individual Stitch screenshot URLs were unavailable in `get_screen`;
  `screenshot: {}` was returned. Canvas previews and existing `.stitch/designs/`
  artifacts were used as degraded references.
- The local server was plain HTTP on `127.0.0.1:8781` for this comparison.
- Main/history/login/metrics/legal local screenshots are saved in
  `.stitch/local/`.
- The main and history after-fix screenshots are saved as
  `main-desktop-after.png`, `main-mobile-after.png`,
  `history-desktop-after.png`, and `history-mobile-after.png`.

## Applied fixes

- Added a mobile sticky header and safe-area-aware action spacing so primary
  session controls remain reachable without covering destructive controls.
- Collapsed desktop setup controls behind a compact session-summary control
  while preserving access to every existing setting.
- Retained the feedback/estimate and responsive score-table hierarchy in the
  existing conversation column.
- Retained the history, login, metrics and legal surfaces on existing CSS
  tokens and preserved existing handlers/routes.

## Remaining deferred items

- Individual Stitch screenshot URLs for exam, feedback and legal pages.
- Low-severity canvas-fallback typography and shadow differences.

## Final verification

- Local desktop/mobile final captures saved under `.stitch/local/`.
- `make test`: 350 Python and 57 JavaScript tests passed.
- `make lint`: passed.
- `make ui-a11y`: all seven 320 px pages scored 100.
- `make ui-ux`: all 40 Playwright/axe tests passed.
- No remaining High/Medium discrepancy was identified in the available idle
  main, history, login and metrics captures.

## Source: comparison-report-2026-12-30.md

> **This document is the source of truth for:** the historical Stitch or visual-comparison evidence: Stitch vs local visual comparison.
> **It is NOT the source of truth for:** current canonical UI/UX verification and decisions; use docs/quality/UI_UX.md.

Reference assets: saved `.stitch/references/` canvas fallbacks and
`.stitch/local/` page captures. Individual Stitch screenshot URLs were
unavailable for some screens, so those rows are marked low or deferred.

| Feature | Dimension | Local value | Stitch reference value | Severity |
|---|---|---|---|---|
| Main desktop | Header density | Five setup/select controls plus three actions wrap in one header row | Compact session summary plus speaker/settings and action buttons | Medium |
| Main desktop | Sidebar hierarchy | Status, hint, mistake, history, feedback and score panels in one column | Status card, latency card and hint card as a tighter 8/12 split | Medium |
| Main mobile | Action placement | Action buttons remain in the header flow | Transcript-first layout with bottom-safe action area | Medium |
| Main mobile | Setup disclosure | Native `<details>` session summary plus local controls | Compact session disclosure with a more complete setup sheet | Low |
| History desktop | Card hierarchy | Existing bordered cards and separate search toolbar | More structured card header/meta/action grouping | Low |
| History mobile | Search/actions | Existing 320 px search and export/delete controls | Larger card spacing and more explicit action grouping | Low |
| Login desktop | Card density | 420 px card with two fields and footer | 420 px classically centered card with stronger header hierarchy | Low |
| Metrics desktop | Surface hierarchy | Status strip plus counter table | Status summary and real counter table | Low |
| Exam/feedback | Live comparison | Dynamic states not captured in a stable screenshot | Iteration 4/5 canvas references show phase, countdown and score hierarchy | Low / deferred |
| Privacy/Impressum/AI | Reference availability | Local page captures | Individual Stitch screenshot URLs unavailable; canvas/HTML fallback used | Low / deferred |

## Source: iteration-10-long-horizon-report.md

> **This document is the source of truth for:** the historical Stitch or visual-comparison evidence: Long-horizon UI/UX redesign — 10 iterations.
> **It is NOT the source of truth for:** current canonical UI/UX verification and decisions; use docs/quality/UI_UX.md.

Date: 2026-12-31

Project: `3253855799073165922` (`Kerstin Voice Companion Redesign`)

## Outcome

The 10-iteration pass completed the UI/UX redesign without changing routes,
state machines, API calls, privacy behavior, or live-region semantics.

The final implementation aligns the local application with the Stitch
`Kerstin — Design System` direction:

- Warm off-white canvas and crisp white surfaces.
- Muted steel-blue primary actions and links.
- Warm rust only for warning/interruption states.
- Flat fine-border hierarchy, no shadows or gradients.
- 8 px controls, 10–12 px cards, 44 px mobile targets.
- 1100 px desktop content width.
- Mona Sans-style UI headings with a Commissioner-style body fallback.
- Reddit Mono-style metrics and countdown typography.

## Iterations

1. **Baseline:** verified the live Stitch project and 13 screen IDs.
2. **Standards research:** checked GitHub implementations of live-region
   chat histories and `aria-live` status patterns.
3. **Token extraction:** compared Stitch design MD tokens with local CSS
   variables and identified the exact palette alignment.
4. **Desktop main variants:** attempted three variants for ready/listening/
   speaking states. The Stitch call timed out; the project was rechecked and
   no exact-code retry was performed.
5. **Mobile variants:** generated and received three refined mobile variants
   for main/history using the 320–390 px constraints.
6. **Cross-screen variants:** attempted history/login/metrics/legal variants.
   The Stitch call timed out; project metadata updated without a retry.
7. **Token implementation:** aligned light/dark CSS variables and status
   colors to the Stitch design system.
8. **Cross-screen hierarchy:** aligned history, dashboard, login, and legal
   surfaces through existing tokens and 1100 px widths.
9. **Mobile behavior:** added active-session fixed action behavior with
   safe-area padding and idle-state body clearance; added focused Playwright
   coverage.
10. **Verification:** ran unit, lint, Lighthouse, Playwright/axe, JSON,
   screenshot, and diff verification.

## Key implementation changes

- `frontend/style.css`
  - Added Stitch light/dark palette variables.
  - Added Mona Sans/Commissioner/Reddit Mono family fallbacks.
  - Made the status pill pill-shaped and contrast-safe.
  - Added active-session fixed mobile action bar.
  - Added bottom padding only while a session is active.
  - Aligned dashboard and history widths to the 1100 px system.
- `frontend/app.js`
  - Toggles `body.session-active` at start, end, feedback, score, exam, and
    WebSocket completion transitions.
- `tests/ui-ux-regression/layout.spec.ts`
  - Added active mobile action-bar fixed-position and safe-clearance checks.
- `tests/ui-ux-regression/theme.spec.ts`
  - Updated exact light/dark token assertions to the Stitch palette.

## Verification

- `make test`: 350 Python tests and 57 JavaScript tests passed.
- `make lint`: passed.
- `make ui-a11y`: main, history, login, privacy, impressum, AI disclosure,
  and dashboard each scored 100.
- `make ui-ux`: 41 Playwright/axe tests passed.
- JSON metadata and diff whitespace checks passed.

## Screenshots

- `.stitch/local/iteration-10-main-desktop.png`
- `.stitch/local/iteration-10-main-mobile.png`
- `.stitch/local/iteration-10-main-mobile-active.png`
- `.stitch/local/iteration-10-history-desktop.png`
- `.stitch/local/iteration-10-history-mobile.png`
- `.stitch/local/iteration-10-login-desktop.png`
- `.stitch/local/iteration-10-metrics-desktop.png`

## Remaining follow-ups

- Dynamic exam and feedback states need live interaction screenshots.
- Individual Stitch screenshot URLs were unavailable; canvas/HTML previews
  remain the degraded reference source.
- No additional Stitch generation calls were made after the three-call
  long-horizon round. Further variants can be requested by Sameer.

## Source: iteration-10b-long-horizon-report-2026-12-31.md

> **This document is the source of truth for:** the historical Stitch or visual-comparison evidence: Long-horizon UI/UX redesign — 10 cycles.
> **It is NOT the source of truth for:** current canonical UI/UX verification and decisions; use docs/quality/UI_UX.md.

Date: 2026-12-31

Project: `3253855799073165922`

## Cycle summary

1. **Baseline:** verified project metadata, existing 13 screens, and current worktree.
2. **Standards:** researched safe-area bottom bars and accessible live-region patterns.
3. **Memory:** persisted the current palette, layout, and accessibility baseline.
4. **Main-state variant:** requested main desktop/mobile ready/listening/speaking variants.
5. **Cross-screen variant:** requested history/login/metrics variants.
6. **Dynamic/legal variant:** requested exam/feedback/legal variants.
7. **Variant recheck:** three calls timed out; project metadata updated asynchronously, but no new screen instances appeared in `list_screens`. No calls were retried.
8. **Implementation:** added the bordered history search panel and desktop exam 8/12 split.
9. **Verification:** added focused history/exam assertions and resolved hidden exam-panel precedence.
10. **Documentation:** captured final main/history/metrics views and recorded this report.

## Implementation

- `frontend/history.html`
  - Wrapped the search form and live status in a grouped `history-search-panel`.
- `frontend/style.css`
  - Added 12 px bordered search-panel styling and mobile 12 px padding.
  - Added desktop exam task/control split.
  - Added `[hidden]` precedence to keep hidden exam panels out of the accessibility tree.
- `tests/ui-ux-regression/layout.spec.ts`
  - Added history panel grouping.
  - Added desktop exam grid assertion.

## Verification

- `make test`: 350 Python and 57 JavaScript tests passed.
- `make lint`: passed.
- `make ui-a11y`: seven 320 px pages scored 100.
- `make ui-ux`: 45 Playwright/axe tests passed.
- The live loopback preview was verified at `127.0.0.1:8780`.

## Captures

- `.stitch/local/iteration-10b-main-desktop.png`
- `.stitch/local/iteration-10b-main-mobile.png`
- `.stitch/local/iteration-10b-history-desktop.png`
- `.stitch/local/iteration-10b-history-mobile.png`
- `.stitch/local/iteration-10b-metrics-desktop.png`

## Remaining items

- Populated history cards need real session data to compare fully.
- Dynamic exam/feedback states need live interaction captures.
- Legal individual Stitch screenshots remain unavailable as direct screenshot fields.

## Source: iteration-10c-long-horizon-report-2026-12-31.md

> **This document is the source of truth for:** the historical Stitch or visual-comparison evidence: Long-horizon UI/UX redesign — 10 cycles (continuation).
> **It is NOT the source of truth for:** current canonical UI/UX verification and decisions; use docs/quality/UI_UX.md.

Date: 2026-12-31

Project: `3253855799073165922`

## Cycle summary

1. **Baseline:** started a loopback preview and confirmed the live idle page.
2. **Standards:** researched login/history busy semantics and accessible live states.
3. **Memory:** recalled the existing palette, 1100 px width, safe-area, and persona constraints.
4. **Main variant:** requested main ready/listening/speaking/mobile refinements.
5. **History/login/metrics variant:** requested empty/loading/populated states and busy/login refinements.
6. **Exam/feedback/legal variant:** requested countdown, observation/estimate, and legal reading refinements; this call succeeded.
7. **Project recheck:** two calls timed out and were not retried; project metadata updated and no new screen instances appeared.
8. **Implementation:** added login and history busy semantics, and a clear Reddit Mono exam countdown block.
9. **Verification:** added login/history busy tests and ran unit, lint, Lighthouse, and Playwright/axe.
10. **Documentation:** captured login/history/exam/feedback screenshots and recorded this report.

## Stitch outcome

- The exam/feedback/legal variant call returned a successful refinement response.
- It clarified the countdown block, feedback observation/estimate grouping, and 720 px / 65 ch legal reading width.
- The main and history/login/metrics variant calls timed out and were not retried.
- No new screen instance IDs appeared in `list_screens`.

## Local implementation

- `frontend/login.js`
  - Sets `aria-busy` on the form/button during login.
  - Changes the submit label to `Wird angemeldet …`.
  - Restores label/busy state on failure.
- `frontend/history.js`
  - Sets `historyList[aria-busy]` during loads.
  - Shows `Wird geladen …` and clears busy state in `finally`.
- `frontend/style.css`
  - Uses the Reddit Mono stack for the exam countdown.
  - Adds a 10 px card-like countdown surface and 44 px/contrast-safe interactions.
- `tests/ui-ux-regression/resilience.spec.ts`
  - Added login busy-state coverage.
  - Added history loading/completion coverage.

## Verification

- `make test`: 350 Python and 57 JavaScript tests passed.
- `make lint`: passed.
- `make ui-a11y`: seven 320 px pages scored 100.
- `make ui-ux`: 47 Playwright/axe tests passed.

## Captures

- `.stitch/local/iteration-10c-login-desktop.png`
- `.stitch/local/iteration-10c-history-desktop.png`
- `.stitch/local/iteration-10c-history-mobile.png`
- `.stitch/local/iteration-10c-exam-desktop.png`
- `.stitch/local/iteration-10c-feedback-desktop.png`

## Remaining items

- Main and history/login/metrics variant timeout artifacts need no retry without a new exact screenshot/code response.
- Real feedback/exam sessions are needed for exact live-state screenshot review.

## Source: visual-comparison-2026-12-31-d2.md

> **This document is the source of truth for:** the historical Stitch or visual-comparison evidence: Stitch vs. local visual comparison — D2.
> **It is NOT the source of truth for:** current canonical UI/UX verification and decisions; use docs/quality/UI_UX.md.

Date: 2026-12-31

Project: `3253855799073165922`

Server: `http://127.0.0.1:8780/`

## Reference availability

All 13 Stitch screens were confirmed. Every `get_screen` response returned
`screenshot: {}` and HTML-only metadata. Existing `.stitch/references/*.png`
canvas previews were used as degraded fallbacks; no reference image was
fabricated.

## Local captures

- `.stitch/local/main-desktop-current.png`
- `.stitch/local/main-mobile-current.png`
- `.stitch/local/history-desktop-current.png`
- `.stitch/local/history-mobile-current.png`
- `.stitch/local/login-desktop-current.png`
- `.stitch/local/metrics-desktop-current.png`
- `.stitch/local/exam-desktop-current.png`
- `.stitch/local/feedback-desktop-current.png`
- `.stitch/local/privacy-desktop-current.png`
- `.stitch/local/impressum-desktop-current.png`
- `.stitch/local/ai-disclosure-desktop-current.png`

## Structured discrepancy report

| Feature | Dimension | Local value | Stitch reference value | Severity |
|---|---|---|---|---|
| Login desktop | Layout / typography | `Kerstin anmelden` wraps to two lines in the 420 px card | Heading remains on one line beside the theme control | Medium |
| Login desktop | Spacing | Compact card and note spacing | Similar compact card hierarchy | Low |
| Main desktop | Layout / state | Setup fields open; utility actions top-right | Same setup and utility hierarchy | Matched |
| Main mobile | Layout / state | Setup closed; 343×44 px summary; fixed bottom action bar | Compact setup plus bottom-safe actions | Matched |
| History desktop/mobile | State/content | Empty local state and grouped search panel | Populated card hierarchy unavailable | Deferred |
| Metrics | Layout/color | Light 3-column status strip plus counter table | Light status strip plus counter table | Matched |
| Exam | Layout/color/state | 8/12 split, clear countdown, unofficial notice | Similar task/countdown/sidebar hierarchy | Matched with fallback |
| Feedback | Layout/color/state | Observation/next-step and estimate cards | Similar two-card/estimate hierarchy | Matched with fallback |
| Privacy/Impressum/AI | Layout/color | 720 px reading cards and flat borders | Similar centered reading surfaces | Matched |

## Feature comparison report

| Feature | Local file(s) | Stitch design file | Key differences | Recommended action |
|---|---|---|---|---|
| Login | `frontend/login.html`, `frontend/login.js`, `frontend/style.css` | `.stitch/references/login-desktop.png` | Heading wraps at 420 px | Increase card width slightly or keep the h1 on one line; preserve theme control and submit behavior |
| Main desktop/mobile | `frontend/index.html`, `frontend/app.js`, `frontend/style.css` | `.stitch/references/main-desktop.png`, `main-mobile.png` | No high/medium mismatch in idle state | No source change |
| History desktop/mobile | `frontend/history.html`, `frontend/history.js`, `frontend/history_ui.js`, `frontend/style.css` | `.stitch/references/history-desktop.png`, `history-mobile.png` | Populated card density unavailable | Defer card-density changes until real session data is captured |
| Metrics | `frontend/dashboard.html`, `frontend/dashboard.js`, `frontend/style.css` | `.stitch/references/metrics-desktop.png` | No high/medium mismatch | No source change |
| Exam/feedback | `frontend/index.html`, `frontend/exam_ui.js`, `frontend/markdown.js`, `frontend/style.css` | `.stitch/references/exam-desktop.png`, `feedback-desktop.png` | Injected live-state fallback closely matches | No source change; real session capture remains preferred |
| Privacy/Impressum/AI | `frontend/privacy.html`, `frontend/impressum.html`, `frontend/ai-disclosure.html`, `frontend/style.css` | `.stitch/references/privacy-desktop.png`, `impressum-desktop.png`, `ai-disclosure-desktop.png` | No high/medium mismatch | No source change |

## Approval gate

The login heading fix was applied after the approval fallback:

- `.auth-card` widened from 420 px to 460 px on desktop.
- `.auth-card-head h1` now stays on one line on desktop.
- Mobile h1 wrapping remains allowed below 480 px.

History populated-state and dynamic exam/feedback items remain deferred.

## After-fix verification

- `.stitch/local/login-desktop-after.png`
- `make test`: 350 Python and 57 JavaScript tests passed.
- `make lint`: passed.
- `make ui-a11y`: all seven 320 px pages scored 100.
- `make ui-ux`: all 48 Playwright/axe tests passed.
- No remaining High or Medium discrepancy was identified in the re-verified login surface.

## Source: visual-comparison-2026-12-31.md

> **This document is the source of truth for:** the historical Stitch or visual-comparison evidence: Stitch vs. local visual comparison.
> **It is NOT the source of truth for:** current canonical UI/UX verification and decisions; use docs/quality/UI_UX.md.

Date: 2026-12-31

Project: `3253855799073165922`

Server: `http://127.0.0.1:8780/`

## Reference availability

Stitch `get_project`, `list_screens`, and `get_screen` confirmed the project and
all 13 screen resources. Every `get_screen` response returned `screenshot: {}`
and HTML-only metadata. The comparison therefore used the existing
`.stitch/references/*.png` canvas previews as degraded fallbacks and did not
invent reference images.

## Local screenshots

- `.stitch/local/main-desktop-current.png`
- `.stitch/local/main-mobile-current.png`
- `.stitch/local/history-desktop-current.png`
- `.stitch/local/history-mobile-current.png`
- `.stitch/local/login-desktop-current.png`
- `.stitch/local/metrics-desktop-current.png`
- `.stitch/local/privacy-desktop-current.png`
- `.stitch/local/impressum-desktop-current.png`
- `.stitch/local/ai-disclosure-desktop-current.png`

## Structured comparison

| Feature | Dimension | Local value | Stitch reference value | Severity |
|---|---|---|---|---|
| Main desktop | Layout / setup | Setup fields are collapsed behind `Sitzungseinstellungen` | Setup fields are visible in the session-control row | Medium |
| Main desktop | Header hierarchy | Theme/history/metrics controls wrap into a second row | Utility navigation sits in a calmer top-right row | Medium |
| Main mobile | Action placement | Session actions stay in normal header flow while idle | Stitch mobile reference presents a bottom-safe action area | Medium |
| Local metrics | Color/theme | In OS-dark preference, `/dashboard.html` remains dark even after light theme is stored | Stitch metrics canvas is light | High |
| History desktop | Layout | Flat search toolbar; no outer search panel card | Search panel is visibly grouped inside a bordered surface | Low |
| History mobile | Layout/state | Empty-state/local-no-data card structure | Populated Stitch card hierarchy | Low/deferred |
| Login | Layout/color | Centered card, border, theme control and two fields match closely | Same overall hierarchy and flat-border system | No high/medium |
| Privacy/Impressum/AI | Layout/color | Legal copy and centered/reading surfaces match the existing canvas fallbacks | Similar header, border, card and footer hierarchy | No high/medium |
| Exam/feedback | Reference availability | Dynamic `/exam` and feedback states were not captured | Exact individual Stitch screenshots unavailable | Deferred |

## Feature comparison report

| Feature | Local file(s) | Stitch design file | Key differences | Recommended action |
|---|---|---|---|---|
| Main desktop | `frontend/index.html`, `frontend/style.css`, `frontend/app.js` | `.stitch/references/main-desktop.png` | Setup summary vs visible setup fields; utility nav row wraps | On desktop, open setup by default and hide/retain summary consistently; align utility navigation to the top-right |
| Main mobile | `frontend/index.html`, `frontend/style.css`, `frontend/app.js` | `.stitch/references/main-mobile.png` | Idle session actions are not in the bottom-safe area | Clarify whether idle actions should be fixed; preserve active-session behavior if adopted |
| History desktop/mobile | `frontend/history.html`, `frontend/history.js`, `frontend/history_ui.js`, `frontend/style.css` | `.stitch/references/history-desktop.png`, `.stitch/references/history-mobile.png` | Search panel grouping and populated card density are not comparable in the empty local state | Apply only the low-severity search-panel grouping; defer card-density changes until populated data can be captured |
| Login | `frontend/login.html`, `frontend/login.js`, `frontend/theme.js`, `frontend/style.css` | `.stitch/references/login-desktop.png` | Closely matched overall | No source change |
| Local metrics | `frontend/dashboard.html`, `frontend/dashboard.js`, `frontend/dashboard_ui.js`, `frontend/style.css` | `.stitch/references/metrics-desktop.png` | Saved light theme is ignored by the metrics page under OS-dark preference | Add saved-theme pre-paint plus theme script to `dashboard.html`; preserve `/health` polling and data rendering |
| Privacy/Impressum/AI | `frontend/privacy.html`, `frontend/impressum.html`, `frontend/ai-disclosure.html`, `frontend/style.css` | `.stitch/references/privacy-desktop.png`, `impressum-desktop.png`, `ai-disclosure-desktop.png` | No high/medium mismatch in the captured fallback comparison | No source change |
| Exam/feedback | `frontend/index.html`, `frontend/exam_ui.js`, `frontend/markdown.js`, `frontend/style.css` | `.stitch/references/exam-desktop.png`, `feedback-desktop.png` | Dynamic states could not be matched against exact direct screenshots | Ask Stitch or the user to share live exam/feedback captures; do not alter state logic |

## Applied fixes

The High and Medium fixes were applied after the comparison report:

- `/dashboard.html` now applies the saved light/dark theme before first paint.
- Desktop setup fields remain open and utility navigation is grouped to the right.
- Mobile session actions remain fixed with safe-area clearance, in idle and active states.

Low-severity history density and dynamic exam/feedback states remain deferred.

## After-fix verification

- `.stitch/local/main-desktop-after.png`
- `.stitch/local/main-mobile-after.png`
- `.stitch/local/metrics-desktop-after.png`
- `make test`: 350 Python and 57 JavaScript tests passed.
- `make lint`: passed.
- `make ui-a11y`: all seven 320 px pages scored 100.
- `make ui-ux`: all 43 Playwright/axe tests passed.
- No remaining High or Medium discrepancy was identified in the corrected main, mobile, and metrics captures.
