---
title: "Privacy notice"
doc_type: reference
status: active
authority: source-of-truth
owner: TBD
last_reviewed: 2026-12-31
supersedes: []
related: []
agent_notes: Use this document according to its scope and authority.
---

# Privacy notice

> **This document is the source of truth for:** current privacy and data-processing implementation.
> **It is NOT the source of truth for:** qualified legal review or operator identity.

This document describes the current implementation of Kerstin. It is an
implementation notice, not legal advice. A qualified review and the operator's
real identity/contact details are required before public deployment.

## 1. Controller placeholders

Before public use, replace these placeholders:

- Controller/operator: `[[BETREIBER_NAME]]`
- Address: `[[BETREIBER_ADRESSE]]`
- Email: `[[BETREIBER_EMAIL]]`
- Data-protection contact: `[[DATENSCHUTZKONTAKT]]`
- Host location: `[[HOST_LOCATION]]`

## 2. Data processed

Kerstin processes:

- microphone audio temporarily for speech-to-text,
- transcript text for conversation and feedback,
- feedback Markdown,
- optional mistake categories,
- optional text-only session history,
- auth usernames, access tokens in environment configuration and signed
  in-memory/session cookie state.

The default application path does not write microphone audio or transcripts to
disk. Audio dumps require an explicit future debug feature and are not enabled
by the current default.

## 3. Data flow

The browser sends microphone PCM audio to the local/remote STT backend configured
by the operator. Transcript text is held in memory for the active session and
is sent to the configured Ollama model for conversation and feedback.

Kerstin's reply text is sent to Piper or Kokoro TTS and then returned to the
browser as audio. Local service URLs and shared hosts are operator-controlled.
No telemetry or analytics is implemented.

Logs do not intentionally include learner text or feedback text.

## 4. Opt-in storage

Kerstin does not silently save full transcripts or feedback:

- the learner enables session history explicitly;
- history stores text messages and feedback in `data/history.sqlite3`;
- no audio, hint text or exam moderation markers are stored in history;
- sessions are pruned after 180 days by default;
- learner-facing clear-all and per-session deletion are available.

The mistake log is also opt-in and stores grammar categories only. It does not
store learner sentences or feedback text.

## 5. Authentication

Authentication is disabled by default for localhost compatibility. When enabled,
access tokens remain in server environment configuration, session cookies are
signed and HttpOnly, and access tokens are not written to browser localStorage.
Per-user/session limits are in memory and reset on process restart.

The T040 implementation does not provide persistent accounts, MFA or SSO.

## 6. Retention and deletion

- active conversation text: memory only,
- history and feedback: 180 days by default, unless deleted earlier,
- mistake categories: 180 days by default,
- session cookies: 8 hours by default,
- auth and limit state: process memory only.

Deletion APIs and UI actions should be tested after deployment.

## 7. Rights and requests

Depending on the applicable GDPR basis, a data subject may request access,
rectification, erasure, restriction, objection or portability. Complaints may
be directed to the relevant supervisory authority.

Before public use, document the operator's contact and the actual data
processing arrangements for hosted STT/LLM/TTS services.

## 8. Sources

- Regulation (EU) 2016/679 (GDPR): https://eur-lex.europa.eu/eli/reg/2016/679/oj
- Regulation (EU) 2024/1689 (EU AI Act): https://eur-lex.europa.eu/eli/reg/2024/1689/oj
- German Digital Services Act, section 5: https://www.gesetze-im-internet.de/ddg/__5.html

This implementation notice is not a substitute for qualified legal review.
