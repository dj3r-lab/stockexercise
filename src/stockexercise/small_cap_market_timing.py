"""KOSPI/KOSDAQ Small composite market-timing compatibility calculations."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from datetime import date
from math import isfinite
from typing import Literal

SmallCapMarketTimingState = Literal["BUY_CONDITION", "SELL_CONDITION"]


@dataclass(frozen=True, slots=True)
class SmallCapMarketTimingObservation:
    """One normalized same-date KOSPI/KOSDAQ Small close observation."""

    date: date
    kospi_small_close: float
    kosdaq_small_close: float


@dataclass(frozen=True, slots=True)
class SmallCapMarketTimingResult:
    """One Gate-D-approved market-timing compatibility result."""

    date: date
    combined_close: float
    ma3: float
    ma5: float
    ma10: float
    state: SmallCapMarketTimingState


def _validate_observations(
    observations: Sequence[SmallCapMarketTimingObservation],
) -> None:
    if len(observations) < 10:
        raise ValueError("at least ten market-timing observations are required")

    previous_date: date | None = None
    for observation in observations:
        if not isinstance(observation.date, date):
            raise ValueError("observation date must be a date")
        if previous_date is not None and observation.date <= previous_date:
            raise ValueError("observation dates must be strictly increasing and unique")
        previous_date = observation.date

        for field_name, value in (
            ("kospi_small_close", observation.kospi_small_close),
            ("kosdaq_small_close", observation.kosdaq_small_close),
        ):
            if isinstance(value, bool) or not isinstance(value, (int, float)):
                raise ValueError(f"{field_name} must be a real number")
            if not isfinite(value):
                raise ValueError(f"{field_name} must be finite")


def _legacy_current_first_mean(
    combined_closes: Sequence[float],
    index: int,
    window: int,
) -> float:
    """Preserve the primary legacy notebook's current-first addition order."""

    total = 0.0
    for offset in range(window):
        total += combined_closes[index - offset]
    return total / window


def calculate_small_cap_market_timing(
    observations: Sequence[SmallCapMarketTimingObservation],
) -> tuple[SmallCapMarketTimingResult, ...]:
    """Calculate the frozen Gate-C primary market-timing signal semantics."""

    _validate_observations(observations)

    combined_closes = [
        observation.kospi_small_close + observation.kosdaq_small_close
        for observation in observations
    ]

    results: list[SmallCapMarketTimingResult] = []
    for index in range(9, len(observations)):
        current = combined_closes[index]
        ma3 = _legacy_current_first_mean(combined_closes, index, 3)
        ma5 = _legacy_current_first_mean(combined_closes, index, 5)
        ma10 = _legacy_current_first_mean(combined_closes, index, 10)

        state: SmallCapMarketTimingState
        if current >= ma3 or current >= ma5 or current >= ma10:
            state = "BUY_CONDITION"
        else:
            state = "SELL_CONDITION"

        results.append(
            SmallCapMarketTimingResult(
                date=observations[index].date,
                combined_close=current,
                ma3=ma3,
                ma5=ma5,
                ma10=ma10,
                state=state,
            )
        )

    return tuple(results)
