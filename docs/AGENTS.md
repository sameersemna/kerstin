---
title: Kerstin agent instructions
doc_type: agent-instructions
status: active
authority: source-of-truth
owner: TBD
last_reviewed: 2026-12-31
supersedes:
  - ../AGENTS.md
  - ../CLAUDE.md
related:
  - ./INDEX.md
  - ./WORKFLOW.md
  - ./ARCHITECTURE.md
  - ./PROTOCOL.md
  - ./ROADMAP.md
  - ./STATUS.md
  - ./DECISIONS.md
  - ../.kilocode/rules/kerstin-worker.md
agent_notes: Read this before editing. It defines agent roles, protected areas and the review loop.
---

# Agent instructions

> **This document is the source of truth for:** agent roles, repository reading order and operational review rules.
> **It is NOT the source of truth for:** task-specific acceptance criteria or current implementation status.

## Role matrix

| Role | Responsibility | Canonical guidance |
|---|---|---|
| Product owner | Makes product and open decisions | Sameer |
| Lead/reviewer | Plans tasks, reviews diffs, runs acceptance gates | This document and `../CLAUDE.md` compatibility stub |
| Worker | Implements one task spec within allowed files | `../.kilocode/rules/kerstin-worker.md` |
| Copilot SDK agent | Reviews, implements or verifies on the active session | This document and the active task prompt |

## Read order

1. `README.md`
2. `docs/STATUS.md`
3. `docs/ARCHITECTURE.md`
4. `docs/PROTOCOL.md`
5. `docs/ROADMAP.md`
6. `docs/WORKFLOW.md`
7. `docs/DECISIONS.md`

For a UI task, also read `docs/quality/UI_UX.md`. For test scope, read
`docs/quality/TESTING.md`. For public-release work, read
`docs/RELEASE_GATES.md`, `docs/LICENSES.md` and `docs/PRIVACY.md`.

## Worker loop

1. Work only on the task file or explicit user request.
2. Change only allowed files unless a necessary small touch is recorded.
3. Preserve existing behavior and accessibility.
4. Run `make test` and `make lint` where code or tests change.
5. Fill the task Worker report if a task file is used.
6. Do not merge or edit ROADMAP/STATUS/DECISIONS unless explicitly requested.

## Hard constraints

- GB10 GPU temperature must remain safe; never add a machine-wide power or clock cap.
- Kerstin must not evict or starve other projects.
- The default path writes no audio and has no telemetry.
- Transcripts stay in memory per session unless opt-in history is explicitly enabled.
- Public/license work must use `docs/LICENSES.md`.
- End-to-end speech latency changes must report their measured or estimated impact.
- UI changes preserve the peer persona and German B2 contract.

## Conflict resolution

- Requirements conflict: use `requirements/SRS.md`.
- Product intent conflict: use `requirements/PRD.md`.
- Architecture conflict: use `ARCHITECTURE.md`.
- Interface conflict: use `PROTOCOL.md`.
- Current state conflict: use `STATUS.md`.
- Work direction conflict: use `ROADMAP.md` and `backlog.md` in their separate scopes.
- Decision conflict: use `DECISIONS.md`.

## Protected areas

Do not modify:

- `*.prs`
- `NOTES.md`
- `docs/research/`
- `docs/prompts/`
- Voice/runtime prompt assets unless the task explicitly targets them
