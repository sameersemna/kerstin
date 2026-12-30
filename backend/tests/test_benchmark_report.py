"""Tests for the dependency-light benchmark report."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parents[2]
SCRIPT = PROJECT_DIR / "scripts" / "benchmark_report.py"


def test_benchmark_report_json(tmp_path: Path):
    payload = {
        "rows": [
            {"stt_ms": 100, "llm_first_token_ms": 150,
             "first_sentence_ms": 300, "tts_first_ms": 200,
             "first_audio_ms": 400, "total_ms": 600},
            {"stt_ms": 200, "llm_first_token_ms": 250,
             "first_sentence_ms": 500, "tts_first_ms": 300,
             "first_audio_ms": 700, "total_ms": 900},
        ],
        "gpu_start_c": 50,
        "gpu_end_c": 55,
        "early_stt": True,
        "vad_tail_ms": 768,
    }
    input_path = tmp_path / "latency.json"
    input_path.write_text(json.dumps(payload), encoding="utf-8")

    result = subprocess.run(
        [sys.executable, str(SCRIPT), str(input_path), "--json"],
        cwd=PROJECT_DIR,
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 0
    report = json.loads(result.stdout)
    assert report["turns"] == 2
    assert report["metrics"]["stt_ms"]["p50"] == 150
    assert report["metrics"]["first_audio_ms"]["p90"] == 670
    assert report["derived"]["llm_to_first_token_ms"]["p50"] == 50
    assert report["derived"]["first_sentence_wait_ms"]["p50"] == 200
    assert report["estimated_end_of_speech_ms"]["p50"] == 1318
    assert report["estimated_end_of_speech_ms"]["p90"] == 1438


def test_benchmark_report_rejects_empty_rows(tmp_path: Path):
    input_path = tmp_path / "empty.json"
    input_path.write_text(json.dumps({"rows": []}), encoding="utf-8")

    result = subprocess.run(
        [sys.executable, str(SCRIPT), str(input_path), "--json"],
        cwd=PROJECT_DIR,
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 2
    assert "at least one benchmark row" in result.stderr
