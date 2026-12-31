---
title: "T042 — Cloud GPU deployment path and cost model"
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
  - ../WORKFLOW.md
agent_notes: Historical task record; do not override current canonical state.
---

# T042 — Cloud GPU deployment path and cost model

> **This document is the source of truth for:** the historical task specification and Worker report for T042 — Cloud GPU deployment path and cost model.
> **It is NOT the source of truth for:** current implementation state or roadmap/status rulings; use STATUS.md, ROADMAP.md and backlog.md.

**Branch:** `task/T042-cloud-deployment` · **Mode:** Docs | DevOps · **Owner:** implementation worker · **Reviewer:** lead/reviewer

## Goal

Provide a vendor-neutral, reproducible single-node cloud deployment path and
document the cost per conversation minute without committing to a provider or
spending live cloud credits.

## Context

- Kerstin currently runs on a GB10 through systemd and host services.
- Ollama, Whisper/STT and Piper/Kokoro are separate components.
- T040 protects public HTTP/WebSocket routes when auth is enabled.
- T041 identifies public/privacy publication gates.
- No live cloud credentials or billing account are assumed in this task.

## Spec

1. Add `deploy/Dockerfile.cloud`:
   - Python 3.12 slim base,
   - install `backend[piper]`,
   - copy backend/frontend/scripts,
   - download the pinned medium German Piper voice,
   - default to `KERSTIN_HOST=0.0.0.0`,
   - default to `KERSTIN_TTS_BACKEND=piper`,
   - run `python -m kerstin`.

2. Add `deploy/docker-compose.cloud.yml`:
   - `app` service for the FastAPI/browser application,
   - `ollama` service with NVIDIA GPU reservation,
   - persistent Ollama and Kerstin data volumes,
   - loopback-safe default ports or explicit host binding,
   - environment variables only; no secrets in YAML,
   - healthchecks for app and Ollama,
   - comments for external STT and optional reverse-proxy/TLS.

3. Add `deploy/cloud.env.example`:
   - host/port,
   - STT URL,
   - Ollama URL,
   - auth enabled/users/secret placeholders,
   - TLS/reverse-proxy guidance,
   - no real secrets.

4. Add `docs/CLOUD_DEPLOYMENT.md`:
   - prerequisites: Docker Engine, NVIDIA Container Toolkit, GPU, model,
   - architecture/data-flow diagram,
   - local/cloud startup and model-pull steps,
   - reverse proxy/TLS/auth and privacy notes,
   - shared-GPU/thermal policy: no machine-wide clock/power cap,
   - backup/restore for `data/history.sqlite3` and `data/mistakes.sqlite3`,
   - vendor-neutral provider selection checklist,
   - cost formula and current-pricing caveat.

5. Add `scripts/cloud_cost.py`:
   - no third-party dependency,
   - arguments for GPU hourly USD, GPU count, active GPU hours/month,
     conversation minutes, conversations/month, storage/egress and fixed cost,
   - `--json` and text output,
   - validate all numeric inputs,
   - formula:
     `gpu_compute = gpu_hourly_usd * gpu_count * gpu_active_hours_month`,
     `total_monthly = gpu_compute + storage + egress + fixed`,
     `cost_per_conversation = total_monthly / conversations_per_month`,
     `gpu_cost_per_conversation_minute = gpu_hourly_usd * gpu_count / 60`.

6. Add `backend/tests/test_cloud_cost.py`:
   - CLI text/JSON output,
   - exact formula test,
   - invalid numeric input test.

7. Add Make targets:
   - `cloud-config`: run `docker compose config` when Docker is available,
   - `cloud-cost`: print local cost estimate.

## Out of scope

- Creating or charging a cloud provider account.
- Installing Kubernetes, Terraform or provider-specific secrets.
- Live GPU benchmark or model download.
- Bundling a commercial/non-commercially cleared Kokoro voice.
- Automatic DNS/TLS certificates.

## Acceptance criteria

- [ ] Dockerfile/Compose paths exist and are vendor-neutral.
- [ ] Compose reserves NVIDIA GPU via supported Compose syntax.
- [ ] App, Ollama, volumes, healthchecks and env-only secrets are documented.
- [ ] Cost CLI is dependency-light and exact formula tests pass.
- [ ] `make test` and `make lint` pass.
- [ ] `make cloud-config` validates Compose if Docker is installed.
- [ ] No live provider credentials or spend is required.

## Worker report

- **Changed files:** `deploy/Dockerfile.cloud`, `deploy/docker-compose.cloud.yml`, `deploy/cloud.env.example`, `docs/CLOUD_DEPLOYMENT.md`, `scripts/cloud_cost.py`, `backend/tests/test_cloud_cost.py`, `Makefile`, `docs/tasks/T042-cloud-deployment.md`, `docs/DECISIONS.md`, `docs/ROADMAP.md`, `docs/STATUS.md`, `docs/backlog.md`, `CHANGELOG.md`, `README.md`, `docs/iteration-log/cycle-08-t042.md`.
- **How tested:** Cloud cost tests passed 2/2. `make cloud-config` validated the Compose scaffold. `make cloud-cost --json` returned an exact estimate. `make lint` passed.
- **Measurements (if any):** No live cloud spend, provider price or GPU benchmark was used. Cost is formula-only and vendor-neutral.
- **Deviations from spec / extra files touched:** Piper is the app-container default rather than Kokoro sidecar; external Kokoro/STT remains a documented optional deployment choice.
- **New dependencies (+license):** No Python dependency added. Docker/NVIDIA runtime are deployment prerequisites, not application dependencies.
- **Open questions:** Provider, region, GPU SKU, TLS ingress, billing and STT host remain external deployment choices.

## Review

- **Verdict:**
- **Notes:**
