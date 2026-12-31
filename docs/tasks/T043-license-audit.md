---
title: "T043 — License audit"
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

# T043 — License audit

> **This document is the source of truth for:** the historical task specification and Worker report for T043 — License audit.
> **It is NOT the source of truth for:** current implementation state or roadmap/status rulings; use STATUS.md, ROADMAP.md and backlog.md.

**Branch:** `task/T043-license-audit` · **Mode:** Docs | Code · **Owner:** implementation worker · **Reviewer:** lead/reviewer

## Goal

Audit every shipped component, remove unresolved synthetic/voice entries from
the public default path and make the license report reproducible.

## Spec

1. Update `docs/LICENSES.md`:
   - add an audit date and source/status per component,
   - mark GitLab/Piper/Kokoro/Whisper/Ollama/browser/runtime dependencies,
   - document GPL obligations for bundled Piper/espeak-ng components,
   - remove Victoria and unresolved Kokoro Kerstin entries from the public
     default/catalog surface,
   - mark evaluation-only/non-commercial components as not shipped.

2. Add `scripts/license_audit.py`:
   - dependency-light Python CLI,
   - read installed package metadata with `importlib.metadata`,
   - check required vendor license files,
   - scan the public voice catalog/default for unresolved entries,
   - emit text or `--json`,
   - exit nonzero for unresolved public-default/license conditions.

3. Switch the public default TTS voice:
   - `KERSTIN_TTS_VOICE_DEFAULT=piper-thorsten`,
   - remove `kokoro-kerstin` from `VOICES`,
   - keep `kokoro-thorsten` and `piper-thorsten` as clearly licensed options,
   - update tests and fallback resolution.

4. Add `make licenses` to run the audit.

5. Update `docs/STATUS.md`, `docs/ROADMAP.md`, `docs/backlog.md`,
   `CHANGELOG.md`, `README.md` and `docs/DECISIONS.md`.

## Out of scope

- Changing model weights or downloading additional models.
- Retrofitting third-party license source files into the repository.
- A paid legal opinion.

## Acceptance criteria

- [ ] No unresolved source/provenance entry remains in the public default
      voice catalog.
- [ ] `scripts/license_audit.py --json` exits 0 for the public default.
- [ ] `make licenses` passes.
- [ ] `make test` and `make lint` pass.
- [ ] Piper Thorsten is the public default.
- [ ] Victoria and Kokoro Kerstin are not in the production voice catalog.
- [ ] T043 is ticked and STATUS records the audit result.

## Worker report

- **Changed files:** `backend/kerstin/voices.py`, `backend/kerstin/config.py`, `backend/kerstin/session.py`, `backend/kerstin/main.py`, `backend/tests/test_voices.py`, `backend/tests/test_api_voices.py`, `backend/tests/test_session.py`, `frontend/tests/voice_ui.test.js`, `scripts/license_audit.py`, `backend/tests/test_license_audit.py`, `Makefile`, `docs/LICENSES.md`, `docs/tasks/T043-license-audit.md`, `docs/DECISIONS.md`, `docs/STATUS.md`, `docs/ROADMAP.md`, `docs/backlog.md`, `CHANGELOG.md`, `README.md`, `.env.example`, `docs/ARCHITECTURE.md`, `docs/iteration-log/cycle-09-t043.md`.
- **How tested:** `make licenses` passed; `make test` passed 333 Python + 55 JavaScript tests; `make lint` passed. License audit returned the public default Piper Thorsten and public catalog Kokoro Thorsten/Piper Thorsten.
- **Measurements (if any):** Public voice and package metadata were checked locally; no live model download or paid license opinion was used.
- **Deviations from spec / extra files touched:** Kokoro Kerstin was removed from the catalog rather than merely marked unavailable. Piper Thorsten became the default.
- **New dependencies (+license):** None.
- **Open questions:** Qualified upstream card review is still recommended before public redistribution, especially for Gemma/Qwen, Piper/espeak GPL obligations and Kokoro Thorsten.

## Review

- **Verdict:** Accepted.
- **Notes:** Public default/catalog and license audit are clear. External upstream-card and GPL redistribution review remain recommended before paid/public release.
