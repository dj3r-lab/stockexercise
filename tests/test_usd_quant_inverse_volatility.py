from datetime import date

import pytest

from stockexercise.usd_quant_50_50 import FXRateRow, QuantEquityRow
from stockexercise.usd_quant_inverse_volatility import (
    USDQuantInverseVolatilityConfig,
    _inverse_volatility_weights,
    _population_std_legacy_order,
    run_usd_quant_inverse_volatility,
)


def _fx(day: date, open_: float = 100.0, close: float = 100.0) -> FXRateRow:
    return FXRateRow(day, open_, close)


def _quant(day: date, total_asset: float) -> QuantEquityRow:
    return QuantEquityRow(day, total_asset)


def test_population_std_uses_population_denominator_and_input_order() -> None:
    values = [0.03, -0.02, 0.01]

    actual = _population_std_legacy_order(values)

    mean = (0.03 - 0.02 + 0.01) / 3
    expected = (((0.03 - mean) ** 2 + (-0.02 - mean) ** 2 + (0.01 - mean) ** 2) / 3) ** 0.5
    assert actual == expected


def test_inverse_volatility_weights_allow_one_zero_volatility_sleeve() -> None:
    quant_weight, fx_weight, quant_std, fx_std = _inverse_volatility_weights(
        [0.0, 0.0],
        [0.10, -0.10],
    )

    assert quant_std == 0.0
    assert fx_std > 0.0
    assert quant_weight == 1.0
    assert fx_weight == 0.0


def test_inverse_volatility_weights_reject_all_zero_volatility() -> None:
    with pytest.raises(ValueError, match="both volatilities are zero"):
        _inverse_volatility_weights([0.0, 0.0], [0.0, 0.0])


def test_first_dynamic_weight_uses_previous_month_adjacent_returns() -> None:
    fx_rows = [
        _fx(date(2007, 1, 2), 100.0, 100.0),
        _fx(date(2007, 1, 3), 100.0, 102.0),
        _fx(date(2007, 1, 4), 100.0, 99.0),
        _fx(date(2007, 2, 1), 100.0, 101.0),
    ]
    quant_rows = [
        _quant(date(2007, 1, 2), 25_000_000.0),
        _quant(date(2007, 1, 3), 26_000_000.0),
        _quant(date(2007, 1, 4), 24_000_000.0),
        _quant(date(2007, 2, 1), 25_000_000.0),
    ]

    result = run_usd_quant_inverse_volatility(fx_rows, quant_rows)
    row = result.rows[-1]

    quant_returns = [
        (24_000_000.0 - 26_000_000.0) / 26_000_000.0,
        (26_000_000.0 - 25_000_000.0) / 25_000_000.0,
    ]
    fx_returns = [
        (99.0 - 102.0) / 102.0,
        (102.0 - 100.0) / 100.0,
    ]
    quant_weight, fx_weight, quant_std, fx_std = _inverse_volatility_weights(
        quant_returns,
        fx_returns,
    )

    assert row.window_count == 2
    assert row.quant_weight == quant_weight
    assert row.fx_weight == fx_weight
    assert row.quant_std == quant_std
    assert row.fx_std == fx_std


def test_month_change_can_take_buy_branch() -> None:
    fx_rows = [
        _fx(date(2007, 1, 2), 100.0, 100.0),
        _fx(date(2007, 1, 3), 100.0, 101.0),
        _fx(date(2007, 1, 4), 100.0, 102.0),
        _fx(date(2007, 2, 1), 100.0, 103.0),
    ]
    quant_rows = [
        _quant(date(2007, 1, 2), 25_000_000.0),
        _quant(date(2007, 1, 3), 25_000_000.0),
        _quant(date(2007, 1, 4), 35_000_000.0),
        _quant(date(2007, 2, 1), 35_000_000.0),
    ]

    result = run_usd_quant_inverse_volatility(fx_rows, quant_rows)

    assert result.rows[-1].event == "REBAL_BUY_USD"
    assert result.rows[-1].usd_trade_qty > 0


def test_month_change_can_take_sell_branch() -> None:
    fx_rows = [
        _fx(date(2007, 1, 2), 100.0, 100.0),
        _fx(date(2007, 1, 3), 100.0, 105.0),
        _fx(date(2007, 1, 4), 100.0, 95.0),
        _fx(date(2007, 2, 1), 100.0, 100.0),
    ]
    quant_rows = [
        _quant(date(2007, 1, 2), 25_000_000.0),
        _quant(date(2007, 1, 3), 25_000_000.0),
        _quant(date(2007, 1, 4), 24_500_000.0),
        _quant(date(2007, 2, 1), 24_500_000.0),
    ]

    result = run_usd_quant_inverse_volatility(fx_rows, quant_rows)

    assert result.rows[-1].event == "REBAL_SELL_USD"
    assert result.rows[-1].usd_trade_qty > 0


def test_december_to_january_is_a_month_transition() -> None:
    fx_rows = [
        _fx(date(2007, 12, 27), 100.0, 100.0),
        _fx(date(2007, 12, 28), 100.0, 102.0),
        _fx(date(2007, 12, 31), 100.0, 99.0),
        _fx(date(2008, 1, 2), 100.0, 100.0),
    ]
    quant_rows = [
        _quant(date(2007, 12, 27), 25_000_000.0),
        _quant(date(2007, 12, 28), 26_000_000.0),
        _quant(date(2007, 12, 31), 24_000_000.0),
        _quant(date(2008, 1, 2), 25_000_000.0),
    ]
    config = USDQuantInverseVolatilityConfig(
        initial_date=date(2007, 12, 27),
        fx_initialization_date=date(2007, 12, 28),
    )

    result = run_usd_quant_inverse_volatility(fx_rows, quant_rows, config)

    assert result.rows[-1].event.startswith("REBAL_")
    assert result.rows[-1].window_count == 2


def test_missing_fx_date_is_rejected() -> None:
    fx_rows = [
        _fx(date(2007, 1, 2)),
        _fx(date(2007, 1, 3)),
    ]
    quant_rows = [
        _quant(date(2007, 1, 2), 25_000_000.0),
        _quant(date(2007, 1, 3), 25_000_000.0),
        _quant(date(2007, 1, 4), 25_100_000.0),
    ]

    with pytest.raises(ValueError, match="missing FX row"):
        run_usd_quant_inverse_volatility(fx_rows, quant_rows)


def test_non_finite_input_is_rejected() -> None:
    fx_rows = [_fx(date(2007, 1, 2)), _fx(date(2007, 1, 3))]
    quant_rows = [
        _quant(date(2007, 1, 2), 25_000_000.0),
        _quant(date(2007, 1, 3), float("nan")),
    ]

    with pytest.raises(ValueError, match="positive finite"):
        run_usd_quant_inverse_volatility(fx_rows, quant_rows)


def test_compatibility_path_can_preserve_negative_residual_krw() -> None:
    fx_rows = [
        _fx(date(2007, 1, 2), 100.0, 100.0),
        _fx(date(2007, 1, 3), 10.0, 10.0),
        _fx(date(2007, 1, 4), 10.0, 30.0),
        _fx(date(2007, 2, 1), 10.0, 10.0),
    ]
    quant_rows = [
        _quant(date(2007, 1, 2), 25_000_000.0),
        _quant(date(2007, 1, 3), 25_000_000.0),
        _quant(date(2007, 1, 4), 1_000_000.0),
        _quant(date(2007, 2, 1), 1_000_000.0),
    ]

    result = run_usd_quant_inverse_volatility(fx_rows, quant_rows)

    assert result.rows[-1].event == "REBAL_SELL_USD"
    assert result.rows[-1].residual_krw < 0
    assert result.negative_residual_rows >= 1


def test_invalid_initial_dates_are_rejected() -> None:
    fx_rows = [_fx(date(2007, 1, 2)), _fx(date(2007, 1, 3))]
    quant_rows = [
        _quant(date(2007, 1, 2), 25_000_000.0),
        _quant(date(2007, 1, 3), 25_000_000.0),
    ]
    config = USDQuantInverseVolatilityConfig(initial_date=date(2007, 1, 3))

    with pytest.raises(ValueError, match="initial_date"):
        run_usd_quant_inverse_volatility(fx_rows, quant_rows, config)
