"""Analytics for the legacy TradingView strategy-4 account-state artifact."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from datetime import date
from math import isfinite
from typing import Literal

from stockexercise.metrics import calendar_cagr

TradingViewStrategy4Event = Literal["LONG", "CLOSE", "NONE"]
_VALID_EVENTS = {"LONG", "CLOSE", "NONE"}


@dataclass(frozen=True, slots=True)
class TradingViewStrategy4State:
    date: date
    event: TradingViewStrategy4Event
    cash: float
    btc: float
    btc_price: float


@dataclass(frozen=True, slots=True)
class TradingViewStrategy4AnalyticsRow:
    date: date
    event: TradingViewStrategy4Event
    cash: float
    btc: float
    btc_price: float
    asset: float
    running_peak: float
    drawdown_percent: float
    running_mdd_percent: float


@dataclass(frozen=True, slots=True)
class TradingViewStrategy4AnalyticsResult:
    rows: tuple[TradingViewStrategy4AnalyticsRow, ...]
    cagr: float

    @property
    def final_asset(self) -> float:
        return self.rows[-1].asset


def _validate_states(states: Sequence[TradingViewStrategy4State]) -> None:
    if len(states) < 2:
        raise ValueError("at least two account-state rows are required")

    previous_date: date | None = None
    for state in states:
        if state.event not in _VALID_EVENTS:
            raise ValueError("event must be one of LONG, CLOSE, or NONE")

        for name, value in (
            ("cash", state.cash),
            ("btc", state.btc),
            ("btc_price", state.btc_price),
        ):
            if not isfinite(value):
                raise ValueError(f"{name} must be finite")

        if state.btc < 0:
            raise ValueError("btc must be non-negative")
        if state.btc_price <= 0:
            raise ValueError("btc_price must be positive")

        if previous_date is not None and state.date <= previous_date:
            raise ValueError("account-state dates must be strictly increasing and unique")
        previous_date = state.date


def run_tradingview_strategy4_analytics(
    states: Sequence[TradingViewStrategy4State],
) -> TradingViewStrategy4AnalyticsResult:
    """Compute the Gate-D-approved row analytics and corrected summary CAGR."""

    _validate_states(states)

    rows: list[TradingViewStrategy4AnalyticsRow] = []
    running_peak = 0.0
    running_mdd = 0.0

    for state in states:
        asset = state.cash + state.btc * state.btc_price
        if not isfinite(asset) or asset <= 0:
            raise ValueError("account-state rows must produce a positive finite Asset")

        if asset > running_peak:
            running_peak = asset
        drawdown = 100 * (asset - running_peak) / running_peak
        if drawdown < running_mdd:
            running_mdd = drawdown

        rows.append(
            TradingViewStrategy4AnalyticsRow(
                date=state.date,
                event=state.event,
                cash=state.cash,
                btc=state.btc,
                btc_price=state.btc_price,
                asset=asset,
                running_peak=running_peak,
                drawdown_percent=drawdown,
                running_mdd_percent=running_mdd,
            )
        )

    cagr = calendar_cagr(
        rows[0].asset,
        rows[-1].asset,
        rows[0].date,
        rows[-1].date,
    )
    return TradingViewStrategy4AnalyticsResult(rows=tuple(rows), cagr=cagr)
