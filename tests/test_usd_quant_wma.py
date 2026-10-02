from datetime import date

import pytest

from stockexercise.usd_quant_50_50 import FXRateRow, QuantEquityRow
from stockexercise.usd_quant_wma import (
    USDQuantWMAConfig,
    _weighted_wma_from_flags,
    _wma_allocation,
    run_usd_quant_wma,
)


def _fx(day: date, open_: float = 100.0, close: float = 100.0) -> FXRateRow:
    return FXRateRow(day, open_, close)


def _quant(day: date, total_asset: float) -> QuantEquityRow:
    return QuantEquityRow(day, total_asset)


def test_literal_weighted_wma_preserves_source_binary64_order() -> None:
    flags = [1, 1, 1, 1, 1, 1, 0, 1, 1, 1, 0, 0]

    numerator, raw_wma = _weighted_wma_from_flags(flags)

    assert numerator == 48
    assert raw_wma == 0.6153846153846153
    assert raw_wma != numerator / 78


def test_wma_zero_boundary_maps_to_one_twelfth() -> None:
    raw_wma, positive_count, numerator, quant_weight = _wma_allocation([0.9] * 12)

    assert raw_wma == 0
    assert positive_count == 0
    assert numerator == 0
    assert quant_weight == 1 / 12


def test_wma_one_boundary_is_not_capped() -> None:
    raw_wma, positive_count, numerator, quant_weight = _wma_allocation([1.01] * 12)

    assert raw_wma == 1
    assert positive_count == 12
    assert numerator == 78
    assert quant_weight == 1


def test_warmup_month_change_keeps_half_weight() -> None:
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

    result = run_usd_quant_wma(fx_rows, quant_rows)
    row = result.rows[-1]

    assert row.monthly_return_count == 1
    assert row.positive_horizon_count is None
    assert row.weighted_horizon_numerator is None
    assert row.raw_wma is None
    assert row.quant_weight == 0.5
    assert row.fx_weight == 0.5
    assert result.dynamic_update_count == 0


def test_december_to_january_is_a_month_transition() -> None:
    fx_rows = [
        _fx(date(2007, 12, 27)),
        _fx(date(2007, 12, 28)),
        _fx(date(2007, 12, 31)),
        _fx(date(2008, 1, 2)),
    ]
    quant_rows = [
        _quant(date(2007, 12, 27), 25_000_000.0),
        _quant(date(2007, 12, 28), 25_000_000.0),
        _quant(date(2007, 12, 31), 25_000_000.0),
        _quant(date(2008, 1, 2), 25_000_000.0),
    ]
    config = USDQuantWMAConfig(
        initial_date=date(2007, 12, 27),
        fx_initialization_date=date(2007, 12, 28),
    )

    result = run_usd_quant_wma(fx_rows, quant_rows, config)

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
        run_usd_quant_wma(fx_rows, quant_rows)


def test_non_finite_input_is_rejected() -> None:
    fx_rows = [_fx(date(2007, 1, 2)), _fx(date(2007, 1, 3))]
    quant_rows = [
        _quant(date(2007, 1, 2), 25_000_000.0),
        _quant(date(2007, 1, 3), float("nan")),
    ]

    with pytest.raises(ValueError, match="positive finite"):
        run_usd_quant_wma(fx_rows, quant_rows)


def test_invalid_initial_dates_are_rejected() -> None:
    fx_rows = [_fx(date(2007, 1, 2)), _fx(date(2007, 1, 3))]
    quant_rows = [
        _quant(date(2007, 1, 2), 25_000_000.0),
        _quant(date(2007, 1, 3), 25_000_000.0),
    ]
    config = USDQuantWMAConfig(initial_date=date(2007, 1, 3))

    with pytest.raises(ValueError, match="initial_date"):
        run_usd_quant_wma(fx_rows, quant_rows, config)
