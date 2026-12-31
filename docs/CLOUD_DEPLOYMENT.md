---
title: "Cloud GPU deployment path"
doc_type: architecture
status: active
authority: source-of-truth
owner: TBD
last_reviewed: 2026-12-31
supersedes: []
related: []
agent_notes: Use this document according to its scope and authority.
---

# Cloud GPU deployment path

> **This document is the source of truth for:** vendor-neutral cloud deployment topology and operator setup.
> **It is NOT the source of truth for:** live provider evidence or public-release approval.

This is a vendor-neutral single-node deployment design. It is not a live
provisioning script and does not require a cloud account or credentials.

## Architecture

```mermaid
flowchart LR
  Browser -->|HTTPS/WebSocket| ReverseProxy
  ReverseProxy -->|HTTP/WS| App
  App -->|Ollama API| Ollama
  App -->|STT HTTP| STT
  App -->|Piper CPU| Browser
  Ollama -->|GPU| NVIDIA
```

- the app container serves FastAPI and the browser client,
- Ollama runs on the GPU with an NVIDIA Compose reservation,
- STT remains external/operator-configured,
- Piper runs in the app container unless a separate TTS is explicitly added,
- a reverse proxy terminates public TLS and forwards to the app,
- auth and limits protect public HTTP/WebSocket routes when enabled.

For Kokoro-only or explicit sidecar operations, see
[tts_server/README.md](../tts_server/README.md). That document is supporting
operational detail; this document remains the cloud topology source.

## Prerequisites

- Docker Engine and Docker Compose,
- NVIDIA Container Toolkit and a compatible GPU,
- enough disk for model weights and conversation history,
- an STT HTTP endpoint,
- an operator-issued TLS certificate or managed reverse proxy,
- configured T040 auth when public access is enabled.

Do not use the default shared/LAN auth-off setting for a public deployment.

## Files

- `deploy/Dockerfile.cloud`: app image,
- `deploy/docker-compose.cloud.yml`: app + Ollama GPU services,
- `deploy/cloud.env.example`: non-secret example environment,
- `scripts/cloud_cost.py`: offline cost estimate,
- `data/`: history/mistake SQLite volumes.

## Startup

From the repository root:

```bash
cp deploy/cloud.env.example deploy/cloud.env
# edit deploy/cloud.env; do not commit it
make cloud-config
docker compose --env-file deploy/cloud.env -f deploy/docker-compose.cloud.yml up -d ollama
docker compose --env-file deploy/cloud.env -f deploy/docker-compose.cloud.yml exec ollama ollama pull gemma4:26b
docker compose --env-file deploy/cloud.env -f deploy/docker-compose.cloud.yml up -d app
curl -f http://127.0.0.1:8770/health
```

The app container may build Piper assets. The cloud host must have outbound
network access during image build and model pull.

## TLS and auth

The Compose app can be exposed behind a reverse proxy. Recommended settings:

- TLS ends at Caddy/NGINX/Traefik or a provider load balancer,
- `KERSTIN_HOST=0.0.0.0`,
- `KERSTIN_AUTH_ENABLED=true`,
- a real allowlist and session secret from deployment secrets,
- `KERSTIN_AUTH_COOKIE_SECURE=true`,
- no access tokens in the compose file or command line,
- no public STT/Ollama management ports.

## Data and privacy

- no audio is written by the default app path,
- history/mistake text stays in the `/app/data` volume,
- the volume can be backed up or cleared independently,
- auth/session/limit state is in process memory,
- provider regions and third-party STT retention must be documented separately.

## Resource policy

- keep one active conversation session in the default configuration,
- keep Ollama `keep_alive=10m`,
- do not stop or evict other projects,
- do not impose a machine-wide GPU clock/power cap,
- stop GPU work after the app/healthcheck detects unsafe temperature policy.

## Cost model

The estimate is vendor-neutral and uses operator-supplied assumptions:

```text
gpu_compute_month = gpu_hourly_usd * gpu_count * gpu_active_hours_month
storage_month = storage_gb_month * storage_cost_per_gb_month
egress_month = egress_gb_month * egress_cost_per_gb
total_month = gpu_compute_month + storage_month + egress_month + fixed_monthly_usd
cost_per_conversation = total_month / conversations_per_month
gpu_cost_per_conversation_minute = gpu_hourly_usd * gpu_count / 60
```

Run:

```bash
make cloud-cost CLOUD_COST_ARGS="--gpu-hourly-usd 2.0 --gpu-active-hours-per-month 720 --conversations-per-month 100"
make cloud-cost CLOUD_COST_ARGS="--json"
```

Cloud prices change; always use a provider quote or calculator for the provider,
region, GPU SKU, storage, bandwidth and discounts. The CLI is an estimate only.

## Local benchmark evidence

Run the existing live latency bench against a server:

```bash
make bench BENCH_ARGS="--runs 2 --warmup 1 --json-out /tmp/latency.json"
make benchmark-report BENCHMARK_REPORT_ARGS="/tmp/latency.json"
make benchmark-report BENCHMARK_REPORT_ARGS="/tmp/latency.json --json"
```

The JSON file contains raw rows and GPU temperatures. The report command
prints p50/p90/max values without starting a model or cloud job.

## Provider selection checklist

- NVIDIA container runtime availability,
- GPU memory ≥ the selected Ollama model,
- model/gpu architecture compatibility,
- aarch64/amd64 runtime support,
- startup/model-load latency,
- outbound model download policy,
- persistent storage and backups,
- quota/egress/VPC/TLS/auth controls,
- shutdown/scale-to-zero behavior.
