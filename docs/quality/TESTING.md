---
title: Kerstin testing guide
doc_type: quality
status: active
authority: source-of-truth
owner: TBD
last_reviewed: 2026-12-31
supersedes: []
related:
  - ../STATUS.md
  - ../ROADMAP.md
  - ../requirements/SRS.md
  - ../../Makefile
  - ../../playwright.config.ts
agent_notes: Use this for test commands and evidence scope. Do not claim public-release gates from executable tests.
---

# Testing guide

> **This document is the source of truth for:** local test commands and executable verification evidence.
> **It is NOT the source of truth for:** external operator, legal or live-cloud release evidence.

## Fast gates

```bash
make test
make lint
make ui-a11y
make ui-ux
```

- `make test` runs Python and JavaScript unit tests without GPU/network requirements.
- `make lint` runs Ruff over backend and scripts.
- `make ui-a11y` runs the seven-page 320 px Lighthouse accessibility matrix.
- `make ui-ux` runs Playwright and axe UI/UX coverage.

## Environment and service checks

```bash
make check
make smoke
make licenses
make cloud-config
make cloud-cost
make proxy-smoke
```

- `make check` verifies local Ollama, STT, voice, vendor and GPU environment readiness.
- `make smoke` requires a running server.
- `make licenses` audits public voice/default and package/license metadata.
- `make cloud-config` validates the cloud Compose scaffold.
- `make cloud-cost` performs an offline cost estimate.
- `make proxy-smoke` verifies local reverse-proxy health, body-size and WebSocket behavior.

## Evaluation commands

```bash
make persona-eval
make feedback-eval
make hint-eval
make exam-eval
make score-eval
make bench
make benchmark-report
```

These commands may require Ollama, a running server or live GPU/model work.
Do not run benchmarks or model-heavy evaluations when the shared GPU policy
requires more conservative behavior.

## Current evidence boundary

Executable test suites provide local evidence only. They do not close:

- real microphone or assistive-technology checks,
- real public DNS/TLS or cloud deployment,
- qualified operator/legal review,
- GPL distribution review,
- live provider billing or latency evidence,
- remote metrics approval.

See [Release gates](../RELEASE_GATES.md).

