"""Shared performance metrics backed by multiple migrated strategy paths."""

from __future__ import annotations

from collections.abc import Sequence
from datetime import date
from math import isfinite


def calendar_cagr(
    initial_equity: float,
    final_equity: float,
    start_date: date,
    end_date: date,
) -> float:
    """Return the legacy calendar-day CAGR used by migrated backtests."""

    if not isfinite(initial_equity) or initial_equity <= 0:
        raise ValueError("initial_equity must be a positive finite number")
    if not isfinite(final_equity) or final_equity < 0:
        raise ValueError("final_equity must be a non-negative finite number")

    period_years = (end_date - start_date).days / 365
    if period_years <= 0:
        raise ValueError("date range must span at least one day")

    return (final_equity / initial_equity) ** (1 / period_years) - 1


def running_peak_mdd(equities: Sequence[float]) -> float:
    """Return the legacy running-peak maximum drawdown percentage.

    The input equity series is owned by the strategy. This function does not
    round row equity or otherwise impose a portfolio precision policy.
    """

    if not equities:
        raise ValueError("equities must not be empty")

    running_peak = 0.0
    worst_mdd = 0.0

    for equity in equities:
        if not isfinite(equity) or equity <= 0:
            raise ValueError("equities must contain positive finite numbers")
        if equity >= running_peak:
            running_peak = equity

        drawdown = 100 * (equity - running_peak) / running_peak
        if drawdown <= worst_mdd:
            worst_mdd = round(drawdown, 2)

    return worst_mdd
