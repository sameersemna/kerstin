---
title: "Cycle 4 — T041 privacy and AI disclosure"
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
agent_notes: Historical cycle record; do not override current canonical state.
---

# Cycle 4 — T041 privacy and AI disclosure

> **This document is the source of truth for:** the historical recursive-cycle record: Cycle 4 — T041 privacy and AI disclosure.
> **It is NOT the source of truth for:** current implementation state or roadmap/status rulings; use STATUS.md, ROADMAP.md and backlog.md.

**Date:** 2026-12-30

## Goals

- Add privacy, Impressum and AI-disclosure materials.
- Visible AI/data disclosures in the UI.
- Keep operator identity and legal review as external publication gates.

## Tasks completed

- Added `docs/PRIVACY.md`, `docs/IMPRESSUM.md` and `docs/AI_DISCLOSURE.md`.
- Added public static privacy/Impressum/AI pages.
- Added footer disclosure links to index, history and login.
- Added D027 and ticked T041.
- Filled the T041 Worker and Review sections.

## Tests run

- `make test`: 330 Python + 55 JavaScript tests passed.
- `make lint`: passed.
- A temporary server served all three static pages; privacy, placeholder and
  AI-disclosure markers were checked with curl.

## Research performed

- Official GDPR EUR-Lex source.
- Official EU AI Act EUR-Lex source.
- Official German DDG §5 source.
- Public policy-pattern searches and repository status checks.
- Tavily configuration restricted tool access; no external Tavily search ran.

## Decisions made

- No operator identity or legal qualification is fabricated.
- The Impressum/privacy/AI disclosures are implementation notices, not legal
  advice or certification.
- Public deployment remains blocked until external operator details and review.

## Blockers

- Real operator name/address/email and qualified local legal review.
- STT/LLM/TTS host retention arrangements must be confirmed by the operator.

## Next-cycle intentions

- Research T042 cloud GPU deployment and cost-per-minute model.
