# T023 follow-up — History search

**Branch:** `task/T023-history-search` · **Mode:** Code · **Owner:** implementation worker · **Reviewer:** lead/reviewer

## Goal

Search stored history without a new database engine or index.

## Spec

- `HistoryStore.search_sessions(q, limit, offset)`.
- Substring match across title, scenario, exam, feedback and message text.
- `GET /api/history/search?q=<text>&limit=50&offset=0`.
- History UI search input and clear action.
- Empty query returns 422.

## Acceptance criteria

- [ ] Title, feedback and message text searches return the session.
- [ ] Missing query is 422.
- [ ] No file/index is created on search miss.
- [ ] `make test` and `make lint` pass.

## Worker report

- **Changed files:** `backend/kerstin/history.py`, `backend/kerstin/main.py`, `backend/tests/test_history.py`, `backend/tests/test_api_history.py`, `frontend/history.html`, `frontend/history.js`, `frontend/style.css`, `docs/PROTOCOL.md`, `docs/tasks/T023-history-search.md`, `docs/STATUS.md`, `docs/backlog.md`, `CHANGELOG.md`, `docs/iteration-log/cycle-16-t023-search.md`.
- **How tested:** 12 focused history/search tests passed; full suite 341? Wait 341 in final. `make lint` passed.
- **Measurements:** No full-text index or new database dependency.
- **New dependencies:** None.
- **Open questions:** Cursor pagination is not yet added.
