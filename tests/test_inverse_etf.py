from datetime import date, timedelta

import pytest

from stockexercise.inverse_etf import (
    InverseETFBar,
    legacy_buy_execution_price,
    legacy_buy_signal,
    legacy_counter_after_action,
    legacy_pma100_value,
    legacy_sell_execution_price,
    run_inverse_etf_backtest,
)


def _bars(count: int = 400) -> list[InverseETFBar]:
    start = date(2024, 1, 1)
    return [
        InverseETFBar(
            date=start + timedelta(days=i),
            inverse_open=4_000,
            inverse_close=4_000,
            kospi_open=100.0,
            kospi_close=100.0,
        )
        for i in range(count)
    ]


def test_legacy_execution_price_boundaries() -> None:
    assert legacy_buy_execution_price(4_999) == 5_004
    assert legacy_buy_execution_price(5_000) == 5_010
    assert legacy_sell_execution_price(4_999) == 4_994
    assert legacy_sell_execution_price(5_000) == 4_990


def test_legacy_pma100_is_not_a_conventional_average() -> None:
    bars = _bars(100)
    bars[99] = InverseETFBar(
        date=bars[99].date,
        inverse_open=4_000,
        inverse_close=4_000,
        kospi_open=200.0,
        kospi_close=100.0,
    )
    assert legacy_pma100_value(bars, 99) == 9_902.0


def test_buy_signal_depends_on_current_day_close() -> None:
    common = {
        "kospi_open": 99.0,
        "previous_kospi_close": 100.0,
        "pma_lag_2": 200.0,
        "pma_lag_3": 200.0,
    }
    assert legacy_buy_signal(kospi_close=400.0, **common) is True
    assert legacy_buy_signal(kospi_close=500.0, **common) is False


def test_legacy_counter_preserves_nonstandard_transitions() -> None:
    assert legacy_counter_after_action(5, "HOLD") == 6
    assert legacy_counter_after_action(5, "BUY", shares_bought=0) == 6
    assert legacy_counter_after_action(5, "BUY", shares_bought=10) == 5
    assert legacy_counter_after_action(5, "SELL") == 0


def test_requires_400_strictly_increasing_aligned_rows() -> None:
    with pytest.raises(ValueError, match="at least 400"):
        run_inverse_etf_backtest(_bars(399))

    duplicate = _bars()
    duplicate[200] = InverseETFBar(
        date=duplicate[199].date,
        inverse_open=4_000,
        inverse_close=4_000,
        kospi_open=100.0,
        kospi_close=100.0,
    )
    with pytest.raises(ValueError, match="strictly increasing"):
        run_inverse_etf_backtest(duplicate)
