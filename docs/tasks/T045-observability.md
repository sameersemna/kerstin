---
title: "T045 — In-memory observability"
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

# T045 — In-memory observability

> **This document is the source of truth for:** the historical task specification and Worker report for T045 — In-memory observability.
> **It is NOT the source of truth for:** current implementation state or roadmap/status rulings; use STATUS.md, ROADMAP.md and backlog.md.

**Branch:** `task/T045-observability` · **Mode:** Ops | Code · **Owner:** implementation worker · **Reviewer:** lead/reviewer

## Goal

Expose low-cost process health and counters without telemetry or third-party
exporters. Add request IDs and processing-time headers for operations support.

## Spec

1. Add `backend/kerstin/observability.py`:
   - thread-safe in-process counters,
   - active/started/closed WebSocket session counts,
   - HTTP status/method counts,
   - turn, history and thermal counters,
   - uptime and snapshot output,
   - no transcript, token, cookie or secret fields.

2. Add FastAPI middleware:
   - accept `X-Request-ID` when 128 characters or less,
   - otherwise generate a short UUID hex value,
   - add `X-Request-ID` and `X-Process-Time` to HTTP responses,
   - log method, path, status, request ID and duration only,
   - never log the query string or WebSocket text.

3. Extend `/health` with `observability` snapshot.

4. Update auth, limit, session and history paths to increment counters.

5. Tests:
   - snapshot and active session counts,
   - HTTP request ID/process time,
   - auth/limit/session counters.

## Out of scope

- Prometheus/OpenTelemetry/Datadog/OTLP exporters,
- external telemetry or remote dashboards,
- transcript/message metrics,
- persistent metric storage.

## Acceptance criteria

- [ ] `/health` includes an in-memory observability snapshot.
- [ ] HTTP responses include request ID/process-time headers.
- [ ] Logs contain no query string or learner text.
- [ ] Counters cover sessions, turns, auth failures and HTTP statuses.
- [ ] `make test` and `make lint` pass.
- [ ] No new dependency is introduced.

## Worker report

- **Changed files:** `backend/kerstin/observability.py`, `backend/kerstin/main.py`, `backend/kerstin/session.py`, `backend/tests/test_observability.py`, `docs/tasks/T045-observability.md`, `docs/DECISIONS.md`, `docs/PROTOCOL.md`, `docs/STATUS.md`, `docs/backlog.md`, `CHANGELOG.md`, `docs/iteration-log/cycle-11-observability.md`.
- **How tested:** Full suite passed 337 Python + 55 JavaScript tests; `make lint` passed. Observability unit/API tests verify counters, active sessions and request-ID/process-time headers.
- **Measurements (if any):** In-memory counters only; no external telemetry or remote exporter.
- **Deviations from spec / extra files touched:** Session history/thermal counters were threaded through `Deps` where practical.
- **New dependencies (+license):** None.
- **Open questions:** Persistent metrics export remains outside T045.

## Review

- **Verdict:** Accepted.
- **Notes:** Metrics are no-text and process-local. External dashboards require a future task.
