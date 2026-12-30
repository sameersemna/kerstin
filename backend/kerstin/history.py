"""Opt-in local session history: text transcripts and feedback only."""

from __future__ import annotations

import asyncio
import base64
import binascii
import sqlite3
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any


def _utc_now() -> datetime:
    return datetime.now(UTC).replace(microsecond=0)


def _iso(value: datetime) -> str:
    return value.isoformat()


def encode_history_cursor(created_at: str, session_id: int) -> str:
    raw = f"{created_at}|{session_id}".encode()
    return base64.urlsafe_b64encode(raw).rstrip(b"=").decode("ascii")


def decode_history_cursor(cursor: str) -> tuple[str, int]:
    try:
        padding = "=" * (-len(cursor) % 4)
        raw = base64.urlsafe_b64decode(
            (cursor + padding).encode("ascii")
        ).decode("utf-8")
        created_at, session_id = raw.rsplit("|", 1)
        session_id_value = int(session_id)
        if not created_at or session_id_value < 1:
            raise ValueError
        return created_at, session_id_value
    except (binascii.Error, UnicodeDecodeError, ValueError) as exc:
        raise ValueError("invalid history cursor") from exc


def format_history_markdown(session: dict[str, Any]) -> str:
    title = str(session.get("title") or "Gespräch")
    created_at = str(session.get("created_at") or "")
    exam = str(session.get("exam") or "")
    lines = [
        f"# {title}",
        "",
        f"- Datum: {created_at}",
        f"- Szenario: {session.get('scenario') or ''}",
    ]
    if exam:
        lines.append(f"- Prüfung: {exam}")
    lines.extend(["", "## Transcript", ""])
    messages = session.get("messages") or []
    for message in sorted(
        (item for item in messages if isinstance(item, dict)),
        key=lambda item: item.get("position", 0),
    ):
        role = "Du" if message.get("role") == "user" else "Kerstin"
        text = str(message.get("text") or "")
        if text:
            lines.append(f"**{role}:** {text}")
            lines.append("")
    lines.extend(["## Feedback", "", str(session.get("feedback") or "")])
    return "\n".join(lines).rstrip() + "\n"


class HistoryStore:
    def __init__(self, path: Path, max_days: int = 180) -> None:
        self.path = Path(path)
        self.max_days = max_days

    async def record(
        self,
        scenario: str,
        title: str,
        exam: str | None,
        lang: str,
        feedback: str,
        messages: list[dict[str, Any]],
        owner: str = "local",
    ) -> int:
        return await asyncio.to_thread(
            self._record,
            scenario,
            title,
            exam,
            lang,
            feedback,
            messages,
            owner,
        )

    async def list_sessions(
        self,
        limit: int = 50,
        offset: int = 0,
        cursor: str | None = None,
        owner: str = "local",
    ) -> dict[str, Any]:
        return await asyncio.to_thread(
            self._list_sessions,
            limit,
            offset,
            cursor,
            owner,
        )

    async def get_session(
        self,
        session_id: int,
        owner: str = "local",
    ) -> dict[str, Any] | None:
        return await asyncio.to_thread(self._get_session, session_id, owner)

    async def search_sessions(
        self,
        query: str,
        limit: int = 50,
        offset: int = 0,
        cursor: str | None = None,
        owner: str = "local",
    ) -> dict[str, Any]:
        return await asyncio.to_thread(
            self._search_sessions,
            query,
            limit,
            offset,
            cursor,
            owner,
        )

    async def delete_session(
        self,
        session_id: int,
        owner: str = "local",
    ) -> bool:
        return await asyncio.to_thread(self._delete_session, session_id, owner)

    async def clear(self, owner: str = "local") -> None:
        await asyncio.to_thread(self._clear, owner)

    async def prune_expired(self) -> int:
        return await asyncio.to_thread(self._prune_expired)

    @staticmethod
    def _ensure_schema(conn: sqlite3.Connection) -> None:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS sessions (
                id INTEGER PRIMARY KEY,
                created_at TEXT NOT NULL,
                owner TEXT NOT NULL DEFAULT 'local',
                scenario TEXT NOT NULL,
                title TEXT NOT NULL,
                exam TEXT,
                feedback_lang TEXT NOT NULL,
                feedback TEXT NOT NULL
            )
            """
        )
        session_columns = {
            row[1]
            for row in conn.execute("PRAGMA table_info(sessions)").fetchall()
        }
        if "owner" not in session_columns:
            conn.execute(
                "ALTER TABLE sessions "
                "ADD COLUMN owner TEXT NOT NULL DEFAULT 'local'"
            )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY,
                session_id INTEGER NOT NULL
                    REFERENCES sessions(id) ON DELETE CASCADE,
                position INTEGER NOT NULL,
                role TEXT NOT NULL,
                text TEXT NOT NULL
            )
            """
        )
        conn.execute(
            """
            CREATE UNIQUE INDEX IF NOT EXISTS uq_messages_session_position
            ON messages(session_id, position)
            """
        )
        conn.execute(
            """
            CREATE INDEX IF NOT EXISTS idx_sessions_created_at
            ON sessions(created_at)
            """
        )

    @staticmethod
    def _tables(conn: sqlite3.Connection) -> set[str]:
        return {
            row[0]
            for row in conn.execute(
                "SELECT name FROM sqlite_master WHERE type = 'table'"
            )
        }

    def _open_read(self) -> sqlite3.Connection | None:
        if not self.path.exists():
            return None
        try:
            conn = sqlite3.connect(
                f"{self.path.resolve().as_uri()}?mode=ro",
                uri=True,
            )
        except sqlite3.OperationalError:
            return None
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA query_only = ON")
        return conn

    def _record(
        self,
        scenario: str,
        title: str,
        exam: str | None,
        lang: str,
        feedback: str,
        messages: list[dict[str, Any]],
        owner: str = "local",
    ) -> int:
        cleaned: list[tuple[str, str]] = []
        for message in messages:
            role = message.get("role")
            text = message.get("text")
            if role in ("user", "assistant") and isinstance(text, str) and text:
                cleaned.append((role, text))

        self.path.parent.mkdir(parents=True, exist_ok=True)
        now = _utc_now()
        cutoff = _iso(now - timedelta(days=self.max_days))
        conn = sqlite3.connect(self.path)
        try:
            conn.execute("PRAGMA foreign_keys = ON")
            conn.execute("PRAGMA secure_delete = ON")
            self._ensure_schema(conn)
            with conn:
                cursor = conn.execute(
                    """
                    INSERT INTO sessions
                        (created_at, owner, scenario, title, exam, feedback_lang, feedback)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                    """,
                    (_iso(now), owner, scenario, title, exam, lang, feedback),
                )
                session_id = cursor.lastrowid
                conn.executemany(
                    """
                    INSERT INTO messages
                        (session_id, position, role, text)
                    VALUES (?, ?, ?, ?)
                    """,
                    [
                        (session_id, position, role, text)
                        for position, (role, text) in enumerate(cleaned)
                    ],
                )
                pruned = conn.execute(
                    "DELETE FROM sessions WHERE created_at < ?",
                    (cutoff,),
                ).rowcount
            if pruned:
                conn.execute("VACUUM")
        finally:
            conn.close()
        return int(session_id)

    def _list_sessions(
        self,
        limit: int,
        offset: int,
        cursor: str | None = None,
        owner: str = "local",
    ) -> dict[str, Any]:
        self._prune_expired()
        conn = self._open_read()
        if conn is None:
            return {"sessions": [], "next_cursor": None}
        try:
            tables = self._tables(conn)
            if "sessions" not in tables or "messages" not in tables:
                return {"sessions": [], "next_cursor": None}
            limit = max(1, min(limit, 100))
            offset = max(0, offset)
            if cursor:
                created_at, session_id = decode_history_cursor(cursor)
                rows = conn.execute(
                    """
                    SELECT s.id,
                           s.created_at,
                           s.scenario,
                           s.title,
                           s.exam,
                           s.feedback_lang,
                           COUNT(m.id) AS message_count
                    FROM sessions AS s
                    LEFT JOIN messages AS m ON m.session_id = s.id
                    WHERE s.owner = ?
                      AND (s.created_at < ?
                        OR (s.created_at = ? AND s.id < ?))
                    GROUP BY s.id
                    ORDER BY s.created_at DESC, s.id DESC
                    LIMIT ?
                    """,
                    (owner, created_at, created_at, session_id, limit + 1),
                ).fetchall()
            else:
                rows = conn.execute(
                    """
                    SELECT s.id,
                           s.created_at,
                           s.scenario,
                           s.title,
                           s.exam,
                           s.feedback_lang,
                           COUNT(m.id) AS message_count
                    FROM sessions AS s
                    LEFT JOIN messages AS m ON m.session_id = s.id
                    WHERE s.owner = ?
                    GROUP BY s.id
                    ORDER BY s.created_at DESC, s.id DESC
                    LIMIT ? OFFSET ?
                    """,
                    (owner, limit + 1, offset),
                ).fetchall()
        finally:
            conn.close()
        has_more = len(rows) > limit
        page = rows[:limit]
        next_cursor = None
        if has_more:
            last = page[-1]
            next_cursor = encode_history_cursor(
                str(last["created_at"]),
                int(last["id"]),
            )
        return {
            "sessions": [
                {
                    "id": int(row["id"]),
                    "created_at": row["created_at"],
                    "scenario": row["scenario"],
                    "title": row["title"],
                    "exam": row["exam"],
                    "feedback_lang": row["feedback_lang"],
                    "message_count": int(row["message_count"]),
                }
                for row in page
            ],
            "next_cursor": next_cursor,
        }

    def _search_sessions(
        self,
        query: str,
        limit: int,
        offset: int,
        cursor: str | None = None,
        owner: str = "local",
    ) -> dict[str, Any]:
        query = query.strip()
        self._prune_expired()
        conn = self._open_read()
        if conn is None or not query:
            if conn is not None:
                conn.close()
            return {"sessions": [], "next_cursor": None}
        try:
            tables = self._tables(conn)
            if "sessions" not in tables or "messages" not in tables:
                return {"sessions": [], "next_cursor": None}
            limit = max(1, min(limit, 100))
            offset = max(0, offset)
            search_where = (
                "instr(lower(COALESCE(s.title, '')), lower(?)) > 0 "
                "OR instr(lower(COALESCE(s.scenario, '')), lower(?)) > 0 "
                "OR instr(lower(COALESCE(s.exam, '')), lower(?)) > 0 "
                "OR instr(lower(COALESCE(s.feedback, '')), lower(?)) > 0 "
                "OR EXISTS ("
                "SELECT 1 FROM messages AS sm "
                "WHERE sm.session_id = s.id "
                "AND instr(lower(COALESCE(sm.text, '')), lower(?)) > 0"
                ")"
            )
            if cursor:
                created_at, session_id = decode_history_cursor(cursor)
                rows = conn.execute(
                    """
                    SELECT s.id,
                           s.created_at,
                           s.scenario,
                           s.title,
                           s.exam,
                           s.feedback_lang,
                           COUNT(m.id) AS message_count
                    FROM sessions AS s
                    LEFT JOIN messages AS m ON m.session_id = s.id
                    WHERE (
                        """ + search_where + """
                    )
                    AND s.owner = ?
                    AND (s.created_at < ? OR (s.created_at = ? AND s.id < ?))
                    GROUP BY s.id
                    ORDER BY s.created_at DESC, s.id DESC
                    LIMIT ?
                    """,
                    (
                        query,
                        query,
                        query,
                        query,
                        query,
                        owner,
                        created_at,
                        created_at,
                        session_id,
                        limit + 1,
                    ),
                ).fetchall()
            else:
                rows = conn.execute(
                    """
                    SELECT s.id,
                           s.created_at,
                           s.scenario,
                           s.title,
                           s.exam,
                           s.feedback_lang,
                           COUNT(m.id) AS message_count
                    FROM sessions AS s
                    LEFT JOIN messages AS m ON m.session_id = s.id
                    WHERE (
                        """ + search_where + """
                    )
                    AND s.owner = ?
                    GROUP BY s.id
                    ORDER BY s.created_at DESC, s.id DESC
                    LIMIT ? OFFSET ?
                    """,
                    (
                        query,
                        query,
                        query,
                        query,
                        query,
                        owner,
                        limit + 1,
                        offset,
                    ),
                ).fetchall()
        finally:
            conn.close()
        has_more = len(rows) > limit
        page = rows[:limit]
        next_cursor = None
        if has_more:
            last = page[-1]
            next_cursor = encode_history_cursor(
                str(last["created_at"]),
                int(last["id"]),
            )
        return {
            "sessions": [
                {
                    "id": int(row["id"]),
                    "created_at": row["created_at"],
                    "scenario": row["scenario"],
                    "title": row["title"],
                    "exam": row["exam"],
                    "feedback_lang": row["feedback_lang"],
                    "message_count": int(row["message_count"]),
                }
                for row in page
            ],
            "next_cursor": next_cursor,
        }

    def _get_session(
        self,
        session_id: int,
        owner: str = "local",
    ) -> dict[str, Any] | None:
        self._prune_expired()
        conn = self._open_read()
        if conn is None:
            return None
        try:
            tables = self._tables(conn)
            if "sessions" not in tables or "messages" not in tables:
                return None
            row = conn.execute(
                """
                SELECT id,
                       created_at,
                       scenario,
                       title,
                       exam,
                       feedback_lang,
                       feedback
                FROM sessions
                WHERE id = ? AND owner = ?
                """,
                (session_id, owner),
            ).fetchone()
            if row is None:
                return None
            message_rows = conn.execute(
                """
                SELECT position, role, text
                FROM messages
                WHERE session_id = ?
                ORDER BY position ASC
                """,
                (session_id,),
            ).fetchall()
        finally:
            conn.close()
        return {
            "id": int(row["id"]),
            "created_at": row["created_at"],
            "scenario": row["scenario"],
            "title": row["title"],
            "exam": row["exam"],
            "feedback_lang": row["feedback_lang"],
            "feedback": row["feedback"],
            "messages": [
                {
                    "position": int(message["position"]),
                    "role": message["role"],
                    "text": message["text"],
                }
                for message in message_rows
            ],
        }

    def _delete_session(
        self,
        session_id: int,
        owner: str = "local",
    ) -> bool:
        if not self.path.exists():
            return False
        conn = sqlite3.connect(self.path)
        try:
            conn.execute("PRAGMA foreign_keys = ON")
            conn.execute("PRAGMA secure_delete = ON")
            tables = self._tables(conn)
            if "sessions" not in tables:
                return False
            with conn:
                cursor = conn.execute(
                    "DELETE FROM sessions WHERE id = ? AND owner = ?",
                    (session_id, owner),
                )
                deleted = cursor.rowcount > 0
            if deleted:
                conn.execute("VACUUM")
            return deleted
        finally:
            conn.close()

    def _prune_expired(self) -> int:
        if not self.path.exists():
            return 0
        cutoff = _iso(_utc_now() - timedelta(days=self.max_days))
        conn = sqlite3.connect(self.path)
        try:
            conn.execute("PRAGMA foreign_keys = ON")
            conn.execute("PRAGMA secure_delete = ON")
            tables = self._tables(conn)
            if "sessions" not in tables:
                return 0
            with conn:
                cursor = conn.execute(
                    "DELETE FROM sessions WHERE created_at < ?",
                    (cutoff,),
                )
                pruned = cursor.rowcount
            if pruned:
                conn.execute("VACUUM")
            return int(pruned)
        finally:
            conn.close()

    def _clear(self, owner: str = "local") -> None:
        if not self.path.exists():
            return
        conn = sqlite3.connect(self.path)
        try:
            conn.execute("PRAGMA foreign_keys = ON")
            conn.execute("PRAGMA secure_delete = ON")
            tables = self._tables(conn)
            if "sessions" not in tables:
                return
            with conn:
                conn.execute(
                    "DELETE FROM sessions WHERE owner = ?",
                    (owner,),
                )
            conn.execute("VACUUM")
        finally:
            conn.close()
