from datetime import date

import pytest

from stockexercise.etf_volatility_breakout import (
    ETFVolatilityBreakoutBar,
    ETFVolatilityBreakoutConfig,
    legacy_etf_fee_adjusted_entry_price,
    legacy_etf_price_step,
    legacy_etf_target_price,
    run_etf_volatility_breakout,
)


def _bar(day: date, open_: int, high: int, low: int, close: int) -> ETFVolatilityBreakoutBar:
    return ETFVolatilityBreakoutBar(day, open_, high, low, close)


def test_etf_price_grid_and_first_frozen_entry() -> None:
    assert legacy_etf_price_step(1_999) == (5, 0)
    assert legacy_etf_price_step(2_000) == (5, 2_000)
    assert legacy_etf_price_step(500_000) == (5, 500_000)

    goal = legacy_etf_target_price(8_414, 8_413, 8_321, 0.2)
    entry_target = legacy_etf_target_price(8_414, 8_413, 8_321, 0.2, 3)
    assert goal == 8_430
    assert entry_target == 8_445
    assert legacy_etf_fee_adjusted_entry_price(entry_target, 0.000042087) == 8_445
    assert legacy_etf_fee_adjusted_entry_price(500_015, 0.000042087) == 500_036


def test_strict_trigger_whole_share_sizing_and_exit_reentry() -> None:
    bars = [
        _bar(date(2006, 6, 30), 8_395, 8_395, 8_239, 8_338),
        _bar(date(2006, 7, 3), 8_413, 8_413, 8_321, 8_394),
        _bar(date(2006, 7, 4), 8_414, 8_472, 8_341, 8_366),
        _bar(date(2006, 7, 5), 8_244, 8_432, 8_244, 8_384),
    ]
    result = run_etf_volatility_breakout(bars)

    first = result.rows[2]
    assert first.event == "ENTRY"
    assert first.goal == 8_430
    assert first.entry_price_basis == 8_445
    assert first.trade_qty == 29
    assert first.cash == 5_095
    assert first.holdings == 29
    assert first.asset == 247_709

    second = result.rows[3]
    assert second.event == "EXIT_REENTRY"
    assert second.exit_price_basis == 8_244
    assert second.goal == 8_270
    assert second.entry_price_basis == 8_285
    assert second.trade_qty == 29
    assert second.cash == 3_895
    assert second.holdings == 29
    assert second.asset == 247_031
    assert result.entry_count == 2
    assert result.exit_count == 1
    assert result.exit_reentry_count == 1

    equal_high = [
        _bar(date(2024, 1, 1), 100, 100, 100, 100),
        _bar(date(2024, 1, 2), 100, 100, 100, 100),
        _bar(date(2024, 1, 3), 100, 100, 95, 100),
    ]
    equal = run_etf_volatility_breakout(equal_high)
    assert equal.rows[2].goal == 100
    assert equal.rows[2].event == "HOLD_CASH"


def test_open_equals_high_penalty_is_applied_before_reentry() -> None:
    bars = [
        _bar(date(2024, 1, 1), 100, 110, 90, 100),
        _bar(date(2024, 1, 2), 100, 110, 90, 100),
        _bar(date(2024, 1, 3), 100, 200, 196, 150),
        _bar(date(2024, 1, 4), 122, 122, 100, 121),
    ]
    result = run_etf_volatility_breakout(bars)

    assert result.rows[2].event == "ENTRY"
    penalty = result.rows[3]
    assert penalty.exit_price_basis == 112
    assert penalty.goal == 120
    assert penalty.event == "EXIT_REENTRY"
    assert result.penalty_exit_count == 1


def test_zero_open_preserves_position_until_a_nonzero_open() -> None:
    bars = [
        _bar(date(2024, 1, 1), 100, 110, 90, 100),
        _bar(date(2024, 1, 2), 100, 110, 90, 100),
        _bar(date(2024, 1, 3), 100, 200, 90, 150),
        _bar(date(2024, 1, 4), 0, 120, 80, 100),
        _bar(date(2024, 1, 5), 100, 100, 90, 95),
    ]
    result = run_etf_volatility_breakout(bars)

    entered = result.rows[2]
    zero_open = result.rows[3]
    after = result.rows[4]
    assert entered.holdings > 0
    assert zero_open.event == "HOLD_POSITION"
    assert zero_open.holdings == entered.holdings
    assert zero_open.cash == entered.cash
    assert zero_open.asset == entered.asset
    assert after.holdings == 0
    assert after.event == "EXIT_ONLY"


def test_final_open_position_is_not_force_liquidated() -> None:
    bars = [
        _bar(date(2024, 1, 1), 100, 110, 90, 100),
        _bar(date(2024, 1, 2), 100, 110, 90, 100),
        _bar(date(2024, 1, 3), 100, 200, 90, 150),
    ]
    result = run_etf_volatility_breakout(bars)

    assert result.rows[-1].event == "ENTRY"
    assert result.final_holdings > 0
    assert result.final_asset == result.rows[-1].asset


def test_invalid_config_or_bars_are_rejected() -> None:
    bars = [
        _bar(date(2024, 1, 1), 100, 110, 90, 100),
        _bar(date(2024, 1, 2), 100, 110, 90, 100),
        _bar(date(2024, 1, 3), 100, 110, 90, 100),
    ]
    with pytest.raises(ValueError, match="initial_cash"):
        run_etf_volatility_breakout(bars, ETFVolatilityBreakoutConfig(initial_cash=0))

    negative = [bars[0], bars[1], _bar(date(2024, 1, 3), -1, 110, 90, 100)]
    with pytest.raises(ValueError, match="non-negative integers"):
        run_etf_volatility_breakout(negative)

    duplicate = [bars[0], bars[1], _bar(date(2024, 1, 2), 100, 110, 90, 100)]
    with pytest.raises(ValueError, match="strictly increasing"):
        run_etf_volatility_breakout(duplicate)
