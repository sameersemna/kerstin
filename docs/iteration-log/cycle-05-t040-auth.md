---
title: "Cycle 2 — T040 authentication implementation"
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
agent_notes: Historical cycle record; do not override current canonical state.
---

# Cycle 2 — T040 authentication implementation

> **This document is the source of truth for:** the historical recursive-cycle record: Cycle 2 — T040 authentication implementation.
> **It is NOT the source of truth for:** current implementation state or roadmap/status rulings; use STATUS.md, ROADMAP.md and backlog.md.

**Date:** 2026-12-30

## Goals

- Implement the T040 auth manager and signed session cookies.
- Protect HTTP entry paths and the WebSocket endpoint.
- Add login/logout/me UI and API behavior.

## Tasks completed

- Added `AuthManager` with constant-time access-token verification.
- Added HMAC-SHA256 signed, HttpOnly, SameSite cookies.
- Added `/api/auth/login`, `/api/auth/logout`, `/api/auth/me`.
- Protected user data/API routes and main/history pages.
- Added login UI and main/history auth checks.
- Added missing/valid cookie WebSocket tests.

## Tests run

- Targeted auth/session/history suite: 87 tests passed.
- Login JS, app JS and history JS syntax checks passed.
- Existing no-auth tests remain green.

## Research performed

- Reused FastAPI HTTPBearer/WebSocket cookie guidance.
- Reused HMAC and signed-cookie patterns from the standard library and public
  secure-cookie implementations; no third-party auth dependency was added.

## Decisions made

- Authentication remains disabled by default.
- Access tokens are sent once at login and never persisted in localStorage.
- `/health` remains public.

## Blockers

- The limit guard and 1013/429 behavior remain for Cycle 3.

## Next-cycle intentions

- Implement `LimitGuard`, WebSocket concurrency and HTTP minute windows.
