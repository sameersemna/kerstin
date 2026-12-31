---
title: Kerstin documentation index
doc_type: agent-instructions
status: active
authority: source-of-truth
owner: TBD
last_reviewed: 2026-12-31
supersedes: []
related:
  - ../README.md
  - ./AGENTS.md
  - ./ARCHITECTURE.md
  - ./requirements/PRD.md
  - ./requirements/SRS.md
  - ./ROADMAP.md
  - ./STATUS.md
  - ./backlog.md
agent_notes: Start here for repository orientation. Follow the single-source links instead of repeating their facts.
---

# Documentation index

> **This document is the source of truth for:** repository navigation and agent reading order.
> **It is NOT the source of truth for:** product intent, requirements, architecture, current state, decisions or release evidence.

## Project summary

Kerstin is a local-first German B2 speaking partner that uses a browser
microphone, FastAPI/WebSocket transport, Whisper, Ollama and Piper or Kokoro
TTS. It runs on a shared GB10 workstation and preserves the hard limits in
[CLAUDE.md](../CLAUDE.md) and [AGENTS.md](../AGENTS.md).

## Standards basis

- ISO/IEC/IEEE 12207 justifies lifecycle, configuration and maintenance records.
- ISO/IEC/IEEE 29148 justifies the PRD/SRS boundary and verifiable requirements.
- ISO/IEC/IEEE 42010 justifies architecture descriptions and decision records.
- ISO/IEC 25010 justifies the quality and test evidence structure.
- IEEE 828 justifies configuration/change control and the changelog.
- WCAG 2.2 justifies UI/UX evidence and accessibility testing.
- GDPR and the EU AI Act inform privacy, disclosure and release-gate documents.
- Keep a Changelog conventions apply to `CHANGELOG.md`.

## Reading order

1. [README](../README.md)
2. [This index](./INDEX.md)
3. [Agent instructions](./AGENTS.md)
4. [Architecture](./ARCHITECTURE.md)
5. [Protocol](./PROTOCOL.md)
6. [Product requirements](./requirements/PRD.md)
7. [Software requirements](./requirements/SRS.md)
8. [Roadmap](./ROADMAP.md)
9. [Status](./STATUS.md)
10. [Backlog](./backlog.md)
11. [Decision log](./DECISIONS.md)
12. [Release gates](./RELEASE_GATES.md)

## Document map

| Concern | Document | Authority |
|---|---|---|
| Project entry and quickstart | [README](../README.md) | Supporting |
| Agent roles and workflow | [AGENTS](./AGENTS.md) | Source-of-truth |
| Product intent and personas | [PRD](./requirements/PRD.md) | Source-of-truth |
| Verifiable requirements | [SRS](./requirements/SRS.md) | Source-of-truth |
| Components and turn flow | [Architecture](./ARCHITECTURE.md) | Source-of-truth |
| HTTP and WebSocket contract | [Protocol](./PROTOCOL.md) | Source-of-truth |
| Long-term direction | [Roadmap](./ROADMAP.md) | Source-of-truth |
| Verified current state | [Status](./STATUS.md) | Source-of-truth |
| Itemized future work | [Backlog](./backlog.md) | Source-of-truth |
| Architecture decisions | [Decision log](./DECISIONS.md) | Source-of-truth |
| Deployment topology | [Cloud deployment](./CLOUD_DEPLOYMENT.md) | Source-of-truth |
| Test commands and evidence | [Testing](./quality/TESTING.md) | Source-of-truth |
| UI/UX evidence | [UI/UX](./quality/UI_UX.md) | Source-of-truth |
| Public release evidence | [Release gates](./RELEASE_GATES.md) | Source-of-truth |
| Licenses and provenance | [Licenses](./LICENSES.md) | Source-of-truth |
| Terminology | [Terminology](./reference/TERMINOLOGY.md) | Source-of-truth |
| Privacy/data notice | [Privacy](./PRIVACY.md) | Source-of-truth |
| German operator notice | [Impressum](./IMPRESSUM.md) | Source-of-truth |
| AI disclosure | [AI disclosure](./AI_DISCLOSURE.md) | Source-of-truth |
| Lead/worker workflow | [Workflow](./WORKFLOW.md) | Supporting |
| Historical task specs | [Tasks](./tasks/) | Supporting/history |
| Historical cycle records | [Iteration logs](./iteration-log/) | Supporting/history |
| T023 history archive | [T023 history cycle archive](./iteration-log/T023-history.md) | Supporting/history |
| Stitch UI/UX archive | [Stitch UI/UX history](./quality/UI_UX_STITCH_HISTORY.md) | Supporting/history |
| Untouched research | `docs/research/` if present | Supporting/history |
| Untouched prompt material | `docs/prompts/` if present | Supporting/history |

## Document relationship

```mermaid
flowchart LR
  README --> INDEX
  INDEX --> PRD
  INDEX --> SRS
  PRD --> ARCH
  SRS --> ARCH
  ARCH --> PROTOCOL
  ARCH --> DEPLOY
  PROTOCOL --> TASKS
  PRD --> ROADMAP
  ROADMAP --> BACKLOG
  BACKLOG --> TASKS
  TASKS --> STATUS
  TASKS --> CHANGELOG
  DECISIONS --> ARCH
  DECISIONS --> PROTOCOL
  TESTING --> STATUS
  UIUX --> STATUS
  RELEASE --> STATUS
  STATUS --> CHANGELOG
```

## How agents should resolve conflicts

- Product intent: `requirements/PRD.md` wins.
- Verifiable requirements: `requirements/SRS.md` wins.
- Architecture or interfaces: `ARCHITECTURE.md` or `PROTOCOL.md` wins.
- Current verified state: `STATUS.md` wins.
- Long-term direction: `ROADMAP.md` wins.
- Itemized work: `backlog.md` wins.
- Decisions: `DECISIONS.md` wins unless a later accepted decision supersedes it.
- External release evidence: `RELEASE_GATES.md` wins.
- Test commands: `quality/TESTING.md` wins.
- Historical task and cycle logs explain history but do not override canonical state.

Raise a clarification in `backlog.md` when no canonical document resolves the conflict.

## Protected and external areas

- `docs/research/` and `docs/prompts/` are untouched if present.
- Root `NOTES.md` and all `*.prs` files are untouched.
- The root [AGENTS.md](../AGENTS.md) and [CLAUDE.md](../CLAUDE.md) are compatibility stubs; use this index and [AGENTS.md](./AGENTS.md) for canonical role guidance.

