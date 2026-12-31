---
title: "T043 follow-up — upstream license recheck"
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

# T043 follow-up — upstream license recheck

> **This document is the source of truth for:** the historical task specification and Worker report for T043 follow-up — upstream license recheck.
> **It is NOT the source of truth for:** current implementation state or roadmap/status rulings; use STATUS.md, ROADMAP.md and backlog.md.

**Branch:** `task/T043-license-recheck` · **Mode:** Docs | Audit · **Owner:** implementation worker · **Reviewer:** lead/reviewer

## Goal

Record an initial upstream recheck and keep unresolved/public-build items explicit.

## Findings

- Ollama runtime, Whisper and ONNX Runtime: MIT upstream.
- Piper upstream engine: MIT; installed `piper-tts` package: GPL-3.0-or-later.
- espeak-ng: GPL-3.0.
- Kokoro base/Thorsten tags include Apache-2.0.
- Gemma 4 26B A4B and 31B official cards: Apache-2.0.
- Qwen3 14B official card: Apache-2.0.
- Piper Thorsten voice model card: Thorsten dataset CC0.

## Acceptance criteria

- [x] `docs/LICENSES.md` records the recheck date and official sources.
- [x] Public default remains Piper Thorsten.
- [x] `make licenses` passes.
- [x] GPL source/notice obligations are documented; qualified legal review remains external.

## Worker report

- **How tested:** `make licenses`; 1 focused license audit test; `make test` (342 Python +55 JS); `make lint`.
- **New dependencies:** None.
- **Open questions:** Qualified legal review of distributed GPL builds remains external.
