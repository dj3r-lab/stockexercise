from datetime import date

import pytest

from stockexercise.usd_quant_50_50 import (
    FXRateRow,
    QuantEquityRow,
    USDQuant5050Config,
    run_usd_quant_50_50,
)


def _fx(day: date, open_: float = 100.0, close: float = 100.0) -> FXRateRow:
    return FXRateRow(day, open_, close)


def _quant(day: date, total_asset: float) -> QuantEquityRow:
    return QuantEquityRow(day, total_asset)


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

    result = run_usd_quant_50_50(fx_rows, quant_rows)

    assert result.rows[0].event == "INIT"
    assert result.rows[0].asset == 50_000_000
    assert result.rows[1].event == "FX_INIT_BUY"
    assert result.rows[1].usd_trade_qty == 26_975
    assert result.rows[1].residual_krw == pytest.approx(405.8878125026822, abs=1e-8)
    assert result.rows[1].dma == pytest.approx(24_983_302.137812503, abs=1e-8)
    assert result.rows[2].event == "HOLD"
    assert result.rows[2].sma == 25_153_101
    assert result.rows[2].dma == 25_123_572


def test_calendar_month_change_can_take_sell_branch() -> None:
    fx_rows = [
        _fx(date(2007, 1, 2)),
        _fx(date(2007, 1, 3)),
        _fx(date(2007, 1, 4)),
        _fx(date(2007, 2, 1)),
    ]
    quant_rows = [
        _quant(date(2007, 1, 2), 25_000_000.0),
        _quant(date(2007, 1, 3), 25_000_000.0),
        _quant(date(2007, 1, 4), 20_000_000.0),
        _quant(date(2007, 2, 1), 20_000_000.0),
    ]

    result = run_usd_quant_50_50(fx_rows, quant_rows)

    assert result.rows[-1].event == "REBAL_SELL_USD"
    assert result.rows[-1].usd_trade_qty > 0
    assert result.rebalance_count == 1


def test_calendar_month_change_can_take_buy_branch() -> None:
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

    result = run_usd_quant_50_50(fx_rows, quant_rows)

    assert result.rows[-1].event == "REBAL_BUY_USD"
    assert result.rows[-1].usd_trade_qty > 0
    assert result.rebalance_count == 1


def test_december_to_january_uses_calendar_transition() -> None:
    fx_rows = [
        _fx(date(2007, 1, 2)),
        _fx(date(2007, 1, 3)),
        _fx(date(2007, 12, 31)),
        _fx(date(2008, 1, 2)),
    ]
    quant_rows = [
        _quant(date(2007, 1, 2), 25_000_000.0),
        _quant(date(2007, 1, 3), 25_000_000.0),
        _quant(date(2007, 12, 31), 25_000_000.0),
        _quant(date(2008, 1, 2), 25_000_000.0),
    ]

    result = run_usd_quant_50_50(fx_rows, quant_rows)

    assert result.rows[2].event.startswith("REBAL_")
    assert result.rows[3].event.startswith("REBAL_")
    assert result.rebalance_count == 2


def test_missing_fx_date_is_rejected() -> None:
    fx_rows = [
        _fx(date(2007, 1, 2)),
        _fx(date(2007, 1, 3)),
    ]
    quant_rows = [
        _quant(date(2007, 1, 2), 25_000_000.0),
        _quant(date(2007, 1, 3), 25_000_000.0),
        _quant(date(2007, 1, 4), 25_000_000.0),
    ]

    with pytest.raises(ValueError, match="missing FX row"):
        run_usd_quant_50_50(fx_rows, quant_rows)


def test_invalid_initial_dates_are_rejected() -> None:
    fx_rows = [_fx(date(2007, 1, 2)), _fx(date(2007, 1, 3))]
    quant_rows = [
        _quant(date(2007, 1, 2), 25_000_000.0),
        _quant(date(2007, 1, 3), 25_000_000.0),
    ]
    config = USDQuant5050Config(initial_date=date(2007, 1, 3))

    with pytest.raises(ValueError, match="initial_date"):
        run_usd_quant_50_50(fx_rows, quant_rows, config)


def test_compatibility_path_allows_negative_residual_krw() -> None:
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

    result = run_usd_quant_50_50(fx_rows, quant_rows)

    assert result.rows[-1].event == "REBAL_SELL_USD"
    assert result.rows[-1].residual_krw == pytest.approx(-20_945.357499994934, abs=1e-8)
    assert result.negative_residual_rows == 1


def test_non_finite_quant_asset_is_rejected() -> None:
    fx_rows = [_fx(date(2007, 1, 2)), _fx(date(2007, 1, 3))]
    quant_rows = [
        _quant(date(2007, 1, 2), 25_000_000.0),
        _quant(date(2007, 1, 3), float("nan")),
    ]

    with pytest.raises(ValueError, match="positive finite"):
        run_usd_quant_50_50(fx_rows, quant_rows)
