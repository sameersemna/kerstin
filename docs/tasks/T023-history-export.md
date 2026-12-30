# T023 follow-up — History export

**Branch:** `task/T023-history-export` · **Mode:** Code · **Owner:** implementation worker · **Reviewer:** lead/reviewer

## Goal

Let a learner download one stored conversation as Markdown or JSON without
exposing audio or adding a new storage service.

## Spec

- `GET /api/history/{session_id}/export?format=markdown|json`.
- Markdown includes title, date, scenario, transcript and feedback.
- JSON includes the existing session detail object.
- Download headers and fixed filenames.
- Invalid format 400; missing/disabled history 404.
- History UI adds Markdown/JSON links.
- Existing auth dependency applies.

## Acceptance criteria

- [ ] Markdown export contains transcript and feedback.
- [ ] JSON export contains ordered session messages.
- [ ] Invalid format is 400.
- [ ] Missing/disabled history is 404.
- [ ] No audio or extra text is added.
- [ ] `make test` and `make lint` pass.

## Worker report

- **Changed files:** `backend/kerstin/history.py`, `backend/kerstin/main.py`, `backend/tests/test_history.py`, `backend/tests/test_api_history.py`, `frontend/history.js`, `frontend/style.css`, `docs/PROTOCOL.md`, `docs/tasks/T023-history-export.md`, `docs/STATUS.md`, `docs/backlog.md`, `CHANGELOG.md`, `docs/iteration-log/cycle-15-t023-export.md`.
- **How tested:** 10 focused history/export tests passed; full suite 339 Python + 55 JavaScript passed; `make lint` passed.
- **Measurements:** No audio or extra text persisted.
- **New dependencies:** None.
- **Open questions:** None.

## Review

- **Verdict:** Accepted.
- **Notes:** Markdown/JSON export is read-only and protected by existing auth.
