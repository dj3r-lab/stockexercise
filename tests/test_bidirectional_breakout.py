from datetime import date

import pytest

from stockexercise.bidirectional_breakout import (
    BidirectionalBar,
    legacy_entry_price,
    legacy_liquidation_proceeds,
    legacy_quantity,
    legacy_residual_cash,
    legacy_target_price,
    run_bidirectional_breakout,
)


def _bar(
    day: int,
    *,
    leverage_open: float = 100.0,
    leverage_high: float = 110.0,
    leverage_low: float = 90.0,
    leverage_close: float = 100.0,
    inverse_open: float = 100.0,
    inverse_high: float = 90.0,
    inverse_low: float = 110.0,
    inverse_close: float = 100.0,
) -> BidirectionalBar:
    return BidirectionalBar(
        date=date(2004, 1, day),
        leverage_open=leverage_open,
        leverage_high=leverage_high,
        leverage_low=leverage_low,
        leverage_close=leverage_close,
        inverse_open=inverse_open,
        inverse_high=inverse_high,
        inverse_low=inverse_low,
        inverse_close=inverse_close,
    )


def test_legacy_target_preserves_negative_inverse_range() -> None:
    assert legacy_target_price(100.9, 90.9, 110.9, 0.5) == 90


def test_simultaneous_breakout_prefers_long() -> None:
    bars = [
        BidirectionalBar(
            date=date(2004, 1, 2),
            leverage_open=None,
            leverage_high=None,
            leverage_low=None,
            leverage_close=100.0,
            inverse_open=None,
            inverse_high=None,
            inverse_low=None,
            inverse_close=100.0,
        ),
        _bar(5),
        _bar(
            6,
            leverage_open=100.0,
            leverage_high=120.0,
            inverse_open=100.0,
            inverse_high=100.0,
        ),
    ]
    result = run_bidirectional_breakout(bars)
    assert result.rows[-1].leverage_breakout is True
    assert result.rows[-1].inverse_breakout is True
    assert result.rows[-1].action == "LONG"
    assert result.simultaneous_breakouts == 1


def test_decimal_precision_28_reproduces_quantity_rounding() -> None:
    budget = 263_877_042_301_381_050_781_692_592_621
    entry_price = 1_825
    exact_floor = budget // entry_price
    quantity = legacy_quantity(budget, entry_price)

    assert exact_floor == 144_590_160_165_140_301_798_187_721
    assert quantity == 144_590_160_165_140_301_798_187_722
    assert quantity == exact_floor + 1


def test_precision_rounding_can_produce_negative_cash() -> None:
    budget = 425_291_690_683_977_096_552_347_861_009
    entry_price = 2_006
    shares = legacy_quantity(budget, entry_price)

    assert shares == 212_009_815_894_305_631_382_027_847
    assert legacy_residual_cash(budget, shares, entry_price) == -91


def test_entry_price_preserves_decimal_float_semantics() -> None:
    assert legacy_entry_price(96_461, 0.00153) == 96_608


def test_liquidation_uses_current_day_low_and_float_fee() -> None:
    assert legacy_liquidation_proceeds(2, 98_960.268161, 0.00153) == 197_617


def test_rejects_incomplete_active_row() -> None:
    bars = [
        BidirectionalBar(
            date=date(2004, 1, 2),
            leverage_open=None,
            leverage_high=None,
            leverage_low=None,
            leverage_close=100.0,
            inverse_open=None,
            inverse_high=None,
            inverse_low=None,
            inverse_close=100.0,
        ),
        _bar(5),
        BidirectionalBar(
            date=date(2004, 1, 6),
            leverage_open=None,
            leverage_high=110.0,
            leverage_low=90.0,
            leverage_close=100.0,
            inverse_open=100.0,
            inverse_high=90.0,
            inverse_low=110.0,
            inverse_close=100.0,
        ),
    ]
    with pytest.raises(ValueError, match="leverage_open"):
        run_bidirectional_breakout(bars)
