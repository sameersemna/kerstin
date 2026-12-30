# Cycle 24 — CSP/HSTS polish

**Date:** 2026-12-30

## Tasks completed

- Added app security headers and HTTPS HSTS.
- Added no-store policy for auth/history/mistake/dashboard routes.
- Mirrored security headers in nginx example.

## Tests run

- 11 focused observability/auth tests passed.
- Full suite: 349 Python +57 JavaScript passed.
- `make lint`: passed.
- `nginx -t`: passed.
