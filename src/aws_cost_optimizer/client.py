"""AWS Cost Explorer client wrapper."""

from __future__ import annotations

from datetime import date, timedelta
from typing import Any

import boto3


def default_period(days: int = 30) -> tuple[str, str]:
    """Return an inclusive-start, exclusive-end Cost Explorer date range."""
    if days < 1 or days > 365:
        raise ValueError("days must be between 1 and 365")
    end = date.today()
    start = end - timedelta(days=days)
    return start.isoformat(), end.isoformat()


def get_service_costs(start: str, end: str, region_name: str | None = None) -> dict[str, Any]:
    """Fetch daily unblended cost grouped by AWS service. Read-only API call."""
    client = boto3.client("ce", region_name=region_name)
    return client.get_cost_and_usage(
        TimePeriod={"Start": start, "End": end},
        Granularity="MONTHLY",
        Metrics=["UnblendedCost"],
        GroupBy=[{"Type": "DIMENSION", "Key": "SERVICE"}],
    )


def get_total_cost(start: str, end: str, region_name: str | None = None) -> dict[str, Any]:
    """Fetch total unblended cost for the selected period."""
    client = boto3.client("ce", region_name=region_name)
    return client.get_cost_and_usage(
        TimePeriod={"Start": start, "End": end},
        Granularity="MONTHLY",
        Metrics=["UnblendedCost"],
    )
