# Cycle 27 — License recheck

**Date:** 2026-12-30

## Tasks completed

- Rechecked Gemma 4 26B/31B, Qwen3 14B, Kokoro-82M and Thorsten cards.
- Confirmed Piper Thorsten voice dataset provenance and CC0 card.
- Documented Piper/espeak GPL source/notice obligations for distributed builds.
- Added license audit JSON distribution-gate reporting.

## Tests run

- `make licenses`: passed.
- License audit unit test passed.
- `make test`: 342 Python +55 JavaScript passed.
- `make lint`: passed.
