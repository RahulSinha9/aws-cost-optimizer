"""Command-line interface for AWS cost reports."""

from __future__ import annotations

import argparse
import json
import sys
from decimal import Decimal, InvalidOperation

from aws_cost_optimizer.client import default_period, get_service_costs, get_total_cost
from aws_cost_optimizer.reports import budget_status, summarize_by_service, total_cost, write_csv


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="aws-cost-optimizer",
        description="Generate read-only AWS Cost Explorer reports.",
    )
    parser.add_argument("--days", type=int, default=30, help="Lookback window (1-365 days).")
    parser.add_argument("--start", help="Start date YYYY-MM-DD (overrides --days).")
    parser.add_argument("--end", help="Exclusive end date YYYY-MM-DD (defaults to today).")
    parser.add_argument("--region", help="AWS SDK region for the Cost Explorer endpoint.")
    parser.add_argument("--budget", help="Optional budget threshold in the report currency.")
    parser.add_argument("--csv", dest="csv_path", help="Optional path for service CSV output.")
    parser.add_argument("--json", dest="json_path", help="Optional path for raw JSON response.")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        default_start, default_end = default_period(args.days)
        start = args.start or default_start
        end = args.end or default_end
        if start >= end:
            raise ValueError("start date must be earlier than end date")
        service_response = get_service_costs(start, end, args.region)
        total_response = get_total_cost(start, end, args.region)
        rows = summarize_by_service(service_response)
        total, unit = total_cost(total_response)
        print(f"AWS spend ({start} to {end}, end exclusive): {total:.2f} {unit}")
        print("\nSpend by service:")
        if not rows:
            print("  No service cost data returned for this period.")
        for row in rows:
            print(f"  {row['service']}: {Decimal(row['amount']):.2f} {row['unit']}")
        if args.budget is not None:
            status = budget_status(total, Decimal(args.budget))
            print(f"\nBudget usage: {status['percent']}% ({status['spend']} / {status['budget']} {unit})")
            if status["exceeded"]:
                print("WARNING: configured budget threshold exceeded.", file=sys.stderr)
        if args.csv_path:
            write_csv(rows, args.csv_path)
            print(f"\nCSV written to {args.csv_path}")
        if args.json_path:
            with open(args.json_path, "w", encoding="utf-8") as handle:
                json.dump({"service_costs": service_response, "total_cost": total_response}, handle, indent=2)
            print(f"Raw JSON written to {args.json_path}")
        return 0
    except (ValueError, InvalidOperation) as exc:
        print(f"Input error: {exc}", file=sys.stderr)
        return 2
    except Exception as exc:  # boto3 surfaces service, credential, and network errors here
        print(f"AWS Cost Explorer request failed: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
