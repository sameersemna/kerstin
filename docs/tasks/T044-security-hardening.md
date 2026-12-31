---
title: "T044 — Security hardening"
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

# T044 — Security hardening

> **This document is the source of truth for:** the historical task specification and Worker report for T044 — Security hardening.
> **It is NOT the source of truth for:** current implementation state or roadmap/status rulings; use STATUS.md, ROADMAP.md and backlog.md.

**Branch:** `task/T044-security-hardening` · **Mode:** Security review | Code · **Owner:** implementation worker · **Reviewer:** lead/reviewer

## Goal

Add bounded, fail-safe WebSocket/input handling and login validation so malformed
or oversized frames cannot crash the turn pipeline or allocate unbounded audio
text in memory.

## Spec

1. **WebSocket text frames**
   - JSON text is valid only as a JSON object.
   - `MAX_WS_TEXT_BYTES=64*1024`.
   - Oversized text returns `{"type":"error","message":"WebSocket message too large"}`.
   - Malformed JSON returns `{"type":"error","message":"invalid JSON message"}`.
   - A JSON list/number/string returns the same invalid message.

2. **Binary frames**
   - `MAX_AUDIO_BYTES=10*1024*1024`.
   - Oversized PCM/draft frames return
     `{"type":"error","message":"audio frame too large"}` and never reach STT.

3. **Login model**
   - username: strict string, 1–128 characters,
   - token: strict string, 1–4096 characters,
   - FastAPI/Pydantic validation returns 422 for invalid types/lengths.

4. **Tests**
   - malformed JSON,
   - JSON list,
   - oversized text,
   - oversized binary,
   - oversized/invalid login fields,
   - existing valid ping and auth flows.

## Acceptance criteria

- [ ] Oversized text/binary frames never reach session/STT code.
- [ ] Malformed JSON and non-object JSON do not crash `/ws`.
- [ ] Login fields reject strict type/length violations.
- [ ] `make test` and `make lint` pass.
- [ ] No new dependencies are introduced.

## Worker report

- **Changed files:** `backend/kerstin/auth.py`, `backend/kerstin/main.py`, `backend/tests/test_api_auth.py`, `docs/tasks/T044-security-hardening.md`, `docs/DECISIONS.md`, `docs/STATUS.md`, `docs/backlog.md`, `CHANGELOG.md`, `docs/iteration-log/cycle-10-hardening.md`.
- **How tested:** 87 focused auth/WebSocket tests passed; full suite passed 335 Python + 55 JavaScript tests; `make lint` passed.
- **Measurements (if any):** Oversized binary frames are capped at 10 MiB and text frames at 64 KiB before session/STT code.
- **Deviations from spec / extra files touched:** None.
- **New dependencies (+license):** None.
- **Open questions:** None for T044.

## Review

- **Verdict:** Accepted.
- **Notes:** Malformed/oversized frames now return JSON errors or Pydantic 422 validation without crashing the session loop or reaching STT.
