# Cycle 16 — T043 upstream license recheck

**Date:** 2026-12-30

## Goals

- Recheck upstream license metadata.
- Record unresolved public-release items.

## Tasks completed

- Updated `docs/LICENSES.md` with a dated recheck.
- Verified Ollama, Whisper, Piper upstream repo, espeak, ONNX and Kokoro tags.
- Kept unresolved Gemma/Qwen/Piper card details explicit.

## Tests run

- `make licenses`: clear for the public default.
- `make test` and `make lint` remain the executable acceptance baseline.
