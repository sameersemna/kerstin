"""In-memory observability tests."""

from __future__ import annotations

from fastapi.testclient import TestClient

import kerstin.main as main_module
from kerstin.observability import Observability


def test_observability_snapshot_and_active_sessions():
    observability = Observability()
    observability.record_http("GET", 200)
    observability.record("turns")
    observability.session_started()

    snapshot = observability.snapshot()
    assert snapshot["active_sessions"] == 1
    assert snapshot["counters"]["http_requests"] == 1
    assert snapshot["counters"]["http_GET_2xx"] == 1
    assert snapshot["counters"]["turns"] == 1

    observability.session_closed()
    assert observability.snapshot()["active_sessions"] == 0


def test_http_middleware_adds_request_id_and_process_time(monkeypatch):
    observability = Observability()
    monkeypatch.setattr(main_module, "observability", observability)
    client = TestClient(main_module.app)

    response = client.get(
        "/api/auth/me",
        headers={"X-Request-ID": "test-request-id"},
    )

    assert response.status_code == 401 or response.status_code == 200
    assert response.headers["X-Request-ID"] == "test-request-id"
    assert "X-Process-Time" in response.headers
    assert response.headers["X-Content-Type-Options"] == "nosniff"
    assert response.headers["X-Frame-Options"] == "DENY"
    assert response.headers["Referrer-Policy"] == "no-referrer"
    assert "microphone=(self)" in response.headers["Permissions-Policy"]
    assert response.headers["Cache-Control"] == "no-store"
    assert "default-src 'self'" in response.headers["Content-Security-Policy"]
    snapshot = observability.snapshot()
    assert snapshot["counters"]["http_requests"] >= 1
