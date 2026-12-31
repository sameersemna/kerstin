---
title: "T041 — Privacy, Impressum and AI disclosure"
doc_type: planning
status: deprecated
authority: supporting
owner: TBD
last_reviewed: 2026-12-31
supersedes: []
related:
  - ../ROADMAP.md
  - ../STATUS.md
  - ../backlog.md
  - ../WORKFLOW.md
agent_notes: Historical task record; do not override current canonical state.
---

# T041 — Privacy, Impressum and AI disclosure

> **This document is the source of truth for:** the historical task specification and Worker report for T041 — Privacy, Impressum and AI disclosure.
> **It is NOT the source of truth for:** current implementation state or roadmap/status rulings; use STATUS.md, ROADMAP.md and backlog.md.

**Branch:** `task/T041-privacy-compliance` · **Mode:** Docs | UI · **Owner:** implementation worker · **Reviewer:** lead/reviewer

## Goal

Prepare the local/public-facing release gate with an accurate privacy notice,
German Impressum template, and clear AI disclosure. Do not publish invented
operator details or claim legal compliance/certification.

## Context

- T023 stores text and feedback only when the learner opts in.
- T020 stores mistake categories only.
- T040 adds opt-in auth and in-memory limits.
- No audio is written to disk by the default application path.
- The EU AI Act and GDPR require disclosure/privacy review before public use.

## Spec

1. Add `docs/PRIVACY.md` in English:
   - describe controller/operator placeholders,
   - state that audio is processed transiently and not written by default,
   - state that transcripts stay in memory until session end,
   - document opt-in history and mistake-category storage,
   - document 180-day retention and deletion,
   - document auth cookie and access-token handling,
   - document logs, telemetry and local/shared-service data flows,
   - describe security, rights, retention, changes and public-release limits,
   - link to D020, D023, D025 and D026.

2. Add `docs/IMPRESSUM.md` in German:
   - contain explicit placeholders for operator name, address, email,
     VAT/register information and supervisory contact if applicable,
   - state that the placeholders must be replaced before public release,
   - reference the German service-provider information requirement and note
     that a qualified review may be required.

3. Add `docs/AI_DISCLOSURE.md`:
   - say that Kerstin is an AI-generated conversational system, not a person,
   - say that answers may contain errors and are not medical/legal/official
     exam advice,
   - state that exam feedback is an estimate, not an official score,
   - link to EU AI Act transparency obligations as an implementation source.

4. Add public static pages:
   - `frontend/privacy.html`
   - `frontend/impressum.html`
   - `frontend/ai-disclosure.html`
   - no auth or API dependency is required for these pages.

5. Add concise UI links/disclosure:
   - index footer: „KI-gespräch · Kerstin ist ein KI-Assistent; Antworten
     können Fehler enthalten.“
   - links to Datenschutz, Impressum and KI-Hinweis,
   - history and login pages include the same AI disclosure footer.

6. Update `README.md`, `CHANGELOG.md`, `docs/ROADMAP.md`, `docs/STATUS.md`
   and `docs/backlog.md`.

## Out of scope

- Inventing a real operator name/address/email.
- Legal advice or certification of GDPR/EU AI Act compliance.
- Adding consent management, analytics or telemetry.
- Publishing or deploying outside the local network.

## Acceptance criteria

- [ ] Privacy, Impressum and AI-disclosure documents exist.
- [ ] No real operator identity is invented; placeholders are clearly marked.
- [ ] No-audio-storage and opt-in-history claims match the code.
- [ ] Static public pages and footer links are present.
- [ ] AI disclosure is visible on index/history/login.
- [ ] T041 is ticked only after an external operator-review gate is recorded.
- [ ] `make test` and `make lint` pass.

## Worker report

- **Changed files:** `docs/PRIVACY.md`, `docs/IMPRESSUM.md`, `docs/AI_DISCLOSURE.md`, `frontend/privacy.html`, `frontend/impressum.html`, `frontend/ai-disclosure.html`, `frontend/index.html`, `frontend/history.html`, `frontend/login.html`, `frontend/style.css`, `docs/tasks/T041-gdpr.md`, `docs/DECISIONS.md`, `docs/ROADMAP.md`, `docs/STATUS.md`, `docs/backlog.md`, `CHANGELOG.md`, `README.md`, `docs/iteration-log/cycle-07-t041.md`.
- **How tested:** `make test` and `make lint` plus static-page/content checks. No GPU or external service work was required.
- **Measurements (if any):** No runtime latency change. Privacy claims were checked against T020, T023 and T040 implementation.
- **Deviations from spec / extra files touched:** None. Operator identity fields remain placeholders by design.
- **New dependencies (+license):** None.
- **Open questions:** Sameer must supply operator name/address/email/register/VAT/DPO details for real publication.

## Review

- **Verdict:** Accepted with external operator-review gate.
- **Notes:** Documents and static UI are accurate to the implementation. Public release remains blocked until the real operator identity and qualified German legal/privacy review are supplied.
