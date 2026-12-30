"""Dependency-free estimate of a single-node cloud GPU deployment."""

from __future__ import annotations

import argparse
import json
import sys
from typing import Any


def positive_float(value: str) -> float:
    number = float(value)
    if number < 0:
        raise argparse.ArgumentTypeError("value must be >= 0")
    return number


def positive_int(value: str) -> int:
    number = int(value)
    if number < 1:
        raise argparse.ArgumentTypeError("value must be >= 1")
    return number


def estimate_cost(args: argparse.Namespace) -> dict[str, Any]:
    gpu_compute = (
        args.gpu_hourly_usd
        * args.gpu_count
        * args.gpu_active_hours_per_month
    )
    storage = args.storage_gb_month * args.storage_cost_per_gb_month
    egress = args.egress_gb_month * args.egress_cost_per_gb
    total_monthly = gpu_compute + storage + egress + args.fixed_monthly_usd
    cost_per_conversation = total_monthly / args.conversations_per_month
    gpu_cost_per_conversation_minute = (
        args.gpu_hourly_usd * args.gpu_count / 60
    )

    return {
        "currency": "USD",
        "gpu_compute_monthly_usd": round(gpu_compute, 6),
        "storage_monthly_usd": round(storage, 6),
        "egress_monthly_usd": round(egress, 6),
        "fixed_monthly_usd": round(args.fixed_monthly_usd, 6),
        "total_monthly_usd": round(total_monthly, 6),
        "cost_per_conversation_usd": round(cost_per_conversation, 6),
        "gpu_cost_per_conversation_minute_usd": round(
            gpu_cost_per_conversation_minute,
            6,
        ),
        "conversations_per_month": args.conversations_per_month,
        "conversation_minutes": args.conversation_minutes,
    }


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Estimate a vendor-neutral GPU cloud conversation cost.",
    )
    parser.add_argument("--gpu-hourly-usd", type=positive_float, default=1.0)
    parser.add_argument("--gpu-count", type=positive_int, default=1)
    parser.add_argument(
        "--gpu-active-hours-per-month",
        type=positive_float,
        default=720.0,
    )
    parser.add_argument(
        "--conversation-minutes",
        type=positive_float,
        default=5.0,
    )
    parser.add_argument(
        "--conversations-per-month",
        type=positive_int,
        default=100,
    )
    parser.add_argument("--storage-gb-month", type=positive_float, default=0.0)
    parser.add_argument(
        "--storage-cost-per-gb-month",
        type=positive_float,
        default=0.0,
    )
    parser.add_argument("--egress-gb-month", type=positive_float, default=0.0)
    parser.add_argument(
        "--egress-cost-per-gb",
        type=positive_float,
        default=0.0,
    )
    parser.add_argument("--fixed-monthly-usd", type=positive_float, default=0.0)
    parser.add_argument("--json", action="store_true")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    result = estimate_cost(args)

    if args.json:
        print(json.dumps(result, sort_keys=True))
        return 0

    print("Vendor-neutral cloud cost estimate")
    print(f"GPU compute / month: ${result['gpu_compute_monthly_usd']:.6f}")
    print(f"Storage / month: ${result['storage_monthly_usd']:.6f}")
    print(f"Egress / month: ${result['egress_monthly_usd']:.6f}")
    print(f"Fixed / month: ${result['fixed_monthly_usd']:.6f}")
    print(f"Total / month: ${result['total_monthly_usd']:.6f}")
    print(f"Cost / conversation: ${result['cost_per_conversation_usd']:.6f}")
    print(
        "GPU cost / conversation minute: "
        f"${result['gpu_cost_per_conversation_minute_usd']:.6f}"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
