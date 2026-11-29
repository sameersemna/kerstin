import { defineConfig, devices } from "@playwright/test";

/**
 * UI/UX & accessibility regression suite (Rounds 1–2 fixes).
 *
 * Starts a dedicated plain-HTTP Kerstin instance on loopback (127.0.0.1:8780):
 * - `KERSTIN_TTS_BACKEND=none` disables audio synthesis paths entirely,
 * - `KERSTIN_OLLAMA_KEEP_ALIVE=0m` guarantees no GPU memory is held by this
 *   instance (the production service on :8770 is untouched),
 * - the suite never triggers a conversation (no mic, no LLM, no GPU work).
 */
export default defineConfig({
  testDir: "tests/ui-ux-regression",
  fullyParallel: false,
  workers: 1,
  retries: 0,
  timeout: 30_000,
  expect: { timeout: 5_000 },
  reporter: [["list"], ["html", { open: "never", outputFolder: "playwright-report" }]],
  use: {
    baseURL: "http://127.0.0.1:8780",
    headless: true,
    channel: "chrome",
    viewport: { width: 1440, height: 900 },
    actionTimeout: 5_000,
    navigationTimeout: 15_000,
  },
  webServer: {
    command:
      "cd backend && KERSTIN_HOST=127.0.0.1 KERSTIN_PORT=8780 KERSTIN_TTS_BACKEND=none KERSTIN_OLLAMA_KEEP_ALIVE=0m ../.venv/bin/python -m uvicorn kerstin.main:app --host 127.0.0.1 --port 8780 --log-level warning",
    url: "http://127.0.0.1:8780/health",
    reuseExistingServer: true,
    timeout: 60_000,
  },
});
