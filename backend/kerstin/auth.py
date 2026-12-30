"""Small dependency-light authentication for Kerstin's public-release path."""

from __future__ import annotations

import asyncio
import base64
import binascii
import hashlib
import hmac
import json
import secrets
import time

from fastapi import Response
from pydantic import BaseModel, Field, StrictStr

COOKIE_PATH = "/"


class LoginRequest(BaseModel):
    username: StrictStr = Field(min_length=1, max_length=128)
    token: StrictStr = Field(min_length=1, max_length=4096)


class AuthManager:
    def __init__(
        self,
        *,
        enabled: bool,
        users_json: str,
        session_secret: str,
        session_ttl_s: int = 28800,
        cookie_name: str = "kerstin_session",
        cookie_secure: bool = False,
    ) -> None:
        self.enabled = enabled
        self.session_ttl_s = session_ttl_s
        self.cookie_name = cookie_name
        self.cookie_secure = cookie_secure
        self.users = self._parse_users(users_json) if enabled else {}
        self._session_secret = (
            session_secret.encode("utf-8") if enabled else b""
        )

        if enabled:
            if not self.users:
                raise ValueError("auth_users_json must contain at least one user")
            if len(self._session_secret) < 32:
                raise ValueError("auth_session_secret must be at least 32 bytes")
            for username, token in self.users.items():
                if not username or len(token) < 16:
                    raise ValueError(
                        "auth users require non-empty names and tokens of at least 16 characters"
                    )

    @staticmethod
    def _parse_users(users_json: str) -> dict[str, str]:
        try:
            value = json.loads(users_json)
        except json.JSONDecodeError as exc:
            raise ValueError("auth_users_json must be valid JSON") from exc
        if not isinstance(value, dict):
            raise TypeError("auth_users_json must be a JSON object")
        users = {
            str(username): str(token)
            for username, token in value.items()
            if isinstance(username, str) and isinstance(token, str)
        }
        return users

    def authenticate(self, username: str, token: str) -> bool:
        matched = False
        for allowed_user, allowed_token in self.users.items():
            name_match = hmac.compare_digest(allowed_user, username)
            token_match = hmac.compare_digest(allowed_token, token)
            matched |= name_match and token_match
        return matched

    @staticmethod
    def _b64encode(value: bytes) -> str:
        return base64.urlsafe_b64encode(value).rstrip(b"=").decode("ascii")

    @staticmethod
    def _b64decode(value: str) -> bytes:
        padding = "=" * (-len(value) % 4)
        return base64.urlsafe_b64decode((value + padding).encode("ascii"))

    def create_session_cookie(self, username: str) -> str:
        payload = json.dumps(
            {
                "u": username,
                "e": int(time.time()) + self.session_ttl_s,
                "n": secrets.token_urlsafe(16),
            },
            separators=(",", ":"),
            sort_keys=True,
        ).encode("utf-8")
        payload_part = self._b64encode(payload)
        signature = hmac.new(
            self._session_secret,
            payload_part.encode("ascii"),
            hashlib.sha256,
        ).digest()
        signature_part = self._b64encode(signature)
        return f"{payload_part}.{signature_part}"

    def verify_session_cookie(self, cookie: str | None) -> str | None:
        if not self.enabled or not cookie:
            return None
        try:
            payload_part, signature_part = cookie.split(".", 1)
            supplied = self._b64decode(signature_part)
            expected = hmac.new(
                self._session_secret,
                payload_part.encode("ascii"),
                hashlib.sha256,
            ).digest()
            if not hmac.compare_digest(supplied, expected):
                return None
            payload = json.loads(self._b64decode(payload_part).decode("utf-8"))
            username = payload.get("u")
            expires = payload.get("e")
            if not isinstance(username, str) or username not in self.users:
                return None
            if not isinstance(expires, int) or expires <= int(time.time()):
                return None
            return username
        except (
            AttributeError,
            binascii.Error,
            ValueError,
            UnicodeDecodeError,
            json.JSONDecodeError,
        ):
            return None

    def set_login_cookie(self, response: Response, username: str) -> None:
        response.set_cookie(
            key=self.cookie_name,
            value=self.create_session_cookie(username),
            max_age=self.session_ttl_s,
            httponly=True,
            samesite="strict",
            secure=self.cookie_secure,
            path=COOKIE_PATH,
        )

    def clear_login_cookie(self, response: Response) -> None:
        response.delete_cookie(
            key=self.cookie_name,
            httponly=True,
            samesite="strict",
            secure=self.cookie_secure,
            path=COOKIE_PATH,
        )


class LimitGuard:
    def __init__(
        self,
        *,
        enabled: bool,
        max_sessions_per_user: int,
        max_sessions_global: int,
        http_requests_per_minute: int,
    ) -> None:
        self.enabled = enabled
        self.max_sessions_per_user = max_sessions_per_user
        self.max_sessions_global = max_sessions_global
        self.http_requests_per_minute = http_requests_per_minute
        self._lock = asyncio.Lock()
        self._per_user_sessions: dict[str, int] = {}
        self._global_sessions = 0
        self._http_windows: dict[str, tuple[int, int]] = {}

    async def acquire_session(self, user: str) -> str | None:
        if not self.enabled:
            return None
        async with self._lock:
            used = self._per_user_sessions.get(user, 0)
            if used >= self.max_sessions_per_user:
                return "per_user"
            if self._global_sessions >= self.max_sessions_global:
                return "global"
            self._per_user_sessions[user] = used + 1
            self._global_sessions += 1
            return None

    async def release_session(self, user: str) -> None:
        if not self.enabled:
            return
        async with self._lock:
            used = self._per_user_sessions.get(user, 0)
            if used <= 1:
                self._per_user_sessions.pop(user, None)
            else:
                self._per_user_sessions[user] = used - 1
            if self._global_sessions > 0:
                self._global_sessions -= 1

    async def http_allowed(self, key: str) -> bool:
        if not self.enabled:
            return True
        minute = int(time.time()) // 60
        async with self._lock:
            window, count = self._http_windows.get(key, (minute, 0))
            if window != minute:
                count = 0
                window = minute
            if count >= self.http_requests_per_minute:
                self._http_windows[key] = (window, count)
                return False
            self._http_windows[key] = (window, count + 1)
            return True

    @staticmethod
    def retry_after_seconds() -> int:
        return 60 - (int(time.time()) % 60)
