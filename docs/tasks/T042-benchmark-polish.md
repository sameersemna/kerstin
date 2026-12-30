# T042 follow-up — Benchmark report polish

## Goal

Make benchmark JSON summaries include complete stage, derived-stage and
end-of-speech estimates without launching live model/GPU work.

## Acceptance criteria

- [x] Benchmark report rejects empty benchmark payloads.
- [x] JSON/text reports include derived stage timings.
- [x] JSON/text reports include end-of-speech to first-audio estimates.
- [x] Unit tests pass.
- [x] `make lint` passes.

## Worker report

- **How tested:** 2 focused benchmark report tests; full suite 350 Python +57 JS; `make lint` pass.
- **New dependencies:** None.
- **Open questions:** A paired live-cloud/local benchmark remains external until provider and GPU evidence is available.
