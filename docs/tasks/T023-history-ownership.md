# T023 follow-up — History ownership

## Goal

Prevent one authenticated principal from listing or deleting another user's
stored history.

## Spec

- Add `owner TEXT NOT NULL DEFAULT 'local'` to history sessions.
- Lazy migrate existing databases.
- Pass `Session.owner` from the WebSocket principal.
- Scope list/search/get/export/delete/clear by owner.
- Auth-disabled mode uses `local`.

## Acceptance criteria

- [ ] Cross-owner list/get/delete/clear isolation passes.
- [ ] Existing local records remain owner `local`.
- [ ] `make test` and `make lint` pass.

## Worker report

- **Changed files:** `backend/kerstin/history.py`, `backend/kerstin/session.py`, `backend/kerstin/main.py`, `backend/tests/test_history.py`, `backend/tests/test_session.py`, `docs/tasks/T023-history-ownership.md`, `docs/STATUS.md`, `docs/backlog.md`, `CHANGELOG.md`, `docs/iteration-log/cycle-23-history-ownership.md`.
- **How tested:** 97 focused history/session/auth tests passed; full suite 348 Python +57 JS passed; lint passed.
- **New dependencies:** None.
