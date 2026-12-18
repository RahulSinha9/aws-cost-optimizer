from datetime import date

import pytest

from aws_cost_optimizer.client import resolve_period


def test_resolve_period_uses_lookback_when_start_missing():
    assert resolve_period(None, None, 7, today=date(2026, 12, 18)) == (
        "2026-12-11", "2026-12-18"
    )


def test_explicit_dates_do_not_depend_on_days_argument():
    assert resolve_period("2026-01-01", "2026-02-01", 0) == (
        "2026-01-01", "2026-02-01"
    )


def test_end_defaults_to_today_for_explicit_start():
    assert resolve_period("2026-12-01", None, today=date(2026, 12, 18)) == (
        "2026-12-01", "2026-12-18"
    )


def test_invalid_date_format_is_rejected():
    with pytest.raises(ValueError, match="YYYY-MM-DD"):
        resolve_period("01-12-2026", "2026-12-18")


def test_start_must_precede_end():
    with pytest.raises(ValueError, match="earlier"):
        resolve_period("2026-12-18", "2026-12-18")


def test_lookback_days_must_be_between_one_and_365():
    with pytest.raises(ValueError, match="1 and 365"):
        resolve_period(None, None, 0)
