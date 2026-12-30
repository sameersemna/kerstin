# T023 follow-up — History cursor pagination

**Branch:** `task/T023-history-cursor` · **Mode:** Code · **Owner:** implementation worker · **Reviewer:** lead/reviewer

## Goal

Add stable keyset pagination to history list/search while keeping offset
compatibility.

## Spec

- Cursor encodes `(created_at, id)`.
- `GET /api/history?cursor=<opaque>&limit=...` returns `next_cursor`.
- Search uses the same cursor contract.
- Invalid cursor returns 400.
- UI appends pages with “Mehr laden”.
- No audio or extra storage.

## Acceptance criteria

- [ ] A 3-session list returns 2/1 across two cursors.
- [ ] Search also returns a cursor.
- [ ] Invalid cursor returns 400.
- [ ] `make test` and `make lint` pass.

## Worker report

- **Changed files:** `backend/kerstin/history.py`, `backend/kerstin/main.py`, `backend/tests/test_history.py`, `backend/tests/test_api_history.py`, `frontend/history.html`, `frontend/history.js`, `frontend/style.css`, `docs/PROTOCOL.md`, `docs/STATUS.md`, `docs/backlog.md`, `CHANGELOG.md`, `docs/tasks/T023-history-cursor.md`, `docs/iteration-log/cycle-21-cursor.md`.
- **How tested:** Full suite 346 Python +57 JS passed; lint passed; cursor 3→2+1 and invalid cursor tests passed.
- **New dependencies:** None.
- **Open questions:** None.

## Review

- **Verdict:** Accepted.
- **Notes:** Offset compatibility remains; UI uses next_cursor.
