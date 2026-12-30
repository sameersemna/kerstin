"""Summarize a latency_bench --json-out payload."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any


def percentile(values: list[float], p: float) -> float:
    if not values:
        return 0.0
    ordered = sorted(values)
    position = (len(ordered) - 1) * p / 100
    lower = int(position)
    upper = min(lower + 1, len(ordered) - 1)
    fraction = position - lower
    return ordered[lower] * (1 - fraction) + ordered[upper] * fraction


def summarize(payload: dict[str, Any]) -> dict[str, Any]:
    rows = payload.get("rows") if isinstance(payload, dict) else None
    if not isinstance(rows, list):
        raise TypeError("JSON payload must contain a 'rows' list")

    fields = (
        "stt_ms",
        "llm_first_token_ms",
        "first_sentence_ms",
        "tts_first_ms",
        "first_audio_ms",
        "total_ms",
    )
    metrics = {}
    for field in fields:
        values = [
            float(row[field])
            for row in rows
            if isinstance(row, dict) and isinstance(row.get(field), (int, float))
        ]
        metrics[field] = {
            "p50": round(percentile(values, 50), 2),
            "p90": round(percentile(values, 90), 2),
            "max": round(max(values), 2) if values else 0.0,
        }
    return {
        "turns": len(rows),
        "gpu_start_c": payload.get("gpu_start_c"),
        "gpu_end_c": payload.get("gpu_end_c"),
        "early_stt": bool(payload.get("early_stt")),
        "vad_tail_ms": payload.get("vad_tail_ms"),
        "metrics": metrics,
    }


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Summarize latency_bench --json-out JSON.",
    )
    parser.add_argument("json_file")
    parser.add_argument("--json", action="store_true")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        payload = json.loads(Path(args.json_file).read_text(encoding="utf-8"))
        result = summarize(payload)
    except (OSError, json.JSONDecodeError, TypeError, ValueError) as exc:
        parser.error(str(exc))

    if args.json:
        print(json.dumps(result, indent=2, sort_keys=True))
    else:
        print(f"Turns: {result['turns']}")
        print(
            "GPU: "
            f"{result['gpu_start_c']} °C -> {result['gpu_end_c']} °C"
        )
        for field, values in result["metrics"].items():
            print(
                f"{field}: p50={values['p50']} "
                f"p90={values['p90']} max={values['max']}"
            )
    return 0


if __name__ == "__main__":
    sys.exit(main())
