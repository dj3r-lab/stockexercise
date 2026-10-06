from datetime import date

import pytest

from stockexercise.usd_quant_50_50 import FXRateRow, QuantEquityRow
from stockexercise.usd_quant_smallmt import (
    SmallMTSignalRow,
    USDQuantSmallMTConfig,
    run_usd_quant_smallmt,
)


def _fx(day: date, open_: float = 100.0, close: float = 100.0) -> FXRateRow:
    return FXRateRow(day, open_, close)


def _quant(day: date, total_asset: float) -> QuantEquityRow:
    return QuantEquityRow(day, total_asset)


def _signal(day: date, remaining: int) -> SmallMTSignalRow:
    return SmallMTSignalRow(day, remaining)


def test_missing_smallmt_date_is_rejected() -> None:
    fx_rows = [_fx(date(2007, 1, 2)), _fx(date(2007, 1, 3))]
    quant_rows = [
        _quant(date(2007, 1, 2), 25_000_000),
        _quant(date(2007, 1, 3), 25_000_000),
    ]
    signal_rows = [_signal(date(2007, 1, 2), 0)]

    with pytest.raises(ValueError, match="missing SmallMT row"):
        run_usd_quant_smallmt(fx_rows, quant_rows, signal_rows)


def test_negative_remaining_count_is_rejected() -> None:
    fx_rows = [_fx(date(2007, 1, 2)), _fx(date(2007, 1, 3))]
    quant_rows = [
        _quant(date(2007, 1, 2), 25_000_000),
        _quant(date(2007, 1, 3), 25_000_000),
    ]
    signal_rows = [
        _signal(date(2007, 1, 2), 0),
        _signal(date(2007, 1, 3), -1),
    ]

    with pytest.raises(ValueError, match="non-negative"):
        run_usd_quant_smallmt(fx_rows, quant_rows, signal_rows)


def test_invalid_initial_dates_are_rejected() -> None:
    fx_rows = [_fx(date(2007, 1, 2)), _fx(date(2007, 1, 3))]
    quant_rows = [
        _quant(date(2007, 1, 2), 25_000_000),
        _quant(date(2007, 1, 3), 25_000_000),
    ]
    signal_rows = [
        _signal(date(2007, 1, 2), 0),
        _signal(date(2007, 1, 3), 0),
    ]
    config = USDQuantSmallMTConfig(initial_date=date(2007, 1, 3))

    with pytest.raises(ValueError, match="initial_date"):
        run_usd_quant_smallmt(fx_rows, quant_rows, signal_rows, config)
