---
title: "T042 follow-up — Benchmark report polish"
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

# T042 follow-up — Benchmark report polish

> **This document is the source of truth for:** the historical task specification and Worker report for T042 follow-up — Benchmark report polish.
> **It is NOT the source of truth for:** current implementation state or roadmap/status rulings; use STATUS.md, ROADMAP.md and backlog.md.

## Goal

Make benchmark JSON summaries include complete stage, derived-stage and
end-of-speech estimates without launching live model/GPU work.

## Acceptance criteria

- [x] Benchmark report rejects empty benchmark payloads.
- [x] JSON/text reports include derived stage timings.
- [x] JSON/text reports include end-of-speech to first-audio estimates.
- [x] Unit tests pass.
- [x] `make lint` passes.

## Worker report

- **How tested:** 2 focused benchmark report tests; full suite 350 Python +57 JS; `make lint` pass.
- **New dependencies:** None.
- **Open questions:** A paired live-cloud/local benchmark remains external until provider and GPU evidence is available.
