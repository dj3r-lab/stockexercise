import csv
from pathlib import Path

import pytest

from stockexercise.bidirectional_breakout import run_bidirectional_breakout
from stockexercise.bidirectional_breakout_csv import load_bidirectional_breakout_csv

FIXTURE_DIR = Path(__file__).parent / "fixtures" / "bidirectional_breakout"


def _read_expected_states() -> list[dict[str, str]]:
    with (FIXTURE_DIR / "expected_states.csv").open(
        encoding="utf-8",
        newline="",
    ) as handle:
        return list(csv.DictReader(handle))


def _optional_int(value: str) -> int | None:
    return None if value == "" else int(value)


def test_bidirectional_full_source_derived_regression() -> None:
    bars = load_bidirectional_breakout_csv(FIXTURE_DIR / "input.csv")
    result = run_bidirectional_breakout(bars)
    expected = _read_expected_states()

    assert len(bars) == len(result.rows) == len(expected) == 4_717

    for actual, row in zip(result.rows, expected, strict=True):
        assert actual.date.isoformat() == row["Date"]
        assert actual.action == row["Action"]
        assert actual.before_cash == int(row["BeforeCash"])
        assert actual.before_long_shares == int(row["BeforeLongShares"])
        assert actual.before_inverse_shares == int(row["BeforeInverseShares"])
        assert actual.liquidated_budget == _optional_int(row["LiquidatedBudget"])
        assert actual.leverage_goal == _optional_int(row["LeverageGoal"])
        assert actual.inverse_goal == _optional_int(row["InverseGoal"])
        assert actual.leverage_breakout is (row["LeverageBreak"] == "1")
        assert actual.inverse_breakout is (row["InverseBreak"] == "1")
        assert actual.entry_price == _optional_int(row["EntryPrice"])
        assert actual.cash == int(row["Cash"])
        assert actual.long_shares == int(row["LongShares"])
        assert actual.inverse_shares == int(row["InverseShares"])
        assert actual.equity == int(row["Equity"])

    counts = {
        action: sum(row.action == action for row in result.rows)
        for action in ("LONG", "INVERSE", "FLAT", "SKIP")
    }
    assert counts == {"LONG": 1_782, "INVERSE": 2_903, "FLAT": 30, "SKIP": 2}
    assert result.simultaneous_breakouts == 48
    assert result.negative_cash_events == 431

    assert result.final_cash == 604_051_285
    assert result.final_long_shares == 0
    assert result.final_inverse_shares == 1_727_975_937_060_071_113_995_967_840_000_000
    assert result.final_equity == 1_909_413_410_451_378_580_965_544_463_804_051_285
    assert result.mdd == -38.78
    assert result.legacy_cagr == pytest.approx(2_315_563_506_357_038, rel=1e-15)
