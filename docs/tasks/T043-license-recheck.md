# T043 follow-up — upstream license recheck

**Branch:** `task/T043-license-recheck` · **Mode:** Docs | Audit · **Owner:** implementation worker · **Reviewer:** lead/reviewer

## Goal

Record an initial upstream recheck and keep unresolved/public-build items explicit.

## Findings

- Ollama runtime, Whisper and ONNX Runtime: MIT upstream.
- Piper upstream engine: MIT; installed `piper-tts` package: GPL-3.0-or-later.
- espeak-ng: GPL-3.0.
- Kokoro base/Thorsten tags include Apache-2.0.
- Gemma 4 and exact Qwen3 license fields need upstream card verification.

## Acceptance criteria

- [ ] `docs/LICENSES.md` records the recheck date.
- [ ] Public default remains Piper Thorsten.
- [ ] `make licenses` passes.
- [ ] Remaining upstream cards are external follow-ups.
