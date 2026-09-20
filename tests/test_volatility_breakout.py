from datetime import date

import pytest

from stockexercise.volatility_breakout import (
    VolatilityBreakoutBar,
    VolatilityBreakoutConfig,
    legacy_fee_adjusted_unit_cost,
    legacy_price_step,
    legacy_quantity_step,
    legacy_target_price,
    run_volatility_breakout,
)


def test_legacy_price_and_quantity_boundaries() -> None:
    assert legacy_price_step(2_000_000) == (1_000.0, 2_000_000.0)
    assert legacy_price_step(1_999_999) == (500.0, 1_000_000.0)
    assert legacy_quantity_step(4_322_000) == 0.001
    assert legacy_quantity_step(50_000_000) == 0.0001


def test_first_gate_c_entry_preserves_decimal_float_truncation() -> None:
    target = legacy_target_price(4_322_000, 4_418_000, 4_311_000, 0.2)
    assert target == 4_343_000
    assert legacy_fee_adjusted_unit_cost(target, 0.0005) == 4_345_171

    bars = [
        VolatilityBreakoutBar(
            date(2017, 9, 25), 4_000_000, 4_100_000, 3_900_000, 4_000_000
        ),
        VolatilityBreakoutBar(
            date(2017, 9, 26), 4_350_000, 4_418_000, 4_311_000, 4_350_000
        ),
        VolatilityBreakoutBar(
            date(2017, 9, 27), 4_322_000, 4_677_000, 4_300_000, 4_657_000
        ),
        VolatilityBreakoutBar(
            date(2017, 9, 28), 4_657_000, 4_657_000, 4_500_000, 4_600_000
        ),
    ]
    result = run_volatility_breakout(bars)

    first_entry = result.rows[2]
    assert first_entry.entered is True
    assert first_entry.target == 4_343_000
    assert first_entry.btc == pytest.approx(0.057, abs=1e-15)
    assert first_entry.cash == 2_326
    assert first_entry.equity == pytest.approx(267_775.0, abs=1e-12)

    next_row = result.rows[3]
    assert next_row.liquidated is True
    assert next_row.entered is False
    assert next_row.cash == 267_642
    assert next_row.btc == 0.0
    assert next_row.equity == 267_642.0


def test_two_row_warmup_and_strict_high_condition() -> None:
    bars = [
        VolatilityBreakoutBar(date(2024, 1, 1), 100, 110, 90, 100),
        VolatilityBreakoutBar(date(2024, 1, 2), 100, 110, 90, 100),
        VolatilityBreakoutBar(date(2024, 1, 3), 100, 105, 95, 100),
    ]
    result = run_volatility_breakout(
        bars,
        VolatilityBreakoutConfig(
            initial_cash=250_000,
            fee_rate=0.0005,
            k=0.2,
        ),
    )

    assert [row.entered for row in result.rows[:2]] == [False, False]
    assert result.rows[2].target == 104
    assert result.rows[2].entered is True

    equal_high = [
        VolatilityBreakoutBar(date(2024, 1, 1), 100, 110, 90, 100),
        VolatilityBreakoutBar(date(2024, 1, 2), 100, 110, 90, 100),
        VolatilityBreakoutBar(date(2024, 1, 3), 100, 104, 95, 100),
    ]
    equal_result = run_volatility_breakout(equal_high)
    assert equal_result.rows[2].target == 104
    assert equal_result.rows[2].entered is False


def test_rejects_non_positive_or_non_monotonic_ohlc() -> None:
    invalid = [
        VolatilityBreakoutBar(date(2024, 1, 1), 100, 110, 90, 100),
        VolatilityBreakoutBar(date(2024, 1, 2), 100, 110, 90, 100),
        VolatilityBreakoutBar(date(2024, 1, 3), 0, 110, 90, 100),
    ]
    with pytest.raises(ValueError, match="positive integers"):
        run_volatility_breakout(invalid)

    duplicate = [
        VolatilityBreakoutBar(date(2024, 1, 1), 100, 110, 90, 100),
        VolatilityBreakoutBar(date(2024, 1, 2), 100, 110, 90, 100),
        VolatilityBreakoutBar(date(2024, 1, 2), 100, 110, 90, 100),
    ]
    with pytest.raises(ValueError, match="strictly increasing"):
        run_volatility_breakout(duplicate)
