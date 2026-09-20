"""Legacy-compatible KFAC BTC backtest core.

This module intentionally preserves the financially meaningful behavior frozen in
Gate C for the first KFAC migration slice. It does not define the project's
future canonical execution-timing model.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from math import isfinite
from typing import Literal, Sequence

TradeSide = Literal["BUY", "SELL"]


@dataclass(frozen=True, slots=True)
class KFACPrice:
    """Normalized KFAC input row used by the compatibility backtest."""

    date: date
    close: float


@dataclass(frozen=True, slots=True)
class KFACConfig:
    """Financial assumptions for the frozen KFAC compatibility slice."""

    initial_cash: float = 250_000.0
    trade_notional: float = 100_000.0
    fee_rate: float = 0.0005
    sma_window: int = 5


@dataclass(frozen=True, slots=True)
class KFACRowResult:
    """End-of-row state after applying the legacy-compatible KFAC rules."""

    date: date
    close: float
    sma: float | None
    action: TradeSide | None
    cash: float
    btc: float
    equity: float


@dataclass(frozen=True, slots=True)
class KFACTrade:
    """Executed trade event in the compatibility backtest."""

    date: date
    side: TradeSide
    price: float
    cash_after: float
    btc_after: float


@dataclass(frozen=True, slots=True)
class KFACResult:
    """KFAC compatibility-backtest result."""

    rows: tuple[KFACRowResult, ...]
    trades: tuple[KFACTrade, ...]
    final_cash: float
    final_btc: float
    cagr: float
    mdd: float

    @property
    def final_equity(self) -> float:
        return self.rows[-1].equity


def _validate_config(config: KFACConfig) -> None:
    if not isfinite(config.initial_cash) or config.initial_cash <= 0:
        raise ValueError("initial_cash must be a positive finite number")
    if not isfinite(config.trade_notional) or config.trade_notional <= 0:
        raise ValueError("trade_notional must be a positive finite number")
    if not isfinite(config.fee_rate) or config.fee_rate < 0:
        raise ValueError("fee_rate must be a non-negative finite number")
    if config.sma_window < 1:
        raise ValueError("sma_window must be at least 1")


def _validate_prices(prices: Sequence[KFACPrice]) -> None:
    if len(prices) < 2:
        raise ValueError("at least two price rows are required")

    previous_date: date | None = None
    for row in prices:
        if not isfinite(row.close) or row.close <= 0:
            raise ValueError("close prices must be positive finite numbers")
        if previous_date is not None and row.date <= previous_date:
            raise ValueError("price dates must be strictly increasing and unique")
        previous_date = row.date


def _rolling_sma(prices: Sequence[KFACPrice], window: int) -> list[float | None]:
    values: list[float | None] = []
    running_sum = 0.0

    for index, row in enumerate(prices):
        running_sum += row.close
        if index >= window:
            running_sum -= prices[index - window].close

        if index + 1 < window:
            values.append(None)
        else:
            values.append(running_sum / window)

    return values


def run_kfac_backtest(
    prices: Sequence[KFACPrice],
    config: KFACConfig = KFACConfig(),
) -> KFACResult:
    """Run the frozen legacy-compatible KFAC backtest semantics.

    Signal evaluation, execution, and mark-to-market all use the same row's
    close. That convention is preserved for regression compatibility only.
    """

    _validate_config(config)
    _validate_prices(prices)

    period_years = (prices[-1].date - prices[0].date).days / 365
    if period_years <= 0:
        raise ValueError("price date range must span at least one day")

    sma_values = _rolling_sma(prices, config.sma_window)

    cash = config.initial_cash
    btc = 0.0
    running_peak = 0.0
    worst_mdd = 0.0
    row_results: list[KFACRowResult] = []
    trades: list[KFACTrade] = []

    for row, sma in zip(prices, sma_values, strict=True):
        action: TradeSide | None = None

        if sma is not None and row.close >= sma and btc == 0:
            cash -= config.trade_notional * (1 + config.fee_rate)
            btc = config.trade_notional / row.close
            action = "BUY"
            trades.append(KFACTrade(row.date, action, row.close, cash, btc))

        if sma is not None and row.close < sma and btc > 0:
            cash += btc * row.close * (1 - config.fee_rate)
            btc = 0.0
            action = "SELL"
            trades.append(KFACTrade(row.date, action, row.close, cash, btc))

        equity = round(cash + btc * row.close, 2)

        if equity >= running_peak:
            running_peak = equity

        drawdown = 100 * (equity - running_peak) / running_peak
        if drawdown <= worst_mdd:
            worst_mdd = round(drawdown, 2)

        row_results.append(
            KFACRowResult(
                date=row.date,
                close=row.close,
                sma=sma,
                action=action,
                cash=cash,
                btc=btc,
                equity=equity,
            )
        )

    final_equity = row_results[-1].equity
    cagr = (final_equity / config.initial_cash) ** (1 / period_years) - 1

    return KFACResult(
        rows=tuple(row_results),
        trades=tuple(trades),
        final_cash=cash,
        final_btc=btc,
        cagr=cagr,
        mdd=worst_mdd,
    )
