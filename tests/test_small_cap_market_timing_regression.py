import csv
from collections import Counter
from datetime import date
from pathlib import Path

from stockexercise.small_cap_market_timing import (
    SmallCapMarketTimingObservation,
    calculate_small_cap_market_timing,
)

FIXTURE_DIR = Path(__file__).parent / "fixtures" / "small_cap_market_timing"


def _read_rows(name: str) -> list[dict[str, str]]:
    with (FIXTURE_DIR / name).open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def _observation(row: dict[str, str]) -> SmallCapMarketTimingObservation:
    return SmallCapMarketTimingObservation(
        date=date.fromisoformat(row["Date"]),
        kospi_small_close=float(row["KOSPISmallClose"]),
        kosdaq_small_close=float(row["KOSDAQSmallClose"]),
    )


def _expected_state(row: dict[str, str]) -> str:
    pair = (row["LegacyBuyLabel"], row["LegacySellLabel"])
    if pair == ("BUY", "DON'T SELL"):
        return "BUY_CONDITION"
    if pair == ("DON'T BUY", "SELL"):
        return "SELL_CONDITION"
    raise AssertionError(f"unexpected frozen legacy label pair: {pair!r}")


def test_small_cap_market_timing_full_gate_c_regression() -> None:
    input_rows = _read_rows("aligned_closes.csv")
    expected_rows = _read_rows("expected_signals.csv")

    assert len(input_rows) == 2107
    assert len(expected_rows) == 2098

    results = calculate_small_cap_market_timing(
        [_observation(row) for row in input_rows]
    )

    assert len(results) == len(expected_rows) == 2098

    states: Counter[str] = Counter()
    for result, expected in zip(results, expected_rows, strict=True):
        assert result.date == date.fromisoformat(expected["Date"])
        assert result.combined_close == float(expected["CombinedClose"])
        assert result.ma3 == float(expected["MA3"])
        assert result.ma5 == float(expected["MA5"])
        assert result.ma10 == float(expected["MA10"])
        assert result.state == _expected_state(expected)
        states[result.state] += 1

    assert states == Counter(
        {
            "BUY_CONDITION": 1500,
            "SELL_CONDITION": 598,
        }
    )
