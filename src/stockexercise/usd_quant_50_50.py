"""Legacy-compatible fixed 50:50 quant/USD monthly-rebalancing core."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from datetime import date
from math import ceil, isfinite
from typing import Literal

from stockexercise.metrics import running_peak_mdd

USDQuantEvent = Literal[
    "INIT",
    "FX_INIT_BUY",
    "REBAL_BUY_USD",
    "REBAL_SELL_USD",
    "HOLD",
]


@dataclass(frozen=True, slots=True)
class FXRateRow:
    """One normalized FX row."""

    date: date
    open: float
    close: float


@dataclass(frozen=True, slots=True)
class QuantEquityRow:
    """One normalized quant-account equity row."""

    date: date
    total_asset: float


@dataclass(frozen=True, slots=True)
class USDQuant5050Config:
    """Frozen compatibility assumptions for the fifth migration slice."""

    initial_asset_krw: int = 50_000_000
    fx_fee_rate: float = 0.00175
    initial_date: date = date(2007, 1, 2)
    fx_initialization_date: date = date(2007, 1, 3)
    legacy_cagr_years: float = 15.76


@dataclass(frozen=True, slots=True)
class USDQuant5050RowResult:
    date: date
    event: USDQuantEvent
    usd_trade_qty: int
    sma: int | float
    dma: int | float
    residual_krw: float
    usd_holdings: int
    asset: int | float
    running_peak: int | float
    worst_mdd_percent: float


@dataclass(frozen=True, slots=True)
class USDQuant5050Result:
    rows: tuple[USDQuant5050RowResult, ...]
    final_sma: int | float
    final_dma: int | float
    final_residual_krw: float
    final_usd_holdings: int
    negative_residual_rows: int
    rebalance_count: int
    legacy_cagr: float
    mdd: float

    @property
    def final_asset(self) -> int | float:
        return self.rows[-1].asset


def _validate_config(config: USDQuant5050Config) -> None:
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
    config: USDQuant5050Config,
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


def _legacy_cagr(final_asset: float, config: USDQuant5050Config) -> float:
    return (final_asset / config.initial_asset_krw) ** (1 / config.legacy_cagr_years) - 1


def run_usd_quant_50_50(
    fx_rows: Sequence[FXRateRow],
    quant_rows: Sequence[QuantEquityRow],
    config: USDQuant5050Config | None = None,
) -> USDQuant5050Result:
    """Run the frozen source-compatible fixed 50:50 quant/USD semantics."""

    if config is None:
        config = USDQuant5050Config()

    _validate_config(config)
    _validate_fx_rows(fx_rows)
    _validate_quant_rows(quant_rows, config)

    fx_by_date = {row.date: row for row in fx_rows}
    missing_fx_dates = [row.date for row in quant_rows if row.date not in fx_by_date]
    if missing_fx_dates:
        raise ValueError(f"missing FX row for quant date {missing_fx_dates[0].isoformat()}")

    initial_half = config.initial_asset_krw / 2
    sma_end_of_month = initial_half
    residual_krw = initial_half
    usd_holdings = 0
    sma: int | float = initial_half
    dma: int | float = residual_krw
    sma_beginning_of_month: int | float = sma
    quant_month_open_asset: float | None = None

    running_peak: int | float = 0
    worst_mdd = 0.0
    negative_residual_rows = 0
    rebalance_count = 0
    rows: list[USDQuant5050RowResult] = []

    for index, quant_row in enumerate(quant_rows):
        fx_row = fx_by_date[quant_row.date]
        event: USDQuantEvent = "HOLD"
        usd_trade_qty = 0

        if quant_row.date == config.initial_date:
            event = "INIT"
            sma = initial_half
            dma = initial_half
            sma_beginning_of_month = sma
        elif quant_row.date == config.fx_initialization_date:
            event = "FX_INIT_BUY"
            sma = quant_row.total_asset
            buy_fx = (1 + config.fx_fee_rate) * fx_row.open
            usd_holdings = int(dma / buy_fx)
            usd_trade_qty = usd_holdings
            residual_krw = dma - buy_fx * usd_holdings
            dma = residual_krw + usd_holdings * fx_row.close
            quant_month_open_asset = quant_row.total_asset
        elif _is_new_month(quant_rows[index - 1].date, quant_row.date):
            rebalance_count += 1
            pre_rebalance_sma = sma
            pre_rebalance_dma = dma

            if pre_rebalance_sma >= pre_rebalance_dma:
                event = "REBAL_BUY_USD"
                buy_fx = (1 + config.fx_fee_rate) * fx_row.open
                buy_qty = int((pre_rebalance_sma - pre_rebalance_dma) / (2 * buy_fx))
                usd_trade_qty = buy_qty
                usd_holdings += buy_qty
                residual_krw = (
                    residual_krw
                    + (pre_rebalance_sma - pre_rebalance_dma) / 2
                    - buy_qty * buy_fx
                )
            else:
                event = "REBAL_SELL_USD"
                raw_sell_qty = (pre_rebalance_dma - pre_rebalance_sma) / (2 * fx_row.open)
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
                / 2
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
            USDQuant5050RowResult(
                date=quant_row.date,
                event=event,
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

    return USDQuant5050Result(
        rows=tuple(rows),
        final_sma=sma,
        final_dma=dma,
        final_residual_krw=residual_krw,
        final_usd_holdings=usd_holdings,
        negative_residual_rows=negative_residual_rows,
        rebalance_count=rebalance_count,
        legacy_cagr=_legacy_cagr(float(rows[-1].asset), config),
        mdd=shared_mdd,
    )
