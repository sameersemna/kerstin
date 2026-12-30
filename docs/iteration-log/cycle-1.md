# Cycle 1 — T023 design

**Date:** 2026-12-30

## Goals

- Select the next roadmap task.
- Research local conversation-history patterns and privacy constraints.
- Design the T023 task spec before runtime changes.

## Tasks completed

- Identified T023 as the next unchecked roadmap item.
- Created `docs/tasks/T023-session-history.md`.
- Added D025 for opt-in text-only history, 180-day retention and deletion.
- Added initial README, changelog and backlog notes.
- Created branch `task/T023-session-history`.

## Tests run

- No runtime or test changes were made in Cycle 1.
- `git status` confirmed the branch and design changes are isolated.

## Research performed

- FastAPI official docs: static mounting, DELETE endpoints and JSON/404 patterns.
- Python `sqlite3` official docs: connection timeout and external thread behavior.
- Public GitHub searches: adjacent `/api/history`, FastAPI, Ollama and SQLite
  implementations.
- Public Stack Exchange searches: older chat-history schema and SQLite patterns.
- Tavily was unavailable with HTTP 432 and Exa was unavailable with HTTP 401.
- Repository evidence: D020, D023, D024, existing `MistakeLog`, `Session.history`,
  protocol handlers and vanilla-JS test patterns.

## Decisions made

- History storage is off by default and requires a strict `save_history=true`.
- Store only text, feedback Markdown and session metadata for 180 days.
- Never store audio, hints or moderation markers.
- Use lazy SQLite schema creation and blocking I/O under `asyncio.to_thread`.

## Blockers

- No architect MCP server was available in this environment.
- No external Tavily/Exa research key was available.
- The task has no auth; T040 remains responsible for multi-user/ownership.

## Next-cycle intentions

- Implement `HistoryStore`, session capture and REST endpoints.
- Implement `/history.html` and the opt-in checkbox.
- Add focused Python and JavaScript tests.
