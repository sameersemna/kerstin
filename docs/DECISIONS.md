---
title: "Decision log"
doc_type: architecture
status: active
authority: source-of-truth
owner: TBD
last_reviewed: 2026-12-31
supersedes: []
related: []
agent_notes: Use this document according to its scope and authority.
---

# Decision log

> **This document is the source of truth for:** accepted, superseded and open decisions.
> **It is NOT the source of truth for:** live implementation details or current verification state.

Format: ID · date · status (Accepted / Open / Superseded) · decision · why.

## D001 · 2026-11-04 · Accepted — Cascaded pipeline, not speech-to-speech
STT → LLM → TTS instead of an end-to-end voice model. Why: works with what already runs on the GB10 (Whisper, Ollama), every stage swappable, transcripts available for feedback. Cost: ~1–1.5 s turn latency instead of ~0.3–0.5 s.

## D002 · 2026-11-04 · Accepted — Kerstin is a peer, not a tutor
Fellow B2 learner persona (Swedish, lives in Berlin). Speaks **correct** B2-range German; may search for words but makes no deliberate grammar errors (modelling errors would teach them). No corrections during the conversation; feedback only at the end. Why: this is the gap in commercial apps, and it lowers speaking anxiety.

## D003 · 2026-11-04 · Accepted — VAD in the browser
Silero VAD via vad-web on the client; server receives complete utterances. Why: simplest robust turn-taking, no streaming STT needed for v0. Revisit if we want partial transcripts or server-side endpointing.

## D004 · 2026-11-04 · Accepted — STT via existing HTTP server by default
`HttpSTT` against an OpenAI-compatible endpoint; `LocalSTT` optional. Why: Sameer already runs Whisper; CTranslate2 CUDA wheels on aarch64 are uncertain.

## D005 · 2026-11-04 · Superseded by D009 — Default LLM `qwen3:30b-a3b`, thinking off
MoE keeps first-token latency low on GB10 memory bandwidth. To be confirmed by T002; alternatives: `gemma3:12b`, `mistral-small3.2`.

## D006 · 2026-11-04 · Superseded by D011 — Piper `de_DE-thorsten-high` as default TTS
Fast on CPU, offline, German. Kokoro-German evaluated in T012.

## D007 · 2026-11-04 · Open — Kerstin's own "learner flavour"
Should Kerstin occasionally show B2-learner traits beyond word-searching (e.g. asking the user to explain a word, mixing in a Swedish word)? Sameer to decide after using v0.

## D008 · 2026-11-04 · Accepted 2026-11-05 — Feedback language: configurable
Sameer's call: the 💡 explanations are English or German, chosen in the UI (remembered per browser) and sent with `end`; server default `KERSTIN_FEEDBACK_LANG=en`. Headings, corrections and the tip stay German. Implemented in T017.

## D009 · 2026-11-04 · Superseded by D015 — Default LLM `qwen3:14b` (supersedes D005)
Sameer's call after T001: it is already pulled, ~10 GB resident (light on the shared GPU), warm first token ≈0.1 s after STT. `qwen3:30b-a3b` stays an untested alternative. Known risk: one German grammar slip seen in T001 ("haben sie auch geregnet"). T010 watches reply correctness.

## D010 · 2026-11-04 · Accepted — HTTPS on the LAN via Uvicorn TLS + local openssl CA
Kerstin serves TLS itself (`KERSTIN_TLS_*`). The cert comes from a project-local CA made by `scripts/make_certs.sh`, and each client trusts that CA once. Why: no new software, and nginx on `:80` belongs to other projects, so it stays untouched. mkcert, Caddy and Tailscale were not needed. The default (no TLS vars) is still plain HTTP on 127.0.0.1. **Accepted risk:** with `KERSTIN_HOST=0.0.0.0` anyone on the home LAN (and NordVPN Meshnet peers) can use Kerstin, with no auth. That's fine for a trusted home network; auth comes with T040 before anything goes public.

## D011 · 2026-11-05 · Accepted — Piper `de_DE-thorsten-medium` as default voice (supersedes D006)
Sameer's call after T002. First-sentence TTS: 190 / 338 ms (p50/p90) for medium vs 398 / 1013 ms for high. `high` is still available via `KERSTIN_PIPER_VOICE_PATH`.

## D012 · 2026-11-05 · Accepted — Keep the 768 ms VAD tail and the shared Whisper server
Sameer's call. A shorter tail risks cutting learners off mid-sentence; a second Whisper instance would add a GPU process. T006 cuts latency by speaking the first clause early instead.

## D013 · 2026-11-05 · Decided 2026-11-07 — Latency target vs. these choices
With D011/D012 the realistic end-of-speech → first audio is ≈2.2–2.4 s p50 (VAD tail 768 + STT ~480 + LLM + TTS), not < 1.5 s as `CLAUDE.md` states. Options: (a) accept and restate the target as "server-side first audio < 1.5 s p50", (b) revisit D012 later. Sameer to decide after trying T006.
**Decision (2026-11-07, Sameer):** keep the < 1.5 s end-of-speech → first-audio target and keep the 768 ms tail (D012). Close the gap with **early STT** (T007): transcribe a draft during the silence tail. Rejected: a shorter tail (cuts learners off), restating the target, and a faster/second Whisper (touches the shared server). Baseline at decision: ≈1.7 s p50 (768 + 918 ms).

## D014 · 2026-11-05 · Resolved by D015 — Revisit the conversation model for German correctness
T010 shows `qwen3:14b` makes grammar errors in ≈25 % of replies and gives wrong explanations when asked, which prompt changes don't fix. This breaks D002 (correct B2 German). Candidates already pulled (Ollama reports Apache 2.0, to verify upstream): `gemma4:26b`, `qwen3.6:latest` (MoE), `mistral-nemo:12b-instruct-2407-q8_0`. Compare with `make persona-eval` (lead judges German) + paired bench. Sameer decides; D009 stands until then. 2026-11-05: Sameer approved only `gemma4:26b` for T015. Thermal policy for evals: cool-down at 76 °C → resume at 70 °C, hard abort 80 °C (Sameer has seen no failures below 83 °C; the margin covers temperature rises between per-turn readings).

## D015 · 2026-11-05 · Accepted — Default LLM `gemma4:26b` (supersedes D009)
Sameer's call after T015 (lead graded 60 replies per model). German errors: 3/60 (5 %) vs ≈11/60 (18 %) for `qwen3:14b`. One wrong correction explanation out of 10 correction requests vs 3. No markdown/emoji. Reacts to repetition instead of copying. Takes the opposing view in *Diskussion*. Faster: first audio p50/p90 1384/1661 vs 1630/2171 ms. Cost: ≈17 GB vs 9.8 GB while loaded on the shared GPU (still unloads after `keep_alive`). License per Ollama: Apache 2.0, to be verified upstream (T043).

## D016 · 2026-11-05 · Accepted — Thermal guard = per-turn admission control, read-only
Kerstin checks GPU temperature (`nvidia-smi --query-gpu=temperature.gpu`, cached ≤ 2 s, no background polling) before each GPU job (session start/warm-up, STT+LLM turn, feedback). At ≥ 80 °C she refuses new GPU work until ≤ 74 °C (hysteresis) and tells the learner; a running reply is not aborted (80 → 84 °C margin covers one short reply). Fail-open when `nvidia-smi` is unavailable. No model switch when hot (loading a second model adds load and memory on the shared GPU), no clock/power/fan changes, no touching other processes. Supersedes the "switch to smaller model" idea in the old ROADMAP line.

## D017 · 2026-11-05 · Accepted — Feedback Markdown: own subset renderer, DOM-only, no library
Feedback is rendered by a small in-repo parser (`frontend/markdown.js`) that supports only headings, lists, quotes, rules, paragraphs, bold/italic/code, and builds nodes with `createElement`/`textContent` — never `innerHTML`. Model output can therefore never become HTML, so no sanitizer and no vendored dependency (no license/CDN question). Links, images, tables and raw HTML are shown as plain text by design. Revisit only if feedback needs tables.

## D018 · 2026-11-05 · Accepted — Hints are typed, text-only, outside the conversation
"Wie sagt man …?" hints (T022) are typed (STT is German-only), answered as text in a side panel (not spoken, so the playback queue and mic gate are untouched), and never added to `history` (so they don't appear as learner lines in the feedback). Same model as the conversation; with Ollama's shared `OLLAMA_NUM_PARALLEL=1` a hint can delay a concurrent turn by ≈1 s, which is accepted and bounded by `max_tokens=120`. Ollama's config is not changed (shared with other projects). Round 1 (lead): hints run at temperature 0.2 and answer in exactly two lines (headword with article/plural or verb forms + one example), with no "Alternative" line, because alternatives were often misleading. Measured with `make hint-eval` (20 hold-out queries): 17/20 fully correct, 1/20 teaches an error ("sich auskommen"), so the UI says the answer may contain errors.

## D019 · 2026-11-06 · Accepted — Feedback stays on the chat model; feedback temperature 0.3
T011 measured gemma4:26b at 0.8 vs 0.3 and gemma4:31b at 0.3 (`make feedback-eval`, 20 feedbacks each). 0.3 is equal or better (EN recall 93 % vs 90 %, 0 vs 1 wrong correction) → `KERSTIN_FEEDBACK_TEMPERATURE=0.3`. gemma4:31b: ≈43 s per feedback, GPU up to 79 °C, worse quality (EN 40 % recall) → rejected. More generally, a second Kerstin model occupies one of Ollama's two shared slots and caused another project's model to be evicted during the eval (by a third party's load), so `KERSTIN_FEEDBACK_MODEL` stays unset. The setting and its eviction guard remain for future experiments.

## D020 · 2026-11-06 · Accepted — Mistake log stores categories only, opt-in, deletable
The mistake log (T020) stores per session only date, scenario, feedback language and grammar categories (classified from the 💡 explanation by keyword rules, no LLM). No learner sentence, correction or feedback text is written — data minimisation, and the server has no auth yet (D010/T040). Opt-in per browser (checkbox, default off); "Alle löschen" wipes and VACUUMs the file; rows older than 180 days are pruned. Storing texts (e.g. for a history page, T023) needs its own opt-in and decision. Steering future conversations from the log is T024.

## D021 · 2026-11-06 · Accepted — Exam training: two data-driven presets, Kerstin as fellow candidate, original content
Sameer chose both formats as presets: one modelled on the telc-style B2 oral (presentation → partner presentation → discussion → planning) and one on the Goethe-style B2 oral (talk → partner talk → discussion). One generic engine (part kinds `prep`, `learner_talk` with collect mode, `kerstin_talk`, `dialog`) driven by `backend/prompts/exam.json`. Kerstin is the learner's fellow candidate (consistent with D002). All tasks are original; no official material, wording or brand names in prompts/UI ("angelehnt an gängige B2-Prüfungsformate – keine offizielle Prüfung"); timings are training approximations. Persona-contract exception: Kerstin's own talk in `kerstin_talk` may exceed 3 sentences (≈130–170 words); everything else keeps 1–3 sentences and no corrections. The system prompt stays fixed per session (all cards included); part changes are `[Moderation]` user messages, rendered as headings in the feedback. Split: T021 engine + content + eval, T026 UI, T025 rubric scoring with calibration.

## D022 · 2026-11-06 · Accepted — Exam score is a text-only estimate on an own 4-band scale
After an exam, `exam_score` gives an estimate for four independent criteria (Aufgabenerfüllung, Kohärenz, Wortschatz, Grammatik) on our own scale: 1 „unter B2“, 2 „B2 knapp“, 3 „B2 sicher“, 4 „über B2“.
- **Not an official score:** no official point tables, no pass/fail, and no "telc/Goethe score". The UI always says it's an estimate from the transcript and that pronunciation and fluency aren't rated.
- **Overall band:** `floor(mean)` of the four bands, computed in code. The median was rejected because it showed B1 learners „B2 knapp“.
- **Grammar ceiling:** the LLM lists verbatim grammar-error snippets; code verifies them and caps grammar by error density per 100 learner words (≥ 3.0 → 1, ≥ 1.5 → 2, ≥ 0.5 → 3).
- **Evidence:** every quoted piece of evidence must appear verbatim in the learner's text, or it is dropped.
- **Settings:** temperature 0, fixed seed (`KERSTIN_SCORE_SEED`).
- **Privacy:** nothing is stored.
- **Validation:** `scripts/score_cases.json` (calibration) and `scripts/score_holdout.json` (hold-out, never iterated against), both lead-written; run with `make score-eval`.


## D023 · 2026-11-06 · Accepted — Kerstin runs as a systemd user service; logs go to journald
- **Service:** a user unit (`make service-install`), not a system unit: no root, same account as the other GB10 projects. The installer only manages units whose name starts with `kerstin` and that carry its marker line. It never touches other units, `sudo`, linger or `journald.conf`.
- **Restarts:** `Restart=on-failure`, at most 3 starts per 5 min, so a crash loop can't keep reloading models onto the shared GPU.
- **Logs:** journald only. No log files of our own, no logrotate. Rotation is journald's system-wide size limit. The journal is persistent, so the T013 rule is binding: no learner or Kerstin text in INFO/WARNING logs (checked in T031 with the smoke sentence).

## D024 · 2026-11-06 · Superseded by D029 — Default voice Kokoro-Kerstin on the GPU, selectable in the UI, Piper as fallback
- **Choice (Sameer, after the T012 A/B):** Kerstin speaks with `kokoro-kerstin`, a female voice matching the persona. Kokoro on the CPU was too slow (≈1.6 s per sentence), so the sidecar runs with `KOKORO_DEVICE=cuda`.
- **Cost:** ≈1.3–1.6 GB VRAM while loaded, short bursts per sentence. Measured 56–60 °C peak with LLM + TTS. The sidecar releases the GPU when idle, mirroring Ollama `keep_alive` (T018).
- **Selectable:** the learner picks a voice in the UI. Choices are `kokoro-kerstin`, `kokoro-thorsten` and `piper-thorsten`; Victoria is not offered (synthetic provenance, LICENSES).
- **Fallback:** if the sidecar is down or a request fails, Kerstin speaks with Piper and tells the UI. A conversation never goes silent because of TTS.
- **License caveat:** Kerstin's voicepack has a synthetic stage-1 base in its lineage (LICENSES ⚠️). Must be verified in T043 before going public; `piper-thorsten` or `kokoro-thorsten` are the clean alternatives.

## D025 · 2026-12-30 · Accepted — Opt-in text-only local session history

- **Context:** Kerstin already keeps the current conversation in memory for turns and feedback. D020 does not permit learner text to be stored as a side effect of the mistake log. T023 needs a separate opt-in contract and a clear deletion/retention model.
- **Decision:** Store full learner/Kerstin text and the final feedback only after an explicit per-browser `saveHistory` opt-in. The setting is off by default and is remembered locally. Store 180 days by default, prune expired sessions on write, and provide per-session and clear-all deletion with SQLite `VACUUM`. Never store audio, hint queries/answers, exam rubric scores or moderation markers.
- **Consequences:** The history feature creates a second opt-in database under `data/history.sqlite3`, but the history database is absent until the learner opts in and ends a real conversation. Anyone who can reach the server can still read or delete local history until T040 adds auth. The implementation adds SQLite I/O, REST detail/list/delete routes and a dedicated history page, but no live-turn latency or shared-GPU work.
- **Status:** Accepted.
- **Date:** 2026-12-30.

## D026 · 2026-12-30 · Accepted — T040 uses local access tokens and signed session cookies

- **Context:** Kerstin is moving toward public access, but it is a small single-process application with no existing account database or identity provider. D010 says authentication belongs in T040.
- **Decision:** Keep authentication disabled by default. When enabled, use a configured username-to-access-token allowlist, constant-time token verification, HMAC-SHA256 signed HttpOnly session cookies and an in-memory per-user limit guard. Do not add JWT/OAuth/password/SSO dependencies in T040.
- **Consequences:** The operator configures access tokens and a session secret in environment variables. Login and logout use POST; browser access tokens are never persisted in `localStorage`. Session and quota state reset on process restart. T040 protects WebSockets and user data APIs but leaves `/health` public. Persistent users, MFA, role authorization and OIDC remain out of scope.
- **Status:** Accepted.
- **Date:** 2026-12-30.

## D027 · 2026-12-30 · Accepted — T041 adds disclosure and operator placeholders

- **Context:** Kerstin sends learner text to local STT/LLM/TTS services, keeps session text in memory and optionally writes text-only history/grammar categories. Public release also requires a clear disclosure that Kerstin is AI-generated and a German operator information notice.
- **Decision:** Add privacy, Impressum and AI-disclosure documents plus visible UI notices. Keep the UI and docs accurate to implementation. Do not invent controller/operator identity or claim legal certification. Replace Impressum placeholders before any public deployment.
- **Consequences:** The repository can explain data flows and transparency obligations, but external operator data and qualified local legal review remain required. Public deployment stays gated by T041/T043 and the T040 auth decision.
- **Status:** Accepted with external operator-review gate.
- **Date:** 2026-12-30.

## D028 · 2026-12-30 · Accepted — T042 uses vendor-neutral single-node container deployment

- **Context:** Kerstin should be deployable outside the local GB10 without
  coupling to one cloud vendor or requiring live provider credentials.
- **Decision:** Use Docker Compose for one GPU VM node: the app container,
  Ollama container with NVIDIA GPU reservation and persistent volumes.
  External STT is an operator-configured HTTP service; the app uses Piper unless
  a separately reviewed TTS sidecar is configured. Add a local cost formula
  without asserting provider pricing.
- **Consequences:** The repository gains a container scaffold and cost CLI, but
  live cloud provisioning, DNS/TLS, DNS certificates and model benchmark data
  remain external. Cloud deployment must preserve auth, no-audio default,
  data-volume deletion and shared/GPU thermal constraints.
- **Status:** Accepted.
- **Date:** 2026-12-30.

## D029 · 2026-12-30 · Accepted — Piper Thorsten is the public TTS default

- **Context:** T043 found unresolved synthetic provenance in the Kokoro
  Kerstin voice lineage. Kokoro Kerstin was the local default, but it is not
  the safest public-shipping choice until the source TTS is clearly commercial.
- **Decision:** Use `piper-thorsten` as the public/configured default and remove
  `kokoro-kerstin` from the production voice catalog. Keep Kokoro Thorsten as an
  optional cleared alternative and retain Piper fallback behavior. Document
  Piper/espeak GPL obligations separately for hosted/bundled distribution.
- **Consequences:** The default voice changes from a female synthetic voice to
  a male CC0 Piper voice; model latency can continue to be measured against
  that choice. The unresolved synthetic voice is not offered to users through
  the normal catalog.
- **Status:** Accepted.
- **Date:** 2026-12-30.

## D030 · 2026-12-30 · Accepted — Bounded WebSocket input

- **Context:** `/ws` accepts text and binary frames from a browser and has no
  authentication-dependent trust for the default local mode.
- **Decision:** Limit text JSON frames to 64 KiB and complete binary audio
  frames to 10 MiB. Reject malformed JSON and non-object JSON without closing
  the session. Strictly constrain login username/token lengths.
- **Consequences:** Oversized or malformed input gets a JSON error and no GPU/STT
  call. Very long PCM/JSON frames are not possible through the normal protocol,
  at the cost of a fixed conservative transport limit.
- **Status:** Accepted.
- **Date:** 2026-12-30.

## D031 · 2026-12-30 · Accepted — In-memory observability only

- **Context:** Operators need basic health and failure visibility, but Kerstin
  promises no telemetry and keeps transcripts private.
- **Decision:** Add dependency-free in-memory counters, request IDs and process
  timing. Expose a snapshot on `/health`; log method/path/status/request ID
  and duration without query strings or WebSocket text.
- **Consequences:** Metrics reset on process restart and are not remotely
  exported. Operators can monitor active sessions and broad HTTP/auth/turn
  counters without a third-party service.
- **Status:** Accepted.
- **Date:** 2026-12-30.

## D032 · 2026-12-30 · Accepted — T046 keeps existing visual tokens

- **Context:** Kerstin already passed an R1/R2 UI/UX audit with AA/AAA tokens,
  authored focus, reflow, reduced-motion and forced-colors rules.
- **Decision:** Preserve the existing token system and make only high-confidence
  fixes on newly added auth/history/legal surfaces. No framework, font or
  visual redesign is introduced in T046.
- **Consequences:** The audit stays surgical and measured. Remaining subjective
  product styling is deferred unless it creates an accessibility failure.
- **Status:** Accepted.
- **Date:** 2026-12-30.

## D033 · 2026-12-30 · Accepted — Security headers and no-store sensitive routes

- **Context:** Kerstin serves auth, history, mistake and dashboard routes on
  browser and WebSocket transports. Responses need basic framing/content/referrer
  protection and cache policy.
- **Decision:** Add nosniff, frame deny, referrer no-referrer, permissions policy
  and HTTPS HSTS headers. Sensitive auth/history/mistake/dashboard responses use
  `Cache-Control: no-store`.
- **Consequences:** Browsers receive defensive defaults without a CSP or runtime
  dependency. Public reverse proxies should add CSP/TLS policy independently.
- **Status:** Accepted.
- **Date:** 2026-12-30.
