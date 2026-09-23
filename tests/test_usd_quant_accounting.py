import pytest

from stockexercise.usd_quant_accounting import (
    initialize_accounting_state,
    initialize_fx_purchase,
    mark_accounting_state,
    rebalance_accounting_state,
)


def _state_ready_for_first_rebalance():
    state = initialize_accounting_state(1_000, 0.5)
    qty = initialize_fx_purchase(
        state,
        quant_sma=500,
        quant_total_asset=100,
        fx_open=10,
        fx_close=10,
        fx_fee_rate=0,
    )
    assert qty == 50

    # Mirror the source path: at least one intra-month row updates the
    # quant-account month-end denominator before the next-month rebalance.
    mark_accounting_state(
        state,
        quant_total_asset=100,
        fx_close=10,
    )
    return state


def test_initialize_accounting_state_preserves_two_sleeve_split() -> None:
    state = initialize_accounting_state(50_000_000, 0.5)

    assert state.sma == 25_000_000
    assert state.dma == 25_000_000
    assert state.residual_krw == 25_000_000
    assert state.usd_holdings == 0
    assert state.sma_beginning_of_month == 25_000_000
    assert state.sma_end_of_month == 25_000_000
    assert state.quant_month_open_asset is None


def test_rebalance_buy_branch_uses_supplied_target_weight() -> None:
    state = _state_ready_for_first_rebalance()

    event, qty, fx_weight = rebalance_accounting_state(
        state,
        quant_total_asset=100,
        target_quant_weight=0.2,
        fx_open=10,
        fx_close=10,
        fx_fee_rate=0,
    )

    assert event == "REBAL_BUY_USD"
    assert qty == 30
    assert fx_weight == 0.8
    assert state.sma == 200
    assert state.dma == 800
    assert state.residual_krw == 0
    assert state.usd_holdings == 80


def test_rebalance_sell_branch_uses_supplied_target_weight() -> None:
    state = _state_ready_for_first_rebalance()

    event, qty, fx_weight = rebalance_accounting_state(
        state,
        quant_total_asset=100,
        target_quant_weight=0.8,
        fx_open=10,
        fx_close=10,
        fx_fee_rate=0,
    )

    assert event == "REBAL_SELL_USD"
    assert qty == 30
    assert fx_weight == pytest.approx(0.2)
    assert state.sma == 800
    assert state.dma == 200
    assert state.residual_krw == 0
    assert state.usd_holdings == 20


def test_mark_accounting_state_updates_quant_and_fx_sleeves() -> None:
    state = _state_ready_for_first_rebalance()
    rebalance_accounting_state(
        state,
        quant_total_asset=100,
        target_quant_weight=0.2,
        fx_open=10,
        fx_close=10,
        fx_fee_rate=0,
    )

    mark_accounting_state(
        state,
        quant_total_asset=110,
        fx_close=11,
    )

    assert state.sma == 220
    assert state.dma == 880
    assert state.sma_end_of_month == 110


def test_mark_accounting_state_requires_month_open_state() -> None:
    state = initialize_accounting_state(1_000, 0.5)

    with pytest.raises(RuntimeError, match="month-open"):
        mark_accounting_state(
            state,
            quant_total_asset=100,
            fx_close=10,
        )
