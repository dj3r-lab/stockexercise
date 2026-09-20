"""Legacy-compatible ETF volatility-breakout backtest core."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from math import isfinite
from typing import Literal

from stockexercise.metrics import calendar_cagr, running_peak_mdd

ETFVolatilityBreakoutEvent = Literal[
    "INIT",
    "HOLD_CASH",
    "HOLD_POSITION",
    "ENTRY",
    "EXIT_ONLY",
    "EXIT_REENTRY",
]


@dataclass(frozen=True, slots=True)
class ETFVolatilityBreakoutBar:
    date: date
    open: int
    high: int
    low: int
    close: int


@dataclass(frozen=True, slots=True)
class ETFVolatilityBreakoutConfig:
    initial_cash: int = 250_000
    fee_rate: float = 0.000042087
    sell_tax_rate: float = 0.0
    k: float = 0.2
    entry_offset_ticks: int = 3
    open_equals_high_exit_penalty_ticks: int = 2


@dataclass(frozen=True, slots=True)
class ETFVolatilityBreakoutRowResult:
    date: date
    event: ETFVolatilityBreakoutEvent
    goal: int | None
    entry_price_basis: int | None
    exit_price_basis: int | None
    trade_qty: int
    cash: int
    holdings: int
    asset: int
    running_peak: int
    worst_mdd_percent: float


@dataclass(frozen=True, slots=True)
class ETFVolatilityBreakoutResult:
    rows: tuple[ETFVolatilityBreakoutRowResult, ...]
    final_cash: int
    final_holdings: int
    entry_count: int
    exit_count: int
    exit_reentry_count: int
    penalty_exit_count: int
    cagr: float
    mdd: float
    buy_and_hold_cagr: float

    @property
    def final_asset(self) -> int:
        return self.rows[-1].asset


def _validate_config(config: ETFVolatilityBreakoutConfig) -> None:
    if (
        isinstance(config.initial_cash, bool)
        or not isinstance(config.initial_cash, int)
        or config.initial_cash <= 0
    ):
        raise ValueError("initial_cash must be a positive integer")
    for name, value in (
        ("fee_rate", config.fee_rate),
        ("sell_tax_rate", config.sell_tax_rate),
        ("k", config.k),
    ):
        if not isfinite(value) or value < 0:
            raise ValueError(f"{name} must be a non-negative finite number")
    for name, value in (
        ("entry_offset_ticks", config.entry_offset_ticks),
        ("open_equals_high_exit_penalty_ticks", config.open_equals_high_exit_penalty_ticks),
    ):
        if isinstance(value, bool) or not isinstance(value, int) or value < 0:
            raise ValueError(f"{name} must be a non-negative integer")


def _validate_bars(bars: Sequence[ETFVolatilityBreakoutBar]) -> None:
    if len(bars) < 3:
        raise ValueError("at least three OHLC rows are required")

    previous_date: date | None = None
    for bar in bars:
        for name, value in (
            ("open", bar.open),
            ("high", bar.high),
            ("low", bar.low),
            ("close", bar.close),
        ):
            if isinstance(value, bool) or not isinstance(value, int) or value < 0:
                raise ValueError(f"{name} prices must be non-negative integers")
        if previous_date is not None and bar.date <= previous_date:
            raise ValueError("bar dates must be strictly increasing and unique")
        previous_date = bar.date


def legacy_etf_price_step(price: float) -> tuple[int, int]:
    """Return the ETF-mode legacy AP() 5-KRW tick and lower anchor."""

    if price < 2_000:
        return 5, 0
    if price < 5_000:
        return 5, 2_000
    if price < 20_000:
        return 5, 5_000
    if price < 50_000:
        return 5, 20_000
    if price < 200_000:
        return 5, 50_000
    if price < 500_000:
        return 5, 200_000
    return 5, 500_000


def legacy_etf_target_price(
    current_open: int,
    previous_high: int,
    previous_low: int,
    k: float,
    offset_ticks: int = 0,
) -> int:
    raw_target = current_open + k * (previous_high - previous_low)
    step, anchor = legacy_etf_price_step(raw_target)
    return anchor + step * (offset_ticks + int((raw_target - anchor) / step))


def legacy_etf_fee_adjusted_entry_price(target: int, fee_rate: float) -> int:
    """Preserve int((1 + Decimal(float_fee)) * target) exactly."""

    return int((Decimal(1) + Decimal(fee_rate)) * target)


def legacy_etf_entry_quantity(budget: int, unit_cost: int) -> int:
    return int(Decimal(budget) / Decimal(unit_cost))


def legacy_etf_residual_cash(budget: int, holdings: int, unit_cost: int) -> int:
    return budget - int(Decimal(holdings) * Decimal(unit_cost))


def _legacy_liquidation_proceeds(
    holdings: int,
    price_basis: int,
    fee_rate: float,
    sell_tax_rate: float,
) -> int:
    return int(holdings * price_basis * (1 - fee_rate - sell_tax_rate))


def run_etf_volatility_breakout(
    bars: Sequence[ETFVolatilityBreakoutBar],
    config: ETFVolatilityBreakoutConfig | None = None,
) -> ETFVolatilityBreakoutResult:
    """Run the frozen legacy-compatible ETF volatility-breakout semantics."""

    if config is None:
        config = ETFVolatilityBreakoutConfig()

    _validate_config(config)
    _validate_bars(bars)

    cash = config.initial_cash
    asset = config.initial_cash
    holdings = 0
    running_peak = 0
    worst_mdd = 0.0
    entry_count = 0
    exit_count = 0
    exit_reentry_count = 0
    penalty_exit_count = 0
    rows: list[ETFVolatilityBreakoutRowResult] = []

    for index, bar in enumerate(bars):
        event: ETFVolatilityBreakoutEvent = "INIT" if index < 2 else "HOLD_CASH"
        goal: int | None = None
        entry_price_basis: int | None = None
        exit_price_basis: int | None = None
        trade_qty = 0

        if index >= 2:
            held_before = holdings > 0
            liquidated = False

            if bar.open != 0:
                step, _ = legacy_etf_price_step(bar.open)
                if bar.open == bar.high:
                    exit_price_basis = (
                        bar.open - config.open_equals_high_exit_penalty_ticks * step
                    )
                    if held_before:
                        penalty_exit_count += 1
                else:
                    exit_price_basis = bar.open

                budget = cash + _legacy_liquidation_proceeds(
                    holdings,
                    exit_price_basis,
                    config.fee_rate,
                    config.sell_tax_rate,
                )
                holdings = 0
                if held_before:
                    liquidated = True
                    exit_count += 1
            else:
                budget = asset

            previous = bars[index - 1]
            goal = legacy_etf_target_price(
                bar.open,
                previous.high,
                previous.low,
                config.k,
            )
            entry_target = legacy_etf_target_price(
                bar.open,
                previous.high,
                previous.low,
                config.k,
                config.entry_offset_ticks,
            )

            if bar.high > goal and bar.open != 0 and previous.open != 0:
                entry_price_basis = legacy_etf_fee_adjusted_entry_price(
                    entry_target,
                    config.fee_rate,
                )
                trade_qty = legacy_etf_entry_quantity(budget, entry_price_basis)
                holdings += trade_qty
                cash = legacy_etf_residual_cash(budget, holdings, entry_price_basis)
                asset = cash + holdings * bar.close
                entry_count += 1
                if liquidated:
                    event = "EXIT_REENTRY"
                    exit_reentry_count += 1
                else:
                    event = "ENTRY"
            elif bar.open == 0:
                asset = budget
                event = "HOLD_POSITION" if holdings > 0 else "HOLD_CASH"
            else:
                cash = budget
                asset = cash
                event = "EXIT_ONLY" if liquidated else "HOLD_CASH"

        if asset >= running_peak:
            running_peak = asset
        drawdown = 100 * (asset - running_peak) / running_peak
        if drawdown <= worst_mdd:
            worst_mdd = round(drawdown, 2)

        rows.append(
            ETFVolatilityBreakoutRowResult(
                date=bar.date,
                event=event,
                goal=goal,
                entry_price_basis=entry_price_basis,
                exit_price_basis=exit_price_basis,
                trade_qty=trade_qty,
                cash=cash,
                holdings=holdings,
                asset=asset,
                running_peak=running_peak,
                worst_mdd_percent=worst_mdd,
            )
        )

    equities = [float(row.asset) for row in rows]
    return ETFVolatilityBreakoutResult(
        rows=tuple(rows),
        final_cash=cash,
        final_holdings=holdings,
        entry_count=entry_count,
        exit_count=exit_count,
        exit_reentry_count=exit_reentry_count,
        penalty_exit_count=penalty_exit_count,
        cagr=calendar_cagr(config.initial_cash, rows[-1].asset, bars[0].date, bars[-1].date),
        mdd=running_peak_mdd(equities),
        buy_and_hold_cagr=calendar_cagr(
            bars[0].close,
            bars[-1].close,
            bars[0].date,
            bars[-1].date,
        ),
    )
