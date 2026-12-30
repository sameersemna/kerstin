#!/usr/bin/env bash
# Run a local 320 px Lighthouse accessibility matrix without GPU/model work.
set -euo pipefail

cd "$(dirname "$0")/.."

PORT="${UI_A11Y_PORT:-8777}"
APP_PID=""
cleanup() {
  if [[ -n "$APP_PID" ]]; then
    kill "$APP_PID" 2>/dev/null || true
  fi
  rm -f /tmp/ui-a11y-*.json /tmp/ui-a11y-*.log
}
trap cleanup EXIT

(
  cd backend
  KERSTIN_AUTH_ENABLED=false \
  KERSTIN_TTS_BACKEND=none \
  KERSTIN_LLM_WARMUP=false \
  ../.venv/bin/python -m uvicorn kerstin.main:app \
    --host 127.0.0.1 --port "$PORT" --log-level warning
) >/tmp/ui-a11y-server.log 2>&1 &
APP_PID=$!

for _ in $(seq 1 40); do
  if curl -fsS --max-time 1 "http://127.0.0.1:${PORT}/health" >/dev/null 2>&1; then
    break
  fi
  sleep 0.1
done

if ! curl -fsS --max-time 2 "http://127.0.0.1:${PORT}/health" >/dev/null; then
  echo "UI a11y server did not start" >&2
  exit 1
fi

if ! command -v npx >/dev/null 2>&1; then
  echo "npx is required for UI a11y automation" >&2
  exit 2
fi

failed=0
for spec in "main:/"; do
  name="${spec%%:*}"
  path="${spec#*:}"
  report="/tmp/ui-a11y-${name}.json"
  npx --yes lighthouse "http://127.0.0.1:${PORT}${path}" \
    --only-categories=accessibility \
    --form-factor=mobile \
    --screenEmulation.mobile=true \
    --screenEmulation.width=320 \
    --screenEmulation.height=812 \
    --chrome-flags='--headless --no-sandbox --disable-gpu' \
    --output=json \
    --output-path="$report" \
    >/tmp/ui-a11y-${name}.log 2>&1
  score=$(python3 - "$report" <<'PY'
import json, sys
with open(sys.argv[1], encoding="utf-8") as handle:
    data = json.load(handle)
print(int(round(float(data["categories"]["accessibility"]["score"]) * 100)))
PY
)
  echo "$name accessibility=$score"
  if [[ "$score" -ne 100 ]]; then
    failed=1
  fi
done

for spec in \
  "history:/history.html" \
  "login:/login.html" \
  "privacy:/privacy.html" \
  "impressum:/impressum.html" \
  "ai:/ai-disclosure.html" \
  "dashboard:/dashboard.html"; do
  name="${spec%%:*}"
  path="${spec#*:}"
  report="/tmp/ui-a11y-${name}.json"
  npx --yes lighthouse "http://127.0.0.1:${PORT}${path}" \
    --only-categories=accessibility \
    --form-factor=mobile \
    --screenEmulation.mobile=true \
    --screenEmulation.width=320 \
    --screenEmulation.height=812 \
    --chrome-flags='--headless --no-sandbox --disable-gpu' \
    --output=json \
    --output-path="$report" \
    >/tmp/ui-a11y-${name}.log 2>&1
  score=$(python3 - "$report" <<'PY'
import json, sys
with open(sys.argv[1], encoding="utf-8") as handle:
    data = json.load(handle)
print(int(round(float(data["categories"]["accessibility"]["score"]) * 100)))
PY
)
  echo "$name accessibility=$score"
  if [[ "$score" -ne 100 ]]; then
    failed=1
  fi
done

exit "$failed"
