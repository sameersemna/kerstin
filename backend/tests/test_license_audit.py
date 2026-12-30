"""Tests for the dependency-light T043 license audit."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parents[2]
SCRIPT = PROJECT_DIR / "scripts" / "license_audit.py"


def test_license_audit_public_default_is_clear():
    result = subprocess.run(
        [sys.executable, str(SCRIPT), "--json"],
        cwd=PROJECT_DIR,
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 0, result.stdout + result.stderr
    audit = json.loads(result.stdout)
    assert audit["clear"] is True
    assert audit["voice_audit"]["public_default"] == "piper-thorsten"
    assert "kokoro-kerstin" not in audit["voice_audit"]["catalog"]
    assert "kokoro-victoria" not in audit["voice_audit"]["catalog"]
    assert any("piper-tts" in gate for gate in audit["distribution_gates"])
    assert any("espeak-ng" in gate for gate in audit["distribution_gates"])
