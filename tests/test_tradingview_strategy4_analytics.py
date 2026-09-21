from datetime import date

import pytest

from stockexercise.metrics import calendar_cagr
from stockexercise.tradingview_strategy4_analytics import (
    TradingViewStrategy4State,
    run_tradingview_strategy4_analytics,
)


def _state(
    day: date,
    event: str,
    cash: float,
    btc: float,
    btc_price: float,
) -> TradingViewStrategy4State:
    return TradingViewStrategy4State(day, event, cash, btc, btc_price)


def test_row_analytics_and_corrected_cagr() -> None:
    states = [
        _state(date(2024, 1, 1), "NONE", 1_000.0, 0.0, 100.0),
        _state(date(2024, 1, 2), "LONG", 0.0, 10.0, 90.0),
        _state(date(2024, 1, 3), "NONE", 0.0, 10.0, 110.0),
    ]

    result = run_tradingview_strategy4_analytics(states)

    assert [row.asset for row in result.rows] == [1_000.0, 900.0, 1_100.0]
    assert [row.running_peak for row in result.rows] == [1_000.0, 1_000.0, 1_100.0]
    assert [row.drawdown_percent for row in result.rows] == [0.0, -10.0, 0.0]
    assert [row.running_mdd_percent for row in result.rows] == [0.0, -10.0, -10.0]
    assert result.cagr == pytest.approx(
        calendar_cagr(1_000.0, 1_100.0, date(2024, 1, 1), date(2024, 1, 3)),
        abs=1e-12,
    )


def test_result_preserves_account_state_fields() -> None:
    states = [
        _state(date(2024, 1, 1), "LONG", 3.15, 1.0, 996.35),
        _state(date(2024, 1, 2), "NONE", 3.15, 1.0, 1_015.5),
    ]

    result = run_tradingview_strategy4_analytics(states)

    for source, row in zip(states, result.rows, strict=True):
        assert row.date == source.date
        assert row.event == source.event
        assert row.cash == source.cash
        assert row.btc == source.btc
        assert row.btc_price == source.btc_price


def test_invalid_state_contract_is_rejected() -> None:
    valid = _state(date(2024, 1, 1), "NONE", 1_000.0, 0.0, 100.0)

    with pytest.raises(ValueError, match="at least two"):
        run_tradingview_strategy4_analytics([valid])

    with pytest.raises(ValueError, match="event"):
        run_tradingview_strategy4_analytics(
            [valid, _state(date(2024, 1, 2), "氛", 1_000.0, 0.0, 100.0)]
        )

    with pytest.raises(ValueError, match="finite"):
        run_tradingview_strategy4_analytics(
            [valid, _state(date(2024, 1, 2), "NONE", float("nan"), 0.0, 100.0)]
        )

    with pytest.raises(ValueError, match="non-negative"):
        run_tradingview_strategy4_analytics(
            [valid, _state(date(2024, 1, 2), "NONE", 1_000.0, -0.05, 100.0)]
        )

    with pytest.raises(ValueError, match="positive"):
        run_tradingview_strategy4_analytics(
            [valid, _state(date(2024, 1, 2), "NONE", 1_000.0, 0.0, 0.0)]
        )

    with pytest.raises(ValueError, match="strictly increasing"):
        run_tradingview_strategy4_analytics(
            [valid, _state(date(2024, 1, 1), "NONE", 1_000.0, 0.0, 100.0)]
        )

    with pytest.raises(ValueError, match="positive finite Asset"):
        run_tradingview_strategy4_analytics(
            [valid, _state(date(2024, 1, 2), "NONE", -1.0, 0.0, 100.0)]
        )
