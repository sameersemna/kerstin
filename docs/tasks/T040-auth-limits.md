---
title: "T040 — Authentication and per-user limits"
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

# T040 — Authentication and per-user limits

> **This document is the source of truth for:** the historical task specification and Worker report for T040 — Authentication and per-user limits.
> **It is NOT the source of truth for:** current implementation state or roadmap/status rulings; use STATUS.md, ROADMAP.md and backlog.md.

**Branch:** `task/T040-auth-limits` · **Mode:** Architect | Code · **Owner:** implementation worker · **Reviewer:** lead/reviewer

## Goal

Before Kerstin goes public, add an explicit opt-in authentication layer and bounded in-memory resource limits. The default remains unchanged for localhost/local-LAN use; enabling auth protects conversation, history and mistake routes for named users.

## Context

- D010 accepts Kerstin's local-LAN risk and states auth comes with T040.
- D023 defines a local systemd service and journald-only logs.
- D025 requires opt-in text history but says T040 will add ownership/auth.
- The app is one FastAPI process with one browser WebSocket session per active conversation.
- The dependency list is intentionally small; do not add an auth framework or JWT library unless it is already in `docs/LICENSES.md`.

## Spec

1. **Add `backend/kerstin/auth.py`:**
   - `class AuthManager`:
     - reads a configured username-to-access-token allowlist,
     - verifies login with `hmac.compare_digest`,
     - issues a short signed session cookie,
     - verifies cookie signature and expiry,
     - never stores or logs access tokens or passwords.
   - Cookie format may use HMAC-SHA256 over base64url payload; it must not be a third-party JWT.
   - Cookie name: `KERSTIN_AUTH_COOKIE_NAME`, default `kerstin_session`.
   - Cookie attributes: `HttpOnly`, `SameSite=Strict`, `Path=/`, `Secure` when TLS is enabled.
   - Session TTL: `KERSTIN_AUTH_SESSION_TTL_S`, default `28800` (8 hours).
   - `AuthManager.enabled` is false when auth is disabled.
   - When auth is enabled, startup must fail clearly if the allowlist or session secret is missing/too short. Do not print secret values.

   - `class LimitGuard`:
     - tracks concurrent active WebSocket sessions per username,
     - tracks global concurrent active WebSocket sessions,
     - tracks HTTP requests per user/IP in fixed one-minute windows,
     - exposes `acquire_session(user)`, `release_session(user)`, `http_allowed(key)`.
   - Defaults:
     - `KERSTIN_MAX_CONCURRENT_SESSIONS_PER_USER=1`
     - `KERSTIN_MAX_CONCURRENT_SESSIONS_GLOBAL=1`
     - `KERSTIN_HTTP_REQUESTS_PER_MINUTE=60`
   - Auth-disabled mode uses a stable local identity and does not change existing behavior.

2. **Config:**
   - Add `auth_enabled: bool = False`.
   - Add `auth_users_json: str = "{}"` containing `{"username":"access-token"}`.
   - Add `auth_session_secret: str = ""`.
   - Add `auth_session_ttl_s: int = 28800`.
   - Add `auth_cookie_name: str = "kerstin_session"`.
   - Add `max_concurrent_sessions_per_user: int = 1`.
   - Add `max_concurrent_sessions_global: int = 1`.
   - Add `http_requests_per_minute: int = 60`.
   - Validate ranges; auth enabled requires a non-empty allowlist and a secret of at least 32 characters.
   - Add `.env.example` comments. Never add real tokens or secrets.

3. **HTTP API:**
   - `POST /api/auth/login` accepts `{"username","token"}` and returns `{"authenticated":true,"username":"..."}` plus the signed HttpOnly cookie.
   - Invalid credentials return 401 and a generic message.
   - `POST /api/auth/logout` clears the cookie and returns `{"authenticated":false}`.
   - `GET /api/auth/me` returns `{"enabled":bool,"authenticated":bool,"username"?}`.
   - `GET /health` remains public for systemd/monitoring.
   - With auth enabled, protect:
     - `/api/scenarios`, `/api/voices`, `/api/exams`,
     - `/api/mistakes`, `/api/history`,
     - `/` and `/history.html`,
     - `/ws`.
   - Static vendor/script/assets may remain public; do not expose user text in static responses.
   - Protected API failures return 401.
   - Rejected HTTP or WebSocket overload returns 429/close code `1013` and does not mutate history or start GPU work.
   - All auth/per-minute dictionaries stay in memory and reset on process restart.

4. **WebSocket:**
   - Read the signed session cookie before `ws.accept()`.
   - Reject missing/invalid cookies with close code `1008` when auth is enabled.
   - Reject concurrent/global limit violations with close code `1013`.
   - Acquire a session slot before starting a `Session`; release it in `finally`.
   - Do not put access tokens or session IDs in WebSocket URLs or logs.
   - Auth-disabled behavior remains unchanged and must pass existing WebSocket tests.

5. **Frontend:**
   - Add `frontend/login.html` and `frontend/login.js`.
   - Login sends username/token over POST; no access token is written to `localStorage`.
   - On success, navigate to `/`.
   - On failure, show a generic German error.
   - Add `GET /api/auth/me` checks to `app.js` and `history.js`.
   - If auth enabled and unauthenticated, redirect to `/login.html`.
   - Add a logout button in the main UI.
   - Logout clears the cookie and redirects to `/login.html`.

6. **Tests:**
   - `backend/tests/test_auth.py`: invalid/missing/expired cookie, valid cookie, constant-time login behavior, secure cookie attributes, and limit guard windows/concurrency.
   - `backend/tests/test_api_auth.py`: login/logout/me, protected 401/429, auth-disabled compatibility and public health.
   - WebSocket test: auth-disabled connection succeeds; auth-enabled missing cookie closes 1008; valid cookie closes 1013 on a second concurrent session.
   - No test requires GPU, network, Ollama or Whisper.

## Files allowed to change

- `backend/kerstin/auth.py` (new)
- `backend/kerstin/config.py`
- `backend/kerstin/main.py`
- `backend/tests/test_auth.py` (new)
- `backend/tests/test_api_auth.py` (new)
- `backend/tests/test_session.py`
- `frontend/login.html` (new)
- `frontend/login.js` (new)
- `frontend/index.html`
- `frontend/app.js`
- `frontend/history.html`
- `frontend/history.js`
- `frontend/style.css`
- `docs/PROTOCOL.md`
- `.env.example`
- `docs/tasks/T040-auth-limits.md`
- `docs/DECISIONS.md`
- `docs/STATUS.md`
- `docs/ROADMAP.md`
- `docs/backlog.md`
- `CHANGELOG.md`
- `docs/iteration-log/cycle-04-t040.md`
- `README.md`

## Out of scope

- Password reset, email verification or self-registration.
- OAuth/OIDC, MFA or SSO.
- Persistent accounts or role-based authorization.
- Cloud identity federation.
- Persistent per-user quota accounting across process restart.
- Automatic public-release DNS/TLS changes.

## Acceptance criteria

- [ ] `make test` and `make lint` pass.
- [ ] Auth-disabled default keeps all existing tests and browser flows unchanged.
- [ ] Auth-enabled startup rejects missing allowlist/secret and never prints secret values.
- [ ] Login returns an HttpOnly SameSite cookie; access tokens are not stored in `localStorage`.
- [ ] Missing/invalid cookie closes protected WebSockets with 1008.
- [ ] Second concurrent session for the same user closes with 1013.
- [ ] HTTP overload returns 429 and `/health` remains public.
- [ ] History/mistake routes require auth when enabled.
- [ ] No access token or session cookie value appears in logs or query strings.
- [ ] No new dependencies are introduced.
- [ ] `git diff main --stat` stays within allowed files.

## Worker report

- **Changed files:** `backend/kerstin/auth.py`, `backend/kerstin/config.py`, `backend/kerstin/main.py`, `backend/tests/test_auth.py`, `backend/tests/test_api_auth.py`, `frontend/login.html`, `frontend/login.js`, `frontend/index.html`, `frontend/app.js`, `frontend/history.html`, `frontend/history.js`, `frontend/style.css`, `docs/PROTOCOL.md`, `.env.example`, `docs/tasks/T040-auth-limits.md`, `docs/DECISIONS.md`, `docs/STATUS.md`, `docs/ROADMAP.md`, `docs/backlog.md`, `CHANGELOG.md`, `docs/iteration-log/cycle-04-t040.md`, `docs/iteration-log/cycle-05-t040-auth.md`, `README.md`.
- **How tested:** `make test` passed 330 Python + 55 JavaScript tests; `make lint` passed. Targeted T040 auth/limit suite passed 85 tests. Live auth-enabled Uvicorn smoke verified public `/health`, unauthenticated root 303, protected scenarios 401, login success, authenticated scenarios 200, logout and post-logout 401.
- **Measurements (if any):** No GPU or latency work. Auth-disabled mode remains unlimited and unchanged. Auth-enabled live smoke used a temporary secret/token and in-memory limits only.
- **Deviations from spec / extra files touched:** None. No persistent account database or third-party auth dependency was added.
- **New dependencies (+license):** None.
- **Open questions:** Persistent accounts/OIDC/MFA and role authorization remain outside T040. Real LAN/browser manual login remains a follow-up.

## Review

- **Verdict:**
- **Notes:**
