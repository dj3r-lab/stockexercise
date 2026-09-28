"""Legacy-compatible BTC volatility-breakout backtest core."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from math import isfinite
from typing import Literal

from stockexercise.metrics import calendar_cagr, running_peak_mdd

TradeSide = Literal["BUY", "SELL"]


@dataclass(frozen=True, slots=True)
class VolatilityBreakoutBar:
    date: date
    open: int
    high: int
    low: int
    close: int


@dataclass(frozen=True, slots=True)
class VolatilityBreakoutConfig:
    initial_cash: int = 250_000
    fee_rate: float = 0.0005
    k: float = 0.2


@dataclass(frozen=True, slots=True)
class VolatilityBreakoutRowResult:
    date: date
    target: int | None
    entered: bool
    liquidated: bool
    cash: int
    btc: float
    equity: float


@dataclass(frozen=True, slots=True)
class VolatilityBreakoutTrade:
    date: date
    side: TradeSide
    price: int
    cash_after: int
    btc_after: float


@dataclass(frozen=True, slots=True)
class VolatilityBreakoutResult:
    rows: tuple[VolatilityBreakoutRowResult, ...]
    trades: tuple[VolatilityBreakoutTrade, ...]
    final_cash: int
    final_btc: float
    cagr: float
    mdd: float

    @property
    def final_equity(self) -> float:
        return self.rows[-1].equity


def _validate_config(config: VolatilityBreakoutConfig) -> None:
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


def _validate_bars(bars: Sequence[VolatilityBreakoutBar]) -> None:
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
            if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
                raise ValueError(f"{name} prices must be positive integers")
        if previous_date is not None and bar.date <= previous_date:
            raise ValueError("bar dates must be strictly increasing and unique")
        previous_date = bar.date


def legacy_price_step(price: float) -> tuple[float, float]:
    """Return the legacy AP() price step and lower anchor."""

    if price < 0.1:
        return 0.0001, 0.0
    if price < 1:
        return 0.001, 0.1
    if price < 10:
        return 0.01, 1.0
    if price < 100:
        return 0.1, 10.0
    if price < 1_000:
        return 1.0, 100.0
    if price < 10_000:
        return 5.0, 1_000.0
    if price < 100_000:
        return 10.0, 10_000.0
    if price < 500_000:
        return 50.0, 100_000.0
    if price < 1_000_000:
        return 100.0, 500_000.0
    if price < 2_000_000:
        return 500.0, 1_000_000.0
    return 1_000.0, 2_000_000.0


def legacy_target_price(
    current_open: int,
    previous_high: int,
    previous_low: int,
    k: float,
) -> int:
    raw_target = current_open + k * (previous_high - previous_low)
    step, anchor = legacy_price_step(raw_target)
    return int(anchor + step * int((raw_target - anchor) / step))


def legacy_quantity_step(price: int) -> float:
    x = 5_000 / price
    if x < 0.00001:
        return 0.000001
    if x < 0.0001:
        return 0.00001
    if x < 0.001:
        return 0.0001
    if x < 0.01:
        return 0.001
    if x < 0.1:
        return 0.01
    if x < 1:
        return 0.1
    return 1.0


def legacy_fee_adjusted_unit_cost(target: int, fee_rate: float) -> int:
    """Preserve int((1 + Decimal(float_fee)) * target) exactly."""

    return int((Decimal(1) + Decimal(fee_rate)) * target)


def legacy_residual_cash(budget: int, btc: float, unit_cost: int) -> int:
    """Preserve budget - int(Decimal(float_btc) * Decimal(int_cost))."""

    return budget - int(Decimal(btc) * Decimal(unit_cost))


def run_volatility_breakout(
    bars: Sequence[VolatilityBreakoutBar],
    config: VolatilityBreakoutConfig | None = None,
) -> VolatilityBreakoutResult:
    """Run the frozen legacy-compatible BTC volatility-breakout semantics."""

    if config is None:
        config = VolatilityBreakoutConfig()

    _validate_config(config)
    _validate_bars(bars)

    cash = config.initial_cash
    equity = float(config.initial_cash)
    btc = 0.0
    rows: list[VolatilityBreakoutRowResult] = []
    trades: list[VolatilityBreakoutTrade] = []

    for index, bar in enumerate(bars):
        target: int | None = None
        entered = False
        liquidated = False

        if index >= 2:
            if btc > 0:
                cash += int(btc * bar.open * (1 - config.fee_rate))
                btc = 0.0
                liquidated = True
                trades.append(
                    VolatilityBreakoutTrade(
                        date=bar.date,
                        side="SELL",
                        price=bar.open,
                        cash_after=cash,
                        btc_after=btc,
                    )
                )

            previous = bars[index - 1]
            target = legacy_target_price(bar.open, previous.high, previous.low, config.k)

            if bar.high > target:
                unit_cost = legacy_fee_adjusted_unit_cost(target, config.fee_rate)
                quantity_step = legacy_quantity_step(bar.open)
                btc = quantity_step * int((cash / unit_cost) / quantity_step)
                cash = legacy_residual_cash(cash, btc, unit_cost)
                entered = True
                trades.append(
                    VolatilityBreakoutTrade(
                        date=bar.date,
                        side="BUY",
                        price=target,
                        cash_after=cash,
                        btc_after=btc,
                    )
                )
                equity = cash + btc * bar.close
            else:
                equity = float(cash)

        rows.append(
            VolatilityBreakoutRowResult(
                date=bar.date,
                target=target,
                entered=entered,
                liquidated=liquidated,
                cash=cash,
                btc=btc,
                equity=equity,
            )
        )

    equities = [row.equity for row in rows]
    return VolatilityBreakoutResult(
        rows=tuple(rows),
        trades=tuple(trades),
        final_cash=cash,
        final_btc=btc,
        cagr=calendar_cagr(config.initial_cash, equities[-1], bars[0].date, bars[-1].date),
        mdd=running_peak_mdd(equities),
    )
