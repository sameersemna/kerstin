"""Tests for the vendor-neutral T042 cloud cost CLI."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parents[2]
SCRIPT = PROJECT_DIR / "scripts" / "cloud_cost.py"


def run_cost(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(SCRIPT), *args],
        cwd=PROJECT_DIR,
        capture_output=True,
        text=True,
        check=False,
    )


def test_cloud_cost_exact_json_formula():
    result = run_cost(
        "--gpu-hourly-usd",
        "2",
        "--gpu-count",
        "1",
        "--gpu-active-hours-per-month",
        "100",
        "--conversation-minutes",
        "10",
        "--conversations-per-month",
        "100",
        "--storage-gb-month",
        "10",
        "--storage-cost-per-gb-month",
        "0.1",
        "--egress-gb-month",
        "20",
        "--egress-cost-per-gb",
        "0.05",
        "--fixed-monthly-usd",
        "5",
        "--json",
    )

    assert result.returncode == 0
    estimate = json.loads(result.stdout)
    assert estimate["gpu_compute_monthly_usd"] == 200.0
    assert estimate["storage_monthly_usd"] == 1.0
    assert estimate["egress_monthly_usd"] == 1.0
    assert estimate["fixed_monthly_usd"] == 5.0
    assert estimate["total_monthly_usd"] == 207.0
    assert estimate["cost_per_conversation_usd"] == 2.07
    assert estimate["gpu_cost_per_conversation_minute_usd"] == 0.033333


def test_cloud_cost_rejects_negative_values():
    result = run_cost("--gpu-hourly-usd", "-1")
    assert result.returncode == 2
    assert "value must be >= 0" in result.stderr
