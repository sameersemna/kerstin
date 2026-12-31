---
title: "Improvement backlog"
doc_type: planning
status: active
authority: source-of-truth
owner: TBD
last_reviewed: 2026-12-31
supersedes: []
related: []
agent_notes: Use this document according to its scope and authority.
---

# Improvement backlog

> **This document is the source of truth for:** itemized improvement work and follow-up items.
> **It is NOT the source of truth for:** long-term direction or current verified state.

Use [ROADMAP.md](./ROADMAP.md) for direction and [STATUS.md](./STATUS.md) for
what is currently verified.

_Last updated: 2026-12-30 (T050 final closeout)_

## T040 follow-up

- [x] Implement T040 in-memory limit behavior.
- [x] Complete T040 login/logout and protected-route integration.

## T041 follow-up

- [ ] Replace all Impressum placeholders with the real operator identity.
- [ ] Complete qualified German privacy/Impressum review before public launch.
- [ ] Confirm the configured STT/LLM/TTS hosts and their retention policies.
- [ ] Validate visible EU AI Act disclosure against the final public UI.

## T042 follow-up

- [ ] Run a live single-node cloud deployment with provider credentials.
- [x] Add a local benchmark JSON/report follow-up.
- [ ] Benchmark real GPU/STT/LLM/TTS cost and latency live.
- [ ] A paired live-local benchmark remains external until real GPU evidence is available.
- [ ] Add a provider-specific DNS/TLS/secrets checklist after provider choice.

## T043 follow-up

- [x] Recheck upstream Gemma/Qwen/Kokoro/Piper cards for the initial public-release audit.
- [x] Document Piper/espeak GPL source and notice obligations for distributed builds.
- [ ] Keep Victoria, XTTS and unresolved synthetic voices out of the public catalog.

## T044 follow-up

- [x] Bound malformed/oversized WebSocket and login inputs.
- [x] Add a live reverse-proxy/body-size policy test.

## T045 follow-up

- [ ] Add persistent/remote metrics export only if explicitly approved.
- [x] Add local dashboard panels for HTTP, auth and WebSocket counters.

## T046 follow-up

- [ ] Run real assistive-technology and live microphone/GPU state checks.
- [x] Re-run Lighthouse after future UI changes via `make ui-a11y`.
- [x] Add Playwright/axe 320 px coverage for critical secondary routes via `make ui-ux`.

## T049 follow-up

- [x] Add security headers and no-store sensitive-route policy.
- [x] Add CSP/no-store policy and HTTPS HSTS review in the public reverse proxy.

## T023 follow-up

- [x] Complete full-suite and lint verification.
- [x] Run a browser smoke test for `/history.html`.
- [x] Add a cursor-based history API for 100-row list/search loads.
- [x] Add full-text transcript search only after the opt-in database is stable.
- [x] Add export/download per session after privacy and deletion semantics are
  independently reviewed.
- [x] Add user/session ownership before exposing history beyond the trusted LAN.

## Research-driven improvements

- [ ] Verify that history pruning remains bounded for long-running installations.
- [x] Test `secure_delete` and `VACUUM` behavior on the GB10 SQLite file.
- [ ] Add browser accessibility automation for the history page.
- [ ] Measure history list/detail latency separately from the voice pipeline.

## Final-audit external gates

See `docs/RELEASE_GATES.md` for the evidence checklist.

- [ ] Replace operator/legal placeholders and complete qualified review.
- [ ] Run live provider deployment and real GPU/STT/LLM/TTS cost benchmark.
- [ ] Run real microphone/GPU latency and assistive-technology checks.
- [ ] Run live reverse-proxy/body-size and remote-metrics decisions.
