---
title: Kerstin terminology
doc_type: reference
status: active
authority: source-of-truth
owner: TBD
last_reviewed: 2026-12-31
supersedes: []
related:
  - ../ARCHITECTURE.md
  - ../PROTOCOL.md
  - ../requirements/PRD.md
  - ../requirements/SRS.md
agent_notes: Every domain term should be defined here before it is added to other documents.
---

# Terminology

> **This document is the source of truth for:** shared Kerstin domain terms.
> **It is NOT the source of truth for:** protocol fields, architecture components or product requirements.

| Term | Definition |
|---|---|
| `Session` | One active browser/WebSocket conversation with a turn state and optional feedback. |
| `Turn` | One learner utterance and the associated Kerstin reply, with a protocol turn ID. |
| `Draft` | A speculative early STT result sent during the VAD silence tail. It does not increment a turn. |
| `VAD` | Browser voice activity detection that determines when a learner utterance ends. |
| `STT` | Speech-to-text conversion of learner PCM audio. |
| `LLM` | Ollama-backed model used for conversation and feedback. |
| `TTS` | Text-to-speech conversion through Piper or an optional Kokoro sidecar. |
| `Kerstin` | The product persona: a peer-like German B2 learner, not a teacher or official examiner. |
| `B2` | The target language level for prompts, exam presets and user-facing practice. |
| `Feedback` | End-of-session markdown guidance generated after the learner ends or completes an exam. |
| `Exam` | Original practice-mode content built from training part kinds, not an official test. |
| `Exam score` | A private text-only estimate on an own 4-band scale; never an official score. |
| `Hint` | A typed word or phrase lookup answered in text outside the conversation. |
| `Mistake log` | Opt-in local storage for grammar categories only, with no learner text or feedback text. |
| `Session history` | Opt-in text-only stored transcript and feedback, excluded from hints and audio. |
| `Thermal guard` | Read-only GPU-temperature admission control that pauses new GPU work while hot. |
| `Active session` | A server Session associated with an open WebSocket. |
| `Release gate` | External evidence not satisfiable by executable tests alone. |
| `Public release` | Deployment offered beyond the trusted local/LAN operator context. |

