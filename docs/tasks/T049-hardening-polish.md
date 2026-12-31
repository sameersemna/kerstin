---
title: "T049 — Hardening polish"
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

# T049 — Hardening polish

> **This document is the source of truth for:** the historical task specification and Worker report for T049 — Hardening polish.
> **It is NOT the source of truth for:** current implementation state or roadmap/status rulings; use STATUS.md, ROADMAP.md and backlog.md.

## Goal

Add final local HTTP security headers and sensitive-route no-store policy.

## Spec

- `X-Content-Type-Options: nosniff`
- `X-Frame-Options: DENY`
- `Referrer-Policy: no-referrer`
- `Permissions-Policy` with camera/geolocation/payment disabled and microphone
  allowed only for same-origin.
- HTTPS HSTS.
- `Cache-Control: no-store` for auth/history/mistake/dashboard routes.
- Unit tests.

## Worker report

- **How tested:** 11 focused observability/auth tests and 342 Python + 57 JavaScript full suite passed; lint passed.
- **New dependencies:** None.
- **Open questions:** TLS/HSTS and CSP should be reviewed by the public reverse-proxy operator.

## Review

- **Verdict:** Accepted.
- **Notes:** Local security headers/no-store policy pass focused and full tests.
