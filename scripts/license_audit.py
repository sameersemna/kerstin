"""Dependency-free public-license audit for the repository."""

from __future__ import annotations

import argparse
import importlib.metadata
import json
import re
import sys
from pathlib import Path
from typing import Any

PROJECT_DIR = Path(__file__).resolve().parent.parent

PUBLIC_VOICES = {"kokoro-thorsten", "piper-thorsten"}
FORBIDDEN_PUBLIC_VOICES = {
    "kokoro-kerstin",
    "kokoro-victoria",
    "xtts-v2",
}

PACKAGE_NAMES = (
    "fastapi",
    "uvicorn",
    "httpx",
    "pydantic",
    "pydantic-settings",
    "piper-tts",
    "numpy",
)

VENDOR_LICENSES = (
    "frontend/vendor/vad-web/LICENSE",
    "frontend/vendor/onnxruntime-web/LICENSE",
)

DISTRIBUTION_GATES = (
    "piper-tts: GPL-3.0-or-later; distributed builds need exact source, license text and notice handling.",
    "espeak-ng: GPL-3.0; distributed builds need exact source, license text and notice handling.",
)


def package_metadata() -> list[dict[str, str]]:
    result = []
    for name in PACKAGE_NAMES:
        try:
            metadata = importlib.metadata.metadata(name)
            license_value = (
                metadata.get("License-Expression")
                or metadata.get("License")
                or "not declared"
            )
            result.append(
                {
                    "name": name,
                    "version": metadata.get("Version") or "unknown",
                    "license": license_value,
                    "status": "installed",
                }
            )
        except importlib.metadata.PackageNotFoundError:
            result.append(
                {
                    "name": name,
                    "version": "",
                    "license": "not installed",
                    "status": "optional",
                }
            )
    return result


def public_voice_audit() -> dict[str, Any]:
    voices_path = PROJECT_DIR / "backend" / "kerstin" / "voices.py"
    config_path = PROJECT_DIR / "backend" / "kerstin" / "config.py"
    voices_text = voices_path.read_text(encoding="utf-8")
    config_text = config_path.read_text(encoding="utf-8")

    catalog = set(
        re.findall(r'VoiceInfo\("([^"]+)"', voices_text)
    )
    default_match = re.search(
        r'tts_voice_default:\s*str\s*=\s*"([^"]+)"',
        config_text,
    )
    public_default = default_match.group(1) if default_match else ""

    forbidden_in_catalog = sorted(catalog & FORBIDDEN_PUBLIC_VOICES)
    unknown_in_catalog = sorted(catalog - PUBLIC_VOICES)
    issues = []
    if public_default != "piper-thorsten":
        issues.append(
            f"public default is {public_default or 'missing'}, expected piper-thorsten"
        )
    if forbidden_in_catalog:
        issues.append(
            "forbidden public voices: " + ", ".join(forbidden_in_catalog)
        )
    if unknown_in_catalog:
        issues.append(
            "unknown public voice IDs: " + ", ".join(unknown_in_catalog)
        )

    return {
        "public_default": public_default,
        "catalog": sorted(catalog),
        "allowed_catalog": sorted(PUBLIC_VOICES),
        "issues": issues,
    }


def vendor_license_audit() -> list[dict[str, str]]:
    result = []
    for relative in VENDOR_LICENSES:
        path = PROJECT_DIR / relative
        if path.is_file():
            status = "present"
        elif (PROJECT_DIR / "frontend" / "vendor").exists():
            status = "missing"
        else:
            status = "generated/not present"
        result.append({"path": relative, "status": status})
    return result


def licenses_audit() -> dict[str, Any]:
    voice = public_voice_audit()
    vendor = vendor_license_audit()
    missing_vendor = [item for item in vendor if item["status"] == "missing"]
    issues = list(voice["issues"])
    if missing_vendor:
        issues.append(
            "missing vendor licenses: "
            + ", ".join(item["path"] for item in missing_vendor)
        )
    return {
        "python_packages": package_metadata(),
        "voice_audit": voice,
        "vendor_licenses": vendor,
        "distribution_gates": list(DISTRIBUTION_GATES),
        "issues": issues,
        "clear": not issues,
    }


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Audit public component licenses and voice catalog.",
    )
    parser.add_argument("--json", action="store_true")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    result = licenses_audit()
    if args.json:
        print(json.dumps(result, indent=2, sort_keys=True))
    else:
        print("Public license audit")
        print(
            "Public default: "
            f"{result['voice_audit']['public_default']}"
        )
        print(
            "Public catalog: "
            + ", ".join(result["voice_audit"]["catalog"])
        )
        for package in result["python_packages"]:
            print(
                f"{package['name']}: "
                f"{package['license']} ({package['status']})"
            )
        for vendor in result["vendor_licenses"]:
            print(f"{vendor['path']}: {vendor['status']}")
        print("Distribution review:")
        for gate in result["distribution_gates"]:
            print(f"- {gate}")
        if result["issues"]:
            print("Unresolved:")
            for issue in result["issues"]:
                print(f"- {issue}")
        else:
            print("Clear for public default.")
    return 0 if result["clear"] else 1


if __name__ == "__main__":
    sys.exit(main())
