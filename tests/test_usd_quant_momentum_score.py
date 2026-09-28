from datetime import date

import pytest

from stockexercise.usd_quant_50_50 import FXRateRow, QuantEquityRow
from stockexercise.usd_quant_momentum_score import (
    USDQuantMomentumScoreConfig,
    USDQuantMomentumScoreRowResult,
    _daily_return_population_std,
    _momentum_allocation,
    run_usd_quant_momentum_score,
)


def _fx(day: date, open_: float = 100.0, close: float = 100.0) -> FXRateRow:
    return FXRateRow(day, open_, close)


def _quant(day: date, total_asset: float) -> QuantEquityRow:
    return QuantEquityRow(day, total_asset)


def _row(day: date, asset: int | float) -> USDQuantMomentumScoreRowResult:
    return USDQuantMomentumScoreRowResult(
        date=day,
        event="HOLD",
        monthly_return_count=None,
        positive_horizon_count=None,
        raw_momentum_score=None,
        quant_weight=0.5,
        fx_weight=0.5,
        usd_trade_qty=0,
        sma=asset,
        dma=0,
        residual_krw=0.0,
        usd_holdings=0,
        asset=asset,
        running_peak=asset,
        worst_mdd_percent=0.0,
    )


def test_all_negative_horizons_use_one_twelfth_floor() -> None:
    raw_score, positive_count, quant_weight = _momentum_allocation([0.9] * 12)

    assert raw_score == 0
    assert positive_count == 0
    assert quant_weight == 1 / 12


def test_all_positive_horizons_use_eleven_twelfths_cap() -> None:
    raw_score, positive_count, quant_weight = _momentum_allocation([1.1] * 12)

    assert raw_score == 1
    assert positive_count == 12
    assert quant_weight == 11 / 12


def test_momentum_horizons_are_accumulated_current_first() -> None:
    monthly_gross_returns = [2.0] + [1.0] * 10 + [0.5]

    raw_score, positive_count, quant_weight = _momentum_allocation(
        monthly_gross_returns
    )

    assert positive_count == 1
    assert raw_score == 1 / 12
    assert quant_weight == 1 / 12


def test_momentum_allocation_requires_twelve_months() -> None:
    with pytest.raises(ValueError, match="at least 12"):
        _momentum_allocation([1.0] * 11)


def test_daily_return_std_includes_initial_zero_return() -> None:
    rows = (
        _row(date(2007, 1, 2), 50_000_000),
        _row(date(2007, 1, 3), 60_000_000),
    )

    result = _daily_return_population_std(rows, 50_000_000)

    assert result == pytest.approx(0.1, rel=0, abs=1e-15)


def test_initialization_matches_frozen_first_states() -> None:
    fx_rows = [
        _fx(date(2007, 1, 2), 927.15, 925.65),
        _fx(date(2007, 1, 3), 925.15, 926.15),
        _fx(date(2007, 1, 4), 931.65, 931.35),
    ]
    quant_rows = [
        _quant(date(2007, 1, 2), 25_000_000.0),
        _quant(date(2007, 1, 3), 25_000_000.0),
        _quant(date(2007, 1, 4), 25_153_101.0),
    ]

    result = run_usd_quant_momentum_score(fx_rows, quant_rows)

    assert result.rows[0].event == "INIT"
    assert result.rows[0].asset == 50_000_000
    assert result.rows[1].event == "FX_INIT_BUY"
    assert result.rows[1].usd_trade_qty == 26_975
    assert result.rows[1].residual_krw == pytest.approx(405.8878125026822, abs=1e-8)
    assert result.rows[2].event == "HOLD"
    assert result.rows[2].sma == 25_153_101
    assert result.rows[2].dma == 25_123_572


def test_first_month_transition_is_still_fifty_fifty_warmup() -> None:
    fx_rows = [
        _fx(date(2007, 1, 2)),
        _fx(date(2007, 1, 3)),
        _fx(date(2007, 1, 4)),
        _fx(date(2007, 2, 1)),
    ]
    quant_rows = [
        _quant(date(2007, 1, 2), 25_000_000.0),
        _quant(date(2007, 1, 3), 25_000_000.0),
        _quant(date(2007, 1, 4), 30_000_000.0),
        _quant(date(2007, 2, 1), 30_000_000.0),
    ]

    result = run_usd_quant_momentum_score(fx_rows, quant_rows)
    row = result.rows[-1]

    assert row.monthly_return_count == 1
    assert row.positive_horizon_count is None
    assert row.raw_momentum_score is None
    assert row.quant_weight == 0.5
    assert row.fx_weight == 0.5
    assert result.dynamic_update_count == 0


def test_warmup_month_change_can_take_buy_branch() -> None:
    fx_rows = [
        _fx(date(2007, 1, 2)),
        _fx(date(2007, 1, 3)),
        _fx(date(2007, 1, 4)),
        _fx(date(2007, 2, 1)),
    ]
    quant_rows = [
        _quant(date(2007, 1, 2), 25_000_000.0),
        _quant(date(2007, 1, 3), 25_000_000.0),
        _quant(date(2007, 1, 4), 30_000_000.0),
        _quant(date(2007, 2, 1), 30_000_000.0),
    ]

    result = run_usd_quant_momentum_score(fx_rows, quant_rows)

    assert result.rows[-1].event == "REBAL_BUY_USD"
    assert result.rows[-1].usd_trade_qty > 0


def test_warmup_month_change_can_take_sell_branch_and_negative_residual() -> None:
    fx_rows = [
        _fx(date(2007, 1, 2), 100.0, 100.0),
        _fx(date(2007, 1, 3), 10.0, 10.0),
        _fx(date(2007, 1, 4), 10.0, 10.0),
        _fx(date(2007, 2, 1), 10.0, 10.0),
    ]
    quant_rows = [
        _quant(date(2007, 1, 2), 25_000_000.0),
        _quant(date(2007, 1, 3), 25_000_000.0),
        _quant(date(2007, 1, 4), 1_000_000.0),
        _quant(date(2007, 2, 1), 1_000_000.0),
    ]

    result = run_usd_quant_momentum_score(fx_rows, quant_rows)

    assert result.rows[-1].event == "REBAL_SELL_USD"
    assert result.rows[-1].residual_krw < 0
    assert result.negative_residual_rows >= 1


def test_december_to_january_is_a_month_transition() -> None:
    fx_rows = [
        _fx(date(2007, 12, 27), 100.0, 100.0),
        _fx(date(2007, 12, 28), 100.0, 100.0),
        _fx(date(2007, 12, 31), 100.0, 100.0),
        _fx(date(2008, 1, 2), 100.0, 100.0),
    ]
    quant_rows = [
        _quant(date(2007, 12, 27), 25_000_000.0),
        _quant(date(2007, 12, 28), 25_000_000.0),
        _quant(date(2007, 12, 31), 25_000_000.0),
        _quant(date(2008, 1, 2), 25_000_000.0),
    ]
    config = USDQuantMomentumScoreConfig(
        initial_date=date(2007, 12, 27),
        fx_initialization_date=date(2007, 12, 28),
    )

    result = run_usd_quant_momentum_score(fx_rows, quant_rows, config)

    assert result.rows[-1].event.startswith("REBAL_")
    assert result.rows[-1].monthly_return_count == 1
    assert result.rebalance_count == 1


def test_missing_fx_date_is_rejected() -> None:
    fx_rows = [_fx(date(2007, 1, 2)), _fx(date(2007, 1, 3))]
    quant_rows = [
        _quant(date(2007, 1, 2), 25_000_000.0),
        _quant(date(2007, 1, 3), 25_000_000.0),
        _quant(date(2007, 1, 4), 25_100_000.0),
    ]

    with pytest.raises(ValueError, match="missing FX row"):
        run_usd_quant_momentum_score(fx_rows, quant_rows)


def test_non_finite_input_is_rejected() -> None:
    fx_rows = [_fx(date(2007, 1, 2)), _fx(date(2007, 1, 3))]
    quant_rows = [
        _quant(date(2007, 1, 2), 25_000_000.0),
        _quant(date(2007, 1, 3), float("nan")),
    ]

    with pytest.raises(ValueError, match="positive finite"):
        run_usd_quant_momentum_score(fx_rows, quant_rows)


def test_invalid_initial_dates_are_rejected() -> None:
    fx_rows = [_fx(date(2007, 1, 2)), _fx(date(2007, 1, 3))]
    quant_rows = [
        _quant(date(2007, 1, 2), 25_000_000.0),
        _quant(date(2007, 1, 3), 25_000_000.0),
    ]
    config = USDQuantMomentumScoreConfig(initial_date=date(2007, 1, 3))

    with pytest.raises(ValueError, match="initial_date"):
        run_usd_quant_momentum_score(fx_rows, quant_rows, config)
