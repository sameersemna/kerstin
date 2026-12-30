# Cycle 21 — T023 cursor pagination

**Date:** 2026-12-30

## Goals

- Add stable cursor pagination to history list/search.
- Keep offset compatibility.

## Tests run

- Cursor encode/decode and 3→2+1 pagination tests.
- Invalid-cursor API test.
- Full suite: 346 Python +57 JavaScript passed.
- `make lint`: passed.
