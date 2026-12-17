from decimal import Decimal

import pytest

from aws_cost_optimizer.reports import budget_status, summarize_by_service, total_cost


@pytest.fixture
def sample_response():
    return {
        "ResultsByTime": [{
            "TimePeriod": {"Start": "2026-01-01", "End": "2026-02-01"},
            "Total": {"UnblendedCost": {"Amount": "125.50", "Unit": "USD"}},
            "Groups": [
                {"Keys": ["Amazon EC2"], "Metrics": {"UnblendedCost": {"Amount": "100.25", "Unit": "USD"}}},
                {"Keys": ["Amazon S3"], "Metrics": {"UnblendedCost": {"Amount": "25.25", "Unit": "USD"}}},
            ],
        }]
    }


def test_service_costs_are_sorted_descending(sample_response):
    rows = summarize_by_service(sample_response)
    assert [row["service"] for row in rows] == ["Amazon EC2", "Amazon S3"]
    assert rows[0]["amount"] == "100.25"


def test_total_cost(sample_response):
    assert total_cost(sample_response) == (Decimal("125.50"), "USD")


def test_budget_threshold_exceeded():
    result = budget_status(Decimal("110"), Decimal("100"))
    assert result["exceeded"] is True
    assert result["percent"] == "110.00"


def test_budget_threshold_not_exceeded():
    assert budget_status(Decimal("80"), Decimal("100"))["exceeded"] is False


def test_budget_must_be_positive():
    with pytest.raises(ValueError):
        budget_status(Decimal("10"), Decimal("0"))
