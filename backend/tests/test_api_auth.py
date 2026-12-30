"""HTTP and WebSocket auth tests."""

from __future__ import annotations

from fastapi.testclient import TestClient
from starlette.websockets import WebSocketDisconnect

import kerstin.main as main_module
from kerstin.auth import AuthManager, LimitGuard
from kerstin.config import BACKEND_DIR
from kerstin.prompts import PromptStore
from kerstin.session import Deps

USERS = '{"learner":"replace-me-with-a-long-token"}'
SECRET = "b" * 32


def make_client(
    monkeypatch,
    *,
    enabled: bool,
    http_requests_per_minute: int = 60,
    max_sessions_per_user: int = 1,
    max_sessions_global: int = 1,
) -> TestClient:
    auth = AuthManager(
        enabled=enabled,
        users_json=USERS if enabled else "{}",
        session_secret=SECRET if enabled else "",
        cookie_name="test_session",
        cookie_secure=False,
    )
    deps = Deps(
        stt=None,
        llm=None,
        tts=None,
        prompts=PromptStore(BACKEND_DIR / "prompts"),
    )
    limit = LimitGuard(
        enabled=enabled,
        max_sessions_per_user=max_sessions_per_user,
        max_sessions_global=max_sessions_global,
        http_requests_per_minute=http_requests_per_minute,
    )
    monkeypatch.setattr(main_module, "auth_manager", auth)
    monkeypatch.setattr(main_module, "limit_guard", limit)
    monkeypatch.setattr(main_module, "deps", deps)
    return TestClient(main_module.app)


def test_auth_disabled_preserves_http_and_websocket(monkeypatch):
    client = make_client(monkeypatch, enabled=False)

    assert client.get("/api/auth/me").json()["enabled"] is False
    assert client.get("/api/scenarios").status_code == 200

    with client.websocket_connect("/ws") as websocket:
        websocket.send_json({"type": "ping"})


def test_login_logout_me_and_protected_http(monkeypatch):
    client = make_client(monkeypatch, enabled=True)

    assert client.get("/api/auth/me").status_code == 401
    assert client.get("/api/scenarios").status_code == 401
    assert client.get("/", follow_redirects=False).status_code in (303, 307)

    login = client.post(
        "/api/auth/login",
        json={"username": "learner", "token": "replace-me-with-a-long-token"},
    )
    assert login.status_code == 200
    assert login.json() == {
        "authenticated": True,
        "enabled": True,
        "username": "learner",
    }
    assert "test_session=" in login.headers["set-cookie"]
    assert "HttpOnly" in login.headers["set-cookie"]

    assert client.get("/api/auth/me").json()["username"] == "learner"
    assert client.get("/api/scenarios").status_code == 200

    logout = client.post("/api/auth/logout")
    assert logout.status_code == 200
    assert logout.json()["authenticated"] is False
    assert client.get("/api/auth/me").status_code == 401


def test_login_rejects_wrong_credentials(monkeypatch):
    client = make_client(monkeypatch, enabled=True)

    response = client.post(
        "/api/auth/login",
        json={"username": "learner", "token": "wrong-token"},
    )
    assert response.status_code == 401
    assert response.json() == {"detail": "invalid credentials"}


def test_websocket_requires_cookie_when_auth_enabled(monkeypatch):
    client = make_client(monkeypatch, enabled=True)

    try:
        with client.websocket_connect("/ws"):
            raise AssertionError("websocket should close before auth")
    except WebSocketDisconnect as exc:
        assert exc.code == 1008


def test_websocket_accepts_valid_cookie(monkeypatch):
    client = make_client(monkeypatch, enabled=True)
    login = client.post(
        "/api/auth/login",
        json={"username": "learner", "token": "replace-me-with-a-long-token"},
    )
    assert login.status_code == 200

    with client.websocket_connect("/ws") as websocket:
        websocket.send_json({"type": "ping"})
        assert websocket.receive_json()["type"] == "pong"


def test_http_limit_returns_429(monkeypatch):
    client = make_client(
        monkeypatch,
        enabled=True,
        http_requests_per_minute=1,
    )
    login = client.post(
        "/api/auth/login",
        json={"username": "learner", "token": "replace-me-with-a-long-token"},
    )
    assert login.status_code == 200

    assert client.get("/api/scenarios").status_code == 200
    limited = client.get("/api/scenarios")
    assert limited.status_code == 429
    assert "Retry-After" in limited.headers


def test_second_concurrent_websocket_closes_1013(monkeypatch):
    client = make_client(
        monkeypatch,
        enabled=True,
        max_sessions_per_user=1,
        max_sessions_global=2,
    )
    login = client.post(
        "/api/auth/login",
        json={"username": "learner", "token": "replace-me-with-a-long-token"},
    )
    assert login.status_code == 200

    with client.websocket_connect("/ws") as first:
        first.send_json({"type": "ping"})
        assert first.receive_json()["type"] == "pong"

        try:
            with client.websocket_connect("/ws"):
                raise AssertionError("second websocket should be rejected")
        except WebSocketDisconnect as exc:
            assert exc.code == 1013


def test_login_rejects_oversized_or_non_string_fields(monkeypatch):
    client = make_client(monkeypatch, enabled=True)

    oversized = client.post(
        "/api/auth/login",
        json={"username": "x" * 129, "token": "replace-me-with-a-long-token"},
    )
    assert oversized.status_code == 422

    non_string = client.post(
        "/api/auth/login",
        json={"username": 123, "token": "replace-me-with-a-long-token"},
    )
    assert non_string.status_code == 422

    oversized_token = client.post(
        "/api/auth/login",
        json={"username": "learner", "token": "x" * 4097},
    )
    assert oversized_token.status_code == 422


def test_websocket_rejects_malformed_and_oversized_messages(monkeypatch):
    client = make_client(monkeypatch, enabled=False)

    with client.websocket_connect("/ws") as websocket:
        websocket.send_text("{")
        assert websocket.receive_json()["message"] == "invalid JSON message"

        websocket.send_text("[]")
        assert websocket.receive_json()["message"] == "invalid JSON message"

        websocket.send_text(" " * (main_module.MAX_WS_TEXT_BYTES + 1))
        assert websocket.receive_json()["message"] == "WebSocket message too large"

        websocket.send_bytes(b"\0" * (main_module.MAX_AUDIO_BYTES + 1))
        assert websocket.receive_json()["message"] == "audio frame too large"
