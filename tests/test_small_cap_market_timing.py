from dataclasses import replace
from datetime import date, timedelta

import pytest

from stockexercise.small_cap_market_timing import (
    SmallCapMarketTimingObservation,
    calculate_small_cap_market_timing,
)


def _observations(
    combined_closes: list[float],
) -> list[SmallCapMarketTimingObservation]:
    start = date(2020, 1, 1)
    return [
        SmallCapMarketTimingObservation(
            date=start + timedelta(days=index),
            kospi_small_close=value,
            kosdaq_small_close=0.0,
        )
        for index, value in enumerate(combined_closes)
    ]


def test_current_observation_is_included_in_all_moving_averages() -> None:
    observations = _observations([1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0, 9.0, 10.0])

    result = calculate_small_cap_market_timing(observations)

    assert len(result) == 1
    assert result[0].combined_close == 10.0
    assert result[0].ma3 == 9.0
    assert result[0].ma5 == 8.0
    assert result[0].ma10 == 5.5
    assert result[0].state == "BUY_CONDITION"


def test_equality_belongs_to_buy_condition() -> None:
    result = calculate_small_cap_market_timing(_observations([5.0] * 10))

    assert result[0].combined_close == result[0].ma3 == result[0].ma5 == result[0].ma10
    assert result[0].state == "BUY_CONDITION"


def test_below_all_moving_averages_is_sell_condition() -> None:
    result = calculate_small_cap_market_timing(_observations([10.0] * 9 + [0.0]))

    assert result[0].combined_close < result[0].ma3
    assert result[0].combined_close < result[0].ma5
    assert result[0].combined_close < result[0].ma10
    assert result[0].state == "SELL_CONDITION"


def test_warmup_produces_one_result_for_exactly_ten_observations() -> None:
    assert len(calculate_small_cap_market_timing(_observations([1.0] * 10))) == 1
    assert len(calculate_small_cap_market_timing(_observations([1.0] * 11))) == 2


def test_fewer_than_ten_observations_are_rejected() -> None:
    with pytest.raises(ValueError, match="at least ten"):
        calculate_small_cap_market_timing(_observations([1.0] * 9))


def test_dates_must_be_strictly_increasing_and_unique() -> None:
    observations = _observations([1.0] * 10)

    duplicate = observations.copy()
    duplicate[5] = replace(duplicate[5], date=duplicate[4].date)
    with pytest.raises(ValueError, match="strictly increasing and unique"):
        calculate_small_cap_market_timing(duplicate)

    decreasing = observations.copy()
    decreasing[5] = replace(decreasing[5], date=decreasing[3].date)
    with pytest.raises(ValueError, match="strictly increasing and unique"):
        calculate_small_cap_market_timing(decreasing)


def test_nonfinite_and_non_numeric_closes_are_rejected() -> None:
    observations = _observations([1.0] * 10)

    with pytest.raises(ValueError, match="kospi_small_close must be finite"):
        calculate_small_cap_market_timing(
            [*observations[:-1], replace(observations[-1], kospi_small_close=float("nan"))]
        )

    with pytest.raises(ValueError, match="kosdaq_small_close must be finite"):
        calculate_small_cap_market_timing(
            [*observations[:-1], replace(observations[-1], kosdaq_small_close=float("inf"))]
        )

    with pytest.raises(ValueError, match="must be a real number"):
        calculate_small_cap_market_timing(
            [
                *observations[:-1],
                replace(
                    observations[-1],
                    kospi_small_close="1.0",  # type: ignore[arg-type]
                ),
            ]
        )


def test_negative_finite_closes_are_not_newly_prohibited() -> None:
    observations = _observations([-10.0] * 10)

    result = calculate_small_cap_market_timing(observations)

    assert result[0].combined_close == -10.0
    assert result[0].state == "BUY_CONDITION"
