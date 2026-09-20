"""Legacy-compatible bidirectional leverage/inverse breakout core."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from datetime import date
from decimal import ROUND_HALF_EVEN, Decimal, localcontext
from math import isfinite
from typing import Literal

from stockexercise.metrics import running_peak_mdd

BidirectionalAction = Literal["LONG", "INVERSE", "FLAT", "SKIP"]


@dataclass(frozen=True, slots=True)
class BidirectionalBar:
    """One normalized date row containing leverage and inverse product OHLC."""

    date: date
    leverage_open: float | None
    leverage_high: float | None
    leverage_low: float | None
    leverage_close: float
    inverse_open: float | None
    inverse_high: float | None
    inverse_low: float | None
    inverse_close: float


@dataclass(frozen=True, slots=True)
class BidirectionalConfig:
    """Frozen financial assumptions for the fourth compatibility slice."""

    initial_cash: int = 250_000
    fee_rate: float = 0.00153
    k: float = 0.5
    skip_dates: tuple[date, ...] = (date(2004, 1, 2), date(2004, 1, 5))
    legacy_cagr_years: float = 2.01
    decimal_precision: int = 28


@dataclass(frozen=True, slots=True)
class BidirectionalRowResult:
    date: date
    action: BidirectionalAction
    before_cash: int
    before_long_shares: int
    before_inverse_shares: int
    liquidated_budget: int | None
    leverage_goal: int | None
    inverse_goal: int | None
    leverage_breakout: bool
    inverse_breakout: bool
    entry_price: int | None
    cash: int
    long_shares: int
    inverse_shares: int
    equity: int


@dataclass(frozen=True, slots=True)
class BidirectionalResult:
    rows: tuple[BidirectionalRowResult, ...]
    final_cash: int
    final_long_shares: int
    final_inverse_shares: int
    simultaneous_breakouts: int
    negative_cash_events: int
    legacy_cagr: float
    mdd: float

    @property
    def final_equity(self) -> int:
        return self.rows[-1].equity


def _validate_config(config: BidirectionalConfig) -> None:
    if (
        isinstance(config.initial_cash, bool)
        or not isinstance(config.initial_cash, int)
        or config.initial_cash <= 0
    ):
        raise ValueError("initial_cash must be a positive integer")
    if not isfinite(config.fee_rate) or config.fee_rate < 0:
        raise ValueError("fee_rate must be a non-negative finite number")
    if not isfinite(config.k) or config.k < 0:
        raise ValueError("k must be a non-negative finite number")
    if not isfinite(config.legacy_cagr_years) or config.legacy_cagr_years <= 0:
        raise ValueError("legacy_cagr_years must be a positive finite number")
    if config.decimal_precision <= 0:
        raise ValueError("decimal_precision must be positive")


def _validate_bars(
    bars: Sequence[BidirectionalBar],
    config: BidirectionalConfig,
) -> None:
    if len(bars) < 3:
        raise ValueError("at least three bidirectional rows are required")

    previous_date: date | None = None
    for bar in bars:
        if previous_date is not None and bar.date <= previous_date:
            raise ValueError("bar dates must be strictly increasing and unique")
        previous_date = bar.date

        for name, value in (
            ("leverage_close", bar.leverage_close),
            ("inverse_close", bar.inverse_close),
        ):
            if not isfinite(value) or value <= 0:
                raise ValueError(f"{name} must be a positive finite number")

        active_fields = (
            ("leverage_open", bar.leverage_open),
            ("leverage_high", bar.leverage_high),
            ("leverage_low", bar.leverage_low),
            ("inverse_open", bar.inverse_open),
            ("inverse_high", bar.inverse_high),
            ("inverse_low", bar.inverse_low),
        )
        if bar.date not in config.skip_dates:
            for name, value in active_fields:
                if value is None or not isfinite(value) or value <= 0:
                    raise ValueError(
                        f"{name} must be positive and finite on active rows"
                    )


def legacy_target_price(
    current_open: float,
    previous_high: float,
    previous_low: float,
    k: float,
) -> int:
    """Preserve int(open) + int(k * (int(high) - int(low)))."""

    return int(current_open) + int(k * (int(previous_high) - int(previous_low)))


def legacy_entry_price(
    target: int,
    fee_rate: float,
    *,
    decimal_precision: int = 28,
) -> int:
    """Preserve int((1 + Decimal(float_fee)) * target) under explicit context."""

    with localcontext() as context:
        context.prec = decimal_precision
        context.rounding = ROUND_HALF_EVEN
        return int((Decimal(1) + Decimal(fee_rate)) * Decimal(target))


def legacy_quantity(
    budget: int,
    entry_price: int,
    *,
    decimal_precision: int = 28,
) -> int:
    """Preserve int(Decimal(budget) / Decimal(entry_price)) exactly."""

    with localcontext() as context:
        context.prec = decimal_precision
        context.rounding = ROUND_HALF_EVEN
        return int(Decimal(budget) / Decimal(entry_price))


def legacy_residual_cash(
    budget: int,
    shares: int,
    entry_price: int,
    *,
    decimal_precision: int = 28,
) -> int:
    """Preserve budget - int(Decimal(shares) * Decimal(entry_price))."""

    with localcontext() as context:
        context.prec = decimal_precision
        context.rounding = ROUND_HALF_EVEN
        spent = int(Decimal(shares) * Decimal(entry_price))
    return budget - spent


def legacy_liquidation_proceeds(
    shares: int,
    current_low: float,
    fee_rate: float,
) -> int:
    """Preserve int(shares * int(current_low) * (1 - float_fee))."""

    return int(shares * int(current_low) * (1 - fee_rate))


def legacy_cagr(
    final_equity: int,
    initial_cash: int,
    legacy_years: float,
) -> float:
    """Return the selected cell's stale hard-coded-period CAGR."""

    return (final_equity / initial_cash) ** (1 / legacy_years) - 1


def run_bidirectional_breakout(
    bars: Sequence[BidirectionalBar],
    config: BidirectionalConfig | None = None,
) -> BidirectionalResult:
    """Run the frozen source-compatible bidirectional breakout semantics."""

    if config is None:
        config = BidirectionalConfig()

    _validate_config(config)
    _validate_bars(bars, config)

    cash = config.initial_cash
    long_shares = 0
    inverse_shares = 0
    equity = config.initial_cash
    simultaneous_breakouts = 0
    negative_cash_events = 0
    rows: list[BidirectionalRowResult] = []

    for index, bar in enumerate(bars):
        before_cash = cash
        before_long_shares = long_shares
        before_inverse_shares = inverse_shares
        liquidated_budget: int | None = None
        leverage_goal: int | None = None
        inverse_goal: int | None = None
        leverage_breakout = False
        inverse_breakout = False
        entry_price: int | None = None
        action: BidirectionalAction = "SKIP"

        if bar.date not in config.skip_dates:
            previous = bars[index - 1]
            if (
                bar.leverage_low is None
                or bar.inverse_low is None
                or bar.leverage_open is None
                or bar.leverage_high is None
                or bar.inverse_open is None
                or bar.inverse_high is None
                or previous.leverage_high is None
                or previous.leverage_low is None
                or previous.inverse_high is None
                or previous.inverse_low is None
            ):
                raise ValueError("active rows and their previous row require complete OHLC")

            liquidated_budget = (
                cash
                + legacy_liquidation_proceeds(
                    long_shares,
                    bar.leverage_low,
                    config.fee_rate,
                )
                + legacy_liquidation_proceeds(
                    inverse_shares,
                    bar.inverse_low,
                    config.fee_rate,
                )
            )
            long_shares = 0
            inverse_shares = 0

            leverage_goal = legacy_target_price(
                bar.leverage_open,
                previous.leverage_high,
                previous.leverage_low,
                config.k,
            )
            inverse_goal = legacy_target_price(
                bar.inverse_open,
                previous.inverse_high,
                previous.inverse_low,
                config.k,
            )
            leverage_breakout = int(bar.leverage_high) >= leverage_goal
            inverse_breakout = int(bar.inverse_high) >= inverse_goal
            if leverage_breakout and inverse_breakout:
                simultaneous_breakouts += 1

            if leverage_breakout:
                action = "LONG"
                entry_price = legacy_entry_price(
                    leverage_goal,
                    config.fee_rate,
                    decimal_precision=config.decimal_precision,
                )
                long_shares = legacy_quantity(
                    liquidated_budget,
                    entry_price,
                    decimal_precision=config.decimal_precision,
                )
                cash = legacy_residual_cash(
                    liquidated_budget,
                    long_shares,
                    entry_price,
                    decimal_precision=config.decimal_precision,
                )
                equity = cash + long_shares * int(bar.leverage_close)
            elif inverse_breakout:
                action = "INVERSE"
                entry_price = legacy_entry_price(
                    inverse_goal,
                    config.fee_rate,
                    decimal_precision=config.decimal_precision,
                )
                inverse_shares = legacy_quantity(
                    liquidated_budget,
                    entry_price,
                    decimal_precision=config.decimal_precision,
                )
                cash = legacy_residual_cash(
                    liquidated_budget,
                    inverse_shares,
                    entry_price,
                    decimal_precision=config.decimal_precision,
                )
                equity = cash + inverse_shares * int(bar.inverse_close)
            else:
                action = "FLAT"
                cash = liquidated_budget
                equity = cash

            if cash < 0:
                negative_cash_events += 1

        rows.append(
            BidirectionalRowResult(
                date=bar.date,
                action=action,
                before_cash=before_cash,
                before_long_shares=before_long_shares,
                before_inverse_shares=before_inverse_shares,
                liquidated_budget=liquidated_budget,
                leverage_goal=leverage_goal,
                inverse_goal=inverse_goal,
                leverage_breakout=leverage_breakout,
                inverse_breakout=inverse_breakout,
                entry_price=entry_price,
                cash=cash,
                long_shares=long_shares,
                inverse_shares=inverse_shares,
                equity=equity,
            )
        )

    equities = [row.equity for row in rows]
    return BidirectionalResult(
        rows=tuple(rows),
        final_cash=cash,
        final_long_shares=long_shares,
        final_inverse_shares=inverse_shares,
        simultaneous_breakouts=simultaneous_breakouts,
        negative_cash_events=negative_cash_events,
        legacy_cagr=legacy_cagr(
            equities[-1],
            config.initial_cash,
            config.legacy_cagr_years,
        ),
        mdd=running_peak_mdd(equities),
    )
