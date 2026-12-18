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


def resolve_period(
    start: str | None,
    end: str | None,
    days: int = 30,
    *,
    today: date | None = None,
) -> tuple[str, str]:
    """Resolve an ISO date range; an explicit start makes --days irrelevant."""
    current_day = today or date.today()
    if start is None:
        if days < 1 or days > 365:
            raise ValueError("days must be between 1 and 365")
        start = (current_day - timedelta(days=days)).isoformat()
    if end is None:
        end = current_day.isoformat()

    try:
        parsed_start = date.fromisoformat(start)
        parsed_end = date.fromisoformat(end)
    except ValueError as exc:
        raise ValueError("start and end must use YYYY-MM-DD format") from exc
    if parsed_start >= parsed_end:
        raise ValueError("start date must be earlier than end date")
    return parsed_start.isoformat(), parsed_end.isoformat()


def get_service_costs(start: str, end: str, region_name: str | None = None) -> dict[str, Any]:
    """Fetch monthly unblended cost grouped by AWS service. Read-only API call."""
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
