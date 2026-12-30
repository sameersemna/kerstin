# Cycle 1 — T040 auth and limits design

**Date:** 2026-12-30

## Goals

- Merge T023 and begin T040.
- Research FastAPI authentication, WebSockets and in-memory limits.
- Produce a testable T040 task spec and privacy/security decision.

## Tasks completed

- Fast-forwarded `main` to T023 commit `fda3bc1`.
- Created branch `task/T040-auth-limits`.
- Created `docs/tasks/T040-auth-limits.md`.
- Added D026 for local access-token auth and signed session cookies.

## Tests run

- Baseline `make test`: 315 Python + 55 JavaScript tests passed.
- Baseline `make lint`: passed.

## Research performed

- FastAPI official docs: HTTPBearer, 401/403 behavior and WebSocket cookie/query dependencies.
- Public Stack Exchange: WebSocket authentication and subprotocol/policy patterns.
- GitHub code search: WebSocket auth and secure cookie examples.
- GitHub repository search: adjacent FastAPI JWT/auth and chat implementations.
- Tavily was unavailable with HTTP 432.

## Decisions made

- Authentication remains disabled by default for localhost compatibility.
- T040 uses configured access-token allowlist + signed HttpOnly cookie.
- No third-party auth dependency or persistent account database is added.
- Concurrent sessions, global sessions and HTTP minute limits are in-memory.

## Blockers

- None for Cycle 1. Persistent roles/OIDC remain outside T040.

## Next-cycle intentions

- Implement `AuthManager`, login/logout/me routes and login UI.
