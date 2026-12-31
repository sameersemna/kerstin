---
title: Kerstin product requirements
doc_type: prd
status: active
authority: source-of-truth
owner: TBD
last_reviewed: 2026-12-31
supersedes: []
related:
  - ../ROADMAP.md
  - ../STATUS.md
  - ../DECISIONS.md
  - ../ARCHITECTURE.md
  - ./SRS.md
agent_notes: Use this for product intent and scope. Use SRS.md for verifiable requirements.
---

# Product requirements

> **This document is the source of truth for:** Kerstin's product intent, target users and product scope.
> **It is NOT the source of truth for:** verifiable interface requirements, implementation architecture or current verification status.

## Product summary

Kerstin is a local, real-time German speaking partner for learners at B2 level.
The learner talks through a browser; Kerstin listens, replies, asks follow-up
questions and challenges the conversation in a peer-like voice. Kerstin does
not correct the learner mid-conversation; feedback is provided after the
session.

## Persona

Kerstin is a fellow B2 learner from Göteborg living in Berlin. She speaks correct
B2-range German, uses a peer voice rather than a teacher voice, avoids
mid-conversation corrections and keeps replies concise.

## Primary goals

- Enable natural spoken German practice through a browser.
- Support free conversation and selected B2 exam-style presets.
- Preserve learner privacy and local-first operation.
- Release feedback, hints and optional text-only history without storing audio.
- Keep GPU and latency behavior compatible with shared workstation use.

## Core users

| User | Need |
|---|---|
| German learner | Practice spontaneous spoken German and receive post-session feedback |
| Local operator | Run or deploy Kerstin with known resource, privacy and license constraints |
| Agent contributor | Orient quickly and verify changes against existing architecture and status |

## Product scope

### In scope

- Browser microphone input and browser playback.
- Speech-to-text, Ollama chat, German sentence splitting and text-to-speech.
- Free conversation and two exam presets.
- End-of-session feedback and unofficial exam estimates.
- Typed hints outside the conversation.
- Opt-in text-only local session history.
- Authentication and limits for public or LAN deployments.
- Privacy, Impressum and AI-disclosure notices.
- Local and vendor-neutral cloud deployment documentation.

### Out of scope

- Official telc or Goethe scoring.
- Pronunciation or fluency scoring from text only.
- Permanent voice, transcript or telemetry storage by default.
- Machine-wide GPU clock or power caps.
- MFA, SSO or persistent account management in the default authentication design.

## Experience principles

- Peer rather than tutor.
- No mid-conversation correction.
- B2-range German in 1–3 sentences outside explicit exam/feedback formats.
- Local-first and privacy-preserving.
- Flat, restrained, accessible UI without decorative gamification.
- Shared-GPU and latency behavior visible in status and metrics.

## Success signals

- The browser completes a voice turn without unrelated GPU work or manual audio storage.
- Feedback is shown after the conversation and clearly labelled as unofficial when relevant.
- Tests, lint and UI accessibility suites pass.
- Public-release and legal gates remain explicit rather than inferred.

## Related requirements

- Functional and interface requirements: [SRS](./SRS.md)
- Architecture: [Architecture](../ARCHITECTURE.md)
- Protocol: [Protocol](../PROTOCOL.md)
- Direction: [Roadmap](../ROADMAP.md)
- Release evidence: [Release gates](../RELEASE_GATES.md)

