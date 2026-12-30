# Cycle 7 — Security hardening

**Date:** 2026-12-30

## Goals

- Bound WebSocket text and audio inputs.
- Fail safely on malformed JSON and non-object JSON.
- Add strict login field lengths and types.

## Tasks completed

- Added 64 KiB text and 10 MiB binary frame limits.
- Added malformed/non-object JSON errors.
- Added strict Pydantic login field constraints.
- Updated T044 Worker report and STATUS/changelog.
- Added focused auth/WebSocket framing tests.

## Tests run
- T044-focused auth/WebSocket tests: 87 passed.
- Full suite: 335 Python + 55 JavaScript tests passed.
- `make lint`: passed.

## Decisions made

- D030: bounded WebSocket input and strict login fields.

## Next-cycle intentions

- Add observability and health metrics with no telemetry.
