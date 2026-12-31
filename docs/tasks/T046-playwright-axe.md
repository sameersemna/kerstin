---
title: "T046 follow-up — Playwright and axe route coverage"
doc_type: planning
status: deprecated
authority: supporting
owner: TBD
last_reviewed: 2026-12-31
supersedes: []
related:
  - ../ROADMAP.md
  - ../STATUS.md
  - ../backlog.md
  - ../WORKFLOW.md
agent_notes: Historical task record; do not override current canonical state.
---

# T046 follow-up — Playwright and axe route coverage

> **This document is the source of truth for:** the historical task specification and Worker report for T046 follow-up — Playwright and axe route coverage.
> **It is NOT the source of truth for:** current implementation state or roadmap/status rulings; use STATUS.md, ROADMAP.md and backlog.md.

## Goal

Extend browser accessibility automation to all critical secondary pages and
preserve 320 px reflow with a repository command.

## Acceptance criteria

- [x] History, login, privacy, Impressum, AI disclosure and dashboard pages pass axe WCAG A/AA scans at 320 px.
- [x] Secondary pages have zero horizontal overflow at 320 px.
- [x] `make ui-ux` runs the Playwright + axe suite.
- [x] Existing dark mobile footer contrast and keyboard cycle checks pass.
- [x] `make test` and `make lint` pass.

## Worker report

- **How tested:** `make ui-ux` 40/40 pass; `make ui-a11y` 7/7 pages 100; `make test` 349 Python +57 JS; `make lint` pass.
- **New dependencies:** None.
- **Open questions:** Real assistive-technology and microphone/GPU runs remain manual.
