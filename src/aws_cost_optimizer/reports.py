"""Cost Explorer report formatting and budget evaluation."""

from __future__ import annotations

import csv
from decimal import Decimal
from pathlib import Path
from typing import Any


def _amount(value: str | float | Decimal) -> Decimal:
    """Parse a cost value and reject non-finite numbers from malformed responses."""
    amount = Decimal(str(value))
    if not amount.is_finite():
        raise ValueError("Cost amounts must be finite numbers")
    return amount


def summarize_by_service(response: dict[str, Any]) -> list[dict[str, str]]:
    """Convert a Cost Explorer grouped response into sorted service totals."""
    rows: list[dict[str, str]] = []
    for result in response.get("ResultsByTime", []):
        for group in result.get("Groups", []):
            keys = group.get("Keys", ["Unknown"])
            metric = group.get("Metrics", {}).get("UnblendedCost", {})
            rows.append({
                "service": keys[0] if keys else "Unknown",
                "amount": str(_amount(metric.get("Amount", "0"))),
                "unit": metric.get("Unit", "USD"),
                "start": result.get("TimePeriod", {}).get("Start", ""),
                "end": result.get("TimePeriod", {}).get("End", ""),
            })
    rows.sort(key=lambda row: _amount(row["amount"]), reverse=True)
    return rows


def total_cost(response: dict[str, Any]) -> tuple[Decimal, str]:
    """Return the total unblended cost and currency unit."""
    total = Decimal(0)
    unit: str | None = None
    for result in response.get("ResultsByTime", []):
        metric = result.get("Total", {}).get("UnblendedCost", {})
        amount_unit = metric.get("Unit", "USD")
        if unit is not None and amount_unit != unit:
            raise ValueError(
                f"Cannot aggregate costs with different currency units: {unit} and {amount_unit}"
            )
        unit = amount_unit
        total += _amount(metric.get("Amount", "0"))
    return total, unit or "USD"


def budget_status(spend: Decimal, budget: Decimal) -> dict[str, str | bool]:
    """Evaluate spend against a configured budget without rounding inputs."""
    if not spend.is_finite() or not budget.is_finite():
        raise ValueError("Spend and budget must be finite numbers")
    if budget <= 0:
        raise ValueError("Budget must be greater than zero")
    percent = (spend / budget) * Decimal(100)
    return {
        "spend": str(spend),
        "budget": str(budget),
        "percent": str(percent.quantize(Decimal("0.01"))),
        "exceeded": spend > budget,
    }


def write_csv(rows: list[dict[str, str]], destination: str | Path) -> None:
    """Write service rows to CSV."""
    path = Path(destination)
    path.parent.mkdir(parents=True, exist_ok=True)
    fields = ["service", "amount", "unit", "start", "end"]
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)
