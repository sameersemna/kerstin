# T023 — Local session history

**Branch:** `task/T023-session-history` · **Mode:** Architect | Code · **Owner:** implementation worker · **Reviewer:** lead/reviewer

## Goal

When the learner explicitly opts in, save a text-only copy of completed conversations and feedback for 180 days. A local history page lists, opens and deletes those sessions. Off is the default, audio is never stored, and hint text and exam moderation markers are not saved.

## Context

- D020 requires a separate opt-in before storing learner text.
- D023 keeps Kerstin local and says transcripts stay in memory unless a future task adds opt-in storage.
- T022 keeps hints outside conversation history.
- T026 already produces transcript/feedback history in `Session.history`; T023 must persist only when the learner asks.
- Storage is for a single local user. No auth is added; D010 remains the security limitation.

## Spec

1. **Add `backend/kerstin/history.py`:**
   - `HistoryStore(path: Path, max_days: int = 180)`.
   - `async record(scenario: str, title: str, exam: str | None, lang: str, feedback: str, messages: list[dict]) -> int`.
   - `async list_sessions(limit: int = 50, offset: int = 0) -> dict`.
   - `async get_session(session_id: int) -> dict | None`.
   - `async delete_session(session_id: int) -> bool`.
   - `async clear() -> None`.
   - Use `sqlite3` from the standard library and `asyncio.to_thread`.
   - Create the parent directory and schema lazily on the first write.
   - Reads must be read-only and must not create a missing database or missing tables.
   - Prune sessions older than `max_days` during every successful write.
   - Store UTC ISO timestamps and local text only.
   - Schema:
     - `sessions(id INTEGER PRIMARY KEY, created_at TEXT NOT NULL, scenario TEXT NOT NULL, title TEXT NOT NULL, exam TEXT, feedback_lang TEXT NOT NULL, feedback TEXT NOT NULL)`.
     - `messages(id INTEGER PRIMARY KEY, session_id INTEGER NOT NULL REFERENCES sessions(id) ON DELETE CASCADE, position INTEGER NOT NULL, role TEXT NOT NULL, text TEXT NOT NULL)`.
   - Add a unique index on `(session_id, position)` and an index on `sessions(created_at)`.
   - Set `PRAGMA foreign_keys=ON` for writes and `PRAGMA secure_delete=ON` for every connection where supported.
   - `clear()` and `delete_session()` must VACUUM after deleting text so the UI cannot recover it from a normal database listing.
   - No audio column, blob column or hint column may be added.

2. **Config:**
   - Add `history_log_path: Path = PROJECT_DIR / "data" / "history.sqlite3"`.
   - Add `history_log_enabled: bool = True`.
   - Add `history_log_max_days: int = 180`.
   - Resolve paths relative to the project root.
   - Add `.env.example` comments.

3. **Session/protocol:**
   - Add `history: HistoryStore | None = None` to `Deps`.
   - Wire the store in `backend/kerstin/main.py`.
   - `end` accepts `save_history` as a strict boolean. `true` saves; all other values are off.
   - Add `save_history: bool = False` to `Session.feedback(...)`.
   - After a successful feedback response, store one session if:
     - `save_history` is true,
     - `Deps.history` is enabled,
     - learner lines exist,
     - the thermal/no-feedback path was not taken.
   - The stored messages contain only real conversation messages: exclude `is_moderation(...)` markers and hint text. Hints are never in `Session.history`.
   - Store the final feedback Markdown, scenario key/title and exam preset (or `null`).
   - On success send `{"type":"history_saved","id":<integer>}`.
   - On DB failure send `{"type":"history_saved","id":null,"error":"failed"}`. The feedback response must remain unchanged.
   - Log only counts, IDs or exception types. Never log learner text or feedback text.
   - Do not store anything for a thermal feedback refusal or a session with no learner lines.

4. **HTTP API:**
   - `GET /api/history?limit=50&offset=0` → `{"enabled": bool, "sessions": [...]}`.
   - List rows contain `id`, `created_at`, `scenario`, `title`, `exam`, `feedback_lang`, `message_count`.
   - `limit` is 1–100 and `offset` is non-negative.
   - `GET /api/history/{session_id}` → session metadata, `feedback` and ordered `messages`.
   - Missing session or disabled history returns 404.
   - `DELETE /api/history/{session_id}` → `{"deleted": true}`; missing or disabled returns 404.
   - `DELETE /api/history` → `{"cleared": true}`; disabled returns 404.
   - Reads must not create `data/history.sqlite3`.

5. **Frontend:**
   - Add an opt-in checkbox with id `saveHistory` to the main UI.
   - Label: `Gespräch-Verlauf nach Feedback lokal speichern`.
   - Default off and remembered in `localStorage` under `kerstin.saveHistory`.
   - Add a link/button to `/history.html`.
   - Add `end.save_history` using the checkbox.
   - Handle `history_saved` by updating local UI status and list availability.
   - Add `frontend/history.html` as a dedicated page with a back link, clear-all control, status/live region and history list.
   - Add `frontend/history.js` to fetch and render `/api/history`.
   - Add `frontend/history_ui.js` as a pure, Node-testable module for date/role/sorting helpers.
   - Use `textContent`, `createElement` and `replaceChildren`; never use `innerHTML` for transcript, title or feedback text.
   - Render feedback through the existing DOM-only `renderMarkdown`.
   - Clear-all and per-session deletion must require a two-step in-page confirmation; no `confirm()`.
   - The history page must have keyboard-visible focus, no fixed viewport overflow, and visible labels.

6. **Tests:**
   - `backend/tests/test_history.py`: lazy missing-file behavior, record/list/get/order, per-session delete, clear/VACUUM, 180-day pruning, and schema/no-audio/no-hint checks.
   - `backend/tests/test_api_history.py`: empty/disabled/list/detail/delete/clear behavior and missing 404.
   - `backend/tests/test_session.py`: opt-in calls `HistoryStore.record`, strict opt-out does not call it, DB failure leaves feedback intact, thermal/no-learner paths do not record, and moderation/hint text is excluded.
   - `frontend/tests/history_ui.test.js`: date formatting, invalid dates, role labels and message sorting.

## Files allowed to change

- `backend/kerstin/history.py` (new)
- `backend/kerstin/config.py`
- `backend/kerstin/session.py`
- `backend/kerstin/main.py`
- `backend/tests/test_history.py` (new)
- `backend/tests/test_api_history.py` (new)
- `backend/tests/test_session.py`
- `frontend/index.html`
- `frontend/app.js`
- `frontend/history.html` (new)
- `frontend/history.js` (new)
- `frontend/history_ui.js` (new)
- `frontend/tests/history_ui.test.js` (new)
- `frontend/style.css`
- `docs/PROTOCOL.md`
- `.env.example`
- `docs/tasks/T023-session-history.md`
- `docs/DECISIONS.md`
- `CHANGELOG.md`
- `docs/STATUS.md`
- `docs/ROADMAP.md`
- `docs/backlog.md`
- `docs/iteration-log/cycle-1.md`
- `docs/iteration-log/cycle-2.md`
- `docs/iteration-log/cycle-3.md`
- `README.md`

## Out of scope

- Authentication or multi-user ownership (T040).
- Audio storage or export.
- Cloud synchronization.
- Full-text search or pagination beyond list/detail APIs.
- Storing hints, exam rubric scores or mistake categories in history.
- Changing the mistake-log database or combining its schema with history.

## Acceptance criteria

- [ ] `make test` and `make lint` pass.
- [ ] `saveHistory` is off by default and `end.save_history=false` when unchecked.
- [ ] A missing history database is not created by `/api/history` or `/api/history/{id}`.
- [ ] Opted-in feedback creates one session with ordered text messages and feedback; no moderation/hint text and no audio column.
- [ ] Sessions older than `max_days` are pruned on record.
- [ ] `/history.html` lists and opens stored sessions, deletes one session and clears all sessions.
- [ ] Deletion of text uses `VACUUM` and a normal 404 follows for deleted IDs.
- [ ] DB failure does not remove or replace the feedback response.
- [ ] Protocol docs describe `save_history`, `history_saved` and every history endpoint.
- [ ] No new dependencies are introduced.
- [ ] `git diff main --stat` stays within the allowed files.

## Worker report

- **Changed files:** `backend/kerstin/history.py`, `backend/kerstin/config.py`, `backend/kerstin/session.py`, `backend/kerstin/main.py`, `backend/tests/test_history.py`, `backend/tests/test_api_history.py`, `backend/tests/test_session.py`, `frontend/index.html`, `frontend/app.js`, `frontend/history.html`, `frontend/history.js`, `frontend/history_ui.js`, `frontend/tests/history_ui.test.js`, `frontend/style.css`, `docs/PROTOCOL.md`, `.env.example`, `docs/tasks/T023-session-history.md`, `docs/DECISIONS.md`, `CHANGELOG.md`, `docs/STATUS.md`, `docs/ROADMAP.md`, `docs/backlog.md`, `docs/iteration-log/cycle-1.md`, `docs/iteration-log/cycle-2.md`, `docs/iteration-log/cycle-3.md`, `README.md`.
- **How tested:** Baseline `make test` passed 303 Python + 51 JS. Final `make test` passed 315 Python + 55 JS. Targeted T023 run passed 78 Python + 4 JS history tests. `make lint` passed. Live Uvicorn smoke served `/health`, `/api/history`, and `/history.html`; an empty list did not create `/tmp/kerstin-t023/history.sqlite3`. Lighthouse reported Accessibility 100 and Agentic Browsing 100.
- **Measurements (if any):** No GPU or end-of-speech latency work was added. The history database has lazy-on-write behavior; reading an empty history left the temporary SQLite path absent. The browser empty state showed "Noch keine gespeicherten Gespräche." and Lighthouse passed 27 audits with one SEO failure (SEO score 75).
- **Deviations from spec / extra files touched:** None. No extra dependency or audio file was added.
- **New dependencies (+license):** None.
- **Open questions:** Sameer should perform a real voice/feedback opt-in check and confirm that transcript text is shown correctly. Auth and multi-user ownership remain deferred to T040.

## Review

- **Verdict:**
- **Notes:**
