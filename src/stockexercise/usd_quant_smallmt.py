"""Corrected SmallMT dollar-market-timing strategy."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from datetime import date
from math import ceil, isfinite, sqrt
from typing import Literal

from stockexercise.metrics import running_peak_mdd
from stockexercise.usd_quant_50_50 import FXRateRow, QuantEquityRow

USDQuantSmallMTEvent = Literal[
    "INIT",
    "FX_INIT_BUY",
    "HOLD",
    "REBAL_BUY_USD",
    "REBAL_SELL_USD",
    "REBAL_SELL_USD_LONG_ONLY",
    "SMALLMT_BUY",
    "STOP_LIQUIDATE",
]


@dataclass(frozen=True, slots=True)
class SmallMTSignalRow:
    """One normalized SmallMT signal row."""

    date: date
    remaining_count: int


@dataclass(frozen=True, slots=True)
class USDQuantSmallMTConfig:
    """Approved corrected assumptions for the fifteenth migration slice."""

    initial_asset_krw: int = 50_000_000
    fx_fee_rate: float = 0.00175
    initial_date: date = date(2007, 1, 2)
    fx_initialization_date: date = date(2007, 1, 3)
    entry_stop_loss: float = 0.03
    running_dma_drawdown_stop: float = 0.035
    legacy_cagr_years: float = 15.76


@dataclass(frozen=True, slots=True)
class USDQuantSmallMTRowResult:
    date: date
    event: USDQuantSmallMTEvent
    smallmt_remaining_count: int
    smallmt_entry: bool
    entry_stop: bool
    running_dma_stop: bool
    long_only_fallback: bool
    usd_trade_qty: int
    sma: int | float
    dma: int | float
    residual_krw: float
    usd_holdings: int
    asset: int | float
    running_peak: int | float
    worst_mdd_percent: float


@dataclass(frozen=True, slots=True)
class USDQuantSmallMTResult:
    rows: tuple[USDQuantSmallMTRowResult, ...]
    final_sma: int | float
    final_dma: int | float
    final_residual_krw: float
    final_usd_holdings: int
    rebalance_count: int
    smallmt_entry_count: int
    stop_liquidation_count: int
    long_only_fallback_count: int
    negative_usd_holding_rows: int
    legacy_cagr: float
    daily_return_population_std: float
    mdd: float

    @property
    def final_asset(self) -> int | float:
        return self.rows[-1].asset


def _validate_config(config: USDQuantSmallMTConfig) -> None:
    if (
        isinstance(config.initial_asset_krw, bool)
        or not isinstance(config.initial_asset_krw, int)
        or config.initial_asset_krw <= 0
    ):
        raise ValueError("initial_asset_krw must be a positive integer")
    for name, value in (
        ("fx_fee_rate", config.fx_fee_rate),
        ("entry_stop_loss", config.entry_stop_loss),
        ("running_dma_drawdown_stop", config.running_dma_drawdown_stop),
    ):
        if not isfinite(value) or value < 0:
            raise ValueError(f"{name} must be a non-negative finite number")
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
    config: USDQuantSmallMTConfig,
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


def _validate_signal_rows(rows: Sequence[SmallMTSignalRow]) -> None:
    if not rows:
        raise ValueError("at least one SmallMT row is required")
    previous_date: date | None = None
    for row in rows:
        if previous_date is not None and row.date <= previous_date:
            raise ValueError("SmallMT dates must be strictly increasing and unique")
        previous_date = row.date
        if isinstance(row.remaining_count, bool) or not isinstance(row.remaining_count, int):
            raise ValueError("SmallMT remaining_count must be an integer")
        if row.remaining_count < 0:
            raise ValueError("SmallMT remaining_count must be non-negative")


def _is_new_month(previous: date, current: date) -> bool:
    return (previous.year, previous.month) != (current.year, current.month)


def _population_std(values: Sequence[float]) -> float:
    if not values:
        raise ValueError("population standard deviation requires at least one value")
    mean = sum(values) / len(values)
    return sqrt(sum((value - mean) ** 2 for value in values) / len(values))


def run_usd_quant_smallmt(
    fx_rows: Sequence[FXRateRow],
    quant_rows: Sequence[QuantEquityRow],
    signal_rows: Sequence[SmallMTSignalRow],
    config: USDQuantSmallMTConfig | None = None,
) -> USDQuantSmallMTResult:
    """Run the approved corrected SmallMT quant/USD strategy."""

    if config is None:
        config = USDQuantSmallMTConfig()

    _validate_config(config)
    _validate_fx_rows(fx_rows)
    _validate_quant_rows(quant_rows, config)
    _validate_signal_rows(signal_rows)

    fx_by_date = {row.date: row for row in fx_rows}
    signal_by_date = {row.date: row for row in signal_rows}
    for quant_row in quant_rows:
        if quant_row.date not in fx_by_date:
            raise ValueError(f"missing FX row for quant date {quant_row.date.isoformat()}")
        if quant_row.date not in signal_by_date:
            raise ValueError(
                f"missing SmallMT row for quant date {quant_row.date.isoformat()}"
            )

    quant_weight = 0.5
    fx_weight = 1 - quant_weight
    sma: int | float = quant_weight * config.initial_asset_krw
    dma: int | float = fx_weight * config.initial_asset_krw
    residual_krw = float(dma)
    usd_holdings = 0
    sma_beginning_of_month: int | float = sma
    sma_end_of_month: int | float = sma
    quant_month_open_asset: float | None = None
    entry_dma: int | float | None = None

    running_dma_peak: int | float = 0
    running_peak: int | float = 0
    worst_mdd = 0.0
    rebalance_count = 0
    smallmt_entry_count = 0
    stop_liquidation_count = 0
    long_only_fallback_count = 0
    negative_usd_holding_rows = 0
    daily_returns: list[float] = []
    previous_asset: int | float = config.initial_asset_krw
    rows: list[USDQuantSmallMTRowResult] = []

    for index, quant_row in enumerate(quant_rows):
        fx_row = fx_by_date[quant_row.date]
        signal_row = signal_by_date[quant_row.date]

        event: USDQuantSmallMTEvent = "HOLD"
        smallmt_entry = False
        entry_stop = False
        running_dma_stop = False
        long_only_fallback = False
        usd_trade_qty = 0

        if quant_row.date == config.initial_date:
            event = "INIT"
        elif quant_row.date == config.fx_initialization_date:
            event = "FX_INIT_BUY"
            sma = 2 * quant_row.total_asset * quant_weight
            buy_fx = (1 + config.fx_fee_rate) * fx_row.open
            usd_holdings = int(dma / buy_fx)
            usd_trade_qty = usd_holdings
            residual_krw = dma - buy_fx * usd_holdings
            dma = residual_krw + usd_holdings * fx_row.close
            entry_dma = dma
            quant_month_open_asset = quant_row.total_asset
        elif _is_new_month(quant_rows[index - 1].date, quant_row.date):
            rebalance_count += 1
            pre_rebalance_sma = sma
            pre_rebalance_dma = dma
            transfer = fx_weight * sma - quant_weight * dma

            if transfer >= 0:
                event = "REBAL_BUY_USD"
                trade_fx = (1 + config.fx_fee_rate) * fx_row.open
                buy_qty = int(transfer / trade_fx)
                usd_trade_qty = buy_qty
                usd_holdings += buy_qty
                residual_krw += transfer - buy_qty * trade_fx
                quant_base = pre_rebalance_sma - transfer
                sma = int(
                    (quant_row.total_asset / sma_end_of_month) * quant_base
                )
            else:
                required_transfer = -transfer
                raw_sell_qty = required_transfer / fx_row.open
                legacy_sell_qty = ceil(raw_sell_qty)

                if legacy_sell_qty <= usd_holdings:
                    event = "REBAL_SELL_USD"
                    usd_trade_qty = legacy_sell_qty
                    usd_holdings -= legacy_sell_qty
                    residual_krw = (
                        residual_krw
                        + fx_row.open * (legacy_sell_qty - int(raw_sell_qty))
                        - config.fx_fee_rate * fx_row.open * legacy_sell_qty
                    )
                    sma = int(
                        (quant_row.total_asset / sma_end_of_month)
                        * (pre_rebalance_sma + pre_rebalance_dma)
                        * quant_weight
                    )
                else:
                    event = "REBAL_SELL_USD_LONG_ONLY"
                    long_only_fallback = True
                    long_only_fallback_count += 1

                    cash_transfer = min(max(residual_krw, 0.0), required_transfer)
                    residual_krw -= cash_transfer
                    remaining_transfer = required_transfer - cash_transfer

                    sale_transfer = 0.0
                    sell_qty = 0
                    if remaining_transfer > 1e-12 and usd_holdings > 0:
                        net_per_usd = fx_row.open * (1 - config.fx_fee_rate)
                        sell_qty = min(
                            usd_holdings,
                            ceil(remaining_transfer / net_per_usd),
                        )
                        net_proceeds = sell_qty * net_per_usd
                        sale_transfer = min(remaining_transfer, net_proceeds)
                        residual_krw += net_proceeds - sale_transfer
                        usd_holdings -= sell_qty

                    usd_trade_qty = sell_qty
                    actual_transfer = cash_transfer + sale_transfer
                    sma = int(
                        (quant_row.total_asset / sma_end_of_month)
                        * (pre_rebalance_sma + actual_transfer)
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
            held_at_row_start = usd_holdings != 0

            if signal_row.remaining_count == 0 and usd_holdings == 0:
                event = "SMALLMT_BUY"
                smallmt_entry = True
                smallmt_entry_count += 1
                buy_fx = (1 + config.fx_fee_rate) * fx_row.open
                usd_holdings = int(residual_krw / buy_fx)
                usd_trade_qty = usd_holdings
                residual_krw -= usd_holdings * buy_fx
                entry_dma = int(usd_holdings * fx_row.close)

            if held_at_row_start:
                if entry_dma is None:
                    raise RuntimeError("entry DMA was not initialized")
                entry_stop = (
                    (dma - entry_dma) / entry_dma <= -config.entry_stop_loss
                )
                running_dma_stop = (
                    (dma - running_dma_peak) / running_dma_peak
                    <= -config.running_dma_drawdown_stop
                )
                if entry_stop or running_dma_stop:
                    event = "STOP_LIQUIDATE"
                    stop_liquidation_count += 1
                    usd_trade_qty = usd_holdings
                    residual_krw += int(
                        usd_holdings * fx_row.open * (1 - config.fx_fee_rate)
                    )
                    usd_holdings = 0

            dma = int(residual_krw + usd_holdings * fx_row.close)
            sma_end_of_month = quant_row.total_asset

        if usd_holdings < 0:
            negative_usd_holding_rows += 1
            raise RuntimeError("corrected SmallMT path produced negative USD holdings")

        if dma >= running_dma_peak:
            running_dma_peak = dma

        asset = sma + dma
        if asset >= running_peak:
            running_peak = asset
        drawdown = 100 * (asset - running_peak) / running_peak
        if drawdown <= worst_mdd:
            worst_mdd = round(drawdown, 2)

        daily_returns.append((asset - previous_asset) / previous_asset)
        previous_asset = asset

        rows.append(
            USDQuantSmallMTRowResult(
                date=quant_row.date,
                event=event,
                smallmt_remaining_count=signal_row.remaining_count,
                smallmt_entry=smallmt_entry,
                entry_stop=entry_stop,
                running_dma_stop=running_dma_stop,
                long_only_fallback=long_only_fallback,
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
    mdd = running_peak_mdd(equities)
    legacy_cagr = (
        float(rows[-1].asset) / config.initial_asset_krw
    ) ** (1 / config.legacy_cagr_years) - 1

    return USDQuantSmallMTResult(
        rows=tuple(rows),
        final_sma=sma,
        final_dma=dma,
        final_residual_krw=residual_krw,
        final_usd_holdings=usd_holdings,
        rebalance_count=rebalance_count,
        smallmt_entry_count=smallmt_entry_count,
        stop_liquidation_count=stop_liquidation_count,
        long_only_fallback_count=long_only_fallback_count,
        negative_usd_holding_rows=negative_usd_holding_rows,
        legacy_cagr=legacy_cagr,
        daily_return_population_std=_population_std(daily_returns),
        mdd=mdd,
    )
