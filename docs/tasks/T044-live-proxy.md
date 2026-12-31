---
title: "T044 follow-up — Live reverse-proxy policy"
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

# T044 follow-up — Live reverse-proxy policy

> **This document is the source of truth for:** the historical task specification and Worker report for T044 follow-up — Live reverse-proxy policy.
> **It is NOT the source of truth for:** current implementation state or roadmap/status rulings; use STATUS.md, ROADMAP.md and backlog.md.

**Branch:** `task/T044-live-proxy-test` · **Mode:** Ops | Test · **Owner:** implementation worker · **Reviewer:** lead/reviewer

## Goal

Verify a local reverse proxy keeps the T044 body limit and WebSocket upgrade
policy observable before a public deployment.

## Spec

- `deploy/nginx/kerstin.conf`: `client_max_body_size 10m`, `/ws` upgrade headers
  and ordinary `/` proxy pass.
- `scripts/check_reverse_proxy.sh`: starts the app and nginx on loopback ports,
  checks health and `X-Request-ID`, sends an 11 MiB body and expects 413,
  performs a WebSocket upgrade handshake and expects 101.
- `make proxy-smoke`.

## Acceptance criteria

- [ ] Proxy health is 200.
- [ ] Request-ID passes through nginx.
- [ ] An 11 MiB login body returns 413.
- [ ] WebSocket upgrade returns 101.
- [ ] `make proxy-smoke` passes.
- [ ] No live provider or cloud account is used.

## Worker report

- **Changed files:** `deploy/nginx/kerstin.conf`, `scripts/check_reverse_proxy.sh`, `Makefile`, `docs/tasks/T044-live-proxy.md`, `docs/STATUS.md`, `docs/backlog.md`, `CHANGELOG.md`, `docs/iteration-log/cycle-14-t044-proxy.md`.
- **How tested:** `make proxy-smoke` passed; health 200, oversized body 413, WebSocket upgrade 101.
- **Measurements (if any):** Nginx local loopback only; no cloud or GPU work.
- **Deviations from spec / extra files touched:** None.
- **New dependencies (+license):** Nginx is an external test prerequisite, not a Python/package dependency.
- **Open questions:** Real public reverse-proxy TLS/DNS/body policy remains external.
