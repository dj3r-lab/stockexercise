"""Legacy-compatible inverse-ETF backtest core."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from datetime import date
from math import isfinite
from typing import Literal

InverseETFAction = Literal["BUY", "SELL", "HOLD"]

_LEGACY_LOOKBACK_ROWS = 99
_LEGACY_TRADING_ROWS = 301
_LEGACY_WINDOW_ROWS = _LEGACY_LOOKBACK_ROWS + _LEGACY_TRADING_ROWS


@dataclass(frozen=True, slots=True)
class InverseETFBar:
    """One explicitly date-aligned row for the inverse-ETF compatibility path."""

    date: date
    inverse_open: int
    inverse_close: int
    kospi_open: float
    kospi_close: float


@dataclass(frozen=True, slots=True)
class InverseETFConfig:
    """Financial assumptions for the frozen inverse-ETF compatibility slice."""

    initial_cash: int = 5_000_000


@dataclass(frozen=True, slots=True)
class InverseETFRowResult:
    """End-of-day state after one legacy-compatible trading row."""

    date: date
    action: InverseETFAction
    inverse_open: int
    inverse_close: int
    cash: int
    stock: int
    equity: int
    legacy_counter: int


@dataclass(frozen=True, slots=True)
class InverseETFResult:
    """Inverse-ETF compatibility-backtest result."""

    rows: tuple[InverseETFRowResult, ...]
    final_cash: int
    final_stock: int
    initial_cash: int

    @property
    def final_equity(self) -> int:
        return self.rows[-1].equity

    @property
    def output_rate_percent(self) -> float:
        return 100 * (self.final_equity - self.initial_cash) / self.initial_cash


def _validate_config(config: InverseETFConfig) -> None:
    if (
        isinstance(config.initial_cash, bool)
        or not isinstance(config.initial_cash, int)
        or config.initial_cash <= 0
    ):
        raise ValueError("initial_cash must be a positive integer")


def _validate_bars(bars: Sequence[InverseETFBar]) -> None:
    if len(bars) < _LEGACY_WINDOW_ROWS:
        raise ValueError(f"at least {_LEGACY_WINDOW_ROWS} aligned rows are required")

    previous_date: date | None = None
    for bar in bars:
        for name, value in (
            ("inverse_open", bar.inverse_open),
            ("inverse_close", bar.inverse_close),
        ):
            if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
                raise ValueError(f"{name} prices must be positive integers")

        for name, value in (
            ("kospi_open", bar.kospi_open),
            ("kospi_close", bar.kospi_close),
        ):
            if isinstance(value, bool) or not isfinite(value) or value <= 0:
                raise ValueError(f"{name} prices must be positive finite numbers")

        if previous_date is not None and bar.date <= previous_date:
            raise ValueError("bar dates must be strictly increasing and unique")
        previous_date = bar.date


def legacy_buy_execution_price(inverse_open: int) -> int:
    """Return the selected cell's adverse BUY price adjustment."""

    return inverse_open + (10 if inverse_open >= 5_000 else 5)


def legacy_sell_execution_price(inverse_open: int) -> int:
    """Return the selected cell's adverse SELL price adjustment."""

    return inverse_open - (10 if inverse_open >= 5_000 else 5)


def legacy_pma100_value(bars: Sequence[InverseETFBar], index: int) -> float:
    """Reproduce the selected cell's PMA100 arithmetic exactly."""

    if index < _LEGACY_LOOKBACK_ROWS:
        raise ValueError("legacy PMA100 requires 99 prior rows")
    previous_close_sum = 0.0
    for offset in range(1, _LEGACY_LOOKBACK_ROWS + 1):
        previous_close_sum += bars[index - offset].kospi_close
    return previous_close_sum + bars[index].kospi_open / 100


def legacy_buy_signal(
    *,
    kospi_open: float,
    kospi_close: float,
    previous_kospi_close: float,
    pma_lag_2: float,
    pma_lag_3: float,
) -> bool:
    """Preserve the look-ahead-dependent legacy BUY condition."""

    gap_percent = 100 * (kospi_open - previous_kospi_close) / kospi_close
    return (
        gap_percent <= -0.25
        and previous_kospi_close <= pma_lag_2
        and pma_lag_2 <= pma_lag_3
    )


def legacy_sell_signal(
    *,
    kospi_open: float,
    previous_kospi_close: float,
    pma_lag_2: float,
    legacy_counter: int,
) -> bool:
    gap_percent = 100 * (kospi_open - previous_kospi_close) / previous_kospi_close
    return gap_percent >= 2 or previous_kospi_close >= pma_lag_2 or legacy_counter >= 5


def legacy_counter_after_action(
    counter: int,
    action: InverseETFAction,
    *,
    shares_bought: int = 0,
) -> int:
    """Preserve the selected cell's nonstandard HOLDINGLENGTH transitions."""

    if action == "SELL":
        return 0
    if action == "BUY" and shares_bought >= 1:
        return counter
    return counter + 1


def run_inverse_etf_backtest(
    bars: Sequence[InverseETFBar],
    config: InverseETFConfig | None = None,
) -> InverseETFResult:
    """Run the frozen legacy-compatible inverse-ETF semantics."""

    if config is None:
        config = InverseETFConfig()

    _validate_config(config)
    _validate_bars(bars)

    window = bars[-_LEGACY_WINDOW_ROWS:]
    cash = config.initial_cash
    stock = 0
    legacy_counter = 0
    pma_history: list[float] = []
    results: list[InverseETFRowResult] = []

    for index in range(_LEGACY_LOOKBACK_ROWS, len(window)):
        bar = window[index]
        previous_kospi_close = window[index - 1].kospi_close
        current_pma = legacy_pma100_value(window, index)
        pma_history.append(current_pma)

        pma_lag_2 = pma_history[-3] if len(pma_history) >= 3 else 0.0
        pma_lag_3 = pma_history[-4] if len(pma_history) >= 4 else 0.0

        buy = legacy_buy_signal(
            kospi_open=bar.kospi_open,
            kospi_close=bar.kospi_close,
            previous_kospi_close=previous_kospi_close,
            pma_lag_2=pma_lag_2,
            pma_lag_3=pma_lag_3,
        )
        sell = legacy_sell_signal(
            kospi_open=bar.kospi_open,
            previous_kospi_close=previous_kospi_close,
            pma_lag_2=pma_lag_2,
            legacy_counter=legacy_counter,
        )

        action: InverseETFAction
        if buy:
            action = "BUY"
            price = legacy_buy_execution_price(bar.inverse_open)
            shares_bought = int(cash / price)
            if shares_bought >= 1:
                stock = shares_bought
                cash -= stock * price
            legacy_counter = legacy_counter_after_action(
                legacy_counter,
                action,
                shares_bought=shares_bought,
            )
        elif sell:
            action = "SELL"
            price = legacy_sell_execution_price(bar.inverse_open)
            cash += int(stock * price)
            stock = 0
            legacy_counter = legacy_counter_after_action(legacy_counter, action)
        else:
            action = "HOLD"
            legacy_counter = legacy_counter_after_action(legacy_counter, action)

        equity = cash + stock * bar.inverse_close
        results.append(
            InverseETFRowResult(
                date=bar.date,
                action=action,
                inverse_open=bar.inverse_open,
                inverse_close=bar.inverse_close,
                cash=cash,
                stock=stock,
                equity=equity,
                legacy_counter=legacy_counter,
            )
        )

    return InverseETFResult(
        rows=tuple(results),
        final_cash=cash,
        final_stock=stock,
        initial_cash=config.initial_cash,
    )
