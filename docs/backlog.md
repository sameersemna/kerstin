# Improvement backlog

_Last updated: 2026-12-30 (T023 cycle 2)_

## T023 follow-up

- [x] Complete full-suite and lint verification.
- [x] Run a browser smoke test for `/history.html`.
- [ ] Add a cursor-based history API only if 100-row list loads become large.
- [ ] Add full-text transcript search only after the opt-in database is stable.
- [ ] Add export/download per session after privacy and deletion semantics are
  independently reviewed.
- [ ] Add user/session ownership before exposing history beyond the trusted LAN.

## Research-driven improvements

- [ ] Verify that history pruning remains bounded for long-running installations.
- [ ] Test `secure_delete` and `VACUUM` behavior on the GB10 SQLite file.
- [ ] Add browser accessibility automation for the history page.
- [ ] Measure history list/detail latency separately from the voice pipeline.
