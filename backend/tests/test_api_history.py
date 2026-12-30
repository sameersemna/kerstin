"""HTTP API tests for local session history."""

from __future__ import annotations

import asyncio
from pathlib import Path

from fastapi.testclient import TestClient

import kerstin.main as main_module
from kerstin.config import BACKEND_DIR
from kerstin.history import HistoryStore
from kerstin.prompts import PromptStore
from kerstin.session import Deps

MESSAGES = [
    {"role": "assistant", "text": "Hallo!"},
    {"role": "user", "text": "Ich wohne in Berlin."},
]


def make_client(
    monkeypatch,
    tmp_path: Path,
    *,
    enabled: bool = True,
) -> tuple[TestClient, HistoryStore | None]:
    history = (
        HistoryStore(tmp_path / "history.sqlite3")
        if enabled
        else None
    )
    deps = Deps(
        stt=None,
        llm=None,
        tts=None,
        prompts=PromptStore(BACKEND_DIR / "prompts"),
        history=history,
    )
    monkeypatch.setattr(main_module, "deps", deps)
    return TestClient(main_module.app), history


def test_empty_history_does_not_create_database(monkeypatch, tmp_path):
    client, history = make_client(monkeypatch, tmp_path)
    assert history is not None

    response = client.get("/api/history")

    assert response.status_code == 200
    assert response.json() == {
        "enabled": True,
        "sessions": [],
        "next_cursor": None,
    }
    assert not history.path.exists()


def test_history_list_detail_delete_and_clear(monkeypatch, tmp_path):
    client, history = make_client(monkeypatch, tmp_path)
    assert history is not None
    session_id = asyncio.run(
        history.record(
            "freies_gespraech",
            "Freies Gespräch",
            None,
            "de",
            "### Feedback",
            MESSAGES,
        )
    )

    listed = client.get("/api/history")
    assert listed.status_code == 200
    assert listed.json()["enabled"] is True
    assert listed.json()["sessions"][0]["id"] == session_id
    assert listed.json()["sessions"][0]["message_count"] == 2

    detail = client.get(f"/api/history/{session_id}")
    assert detail.status_code == 200
    assert detail.json()["feedback"] == "### Feedback"
    assert detail.json()["messages"][1]["text"] == "Ich wohne in Berlin."

    deleted = client.delete(f"/api/history/{session_id}")
    assert deleted.status_code == 200
    assert deleted.json() == {"deleted": True}
    assert client.get(f"/api/history/{session_id}").status_code == 404

    asyncio.run(
        history.record(
            "freies_gespraech",
            "Freies Gespräch",
            None,
            "en",
            "Second feedback",
            MESSAGES,
        )
    )
    cleared = client.delete("/api/history")
    assert cleared.status_code == 200
    assert cleared.json() == {"cleared": True}
    assert client.get("/api/history").json()["sessions"] == []


def test_history_markdown_and_json_export(monkeypatch, tmp_path):
    client, history = make_client(monkeypatch, tmp_path)
    assert history is not None
    session_id = asyncio.run(
        history.record(
            "freies_gespraech",
            "Freies Gespräch",
            None,
            "de",
            "### Feedback\n- Gut.",
            MESSAGES,
        )
    )

    markdown = client.get(
        f"/api/history/{session_id}/export",
        params={"format": "markdown"},
    )
    assert markdown.status_code == 200
    assert markdown.headers["content-type"].startswith("text/markdown")
    assert "attachment;" in markdown.headers["content-disposition"]
    assert "# Freies Gespräch" in markdown.text
    assert "**Du:** Ich wohne in Berlin." in markdown.text

    json_export = client.get(
        f"/api/history/{session_id}/export",
        params={"format": "json"},
    )
    assert json_export.status_code == 200
    assert json_export.headers["content-type"].startswith("application/json")
    assert json_export.json()["id"] == session_id

    invalid = client.get(
        f"/api/history/{session_id}/export",
        params={"format": "txt"},
    )
    assert invalid.status_code == 400

    missing = client.get("/api/history/999/export")
    assert missing.status_code == 404


def test_history_search(monkeypatch, tmp_path):
    client, history = make_client(monkeypatch, tmp_path)
    assert history is not None
    asyncio.run(
        history.record(
            "freies_gespraech",
            "Berlin Alltag",
            None,
            "de",
            "### Feedback\n- Gut.",
            MESSAGES,
        )
    )

    found = client.get("/api/history/search", params={"q": "Berlin"})
    assert found.status_code == 200
    assert found.json()["query"] == "Berlin"
    assert len(found.json()["sessions"]) == 1

    missing = client.get("/api/history/search", params={"q": "xyz"})
    assert missing.status_code == 200
    assert missing.json()["sessions"] == []

    blank = client.get("/api/history/search", params={"q": ""})
    assert blank.status_code == 422


def test_history_cursor_pagination(monkeypatch, tmp_path):
    client, history = make_client(monkeypatch, tmp_path)
    assert history is not None
    for title in ("Erste", "Zweite", "Dritte"):
        asyncio.run(
            history.record(
                "freies_gespraech",
                title,
                None,
                "de",
                "Feedback",
                MESSAGES,
            )
        )

    first = client.get("/api/history", params={"limit": 2})
    assert first.status_code == 200
    first_data = first.json()
    assert len(first_data["sessions"]) == 2
    assert first_data["next_cursor"] is not None

    second = client.get(
        "/api/history",
        params={"limit": 2, "cursor": first_data["next_cursor"]},
    )
    assert second.status_code == 200
    assert len(second.json()["sessions"]) == 1
    assert second.json()["next_cursor"] is None

    invalid = client.get(
        "/api/history",
        params={"limit": 2, "cursor": "not-a-cursor"},
    )
    assert invalid.status_code == 400


def test_disabled_history(monkeypatch, tmp_path):
    client, history = make_client(monkeypatch, tmp_path, enabled=False)
    assert history is None

    assert client.get("/api/history").json() == {
        "enabled": False,
        "sessions": [],
    }
    assert client.get("/api/history/1").status_code == 404
    assert client.delete("/api/history/1").status_code == 404
    assert client.delete("/api/history").status_code == 404
