"""Dependency-free in-memory request/session counters."""

from __future__ import annotations

import threading
import time


class Observability:
    def __init__(self) -> None:
        self.started_at = time.monotonic()
        self._lock = threading.Lock()
        self._counters: dict[str, int] = {}
        self._active_sessions = 0

    def record(self, key: str, increment: int = 1) -> None:
        with self._lock:
            self._counters[key] = self._counters.get(key, 0) + increment

    def session_started(self) -> None:
        with self._lock:
            self._active_sessions += 1
            self._counters["ws_sessions_started"] = (
                self._counters.get("ws_sessions_started", 0) + 1
            )

    def session_closed(self) -> None:
        with self._lock:
            if self._active_sessions > 0:
                self._active_sessions -= 1
            self._counters["ws_sessions_closed"] = (
                self._counters.get("ws_sessions_closed", 0) + 1
            )

    def record_http(self, method: str, status: int) -> None:
        if status >= 500:
            status_class = "5xx"
        elif status >= 400:
            status_class = "4xx"
        elif status >= 300:
            status_class = "3xx"
        else:
            status_class = "2xx"
        with self._lock:
            self._counters["http_requests"] = (
                self._counters.get("http_requests", 0) + 1
            )
            key = f"http_{method.upper()}_{status_class}"
            self._counters[key] = self._counters.get(key, 0) + 1

    def reset(self) -> None:
        with self._lock:
            self._counters.clear()
            self._active_sessions = 0
            self.started_at = time.monotonic()

    def snapshot(self) -> dict:
        with self._lock:
            counters = dict(sorted(self._counters.items()))
            active_sessions = self._active_sessions
        return {
            "uptime_s": int(time.monotonic() - self.started_at),
            "active_sessions": active_sessions,
            "counters": counters,
        }
