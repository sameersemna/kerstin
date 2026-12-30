# Changelog

## Unreleased

- T050 final closeout: roadmap/status/backlog consistency and cycle-30 completion record.

- T050 release gates: added an evidence checklist for operator/legal, live cloud, manual performance, CSP/HSTS, GPL and metrics decisions.

- T050 third final audit: complete executable acceptance matrix and external-gate record.

- T043 license recheck: confirmed Gemma 4, Qwen3, Kokoro/Thorsten upstream cards and documented Piper/espeak GPL distribution obligations.

- T042 benchmark polish: expanded JSON/text summaries with derived stages and end-of-speech estimates.

- T046 automation follow-up: expanded Playwright/axe coverage to 320 px secondary routes and added `make ui-ux`.

- T049 CSP/HSTS: added CSP, frame/referrer/permissions headers and HTTPS HSTS.

- T023 retention: added read-time 180-day pruning and owner-safe VACUUM clear/delete checks.

- T023 ownership: history sessions and operations are scoped by authenticated principal.

- T023 cursor: added stable history list/search cursor pagination and “Mehr laden”.

- T050 second final audit: complete 20-cycle executable acceptance matrix and
  external-only gate summary.
- T049 hardening: added security headers, no-store sensitive routes and
  focused observability/auth tests.
- T046 automation: added `make ui-a11y` 320 px Lighthouse matrix for seven pages.
- T046 automation: added 320 px Lighthouse smoke matrix for seven local UI pages.
- T045 dashboard: added a local no-telemetry observability page.
- T043 recheck: recorded upstream license-card findings and unresolved release gates.
- T042 benchmark: added JSON latency output and a local p50/p90/max report.
- T023 search: added protected history substring search and UI search/clear controls.
- T023 export: added Markdown/JSON session-history download links and API.
- T044 reverse-proxy: added local Nginx health/413/WebSocket-upgrade smoke test.
- T047 final audit: recorded the 10-cycle acceptance matrix and external-only
  publication/manual follow-up gates.
- T046 UI: verified 320 px Lighthouse accessibility at 100 on main, history,
  login and legal pages; raised mobile touch targets for links/inputs.
- T045 observability: added in-memory health counters, request IDs and
  process-time headers with no external telemetry.
- T044 hardening: bounded 64 KiB WebSocket text and 10 MiB binary frames,
  strict login field lengths and malformed/non-object JSON handling.
- T043 license: made Piper Thorsten the public default, removed unresolved
  Kokoro Kerstin/Kokoro Victoria voices from the catalog and added a license audit CLI.
- T042 cloud: added vendor-neutral Docker/NVIDIA Compose scaffold, cost CLI
  and cloud deployment/cost documentation.
- T041 privacy: added privacy, Impressum and AI-disclosure documents plus
  public static pages and visible footer notices.
- T040 limits: added in-memory per-user/global WebSocket concurrency and
  one-minute HTTP request limits with 1013/429 responses.
- T040 auth (cycle 2): added signed HttpOnly session cookies, login/logout/me
  routes, login UI and protected HTTP/WebSocket entry paths.
- T040 design: added the authentication/per-user-limit task and D026 for
  configured access tokens plus signed HttpOnly session cookies.
- T023 implementation: added opt-in text-only session history, REST
  list/detail/delete APIs, a dedicated history page and 180-day retention.
- T023 design: added the opt-in, text-only local session-history task and
  D025 privacy decision.
