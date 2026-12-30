# Cycle 12 — T044 reverse-proxy smoke

**Date:** 2026-12-30

## Goals

- Verify a local reverse proxy preserves health, body limit and WebSocket upgrade.
- Document a reusable loopback proxy test.

## Tasks completed

- Added `deploy/nginx/kerstin.conf`.
- Added `scripts/check_reverse_proxy.sh`.
- Added `make proxy-smoke`.
- Marked the T044 live reverse-proxy follow-up complete.

## Tests run

- Proxy health: 200.
- Oversized 11 MiB body: 413.
- WebSocket upgrade handshake: 101.
- `X-Request-ID` passed through nginx.

## Decisions made

- Nginx is an external test prerequisite, not a Python dependency.
- TLS/DNS/public deployment remain external.

## Next-cycle intentions

- Add history export and transaction-safe deletion.
