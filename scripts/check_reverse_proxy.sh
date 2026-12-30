#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")/.."
APP_PID=""
NGINX_PID=""
BODY="/tmp/kerstin-reverse-proxy-body.bin"
cleanup() {
  if [[ -n "$NGINX_PID" ]]; then kill "$NGINX_PID" 2>/dev/null || true; fi
  if [[ -n "$APP_PID" ]]; then kill "$APP_PID" 2>/dev/null || true; fi
  rm -f "$BODY"
}
trap cleanup EXIT

(
  cd backend
  KERSTIN_AUTH_ENABLED=false \
  KERSTIN_TTS_BACKEND=none \
  KERSTIN_LLM_WARMUP=false \
  ../.venv/bin/python -m uvicorn kerstin.main:app \
    --host 127.0.0.1 --port 8776 --log-level warning
) >/tmp/kerstin-proxy-app.log 2>&1 &
APP_PID=$!

for _ in $(seq 1 30); do
  if curl -fsS --max-time 1 http://127.0.0.1:8776/health >/dev/null 2>&1; then
    break
  fi
  sleep 0.1
done

nginx -c "$PWD/deploy/nginx/kerstin.conf" -g 'daemon off;' >/tmp/kerstin-proxy-nginx.log 2>&1 &
NGINX_PID=$!

for _ in $(seq 1 30); do
  if curl -fsS --max-time 1 http://127.0.0.1:8780/health >/dev/null 2>&1; then
    break
  fi
  sleep 0.1
done

health_headers=$(curl -fsS -D - -o /dev/null \
  -H 'X-Request-ID: reverse-proxy-smoke' \
  http://127.0.0.1:8780/health)
echo "$health_headers" | grep -qi '^x-request-id: reverse-proxy-smoke'

dd if=/dev/zero of="$BODY" bs=1048576 count=11 status=none
body_status=$(curl -sS -o /dev/null -w '%{http_code}' \
  -H 'Content-Type: application/json' \
  --data-binary @"$BODY" \
  http://127.0.0.1:8780/api/auth/login)
if [[ "$body_status" != "413" ]]; then
  echo "oversized body status: $body_status (expected 413)" >&2
  exit 1
fi

ws_status=$(curl -sS --max-time 2 -o /dev/null -w '%{http_code}' \
  -H 'Connection: Upgrade' \
  -H 'Upgrade: websocket' \
  -H 'Sec-WebSocket-Key: dGhlIHNhbXBsZSBub25jZQ==' \
  -H 'Sec-WebSocket-Version: 13' \
  http://127.0.0.1:8780/ws || true)
if [[ "$ws_status" != "101" && "$ws_status" != "200" ]]; then
  echo "WebSocket upgrade status: $ws_status" >&2
  exit 1
fi

echo "reverse proxy health: 200"
echo "oversized body: $body_status"
echo "WebSocket upgrade: $ws_status"
