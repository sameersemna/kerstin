"""Tests for the opt-in text-only local session-history store."""

from __future__ import annotations

import asyncio
import sqlite3
from pathlib import Path

from kerstin.history import (
    HistoryStore,
    decode_history_cursor,
    encode_history_cursor,
    format_history_markdown,
)

MESSAGES = [
    {"role": "assistant", "text": "Hallo!"},
    {"role": "user", "text": "Ich wohne in Berlin."},
    {"role": "assistant", "text": "Erzähl mir davon."},
]


def test_missing_database_reads_do_not_create_it(tmp_path: Path):
    store = HistoryStore(tmp_path / "history.sqlite3")

    assert asyncio.run(store.list_sessions()) == {
        "sessions": [],
        "next_cursor": None,
    }
    assert asyncio.run(store.get_session(1)) is None
    assert asyncio.run(store.delete_session(1)) is False
    asyncio.run(store.clear())

    assert not store.path.exists()


def test_record_list_and_detail(tmp_path: Path):
    store = HistoryStore(tmp_path / "history.sqlite3")

    session_id = asyncio.run(
        store.record(
            scenario="freies_gespraech",
            title="Freies Gespräch",
            exam=None,
            lang="de",
            feedback="### Feedback\n- Gut.",
            messages=MESSAGES,
        )
    )

    listed = asyncio.run(store.list_sessions())
    assert listed["sessions"][0]["id"] == session_id
    assert listed["sessions"][0]["title"] == "Freies Gespräch"
    assert listed["sessions"][0]["exam"] is None
    assert listed["sessions"][0]["feedback_lang"] == "de"
    assert listed["sessions"][0]["message_count"] == 3

    detail = asyncio.run(store.get_session(session_id))
    assert detail is not None
    assert detail["feedback"] == "### Feedback\n- Gut."
    assert [message["role"] for message in detail["messages"]] == [
        "assistant",
        "user",
        "assistant",
    ]
    assert [message["text"] for message in detail["messages"]] == [
        "Hallo!",
        "Ich wohne in Berlin.",
        "Erzähl mir davon.",
    ]
    assert [message["position"] for message in detail["messages"]] == [0, 1, 2]


def test_delete_one_and_clear(tmp_path: Path):
    store = HistoryStore(tmp_path / "history.sqlite3")
    first = asyncio.run(
        store.record(
            "freies_gespraech",
            "Freies Gespräch",
            None,
            "en",
            "Feedback",
            MESSAGES,
        )
    )
    second = asyncio.run(
        store.record(
            "freies_gespraech",
            "Freies Gespräch",
            None,
            "de",
            "Feedback zwei",
            MESSAGES,
        )
    )

    assert asyncio.run(store.delete_session(first)) is True
    assert asyncio.run(store.get_session(first)) is None
    assert asyncio.run(store.get_session(second)) is not None

    asyncio.run(store.clear())
    assert asyncio.run(store.list_sessions()) == {
        "sessions": [],
        "next_cursor": None,
    }

    conn = sqlite3.connect(store.path)
    try:
        assert conn.execute("SELECT COUNT(*) FROM sessions").fetchone()[0] == 0
        assert conn.execute("SELECT COUNT(*) FROM messages").fetchone()[0] == 0
    finally:
        conn.close()


def test_read_prunes_expired_session_without_new_record(tmp_path: Path):
    store = HistoryStore(tmp_path / "history.sqlite3", max_days=30)
    session_id = asyncio.run(
        store.record(
            "freies_gespraech",
            "Alte Sitzung",
            None,
            "de",
            "Feedback",
            MESSAGES,
            owner="alice",
        )
    )
    conn = sqlite3.connect(store.path)
    try:
        conn.execute(
            "UPDATE sessions SET created_at = ? WHERE id = ?",
            ("2000-01-01T00:00:00+00:00", session_id),
        )
        conn.commit()
    finally:
        conn.close()

    listed = asyncio.run(store.list_sessions(owner="alice"))
    assert listed["sessions"] == []
    assert asyncio.run(store.get_session(session_id, owner="alice")) is None
    assert asyncio.run(store.prune_expired()) == 0


def test_prunes_sessions_older_than_max_days(tmp_path: Path):
    store = HistoryStore(tmp_path / "history.sqlite3", max_days=30)
    session_id = asyncio.run(
        store.record(
            "freies_gespraech",
            "Freies Gespräch",
            None,
            "en",
            "New feedback",
            MESSAGES,
        )
    )

    conn = sqlite3.connect(store.path)
    try:
        conn.execute(
            "UPDATE sessions SET created_at = ? WHERE id = ?",
            ("2000-01-01T00:00:00+00:00", session_id),
        )
        conn.commit()
    finally:
        conn.close()

    asyncio.run(
        store.record(
            "freies_gespraech",
            "Freies Gespräch",
            None,
            "en",
            "Another feedback",
            MESSAGES,
        )
    )

    assert asyncio.run(store.get_session(session_id)) is None


def test_schema_has_no_audio_or_hint_columns(tmp_path: Path):
    store = HistoryStore(tmp_path / "history.sqlite3")
    asyncio.run(
        store.record(
            "freies_gespraech",
            "Freies Gespräch",
            None,
            "en",
            "Feedback",
            MESSAGES,
        )
    )

    conn = sqlite3.connect(store.path)
    try:
        session_columns = {
            row[1] for row in conn.execute("PRAGMA table_info(sessions)")
        }
        message_columns = {
            row[1] for row in conn.execute("PRAGMA table_info(messages)")
        }
        all_columns = session_columns | message_columns
        assert "audio" not in all_columns
        assert "blob" not in all_columns
        assert "hint" not in all_columns
        assert "role" in message_columns
        assert "text" in message_columns
    finally:
        conn.close()


def test_cursor_pagination(tmp_path: Path):
    store = HistoryStore(tmp_path / "history.sqlite3")
    for title in ("Erste Sitzung", "Zweite Sitzung", "Dritte Sitzung"):
        asyncio.run(
            store.record(
                "freies_gespraech",
                title,
                None,
                "de",
                "Feedback",
                MESSAGES,
            )
        )

    first = asyncio.run(store.list_sessions(limit=2))
    assert len(first["sessions"]) == 2
    assert first["next_cursor"] is not None
    created_at = first["sessions"][-1]["created_at"]
    session_id = first["sessions"][-1]["id"]
    assert decode_history_cursor(first["next_cursor"]) == (
        created_at,
        session_id,
    )

    second = asyncio.run(
        store.list_sessions(limit=2, cursor=first["next_cursor"])
    )
    assert len(second["sessions"]) == 1
    assert second["next_cursor"] is None


def test_invalid_cursor_is_rejected():
    try:
        decode_history_cursor("not-a-cursor")
    except ValueError as exc:
        assert "invalid history cursor" in str(exc)
    else:
        raise AssertionError("invalid cursor was accepted")


def test_cursor_is_deterministic():
    cursor = encode_history_cursor("2026-12-30T12:00:00+00:00", 42)
    assert decode_history_cursor(cursor) == (
        "2026-12-30T12:00:00+00:00",
        42,
    )


def test_history_isolated_by_owner(tmp_path: Path):
    store = HistoryStore(tmp_path / "history.sqlite3")
    alice_id = asyncio.run(
        store.record(
            "freies_gespraech",
            "Alice Sitzung",
            None,
            "de",
            "Feedback",
            MESSAGES,
            owner="alice",
        )
    )
    bob_id = asyncio.run(
        store.record(
            "freies_gespraech",
            "Bob Sitzung",
            None,
            "de",
            "Feedback",
            MESSAGES,
            owner="bob",
        )
    )

    alice_list = asyncio.run(store.list_sessions(owner="alice"))
    bob_list = asyncio.run(store.list_sessions(owner="bob"))
    assert [item["title"] for item in alice_list["sessions"]] == ["Alice Sitzung"]
    assert [item["title"] for item in bob_list["sessions"]] == ["Bob Sitzung"]
    assert asyncio.run(store.get_session(bob_id, owner="alice")) is None
    assert asyncio.run(store.get_session(alice_id, owner="alice")) is not None
    assert asyncio.run(store.delete_session(bob_id, owner="alice")) is False

    asyncio.run(store.clear(owner="alice"))
    assert asyncio.run(store.list_sessions(owner="alice")) == {
        "sessions": [],
        "next_cursor": None,
    }
    assert len(asyncio.run(store.list_sessions(owner="bob"))["sessions"]) == 1


def test_search_sessions_by_title_feedback_and_messages(tmp_path: Path):
    store = HistoryStore(tmp_path / "history.sqlite3")
    asyncio.run(
        store.record(
            "freies_gespraech",
            "Berlin Alltag",
            None,
            "de",
            "### Feedback\n- Gute Wortwahl.",
            [
                {"role": "user", "text": "Ich wohne seit Jahren in Berlin."},
                {"role": "assistant", "text": "Erzähl mir davon."},
            ],
        )
    )

    assert len(asyncio.run(store.search_sessions("berlin"))["sessions"]) == 1
    assert len(asyncio.run(store.search_sessions("wortwahl"))["sessions"]) == 1
    assert len(asyncio.run(store.search_sessions("erzähl"))["sessions"]) == 1
    assert asyncio.run(store.search_sessions("nicht vorhanden")) == {
        "sessions": [],
        "next_cursor": None,
    }


def test_format_history_markdown():
    markdown = format_history_markdown(
        {
            "title": "Freies Gespräch",
            "created_at": "2026-12-30T12:00:00+00:00",
            "scenario": "freies_gespraech",
            "exam": None,
            "messages": [
                {"position": 1, "role": "user", "text": "Ich wohne in Berlin."},
                {"position": 0, "role": "assistant", "text": "Hallo!"},
            ],
            "feedback": "### Feedback\n- Gut.",
        }
    )

    assert "# Freies Gespräch" in markdown
    assert "**Kerstin:** Hallo!" in markdown
    assert "**Du:** Ich wohne in Berlin." in markdown
    assert "## Feedback" in markdown
    assert "### Feedback" in markdown
