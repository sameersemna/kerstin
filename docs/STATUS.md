---
title: "Status"
doc_type: quality
status: active
authority: source-of-truth
owner: TBD
last_reviewed: 2026-12-31
supersedes: []
related: []
agent_notes: Use this document according to its scope and authority.
---

# Status

> **This document is the source of truth for:** current verified and unverified state.
> **It is NOT the source of truth for:** long-term direction or itemized future work.

Use [ROADMAP.md](./ROADMAP.md) for direction and [backlog.md](./backlog.md) for
open work. Do not copy future items or roadmap phases into this status section.

_Last updated: 2026-12-30 (T050 final closeout)_

## Works on the GB10 (T001, 2026-11-04)
- End-to-end headless: `make smoke` passes. German utterance → whisper.cpp (`:8768`, `language=de`) → Ollama → Piper → WAV over `/ws`.
- Versions: Python 3.12.3 (aarch64), piper-tts 1.8.0 (installs cleanly), Ollama 0.34.2, `think: false` works (no `<think>` text seen).
- Model: **`gemma4:26b`**, the default since D015 (≈17 GB, 100% GPU, `think: false` accepted). Previous default `qwen3:14b` stays available.
- Warm latency (server-side, from receiving the utterance): first audio 1.2–2.2 s. STT 0.36–0.70 s (varies with load on the shared Whisper server), LLM first token +0.1 s, first sentence complete ≈0.7 s later, Piper ≈0.65 s for the first sentence. Cold first turn: ≈8.8 s (model load).
- GPU stayed at 47–59 °C during smoke runs.

- Browser path works (Sameer, 2026-11-04): mic → vad-web (CDN) → reply audio over the SSH tunnel.
- Browser assets vendored (T003): `make vendor` downloads vad-web 0.0.22 + onnxruntime-web 1.14.0 (SHA-pinned) into `frontend/vendor/`; no CDN at runtime. Headless check with jsDelivr blocked passed; Sameer's browser check on the vendored files is pending. Only `ort-wasm-simd.wasm` is shipped (browsers without WASM SIMD, e.g. Safari < 16.4, will fail VAD init).

- HTTPS on the LAN (T032): Uvicorn TLS with a local CA (`make certs`). Verified with curl and a `wss://` smoke test from the GB10; Sameer's check from the Mac is still pending. Names in the cert: `promaxgb10-6116.fritz.box` (recommended), `.local`, `192.168.178.55`, `localhost`.
- systemd user service (T031): `make service-install` installs `kerstin.service`, restarts on failure with a 3-start/5-minute limit, logs to journald; `make service-status`, `make logs`, `make service-uninstall`.
- Voice selection (T018/T043): `piper-thorsten` public default, `kokoro-thorsten` optional sidecar voice, per-session TTS, Piper fallback, sidecar allowlist and idle GPU release; unresolved Kokoro Kerstin/Victoria voices are not in the production catalog.
- mDNS caveat: avahi advertises the Docker bridge (`172.30.0.1`) for `promaxgb10-6116.local`, so prefer the `.fritz.box` name or the IP.

## Latency baseline (T002, `make bench`, 20 warm turns, qwen3:14b)
| ms (p50 / p90) | STT | LLM 1st token after STT | wait for 1st sentence | TTS 1st sentence | first audio (server) | + VAD tail 768 → est. real |
|---|---|---|---|---|---|---|
| Piper thorsten-**high** | 484 / 652 | 123 / 764 | 454 / 1200 | 398 / 1013 | 1935 / 3345 | **2703 / 4113** |
| Piper thorsten-**medium** | 478 / 669 | 156 / 860 | 554 / 1357 | 190 / 338 | 1881 / 2636 | **2649 / 3404** |

Target < 1500 ms. Biggest stages: VAD tail (768, fixed), STT (~480, shared server), first-sentence decode (~450–550), TTS (190–400).
Since T005: random `seed` per request (`KERSTIN_LLM_SEED` fixes it for benches), and a warm-up on `start` loads the model while the opener plays. Cold first turn: 1.4 s to first audio (was 8.8 s). Warm p50 first audio after T005: 1.8 s server-side.

Since T006: the first clause (≥ 4 words at `,` `;` `:` `–`) is spoken early. Paired A/B (fixed seed): median −379 ms first audio; 0 cost when no clause. Estimated real end-of-speech → audio now ≈ 2.2–2.6 s p50 (D013 open).

T015 latency with `gemma4:26b` (fixed seed, `--runs 2`): first audio p50/p90 1384/1661 ms server-side → est. real 2152/2429 ms with the VAD tail. The T002 table above is the `qwen3:14b` baseline.

T007 early STT (fixed seed 17, `--runs 2`, Kokoro-kerstin, 20 warm turns): without early STT first audio 1232/1513 ms server-side → est. real **2000/2280 ms**; with `--early-stt` 642/1059 ms → est. real **1410/1827 ms**. `stt_wait_ms` 0/104 ms (p50/p90); 20/20 drafts committed and used, 0 wasted STT. Target p50 < 1500 ms met; p90 remains above. Lead fix: frames between the VAD thresholds also invalidate a draft (they stay in the final audio without resetting the tail). Real-speech wasted-draft rate is unmeasured; the fake-mic mid-sentence pause run wasted 2 drafts in one turn.

## Works (verified in a dev sandbox)
- Unit tests: sentence splitter (abbreviations, ordinals, quotes) and session pipeline with fake STT/LLM/TTS, including barge-in cancel, feedback and early-STT draft/commit paths. `make test` → 303 Python + 45 JS (`node --test`: mic gate, Markdown renderer, exam UI, voice UI, early STT) passed.
- App starts; `/health`, `/api/scenarios`, `/`, static files served; WebSocket `start` → session + opener text.
- Session history (T023): opt-in text-only SQLite storage for transcripts and feedback, 180-day pruning, per-session and clear-all deletion, `/api/history` CRUD routes and `/history.html`. `make test` → 315 Python + 55 JS passed; `make lint` passed. A live plain-HTTP smoke returned an enabled empty history, served `/history.html`, and did not create `data/history.sqlite3` on list/detail reads. Lighthouse: Accessibility 100, Agentic Browsing 100.
- History export follow-up: stored sessions can be downloaded as Markdown or JSON from `/history.html`; export uses the existing auth/retention rules and stores no audio.
- History search follow-up: `/history.html` can search stored title/scenario/exam/feedback/message text through the protected `/api/history/search` route.
- History ownership follow-up: stored sessions carry an owner and list/detail/search/export/delete/clear operations are scoped to the authenticated principal; auth-disabled mode uses `local`.
- History retention follow-up: list/search/get trigger 180-day pruning; clear/delete remain owner-scoped and VACUUM removes text data.
- History cursor follow-up: list/search APIs return opaque `next_cursor` values and the history page appends pages with “Mehr laden”.
- Authentication (T040): opt-in configured access-token allowlist, signed HttpOnly/SameSite session cookies, login/logout/me APIs, protected HTTP and WebSocket routes, and in-memory per-user/global concurrency plus HTTP minute limits. Auth is disabled by default. `make test` → 330 Python + 55 JS passed; `make lint` passed. Live smoke verified public `/health`, 303 unauthenticated root, 401 protected scenarios, login, authenticated scenarios and logout.
- Privacy/AI disclosure (T041): privacy, Impressum and AI-disclosure documents plus public static pages and visible footer notices. The no-audio-default and opt-in history claims match the implementation. Operator identity and qualified legal review remain external publication gates.
- Cloud deployment (T042): vendor-neutral Docker/Docker-Compose scaffold, NVIDIA GPU reservation, app/Ollama healthchecks, persistent volumes and dependency-free cost CLI. `make cloud-config` validates Compose and `make cloud-cost` emits a vendor-neutral estimate. No live provider, credentials or spend is required for this stage.
- Local benchmark follow-up (T042): `latency_bench --json-out` writes raw measured rows/temperatures and `benchmark_report` prints p50/p90/max without starting a live GPU job.
- Benchmark report follow-up (T042): summaries now include derived stage timing and the estimated end-of-speech-to-first-audio p50/p90/max and reject empty payloads.
- License audit (T043): Piper Thorsten is the public default; Kokoro Thorsten and Piper Thorsten are the only production voices. Kokoro Kerstin, Victoria and Coqui XTTS are outside the public catalog. `make licenses` passes; package/vendor metadata is recorded in `docs/LICENSES.md`.
- License recheck (T043 follow-up): Gemma 4 26B/31B, Qwen3 14B, Kokoro and Thorsten cards are confirmed; Piper/espeak GPL distribution obligations are documented. Qualified legal review remains external.
- Security hardening (T044): WebSocket text frames are capped at 64 KiB, binary audio frames at 10 MiB, malformed/non-object JSON gets a JSON error, and login username/token fields are strictly typed and length-bounded. Full suite/lint pass.
- Reverse-proxy follow-up (T044): local Nginx smoke verifies health 200, 10 MiB body policy 413 and WebSocket upgrade 101; real TLS/DNS is external.
- Observability (T045): `/health` includes process-local uptime/active-session/counter snapshots, HTTP responses include request ID/process time, and middleware logs no query text or transcript content. No external exporter or telemetry is added.
- Local observability dashboard (T045 follow-up): `/dashboard.html` refreshes `/health.observability` every 5 seconds with uptime, active sessions and sorted counters.
- UI accessibility (T046): main, history, login, privacy, Impressum and AI-disclosure pages pass a 320 px Lighthouse accessibility score of 100. Main 320 px reflow has zero horizontal overflow; touch targets for links/inputs were raised to 44 px.
- UI automation (T046 follow-up): `make ui-a11y` audits seven critical pages at 320 px and requires accessibility 100.
- UI automation (T046 Playwright/axe follow-up): `make ui-ux` passes 40 Playwright/axe UI tests, including 320 px WCAG A/AA and overflow checks for history, login, legal and dashboard routes.
- CSP/HSTS follow-up (T049): app and nginx sample mirror no-sniff, frame deny, referrer, permissions and CSP; HSTS is HTTPS-only.
- Hardening polish (T049): security headers, HSTS for HTTPS, no-store sensitive routes and focused observability/auth tests pass.
- UI automation (T046 follow-up): `make ui-a11y` audits seven critical pages at 320 px and requires accessibility 100.
- UI automation (T046 follow-up): `make ui-a11y` audits seven critical pages at 320 px and requires accessibility 100; the temporary server uses no GPU work.
- Final audit (T047): acceptance matrix complete. 337 Python tests + 55 JavaScript tests pass, lint/licenses/cloud config/cost pass, and `make check` reports Ollama/STT/Piper/vendor/TLS/GPU green. External operator, live-cloud, live-voice and assistive-technology checks remain.
- Second final audit (T050): acceptance matrix complete. 342 Python tests + 57 JavaScript tests pass, lint/licenses/cloud config/cost/proxy/UI automation pass, and `make check` remains green. External operator/legal/live-cloud/live-voice/assistive checks remain.
- Third final audit (T050 follow-up): executable matrix passes 350 Python +57 JavaScript tests, lint, licenses, cloud config/cost, proxy smoke, seven Lighthouse pages, 40 Playwright/axe tests and local environment checks. Operator/legal, live-cloud/billing, real microphone/GPU/assistive and remote-metrics decisions remain external.

Public release evidence is tracked in [docs/RELEASE_GATES.md](./RELEASE_GATES.md); executable tests do not close these gates.

## Not yet verified
- `LocalSTT` (faster-whisper): CTranslate2 PyPI wheels for aarch64 may be CPU-only; CUDA may need a source build. Not on the default path.
- True end-of-speech latency, including the browser VAD tail (T002).

## Known limitations
- **Latency:** p50 target met after T007 (est. 1.41 s end-of-speech → first audio); p90 is still ≈1.83 s because LLM/TTS variance remains outside the hidden STT window.
- German correctness (T015, lead-graded): `gemma4:26b` makes errors in ≈5 % of replies (3/60), and 1 of 10 correction explanations was wrong ("auf dem Tisch"). Better than `qwen3:14b` (18 %) but not zero; keep checking with `make persona-eval`.
- STT filter (T013): an utterance consisting *only* of "Vielen Dank", "Tschüss" or "Amen" is dropped as a likely Whisper hallucination (whisper.cpp outputs these for clicks/noise even at speech level). Gate threshold −55 dBFS: tune it against the "Pegel" shown in the UI.
- Feedback 💡 explanations in English or German (T017, D008): UI selector "Erklärungen", remembered per browser, sent with `end`; server default `KERSTIN_FEEDBACK_LANG=en`. Feedback quality (T016, `make feedback-eval`, 5 planted-error cases, gemma4:26b, revised prompt): DE 14/15 errors found, 0 wrong corrections; EN 13/15, 1 wrong correction (non-word "gefossen"); 0 false corrections of correct German, 0 ungrounded/Kerstin quotes, 0 LaTeX noise. Fixed preposition verbs (*sich kümmern um*) are the weak spot.
- Feedback runs at temperature 0.3 on the chat model (T011, D019): EN/DE recall 93 % on the planted-error eval, 0 wrong corrections, ≈8.5 s p50. `KERSTIN_FEEDBACK_MODEL` exists (eviction-guarded) but is unset; gemma4:31b was too slow/hot.
- Mistake log (T020, D020): opt-in checkbox (default off) stores grammar categories per session in `data/mistakes.sqlite3` (no learner text); "Deine Schwerpunkte" shows 90-day counts; "Alle löschen" wipes it. Categories come from keyword rules on the 💡 explanation (31-line real corpus, 100 %). T040 protects the endpoints when auth is enabled; default localhost mode remains opt-in-by-deployment (D010).
- Focus steering (T024): opt-in "Im Gespräch gezielt üben" picks the top 1–2 logged categories (last 30 days, count ≥ 2) and appends hidden conversation prompts to the system prompt; Kerstin never mentions them. Persona eval: verbposition invite rate 47 % vs 23 % baseline, perfekt/präposition 20 % vs 13 %; no meta talk outside explicit correction requests; +≈12 ms first token.
- Exam training (T021 engine, T026 UI; D021): pick a preset in the mode selector; a panel shows the part, the card, a countdown and „Ich bin bereit“/„Fertig“/„Weiter“; prep auto-advances and mutes the mic (server drops prep audio before STT); the learner talk auto-finishes at time + 30 s. UI verified headless only, voice run pending. Two presets: telc-style "Präsentation, Diskussion und Planung" and Goethe-style "Vortrag und Diskussion", with original practice cards (no official material, no brand names). Kerstin is a fellow candidate: she makes no LLM calls during the learner's talk, asks one follow-up, gives her own talk (≈130/170 words, first sentence ≈0.35–0.5 s), uses "du", pushes back in the discussion and opens planning with a proposal. `make exam-eval`: 3/4 runs pass all checks; the 4th only has 4-sentence replies. Kerstin's German slips are ≈1–3 per 40 replies. After the exam feedback, an „Einschätzung“ (T025, D022) rates Aufgabenerfüllung, Kohärenz, Wortschatz and Grammatik on an own 4-band scale (unter B2 … über B2) with one-sentence reasons and verbatim quotes; grammar is capped by verified error density. Calibration and lead hold-out sets both rank B1 → 1, B2 → 3, C1 → 4 overall; adds ≈5–8 s after the feedback. Text only: no pronunciation/fluency; not an official score.
- Hint box "Wie sagt man …?" (T022, D018): typed query → 2-line German answer (headword with article/plural or forms + example), text only, not in history/feedback; p50 ≈0.9–1.2 s; a concurrent hint delays a turn by ≈0.7 s (`OLLAMA_NUM_PARALLEL=1`). Quality (`make hint-eval`, 20 hold-out queries): 17/20 fully correct, 1/20 wrong ("sich auskommen mit"); the UI warns that answers may contain errors.
- Feedback is rendered from a Markdown subset by `frontend/markdown.js` (T004, D017; DOM-only, links/images/HTML show as text).
- Echo (T014): speaker mode (default) pauses the mic while Kerstin speaks; interrupt with space bar or "Unterbrechen". Headphone mode keeps voice barge-in. Server drops transcripts ≥ 6 words that are ≥ 80 % Kerstin's last reply (`echo`). Not yet verified by ear without headphones (Sameer's manual check).
- Thermal guard (T030, D016): before each start/turn/feedback the server reads the GPU temperature (cached 2 s, ≈17 ms uncached). At ≥ 80 °C it pauses new GPU work until ≤ 74 °C and the UI shows "GPU zu warm"; a reply already playing finishes. Read-only, fail-open without `nvidia-smi`. `/health` shows `gpu_temp_c` and `thermal`. Verified with a forced threshold, not under real heat.
- Single-user default. Auth is off by default for localhost compatibility (T040); when enabled, protected HTTP/WebSocket routes use configured access tokens and signed session cookies. Default bind is 127.0.0.1; with `KERSTIN_HOST=0.0.0.0` anyone on the LAN or NordVPN Meshnet can reach the server unless auth is enabled (D010).
