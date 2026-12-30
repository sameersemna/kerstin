# Cycle 25 — Playwright and axe expansion

**Date:** 2026-12-30

## Tasks completed

- Added 320 px WCAG A/AA axe coverage for history, login, privacy, Impressum,
  AI disclosure and dashboard routes.
- Added dedicated footer link colors for AAA contrast in light and dark themes.
- Hardened the keyboard Tab-cycle test against Chromium navigation state.
- Added `make ui-ux`.

## Tests run

- `make ui-ux`: 40 Playwright/axe tests passed.
- `make ui-a11y`: seven pages scored accessibility 100.
- `make test`: 349 Python +57 JavaScript passed.
- `make lint`: passed.
