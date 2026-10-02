"""Legacy-compatible weighted-momentum/WMA quant/USD allocation core."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from datetime import date
from math import isfinite, sqrt

from stockexercise.metrics import running_peak_mdd
from stockexercise.usd_quant_50_50 import FXRateRow, QuantEquityRow
from stockexercise.usd_quant_accounting import (
    USDQuantEvent,
    initialize_accounting_state,
    initialize_fx_purchase,
    mark_accounting_state,
    rebalance_accounting_state,
)


@dataclass(frozen=True, slots=True)
class USDQuantWMAConfig:
    """Frozen compatibility assumptions for the fourteenth migration slice."""

    initial_asset_krw: int = 50_000_000
    fx_fee_rate: float = 0.00175
    initial_date: date = date(2007, 1, 2)
    fx_initialization_date: date = date(2007, 1, 3)
    legacy_cagr_years: float = 15.76


@dataclass(frozen=True, slots=True)
class USDQuantWMARowResult:
    date: date
    event: USDQuantEvent
    monthly_return_count: int | None
    positive_horizon_count: int | None
    weighted_horizon_numerator: int | None
    raw_wma: float | None
    quant_weight: float
    fx_weight: float
    usd_trade_qty: int
    sma: int | float
    dma: int | float
    residual_krw: float
    usd_holdings: int
    asset: int | float
    running_peak: int | float
    worst_mdd_percent: float


@dataclass(frozen=True, slots=True)
class USDQuantWMAResult:
    rows: tuple[USDQuantWMARowResult, ...]
    final_sma: int | float
    final_dma: int | float
    final_residual_krw: float
    final_usd_holdings: int
    negative_residual_rows: int
    rebalance_count: int
    dynamic_update_count: int
    legacy_cagr: float
    daily_return_population_std: float
    mdd: float

    @property
    def final_asset(self) -> int | float:
        return self.rows[-1].asset


def _validate_config(config: USDQuantWMAConfig) -> None:
    if (
        isinstance(config.initial_asset_krw, bool)
        or not isinstance(config.initial_asset_krw, int)
        or config.initial_asset_krw <= 0
    ):
        raise ValueError("initial_asset_krw must be a positive integer")
    if not isfinite(config.fx_fee_rate) or config.fx_fee_rate < 0:
        raise ValueError("fx_fee_rate must be a non-negative finite number")
    if not isfinite(config.legacy_cagr_years) or config.legacy_cagr_years <= 0:
        raise ValueError("legacy_cagr_years must be a positive finite number")
    if config.initial_date >= config.fx_initialization_date:
        raise ValueError("initial_date must precede fx_initialization_date")


def _validate_fx_rows(rows: Sequence[FXRateRow]) -> None:
    if not rows:
        raise ValueError("at least one FX row is required")
    previous_date: date | None = None
    for row in rows:
        if previous_date is not None and row.date <= previous_date:
            raise ValueError("FX dates must be strictly increasing and unique")
        previous_date = row.date
        if not isfinite(row.open) or row.open <= 0:
            raise ValueError("FX open must be a positive finite number")
        if not isfinite(row.close) or row.close <= 0:
            raise ValueError("FX close must be a positive finite number")


def _validate_quant_rows(
    rows: Sequence[QuantEquityRow],
    config: USDQuantWMAConfig,
) -> None:
    if len(rows) < 2:
        raise ValueError("at least two quant rows are required")
    previous_date: date | None = None
    for row in rows:
        if previous_date is not None and row.date <= previous_date:
            raise ValueError("quant dates must be strictly increasing and unique")
        previous_date = row.date
        if not isfinite(row.total_asset) or row.total_asset <= 0:
            raise ValueError("quant total_asset must be a positive finite number")
    if rows[0].date != config.initial_date:
        raise ValueError("first quant date must match initial_date")
    if rows[1].date != config.fx_initialization_date:
        raise ValueError("second quant date must match fx_initialization_date")


def _is_new_month(previous: date, current: date) -> bool:
    return (previous.year, previous.month) != (current.year, current.month)


def _legacy_cagr(
    final_asset: float,
    config: USDQuantWMAConfig,
) -> float:
    return (final_asset / config.initial_asset_krw) ** (1 / config.legacy_cagr_years) - 1


def _population_std_legacy_order(values: Sequence[float]) -> float:
    if not values:
        raise ValueError("population standard deviation requires at least one value")

    total = 0.0
    for value in values:
        total += value
    mean = total / len(values)

    squared_deviation_total = 0.0
    for value in values:
        squared_deviation_total += (value - mean) ** 2
    return sqrt(squared_deviation_total / len(values))


def _weighted_wma_from_flags(
    horizon_flags: Sequence[int],
) -> tuple[int, float]:
    """Return the weighted numerator and literal source-order WMA."""

    if len(horizon_flags) != 12:
        raise ValueError("WMA requires exactly 12 horizon flags")
    if any(flag not in (0, 1) for flag in horizon_flags):
        raise ValueError("WMA horizon flags must be binary")

    weighted_numerator = 0
    raw_wma = 0.0
    for source_offset in range(1, 13):
        horizon_weight = 13 - source_offset
        flag = horizon_flags[-source_offset]
        weighted_numerator += horizon_weight * flag
        raw_wma += horizon_weight * flag / 78
    return weighted_numerator, raw_wma


def _wma_allocation(
    monthly_gross_returns: Sequence[float],
) -> tuple[float, int, int, float]:
    """Return raw WMA, horizon counts/numerator, and legacy quant weight."""

    if len(monthly_gross_returns) < 12:
        raise ValueError("WMA allocation requires at least 12 monthly gross returns")

    cumulative = 1.0
    horizon_flags: list[int] = []
    for offset in range(1, 13):
        cumulative *= monthly_gross_returns[-offset]
        horizon_flags.append(1 if cumulative >= 1 else 0)

    positive_horizon_count = sum(horizon_flags)
    weighted_numerator, raw_wma = _weighted_wma_from_flags(horizon_flags)
    quant_weight = 1 / 12 if raw_wma == 0 else raw_wma
    return raw_wma, positive_horizon_count, weighted_numerator, quant_weight


def _daily_return_population_std(
    rows: Sequence[USDQuantWMARowResult],
    initial_asset_krw: int,
) -> float:
    if not rows:
        raise ValueError("at least one portfolio state is required for daily-return volatility")

    daily_returns: list[float] = []
    previous_asset: int | float = initial_asset_krw
    for row in rows:
        daily_returns.append((row.asset - previous_asset) / previous_asset)
        previous_asset = row.asset

    return _population_std_legacy_order(daily_returns)


def run_usd_quant_wma(
    fx_rows: Sequence[FXRateRow],
    quant_rows: Sequence[QuantEquityRow],
    config: USDQuantWMAConfig | None = None,
) -> USDQuantWMAResult:
    """Run the frozen source-compatible weighted-momentum quant/USD semantics."""

    if config is None:
        config = USDQuantWMAConfig()

    _validate_config(config)
    _validate_fx_rows(fx_rows)
    _validate_quant_rows(quant_rows, config)

    fx_by_date = {row.date: row for row in fx_rows}
    missing_fx_dates = [row.date for row in quant_rows if row.date not in fx_by_date]
    if missing_fx_dates:
        raise ValueError(f"missing FX row for quant date {missing_fx_dates[0].isoformat()}")

    quant_weight = 0.5
    fx_weight = 1 - quant_weight
    accounting = initialize_accounting_state(
        config.initial_asset_krw,
        quant_weight,
    )
    monthly_gross_returns: list[float] = []

    running_peak: int | float = 0
    worst_mdd = 0.0
    negative_residual_rows = 0
    rebalance_count = 0
    dynamic_update_count = 0
    rows: list[USDQuantWMARowResult] = []

    for index, quant_row in enumerate(quant_rows):
        fx_row = fx_by_date[quant_row.date]
        event: USDQuantEvent = "HOLD"
        monthly_return_count: int | None = None
        positive_horizon_count: int | None = None
        weighted_horizon_numerator: int | None = None
        raw_wma: float | None = None
        usd_trade_qty = 0

        if quant_row.date == config.initial_date:
            event = "INIT"
        elif quant_row.date == config.fx_initialization_date:
            event = "FX_INIT_BUY"
            usd_trade_qty = initialize_fx_purchase(
                accounting,
                quant_sma=2 * quant_row.total_asset * quant_weight,
                quant_total_asset=quant_row.total_asset,
                fx_open=fx_row.open,
                fx_close=fx_row.close,
                fx_fee_rate=config.fx_fee_rate,
            )
        elif _is_new_month(quant_rows[index - 1].date, quant_row.date):
            monthly_gross_return = (
                1
                + (
                    accounting.sma_end_of_month
                    - accounting.sma_beginning_of_month
                )
                / accounting.sma_beginning_of_month
            )
            monthly_gross_returns.append(monthly_gross_return)
            monthly_return_count = len(monthly_gross_returns)

            if monthly_return_count >= 12:
                (
                    raw_wma,
                    positive_horizon_count,
                    weighted_horizon_numerator,
                    quant_weight,
                ) = _wma_allocation(monthly_gross_returns)
                dynamic_update_count += 1
            else:
                quant_weight = 0.5
            fx_weight = 1 - quant_weight

            rebalance_count += 1
            event, usd_trade_qty, fx_weight = rebalance_accounting_state(
                accounting,
                quant_total_asset=quant_row.total_asset,
                target_quant_weight=quant_weight,
                fx_open=fx_row.open,
                fx_close=fx_row.close,
                fx_fee_rate=config.fx_fee_rate,
            )
        else:
            mark_accounting_state(
                accounting,
                quant_total_asset=quant_row.total_asset,
                fx_close=fx_row.close,
            )

        asset = accounting.sma + accounting.dma
        if asset >= running_peak:
            running_peak = asset
        drawdown = 100 * (asset - running_peak) / running_peak
        if drawdown <= worst_mdd:
            worst_mdd = round(drawdown, 2)
        if accounting.residual_krw < 0:
            negative_residual_rows += 1

        rows.append(
            USDQuantWMARowResult(
                date=quant_row.date,
                event=event,
                monthly_return_count=monthly_return_count,
                positive_horizon_count=positive_horizon_count,
                weighted_horizon_numerator=weighted_horizon_numerator,
                raw_wma=raw_wma,
                quant_weight=quant_weight,
                fx_weight=fx_weight,
                usd_trade_qty=usd_trade_qty,
                sma=accounting.sma,
                dma=accounting.dma,
                residual_krw=accounting.residual_krw,
                usd_holdings=accounting.usd_holdings,
                asset=asset,
                running_peak=running_peak,
                worst_mdd_percent=worst_mdd,
            )
        )

    equities = [float(row.asset) for row in rows]
    shared_mdd = running_peak_mdd(equities)

    return USDQuantWMAResult(
        rows=tuple(rows),
        final_sma=accounting.sma,
        final_dma=accounting.dma,
        final_residual_krw=accounting.residual_krw,
        final_usd_holdings=accounting.usd_holdings,
        negative_residual_rows=negative_residual_rows,
        rebalance_count=rebalance_count,
        dynamic_update_count=dynamic_update_count,
        legacy_cagr=_legacy_cagr(float(rows[-1].asset), config),
        daily_return_population_std=_daily_return_population_std(
            rows,
            config.initial_asset_krw,
        ),
        mdd=shared_mdd,
    )
