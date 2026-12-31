---
title: "T046 follow-up — UI accessibility automation"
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

# T046 follow-up — UI accessibility automation

> **This document is the source of truth for:** the historical task specification and Worker report for T046 follow-up — UI accessibility automation.
> **It is NOT the source of truth for:** current implementation state or roadmap/status rulings; use STATUS.md, ROADMAP.md and backlog.md.

**Branch:** `task/T046-ui-automation` · **Mode:** QA | UI · **Owner:** implementation worker · **Reviewer:** lead/reviewer

## Goal

Provide repeatable 320 px Lighthouse accessibility automation for critical pages.

## Spec

- `scripts/ui_a11y_smoke.sh`.
- `make ui-a11y`.
- Audit main, history, login, privacy, Impressum, AI disclosure and dashboard.
- Require accessibility 100.
- Temporary no-GPU server; no app dependency added.

## Acceptance criteria

- [ ] Script starts/stops its temporary server.
- [ ] All six/seven page scores are 100.
- [ ] `make lint` passes.
- [ ] No app runtime dependency is added.

## Worker report

- **Changed files:** `scripts/ui_a11y_smoke.sh`, `Makefile`, `docs/tasks/T046-ui-automation.md`, `docs/STATUS.md`, `docs/backlog.md`, `CHANGELOG.md`, `docs/iteration-log/cycle-20-ui-automation.md`.
- **How tested:** `make ui-a11y` passed 100 accessibility for main, history, login, privacy, Impressum, AI-disclosure and dashboard pages at 320 px.
- **New dependencies:** npx/Lighthouse dev-only; no app runtime dependency.
- **Open questions:** Real assistive-technology and live microphone/GPU state remain manual.

## Review

- **Verdict:** Accepted.
- **Notes:** The script is repeatable and starts/stops a text-only temporary server.

## Worker report

- **Changed files:** `scripts/ui_a11y_smoke.sh`, `Makefile`, `docs/tasks/T046-ui-automation.md`, `docs/STATUS.md`, `docs/backlog.md`, `CHANGELOG.md`, `docs/iteration-log/cycle-20-ui-automation.md`.
- **How tested:** `make ui-a11y` passed 100 accessibility for main, history, login, privacy, Impressum, AI-disclosure and dashboard pages.
- **New dependencies:** npx/Lighthouse dev-only; no app runtime dependency.
- **Open questions:** Real assistive-technology and live microphone/GPU state remain external.
