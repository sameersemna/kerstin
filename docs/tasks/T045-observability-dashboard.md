# T045 follow-up — Local observability dashboard

**Branch:** `task/T045-observability-dashboard` · **Mode:** UI | Code · **Owner:** implementation worker · **Reviewer:** lead/reviewer

## Goal

Add a text-only local dashboard for `/health.observability`.

## Spec

- `/dashboard.html` protected by existing auth when enabled.
- Refresh `/health` every 5 seconds.
- Show uptime, active sessions and sorted counters.
- No external telemetry/export.
- Add dashboard UI unit tests.

## Acceptance criteria

- [ ] Dashboard shows uptime and active sessions.
- [ ] Counters are sorted and text-only.
- [ ] Auth-enabled mode protects `/dashboard.html`.
- [ ] `make test` and `make lint` pass.

## Worker report

- **Changed files:** `frontend/dashboard.html`, `frontend/dashboard.js`, `frontend/dashboard_ui.js`, `frontend/tests/dashboard_ui.test.js`, `frontend/style.css`, `backend/kerstin/main.py`, `docs/tasks/T045-observability-dashboard.md`, `docs/STATUS.md`, `docs/backlog.md`, `CHANGELOG.md`, `docs/iteration-log/cycle-19-observability-dashboard.md`.
- **How tested:** Dashboard UI unit test; full suite/lint; auth route and protected page checks.
- **New dependencies:** None.
- **Open questions:** Remote metrics/dashboard export remains unapproved.

## Review

- **Verdict:** Accepted.
- **Notes:** Local text-only metrics only; no persistence or external telemetry.
