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
    assert response.json() == {"enabled": True, "sessions": []}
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
