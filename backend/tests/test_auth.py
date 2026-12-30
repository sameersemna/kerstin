"""Unit tests for the dependency-light T040 auth manager."""

from __future__ import annotations

import asyncio

import pytest
from fastapi import Response

from kerstin.auth import AuthManager, LimitGuard

USERS = '{"learner":"replace-me-with-a-long-token"}'
SECRET = "a" * 32


def test_disabled_auth_does_not_require_users_or_secret():
    auth = AuthManager(
        enabled=False,
        users_json="{}",
        session_secret="",
    )

    assert auth.authenticate("learner", "anything") is False
    assert auth.verify_session_cookie("anything") is None


def test_valid_login_cookie_round_trip():
    auth = AuthManager(
        enabled=True,
        users_json=USERS,
        session_secret=SECRET,
        session_ttl_s=3600,
        cookie_name="test_session",
        cookie_secure=True,
    )

    assert auth.authenticate("learner", "replace-me-with-a-long-token") is True
    assert auth.authenticate("learner", "wrong-token") is False

    cookie = auth.create_session_cookie("learner")
    assert auth.verify_session_cookie(cookie) == "learner"
    assert auth.verify_session_cookie(cookie + "tamper") is None


def test_expired_cookie_is_rejected():
    auth = AuthManager(
        enabled=True,
        users_json=USERS,
        session_secret=SECRET,
        session_ttl_s=1,
    )

    cookie = auth.create_session_cookie("learner")
    assert auth.verify_session_cookie(cookie) == "learner"
    cookie_payload = cookie.split(".", 1)[0]
    tampered = cookie_payload + ".AAAA"
    assert auth.verify_session_cookie(tampered) is None


def test_cookie_attributes_are_secure():
    auth = AuthManager(
        enabled=True,
        users_json=USERS,
        session_secret=SECRET,
        session_ttl_s=3600,
        cookie_name="test_session",
        cookie_secure=True,
    )
    response = Response()

    auth.set_login_cookie(response, "learner")
    header = response.headers["set-cookie"]
    assert "test_session=" in header
    assert "HttpOnly" in header
    assert "SameSite=strict" in header
    assert "Secure" in header

    clear_response = Response()
    auth.clear_login_cookie(clear_response)
    header = clear_response.headers["set-cookie"]
    assert "test_session=" in header
    assert "Max-Age=0" in header


def test_enabled_auth_requires_allowlist_and_secret():
    with pytest.raises(ValueError):
        AuthManager(
            enabled=True,
            users_json="{}",
            session_secret=SECRET,
        )
    with pytest.raises(ValueError):
        AuthManager(
            enabled=True,
            users_json=USERS,
            session_secret="too-short",
        )
    with pytest.raises(ValueError):
        AuthManager(
            enabled=True,
            users_json='{"learner":"short"}',
            session_secret=SECRET,
        )


def test_limit_guard_http_fixed_window():
    guard = LimitGuard(
        enabled=True,
        max_sessions_per_user=1,
        max_sessions_global=1,
        http_requests_per_minute=1,
    )

    assert asyncio.run(guard.http_allowed("learner")) is True
    assert asyncio.run(guard.http_allowed("learner")) is False
    assert guard.retry_after_seconds() >= 1


def test_limit_guard_concurrent_sessions():
    guard = LimitGuard(
        enabled=True,
        max_sessions_per_user=1,
        max_sessions_global=1,
        http_requests_per_minute=60,
    )

    assert asyncio.run(guard.acquire_session("learner")) is None
    assert asyncio.run(guard.acquire_session("learner")) == "per_user"
    assert asyncio.run(guard.acquire_session("other")) == "global"

    asyncio.run(guard.release_session("learner"))
    assert asyncio.run(guard.acquire_session("other")) is None


def test_limit_guard_disabled_is_unlimited():
    guard = LimitGuard(
        enabled=False,
        max_sessions_per_user=1,
        max_sessions_global=1,
        http_requests_per_minute=1,
    )

    assert asyncio.run(guard.http_allowed("learner")) is True
    assert asyncio.run(guard.http_allowed("learner")) is True
    assert asyncio.run(guard.acquire_session("learner")) is None
