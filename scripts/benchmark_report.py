"""Summarize a latency_bench --json-out payload."""

from __future__ import annotations

import argparse
import json
import math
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
    if not rows:
        raise TypeError("JSON payload must contain at least one benchmark row")

    fields = (
        "audio_s",
        "stt_ms",
        "stt_wait_ms",
        "llm_first_token_ms",
        "first_sentence_ms",
        "tts_first_ms",
        "first_audio_ms",
        "total_ms",
        "sentences",
    )
    metrics = {}
    for field in fields:
        values = []
        for row in rows:
            if not isinstance(row, dict):
                continue
            value = row.get(field)
            if isinstance(value, (int, float)) and not isinstance(value, bool):
                number = float(value)
                if math.isfinite(number):
                    values.append(number)
        if not values:
            continue
        metrics[field] = {
            "p50": round(percentile(values, 50), 2),
            "p90": round(percentile(values, 90), 2),
            "max": round(max(values), 2),
        }

    vad_tail_ms = payload.get("vad_tail_ms")
    if isinstance(vad_tail_ms, (int, float)) and not isinstance(vad_tail_ms, bool):
        vad_tail_ms = float(vad_tail_ms)
    else:
        vad_tail_ms = 768.0

    estimated = [
        float(row["first_audio_ms"]) + vad_tail_ms
        for row in rows
        if isinstance(row, dict)
        and isinstance(row.get("first_audio_ms"), (int, float))
        and not isinstance(row.get("first_audio_ms"), bool)
    ]
    estimated_summary = {
        "p50": round(percentile(estimated, 50), 2),
        "p90": round(percentile(estimated, 90), 2),
        "max": round(max(estimated), 2) if estimated else 0.0,
        "vad_tail_ms": round(vad_tail_ms, 2),
        "target_ms": 1500.0,
    }

    def derive(lhs: str, rhs: str) -> dict[str, Any] | None:
        values = []
        for row in rows:
            if not isinstance(row, dict):
                continue
            left = row.get(lhs)
            right = row.get(rhs)
            if (
                isinstance(left, (int, float))
                and isinstance(right, (int, float))
                and not isinstance(left, bool)
                and not isinstance(right, bool)
            ):
                values.append(float(left) - float(right))
        if not values:
            return None
        return {
            "p50": round(percentile(values, 50), 2),
            "p90": round(percentile(values, 90), 2),
            "max": round(max(values), 2),
        }

    derived = {
        "llm_to_first_token_ms": derive(
            "llm_first_token_ms",
            "stt_ms",
        ),
        "first_sentence_wait_ms": derive(
            "first_sentence_ms",
            "llm_first_token_ms",
        ),
    }
    derived = {key: value for key, value in derived.items() if value is not None}

    return {
        "turns": len(rows),
        "gpu_start_c": payload.get("gpu_start_c"),
        "gpu_end_c": payload.get("gpu_end_c"),
        "early_stt": bool(payload.get("early_stt")),
        "vad_tail_ms": payload.get("vad_tail_ms"),
        "metrics": metrics,
        "derived": derived,
        "estimated_end_of_speech_ms": estimated_summary,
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
        for field, values in result["derived"].items():
            print(
                f"{field}: p50={values['p50']} "
                f"p90={values['p90']} max={values['max']}"
            )
        estimate = result["estimated_end_of_speech_ms"]
        print(
            "estimated end-of-speech -> first audio: "
            f"p50={estimate['p50']} p90={estimate['p90']} "
            f"max={estimate['max']} "
            f"(VAD tail={estimate['vad_tail_ms']} ms)"
        )
    return 0


if __name__ == "__main__":
    sys.exit(main())
