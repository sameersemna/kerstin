---
title: Kerstin
doc_type: reference
status: active
authority: supporting
owner: TBD
last_reviewed: 2026-12-31
supersedes: []
related:
  - ./docs/INDEX.md
  - ./docs/AGENTS.md
  - ./docs/ARCHITECTURE.md
  - ./docs/requirements/PRD.md
  - ./docs/requirements/SRS.md
  - ./docs/ROADMAP.md
  - ./docs/STATUS.md
agent_notes: Start with docs/INDEX.md for agent navigation. Use canonical docs instead of duplicating facts from this quickstart.
---

# Kerstin

> **This document is the source of truth for:** project quickstart and a concise human-facing overview.
> **It is NOT the source of truth for:** architecture, requirements, current status or decisions.

A local, real-time German speaking partner at **B2 level**. You talk; Kerstin — a fellow B2 learner from Göteborg living in Berlin — talks back, asks follow-up questions and disagrees with you. She does **not** correct you mid-conversation; at the end you get a short feedback report.

Runs entirely on the Dell Pro Max GB10: **Whisper** (speech-to-text) → **Ollama** (LLM) → **Piper** (German TTS), with a browser client.

```
Browser (mic + Silero VAD) ──PCM──▶ FastAPI /ws ──▶ Whisper ──▶ Ollama (stream) ──▶ sentence splitter ──▶ Piper ──WAV──▶ Browser
```

## Quickstart (on the GB10)

```bash
make setup          # venv + deps, creates .env from .env.example
make voice          # download de_DE-thorsten-medium Piper voice
make vendor         # download pinned browser VAD/ONNX assets into frontend/vendor
ollama pull gemma4:26b
# edit .env: point KERSTIN_STT_URL at your Whisper server
make check          # Ollama, STT, voice, GPU temperature
make run            # http://127.0.0.1:8770
make test           # unit tests, no GPU needed
make ui-a11y        # Lighthouse 320 px accessibility matrix
make ui-ux          # Playwright + axe UI/UX regression suite
```

## Session history (T023)

Session history is a separate opt-in feature. When enabled before pressing
“Beenden & Feedback”, Kerstin can store the text transcript and the final
feedback in `data/history.sqlite3`. It is off by default, records no audio,
keeps hints outside history, prunes entries after 180 days, and offers
per-session plus clear-all deletion. Anyone who can reach the server can
currently access local history until authentication is added with T040.

## Authentication (T040)

Local use remains unchanged while authentication is disabled. Public/LAN
deployment can opt into configured username/access-token credentials with a
signed HttpOnly session cookie, protected HTTP/WebSocket routes, and
in-memory per-user concurrency and HTTP limits.

## Voice and Kokoro sidecar

Kerstin opens with `piper-thorsten` by default. The header voice selector offers
`kokoro-thorsten` and `piper-thorsten`; the choice is stored in the browser.
Kokoro voices need the sidecar (`make kokoro-setup && make
kokoro-voices`, then `make kokoro-run` or the TTS service). If the sidecar is
down or a request fails, Piper speaks the reply and the UI shows
„Stimme nicht erreichbar – Piper springt ein“. `KERSTIN_TTS_VOICE_DEFAULT`
changes the server default; `piper` mode offers only the Piper voice.
`make service-install` installs both the app and TTS units when the sidecar
assets exist, with a soft `Wants=` from the app unit.

## Run as a service

Stop a manual `make run` first. Then install Kerstin as a systemd **user** service:

```bash
make service-install                    # start the service now
make service-install SERVICE_ARGS="--enable"  # also start on boot (uses existing linger)
make service-status                     # systemd status + /health
make logs                               # journalctl --user -u kerstin -f
make service-uninstall                  # stop and remove the unit
```

The unit uses `.env` for host, port, TLS and models; `SERVICE_ARGS="--name kerstin-dev --port 8771"` is available for a separate dev unit. The installer never runs `sudo` or `loginctl enable-linger`; it prints the linger hint if needed.

## Using it from the Mac / phone (HTTPS)

The browser only allows the microphone on `localhost` or HTTPS. Kerstin can serve HTTPS itself on the LAN with a small local CA (D010); no SSH tunnel and no nginx changes are needed.

On the GB10:

```bash
make certs          # creates certs/ (gitignored), reuses the CA on later runs
# add to .env:
#   KERSTIN_HOST=0.0.0.0
#   KERSTIN_TLS_CERTFILE=certs/kerstin.crt
#   KERSTIN_TLS_KEYFILE=certs/kerstin.key
#   KERSTIN_TLS_CA_CERTFILE=certs/kerstin-ca.crt
make run
```

`KERSTIN_HOST=0.0.0.0` makes Kerstin reachable from the LAN (and NordVPN Meshnet peers) **with no auth** — use it only on a trusted home network.

Trust the CA once per device. Download it from `https://promaxgb10-6116.local:8770/kerstin-ca.crt` (the browser warns this one time because the CA is not trusted yet) or copy it with `scp`:

- **macOS:** open the certificate → Keychain Access → System → the cert → Trust → “Always Trust”. Chrome and Safari use this; Firefox needs its own import or `security.enterprise_roots.enabled=true`.
- **iOS:** open the URL in Safari → install the profile → Settings → General → About → Certificate Trust Settings → enable it.
- **Android:** Settings → Security → Encryption & credentials → Install a certificate → CA certificate.

Then open `https://promaxgb10-6116.fritz.box:8770` (the FritzBox's DNS name; requires `make certs CERTS_ARGS="--dns promaxgb10-6116.fritz.box"`) or `https://promaxgb10-6116.local:8770`. On the GB10, avahi also advertises Docker bridge addresses for `.local`, so that name can point the Mac to an address it can't reach. If both names fail, use `https://192.168.178.55:8770`.

Fallback to the SSH tunnel (plain HTTP on localhost):

```bash
ssh -N -L 8770:127.0.0.1:8770 promaxgb10-6116
# then open http://localhost:8770 on the Mac
```

- **Lautsprecher-Modus (Standard):** das Mikrofon pausiert, während Kerstin spricht. Mit der **Leertaste** (oder „Unterbrechen“) stoppst du sie und sprichst weiter.
- **Kopfhörer-Modus:** einfach dazwischenreden — wie bisher.

## Configuration

All settings are `KERSTIN_*` environment variables (see `.env.example`, defined in `backend/kerstin/config.py`). Most important:

| Setting | Default | Notes |
|---|---|---|
| `KERSTIN_OLLAMA_MODEL` | `gemma4:26b` | ~17 GB while loaded; best German in T015 (5 % vs 18 % error rate) and fastest first audio. Lighter alternative: `qwen3:14b` (D015) |
| `KERSTIN_STT_BACKEND` | `http` | `http` = your running Whisper server (OpenAI-compatible); `local` = faster-whisper in-process |
| `KERSTIN_TTS_BACKEND` | `auto` | Kokoro + Piper fallback; `piper` or `none` are explicit |
| `KERSTIN_TTS_VOICE_DEFAULT` | `piper-thorsten` | public catalog id; `piper-*` when `KERSTIN_TTS_BACKEND=piper` |
| `KERSTIN_OLLAMA_KEEP_ALIVE` | `10m` | frees the shared GPU when idle |

## Project docs

The canonical documentation entry point is [docs/INDEX.md](docs/INDEX.md).
It links to product requirements, architecture, protocol, status, roadmap,
backlog, decisions, testing, UI/UX evidence and public-release gates.

Agent-specific compatibility entries:

- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [.kilocode/rules/kerstin-worker.md](.kilocode/rules/kerstin-worker.md)
