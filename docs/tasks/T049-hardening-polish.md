# T049 — Hardening polish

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
