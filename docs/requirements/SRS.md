---
title: Kerstin software requirements
doc_type: srs
status: active
authority: source-of-truth
owner: TBD
last_reviewed: 2026-12-31
supersedes: []
related:
  - ./PRD.md
  - ../ARCHITECTURE.md
  - ../PROTOCOL.md
  - ../STATUS.md
  - ../quality/TESTING.md
  - ../RELEASE_GATES.md
agent_notes: Use this for verifiable requirements. Link to PRD.md for product intent and STATUS.md for evidence.
---

# Software requirements

> **This document is the source of truth for:** verifiable Kerstin software requirements.
> **It is NOT the source of truth for:** product intent or current verification results.

## Functional requirements

| ID | Requirement |
|---|---|
| FR-001 | The browser shall capture microphone audio and send it to the server as the defined binary protocol. |
| FR-002 | The server shall support HTTP and WebSocket STT, with HTTP STT as the default and optional LocalSTT. |
| FR-003 | The server shall stream Ollama chat output and split it into German-aware sentence chunks. |
| FR-004 | The server shall synthesize reply chunks through Piper or an explicitly configured Kokoro sidecar. |
| FR-005 | The browser shall support speaker and headphone microphone modes and learner interruption. |
| FR-006 | The server shall expose exam presets and advance original practice tasks through prep, learner, Kerstin, dialog and done parts. |
| FR-007 | The server shall produce feedback and, in exam mode, an unofficial 4-band estimate. |
| FR-008 | Typed hints shall be text-only and outside conversation history and feedback. |
| FR-009 | Session history shall remain disabled unless the learner opts in. |
| FR-010 | When enabled, history shall support list, search, detail, export, per-session delete and clear-all operations. |
| FR-011 | Authentication shall remain disabled by default and protect HTTP and WebSocket routes when enabled. |
| FR-012 | The UI shall expose privacy, Impressum and AI-disclosure notices. |

## Interface requirements

- Binary turn and draft frames shall follow `docs/PROTOCOL.md`.
- JSON status, transcript, feedback and exam frames shall follow `docs/PROTOCOL.md`.
- HTTP routes shall include request ID and process-time headers.
- Public or LAN routes shall apply authentication and limit behavior when enabled.
- UI routes shall remain available at the documented `/`, `/history.html`, `/dashboard.html`, `/login.html`, `/privacy.html`, `/impressum.html` and `/ai-disclosure.html` surfaces.

## Resource requirements

- Kerstin shall keep one active session as the default.
- Ollama shall keep `keep_alive=10m` or an explicitly configured idle release.
- Kerstin shall not impose machine-wide GPU clocks or power caps.
- Kerstin shall fail open if the thermal reader is unavailable.
- Blocking STT/TTS work shall not run directly on the async server event loop.

## Privacy requirements

- The default path shall not write microphone audio or transcripts to disk.
- Session history and mistake categories require explicit opt-in.
- Session history shall be text-only and include no audio or hint data.
- Logs shall not intentionally include learner or Kerstin text.
- Authentication tokens shall not be written to browser local storage.

## Quality requirements

- Unit and UI tests shall run without GPU, network, microphone or LLM dependencies where possible.
- `make lint` shall pass before code changes are reported.
- Critical pages shall pass a 320 px Lighthouse accessibility score of 100.
- Playwright/axe coverage shall verify desktop/mobile reflow, focus, theme and route accessibility.
- UI changes shall preserve keyboard focus, live regions and 44 px coarse-pointer targets.

## Latency requirements

- The target shall remain under 1.5 seconds from end-of-speech to first audio.
- Measurement and release claims shall identify server-side and estimated real latency separately.
- The existing VAD tail shall not be shortened without an accepted decision.
- Changes that add latency shall record the estimated or measured impact.

## External verification

Live microphone, real GPU heat, public cloud deployment, public TLS/DNS,
assistive technology and qualified legal review remain external release gates.
Record their evidence in `docs/RELEASE_GATES.md` and only update
`docs/STATUS.md` when evidence exists.

