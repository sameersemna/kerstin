---
title: "Cycle 5 — T042 cloud deployment and cost model"
doc_type: planning
status: deprecated
authority: supporting
owner: TBD
last_reviewed: 2026-12-31
supersedes: []
related:
  - ../ROADMAP.md
  - ../STATUS.md
  - ../backlog.md
agent_notes: Historical cycle record; do not override current canonical state.
---

# Cycle 5 — T042 cloud deployment and cost model

> **This document is the source of truth for:** the historical recursive-cycle record: Cycle 5 — T042 cloud deployment and cost model.
> **It is NOT the source of truth for:** current implementation state or roadmap/status rulings; use STATUS.md, ROADMAP.md and backlog.md.

**Date:** 2026-12-30

## Goals

- Provide a vendor-neutral cloud GPU deployment scaffold.
- Add a dependency-free cost-per-conversation estimate.
- Keep live provider deployment out of scope.

## Tasks completed

- Added cloud Dockerfile and Docker Compose app/Ollama services.
- Added NVIDIA GPU reservation, persistent volumes and healthchecks.
- Added `cloud.env.example` and cloud runbook.
- Added `scripts/cloud_cost.py` and exact formula tests.
- Added `make cloud-config` and `make cloud-cost`.
- Ticked T042 and updated STATUS/backlog/changelog.

## Tests run

- 2 cloud cost tests passed.
- `make cloud-config`: Compose config OK.
- `make cloud-cost --json`: returned a vendor-neutral estimate.
- `make lint`: passed.

## Research performed

- Official Docker Compose GPU/resource syntax.
- Official NVIDIA Container Toolkit guidance.
- Adjacent Ollama/Docker and GPU container repository patterns.
- Live provider pricing was deliberately excluded.

## Decisions made

- D028: vendor-neutral single-node container deployment.
- No live provider credentials or spend.
- Piper is the cloud-app default; external Kokoro/STT remains optional.

## Blockers

- Provider, region, GPU SKU, TLS ingress and STT host are external choices.

## Next-cycle intentions

- Run T043 license audit and public-release component clearance.
