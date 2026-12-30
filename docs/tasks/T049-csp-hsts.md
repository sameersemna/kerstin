# T049 follow-up — CSP/HSTS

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
