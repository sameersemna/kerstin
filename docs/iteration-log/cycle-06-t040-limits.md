---
title: "Cycle 3 — T040 limits and verification"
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

# Cycle 3 — T040 limits and verification

> **This document is the source of truth for:** the historical recursive-cycle record: Cycle 3 — T040 limits and verification.
> **It is NOT the source of truth for:** current implementation state or roadmap/status rulings; use STATUS.md, ROADMAP.md and backlog.md.

**Date:** 2026-12-30

## Goals

- Add per-user/global concurrency and HTTP minute limits.
- Complete T040 live smoke and documentation.
- Tick T040 and close its Worker report.

## Tasks completed

- Added `LimitGuard` with fixed-minute HTTP windows and session counters.
- Wired 429/Retry-After and WebSocket close 1013.
- Added unit/API tests for limits and second concurrent sessions.
- Verified auth-enabled live login/logout and protected routes.
- Updated ROADMAP, STATUS, changelog, backlog and T040 Worker report.

## Tests run

- Targeted auth/limit suite: 85 tests passed.
- Full suite: 330 Python + 55 JavaScript tests passed.
- `make lint`: passed.
- Live auth-enabled smoke: health 200; unauthenticated root 303; protected scenarios 401; login success; authenticated scenarios 200; logout and post-logout 401.

## Research performed

- Reused FastAPI security and WebSocket cookie patterns.
- No external Tavily result was available; official docs and public code search were used.

## Decisions made

- T040 is complete for configured access-token auth and in-memory limits.
- Auth stays disabled by default.
- Persistent identity and role management remain deferred.

## Blockers

- Real LAN/browser manual login remains for Sameer.
- Persistent OIDC/MFA/role authorization is out of scope.

## Next-cycle intentions

- Start T041 privacy/legal documentation and EU AI Act disclosure.
