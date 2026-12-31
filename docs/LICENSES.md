---
title: "Component licenses"
doc_type: reference
status: active
authority: source-of-truth
owner: TBD
last_reviewed: 2026-12-31
supersedes: []
related: []
agent_notes: Use this document according to its scope and authority.
---

# Component licenses

> **This document is the source of truth for:** component, voice and package license evidence.
> **It is NOT the source of truth for:** legal advice or qualified distribution review.

TTS public/configured default: **Piper Thorsten** (D029).

## T043 upstream recheck — 2026-12-30

Public sources checked:

| Component | Result |
|---|---|
| Ollama runtime | MIT (`ollama/ollama`) |
| OpenAI Whisper | MIT (`openai/whisper`) |
| Piper engine | MIT upstream repo (`rhasspy/piper`) |
| Piper package `piper-tts` | GPL-3.0-or-later in installed metadata |
| Piper voices / Thorsten | Thorsten dataset and Piper voice repository; retain CC0/voice-card verification per release |
| Hexgrad Kokoro base | HuggingFace tags include Apache-2.0 |
| Thorsten Voice Kokoro | HuggingFace tags include Apache-2.0 |
| espeak-ng | GPL-3.0 |
| ONNX Runtime | MIT |
| Silero VAD | MIT |

Items still requiring upstream/release verification:

- Kokoro training/source lineage for synthetic voice variants,
- qualified legal review of GPL distribution mechanics and release packaging.

Kerstin may become a public, paid service. T043 verified the public
default/catalog on 2026-12-30; upstream model/voice cards should still be
rechecked before a new public build. This table is not legal advice.

### 2026-12-30 upstream source recheck

- Gemma 4 26B A4B: Apache-2.0 at `google/gemma-4-26B-A4B-it` and `google/gemma-4-26B-A4B`.
- Gemma 4 31B: Apache-2.0 at `google/gemma-4-31B-it`.
- Qwen3 14B: Apache-2.0 at `https://huggingface.co/Qwen/Qwen3-14B`.
- Kokoro-82M: Apache-2.0 at `https://huggingface.co/hexgrad/Kokoro-82M`.
- Kokoro Thorsten: Apache-2.0 plus Thorsten-Voice CC0 dataset at `https://huggingface.co/Thorsten-Voice/Kokoro`.
- Piper Thorsten medium: voice model card records Thorsten dataset CC0 at `https://huggingface.co/rhasspy/piper-voices/blob/main/de/de_DE/thorsten/medium/MODEL_CARD`.
- Piper upstream: MIT at `https://github.com/rhasspy/piper/blob/master/LICENSE.md`; installed `piper-tts` metadata is GPL-3.0-or-later.
- espeak-ng: GPL-3.0 at `https://github.com/espeak-ng/espeak-ng/blob/master/COPYING`.

### GPL distribution checklist

For a hosted-only deployment, receiving GPL notice/source obligations as a
distribution obligation does not replace local runtime and package review.
Before distributing or publishing a container/app bundle containing
`piper-tts` or espeak-ng:

- preserve each GPL license and applicable source provenance,
- include the corresponding source offer or written offer for the exact
  distributed binary/package version,
- preserve upstream copyright and modification notices,
- verify that relinked/repackaged dependencies and container layers expose the
  correct source and license files,
- record the chosen distribution mechanism in the public-build release checklist.

| Component | Role | License (as understood) | Commercial OK? | Notes |
|---|---|---|---|---|
| FastAPI, Uvicorn, httpx, pydantic | server | MIT / BSD | ✅ | |
| OpenAI Whisper weights | STT | MIT | ✅ | |
| faster-whisper / CTranslate2 | STT (optional) | MIT | ✅ | |
| Qwen3 (Ollama) | LLM | Apache 2.0 | ✅ | default |
| Mistral Small 3.x | LLM alt | Apache 2.0 | ✅ | |
| Gemma 4 (`gemma4:26b`) | LLM (default, D015) | Apache 2.0 (official upstream card) | ✅ | 26B A4B official card confirmed 2026-12-30 |
| Gemma 4 31B (`gemma4:31b`) | LLM (feedback eval only) | Apache 2.0 (official upstream card) | ✅ | 31B official card confirmed 2026-12-30 |
| Qwen3 14B | LLM alt | Apache 2.0 (official upstream card) | ✅ | official card confirmed 2026-12-30 |
| Ollama | LLM runtime | MIT | ✅ | |
| piper-tts (piper1-gpl) | TTS engine | GPL-3.0 | ⚠️ | OK for a hosted service; distribution of a bundled app has GPL obligations. Original rhasspy/piper was MIT. |
| Piper voices `de_DE-thorsten-medium` (default), `-high` | TTS voice | Thorsten dataset CC0 (upstream model card) | ✅ | confirmed 2026-12-30 |
| Kokoro-82M base weights (`hexgrad/Kokoro-82M`) | TTS model | Apache-2.0 | ✅ (verify) | base of all Kokoro voices; check hexgrad's training-data statement (it mentions synthetic audio) in T043 |
| kokoro (semidark fork) | TTS engine | Apache-2.0 | ✅ | pinned `b96fef95e6a746495f92443fac7c688f90fc57fc`; fork of hexgrad/kokoro for German |
| misaki (semidark fork) | G2P | Apache-2.0 | ✅ | pinned `6d252a2e02f3b030f22f56686f1a73786c16ffc8`; uses espeak-ng |
| espeak-ng | G2P runtime | GPL-3.0 | ⚠️ | same situation as Piper; system library, no bundling decided |
| torch | TTS runtime | BSD-3-Clause | ✅ | CUDA wheel 2.9.1+cu130 in `.venv-kokoro` only |
| Kokoro German Thorsten (`Thorsten-Voice/Kokoro`) | TTS voice | Apache-2.0; Thorsten-Voice dataset CC0 | ✅ | weights and dataset card saved under `voices/kokoro/thorsten/` |
| Kokoro German Kerstin (`cryptomilk/kokoro-german-kerstin`) | legacy/evaluation voice | Apache-2.0; Kerstin 1.0 dataset CC0-1.0; synthetic base provenance unresolved | ❌ not in public catalog | removed from the public voice catalog by D029; no commercial claim until upstream source provenance is resolved |
| Kokoro German Victoria (`kikiri-tts/kikiri-german-victoria`) | evaluation voice | Apache-2.0 on weights; synthetic base provenance unresolved | ❌ not in public catalog | not offered through the production catalog |
| Coqui XTTS v2 | legacy/evaluation TTS | Coqui Public Model License | ❌ not shipped | non-commercial — do not use in the default or public path |
| @ricky0123/vad-web | browser VAD | ISC | ✅ | |
| Silero VAD model | VAD | MIT | ✅ | |
| onnxruntime-web | browser runtime | MIT | ✅ | |
| @playwright/test | E2E test runner (dev-only) | Apache-2.0 | ✅ | never ships to users; installs browsers separately (`npx playwright install`) |
| @axe-core/playwright | a11y scan (dev-only) | MPL-2.0 | ✅ | testing library; MPL file-level copyleft does not affect the app |

The browser assets for `@ricky0123/vad-web`, the Silero VAD model and `onnxruntime-web` are downloaded by `make vendor` into `frontend/vendor/` (gitignored) together with each package's `LICENSE` file.
