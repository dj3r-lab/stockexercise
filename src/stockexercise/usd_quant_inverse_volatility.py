"""Legacy-compatible dynamic inverse-volatility quant/USD allocation core."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from datetime import date
from math import ceil, isfinite, sqrt

from stockexercise.metrics import running_peak_mdd
from stockexercise.usd_quant_50_50 import FXRateRow, QuantEquityRow, USDQuantEvent


@dataclass(frozen=True, slots=True)
class USDQuantInverseVolatilityConfig:
    """Frozen compatibility assumptions for the eleventh migration slice."""

    initial_asset_krw: int = 50_000_000
    fx_fee_rate: float = 0.00175
    initial_date: date = date(2007, 1, 2)
    fx_initialization_date: date = date(2007, 1, 3)
    legacy_cagr_years: float = 15.76


@dataclass(frozen=True, slots=True)
class USDQuantInverseVolatilityRowResult:
    date: date
    event: USDQuantEvent
    window_count: int | None
    quant_weight: float
    fx_weight: float
    quant_std: float | None
    fx_std: float | None
    usd_trade_qty: int
    sma: int | float
    dma: int | float
    residual_krw: float
    usd_holdings: int
    asset: int | float
    running_peak: int | float
    worst_mdd_percent: float


@dataclass(frozen=True, slots=True)
class USDQuantInverseVolatilityResult:
    rows: tuple[USDQuantInverseVolatilityRowResult, ...]
    final_sma: int | float
    final_dma: int | float
    final_residual_krw: float
    final_usd_holdings: int
    negative_residual_rows: int
    rebalance_count: int
    legacy_cagr: float
    daily_return_population_std: float
    mdd: float

    @property
    def final_asset(self) -> int | float:
        return self.rows[-1].asset


def _validate_config(config: USDQuantInverseVolatilityConfig) -> None:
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
    config: USDQuantInverseVolatilityConfig,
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
    config: USDQuantInverseVolatilityConfig,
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


def _previous_month_returns(
    current_index: int,
    quant_rows: Sequence[QuantEquityRow],
    fx_by_date: dict[date, FXRateRow],
) -> tuple[list[float], list[float]]:
    previous_index = current_index - 1
    previous_month = (
        quant_rows[previous_index].date.year,
        quant_rows[previous_index].date.month,
    )
    quant_returns: list[float] = []
    fx_returns: list[float] = []

    cursor = previous_index
    while cursor > 0:
        current_row = quant_rows[cursor]
        prior_row = quant_rows[cursor - 1]
        if (prior_row.date.year, prior_row.date.month) != previous_month:
            break

        quant_returns.append(
            (current_row.total_asset - prior_row.total_asset) / prior_row.total_asset
        )
        current_fx_close = fx_by_date[current_row.date].close
        prior_fx_close = fx_by_date[prior_row.date].close
        fx_returns.append((current_fx_close - prior_fx_close) / prior_fx_close)
        cursor -= 1

    if not quant_returns:
        raise ValueError("previous calendar month must contain at least one adjacent return")
    return quant_returns, fx_returns


def _inverse_volatility_weights(
    quant_returns: Sequence[float],
    fx_returns: Sequence[float],
) -> tuple[float, float, float, float]:
    if len(quant_returns) != len(fx_returns):
        raise ValueError("quant and FX return windows must have the same length")
    if not quant_returns:
        raise ValueError("inverse-volatility allocation requires a non-empty return window")

    quant_std = _population_std_legacy_order(quant_returns)
    fx_std = _population_std_legacy_order(fx_returns)
    total_std = quant_std + fx_std
    if total_std == 0:
        raise ValueError(
            "inverse-volatility allocation is undefined when both volatilities are zero"
        )

    quant_weight = fx_std / total_std
    fx_weight = 1 - quant_weight
    return quant_weight, fx_weight, quant_std, fx_std


def _daily_return_population_std(
    rows: Sequence[USDQuantInverseVolatilityRowResult],
) -> float:
    if len(rows) < 2:
        raise ValueError("at least two portfolio states are required for daily-return volatility")

    daily_returns: list[float] = []
    for index in range(1, len(rows)):
        previous_asset = rows[index - 1].asset
        current_asset = rows[index].asset
        daily_returns.append((current_asset - previous_asset) / previous_asset)

    return _population_std_legacy_order(daily_returns)


def run_usd_quant_inverse_volatility(
    fx_rows: Sequence[FXRateRow],
    quant_rows: Sequence[QuantEquityRow],
    config: USDQuantInverseVolatilityConfig | None = None,
) -> USDQuantInverseVolatilityResult:
    """Run the frozen source-compatible dynamic inverse-volatility semantics."""

    if config is None:
        config = USDQuantInverseVolatilityConfig()

    _validate_config(config)
    _validate_fx_rows(fx_rows)
    _validate_quant_rows(quant_rows, config)

    fx_by_date = {row.date: row for row in fx_rows}
    missing_fx_dates = [row.date for row in quant_rows if row.date not in fx_by_date]
    if missing_fx_dates:
        raise ValueError(f"missing FX row for quant date {missing_fx_dates[0].isoformat()}")

    quant_weight = 0.5
    fx_weight = 1 - quant_weight
    sma_end_of_month = quant_weight * config.initial_asset_krw
    residual_krw = fx_weight * config.initial_asset_krw
    usd_holdings = 0
    sma: int | float = sma_end_of_month
    dma: int | float = residual_krw
    sma_beginning_of_month: int | float = sma
    quant_month_open_asset: float | None = None

    running_peak: int | float = 0
    worst_mdd = 0.0
    negative_residual_rows = 0
    rebalance_count = 0
    rows: list[USDQuantInverseVolatilityRowResult] = []

    for index, quant_row in enumerate(quant_rows):
        fx_row = fx_by_date[quant_row.date]
        event: USDQuantEvent = "HOLD"
        window_count: int | None = None
        quant_std: float | None = None
        fx_std: float | None = None
        usd_trade_qty = 0

        if quant_row.date == config.initial_date:
            event = "INIT"
            sma = quant_weight * config.initial_asset_krw
            dma = fx_weight * config.initial_asset_krw
            sma_beginning_of_month = sma
        elif quant_row.date == config.fx_initialization_date:
            event = "FX_INIT_BUY"
            sma = 2 * quant_row.total_asset * quant_weight
            buy_fx = (1 + config.fx_fee_rate) * fx_row.open
            usd_holdings = int(dma / buy_fx)
            usd_trade_qty = usd_holdings
            residual_krw = dma - buy_fx * usd_holdings
            dma = residual_krw + usd_holdings * fx_row.close
            quant_month_open_asset = quant_row.total_asset
        elif _is_new_month(quant_rows[index - 1].date, quant_row.date):
            quant_returns, fx_returns = _previous_month_returns(
                index,
                quant_rows,
                fx_by_date,
            )
            window_count = len(quant_returns)
            (
                quant_weight,
                fx_weight,
                quant_std,
                fx_std,
            ) = _inverse_volatility_weights(quant_returns, fx_returns)

            rebalance_count += 1
            pre_rebalance_sma = sma
            pre_rebalance_dma = dma

            legacy_quant_weight = 1 - fx_weight
            if fx_weight * sma >= legacy_quant_weight * dma:
                event = "REBAL_BUY_USD"
                trade_fx = (1 + config.fx_fee_rate) * fx_row.open
                buy_qty = int(
                    (fx_weight * sma - legacy_quant_weight * dma) / trade_fx
                )
                usd_trade_qty = buy_qty
                usd_holdings += buy_qty
                residual_krw = (
                    residual_krw
                    + (fx_weight * sma - legacy_quant_weight * dma)
                    - buy_qty * trade_fx
                )
            else:
                event = "REBAL_SELL_USD"
                raw_sell_qty = (
                    legacy_quant_weight * dma - fx_weight * sma
                ) / fx_row.open
                sell_qty = ceil(raw_sell_qty)
                usd_trade_qty = sell_qty
                usd_holdings -= sell_qty
                residual_krw = (
                    residual_krw
                    + fx_row.open * (sell_qty - int(raw_sell_qty))
                    - config.fx_fee_rate * fx_row.open * sell_qty
                )

            sma = int(
                (quant_row.total_asset / sma_end_of_month)
                * (pre_rebalance_sma + pre_rebalance_dma)
                * quant_weight
            )
            dma = int(residual_krw + usd_holdings * fx_row.close)
            quant_month_open_asset = quant_row.total_asset
            sma_beginning_of_month = sma
        else:
            if quant_month_open_asset is None:
                raise RuntimeError("quant month-open state was not initialized")
            sma = int(
                (quant_row.total_asset / quant_month_open_asset)
                * sma_beginning_of_month
            )
            dma = int(residual_krw + usd_holdings * fx_row.close)
            sma_end_of_month = quant_row.total_asset

        asset = sma + dma
        if asset >= running_peak:
            running_peak = asset
        drawdown = 100 * (asset - running_peak) / running_peak
        if drawdown <= worst_mdd:
            worst_mdd = round(drawdown, 2)
        if residual_krw < 0:
            negative_residual_rows += 1

        rows.append(
            USDQuantInverseVolatilityRowResult(
                date=quant_row.date,
                event=event,
                window_count=window_count,
                quant_weight=quant_weight,
                fx_weight=fx_weight,
                quant_std=quant_std,
                fx_std=fx_std,
                usd_trade_qty=usd_trade_qty,
                sma=sma,
                dma=dma,
                residual_krw=residual_krw,
                usd_holdings=usd_holdings,
                asset=asset,
                running_peak=running_peak,
                worst_mdd_percent=worst_mdd,
            )
        )

    equities = [float(row.asset) for row in rows]
    shared_mdd = running_peak_mdd(equities)

    return USDQuantInverseVolatilityResult(
        rows=tuple(rows),
        final_sma=sma,
        final_dma=dma,
        final_residual_krw=residual_krw,
        final_usd_holdings=usd_holdings,
        negative_residual_rows=negative_residual_rows,
        rebalance_count=rebalance_count,
        legacy_cagr=_legacy_cagr(float(rows[-1].asset), config),
        daily_return_population_std=_daily_return_population_std(rows),
        mdd=shared_mdd,
    )
