# T049 follow-up — CSP/HSTS

## Goal

Apply explicit CSP, frame, referrer and permissions policy at app and nginx
proxy layers. HSTS is HTTPS-only.

## Acceptance criteria

- [ ] App middleware sets security headers.
- [ ] Sensitive routes set `Cache-Control: no-store`.
- [ ] Nginx sample mirrors security headers.
- [ ] Tests pass.

## Worker report

- **How tested:** 11 focused observability/auth tests; 349 Python +57 JS full suite; lint; nginx -t.
- **New dependencies:** None.
- **Open questions:** Public CSP/HSTS/CSP external reverse-proxy policy review remains.
