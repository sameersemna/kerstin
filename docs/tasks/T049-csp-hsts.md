---
title: "T049 follow-up — CSP/HSTS"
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

# T049 follow-up — CSP/HSTS

> **This document is the source of truth for:** the historical task specification and Worker report for T049 follow-up — CSP/HSTS.
> **It is NOT the source of truth for:** current implementation state or roadmap/status rulings; use STATUS.md, ROADMAP.md and backlog.md.

## Goal

Apply explicit CSP, frame, referrer and permissions policy at app and nginx
proxy layers. HSTS is HTTPS-only.

## Acceptance criteria

- [x] App middleware sets security headers.
- [x] Sensitive routes set `Cache-Control: no-store`.
- [x] Nginx sample mirrors security headers.
- [x] Tests pass.

## Worker report

- **How tested:** 11 focused observability/auth tests; 349 Python +57 JS full suite; lint; nginx -t.
- **New dependencies:** None.
- **Open questions:** Public CSP/HSTS/CSP external reverse-proxy policy review remains.
