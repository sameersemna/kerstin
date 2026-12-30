# Cycle 18 — T046 UI automation

**Date:** 2026-12-30

## Goals

- Repeat 320 px Lighthouse accessibility checks.
- Cover all critical local UI pages.

## Tasks completed

- Added `scripts/ui_a11y_smoke.sh`.
- Added `make ui-a11y`.
- Audited main, history, login, privacy, Impressum, AI-disclosure and dashboard pages.

## Tests run

- `make ui-a11y`: all seven pages 100 accessibility.
- `make lint`: passed.
