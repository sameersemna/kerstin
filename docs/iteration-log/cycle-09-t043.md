# Cycle 6 — T043 license audit

**Date:** 2026-12-30

## Goals

- Audit public and shipped component licenses.
- Remove unresolved synthetic voices from the public default.
- Add a reproducible license audit command.

## Tasks completed

- Switched the public default from Kokoro Kerstin to Piper Thorsten.
- Removed Kokoro Kerstin from the production voice catalog.
- Added `scripts/license_audit.py`, tests and `make licenses`.
- Updated LICENSES, STATUS, ROADMAP and T043 Worker report.

## Tests run

- `make licenses`: clear for the public default.
- `make test`: 333 Python + 55 JavaScript tests passed.
- `make lint`: passed.

## Research performed

- Installed package metadata for FastAPI, Uvicorn, HTTPX, Pydantic and Piper.
- Vendor license files.
- GitHub and model-card metadata for Ollama, Whisper, Kokoro, Piper and voice projects.
- Unresolved synthetic voice entries were removed rather than shipped.

## Decisions made

- D029: Piper Thorsten is the public TTS default.
- Kokoro Kerstin and Victoria are not production voice options.
- GPL components remain documented; hosted/bundled obligations require review.

## Blockers

- Qualified upstream model-card review and public-distribution GPL review.
- No live model download or paid legal opinion was used.

## Next-cycle intentions

- Start Cycle 7 hardening: security review, input validation and resource cleanup.
