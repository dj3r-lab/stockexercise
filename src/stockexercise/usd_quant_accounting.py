"""Shared legacy-compatible accounting transition for the quant/USD strategy family."""

from __future__ import annotations

from dataclasses import dataclass
from math import ceil
from typing import Literal

USDQuantEvent = Literal[
    "INIT",
    "FX_INIT_BUY",
    "REBAL_BUY_USD",
    "REBAL_SELL_USD",
    "HOLD",
]


@dataclass(slots=True)
class USDQuantAccountingState:
    """Mutable accounting state shared by the compatible quant/USD slices."""

    sma: int | float
    dma: int | float
    residual_krw: float
    usd_holdings: int
    sma_beginning_of_month: int | float
    sma_end_of_month: int | float
    quant_month_open_asset: float | None


def initialize_accounting_state(
    initial_asset_krw: int,
    quant_weight: float,
) -> USDQuantAccountingState:
    """Create the legacy two-sleeve state before the first source row."""

    fx_weight = 1 - quant_weight
    sma = quant_weight * initial_asset_krw
    residual_krw = fx_weight * initial_asset_krw
    return USDQuantAccountingState(
        sma=sma,
        dma=residual_krw,
        residual_krw=residual_krw,
        usd_holdings=0,
        sma_beginning_of_month=sma,
        sma_end_of_month=sma,
        quant_month_open_asset=None,
    )


def initialize_fx_purchase(
    state: USDQuantAccountingState,
    *,
    quant_sma: int | float,
    quant_total_asset: float,
    fx_open: float,
    fx_close: float,
    fx_fee_rate: float,
) -> int:
    """Apply the frozen second-row USD purchase and mark-to-close accounting."""

    state.sma = quant_sma
    buy_fx = (1 + fx_fee_rate) * fx_open
    state.usd_holdings = int(state.dma / buy_fx)
    state.residual_krw = state.dma - buy_fx * state.usd_holdings
    state.dma = state.residual_krw + state.usd_holdings * fx_close
    state.quant_month_open_asset = quant_total_asset
    return state.usd_holdings


def rebalance_accounting_state(
    state: USDQuantAccountingState,
    *,
    quant_total_asset: float,
    target_quant_weight: float,
    fx_open: float,
    fx_close: float,
    fx_fee_rate: float,
) -> tuple[USDQuantEvent, int, float]:
    """Apply one frozen monthly rebalance using an externally supplied policy weight."""

    fx_weight = 1 - target_quant_weight
    pre_rebalance_sma = state.sma
    pre_rebalance_dma = state.dma

    # Preserve the source's second subtraction instead of substituting target_quant_weight.
    legacy_quant_weight = 1 - fx_weight
    if fx_weight * state.sma >= legacy_quant_weight * state.dma:
        event: USDQuantEvent = "REBAL_BUY_USD"
        trade_fx = (1 + fx_fee_rate) * fx_open
        buy_qty = int(
            (fx_weight * state.sma - legacy_quant_weight * state.dma) / trade_fx
        )
        trade_qty = buy_qty
        state.usd_holdings += buy_qty
        state.residual_krw = (
            state.residual_krw
            + (fx_weight * state.sma - legacy_quant_weight * state.dma)
            - buy_qty * trade_fx
        )
    else:
        event = "REBAL_SELL_USD"
        raw_sell_qty = (
            legacy_quant_weight * state.dma - fx_weight * state.sma
        ) / fx_open
        sell_qty = ceil(raw_sell_qty)
        trade_qty = sell_qty
        state.usd_holdings -= sell_qty
        state.residual_krw = (
            state.residual_krw
            + fx_open * (sell_qty - int(raw_sell_qty))
            - fx_fee_rate * fx_open * sell_qty
        )

    state.sma = int(
        (quant_total_asset / state.sma_end_of_month)
        * (pre_rebalance_sma + pre_rebalance_dma)
        * target_quant_weight
    )
    state.dma = int(state.residual_krw + state.usd_holdings * fx_close)
    state.quant_month_open_asset = quant_total_asset
    state.sma_beginning_of_month = state.sma
    return event, trade_qty, fx_weight


def mark_accounting_state(
    state: USDQuantAccountingState,
    *,
    quant_total_asset: float,
    fx_close: float,
) -> None:
    """Mark an intra-month row using the frozen quant-rescaling and FX-close rules."""

    if state.quant_month_open_asset is None:
        raise RuntimeError("quant month-open state was not initialized")

    state.sma = int(
        (quant_total_asset / state.quant_month_open_asset)
        * state.sma_beginning_of_month
    )
    state.dma = int(state.residual_krw + state.usd_holdings * fx_close)
    state.sma_end_of_month = quant_total_asset
