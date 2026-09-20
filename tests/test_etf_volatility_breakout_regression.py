import csv
from collections import Counter
from pathlib import Path

import pytest

from stockexercise.etf_volatility_breakout import run_etf_volatility_breakout
from stockexercise.etf_volatility_breakout_csv import load_etf_volatility_breakout_csv

FIXTURE_DIR = Path(__file__).parent / "fixtures" / "etf_volatility_breakout"


def _optional_int(value: str) -> int | None:
    return None if value == "" else int(value)


def _read_expected_states() -> list[dict[str, str]]:
    with (FIXTURE_DIR / "expected_states.csv").open(
        encoding="utf-8",
        newline="",
    ) as handle:
        return list(csv.DictReader(handle))


def test_etf_volatility_breakout_full_source_regression() -> None:
    bars = load_etf_volatility_breakout_csv(FIXTURE_DIR / "input.csv")
    result = run_etf_volatility_breakout(bars)
    expected = _read_expected_states()

    assert len(bars) == len(result.rows) == len(expected) == 4_181

    for actual, row in zip(result.rows, expected, strict=True):
        assert actual.date.strftime("%Y%m%d") == row["Date"]
        assert actual.event == row["Event"]
        assert actual.goal == _optional_int(row["Goal"])
        assert actual.entry_price_basis == _optional_int(row["EntryPriceBasis"])
        assert actual.exit_price_basis == _optional_int(row["ExitPriceBasis"])
        assert actual.trade_qty == int(row["TradeQty"])
        assert actual.cash == int(row["Cash"])
        assert actual.holdings == int(row["Holdings"])
        assert actual.asset == int(row["Asset"])
        assert actual.running_peak == int(row["RunningPeak"])
        assert actual.worst_mdd_percent == float(row["WorstMDDPercent"])

    counts = Counter(row.event for row in result.rows)
    assert counts == {
        "INIT": 2,
        "HOLD_CASH": 641,
        "ENTRY": 980,
        "EXIT_ONLY": 979,
        "EXIT_REENTRY": 1_579,
    }
    assert result.entry_count == 2_559
    assert result.exit_count == 2_558
    assert result.exit_reentry_count == 1_579
    assert result.penalty_exit_count == 493

    assert result.final_cash == 25_599
    assert result.final_holdings == 61_095
    assert result.final_asset == 1_808_437_599
    assert result.rows[-1].running_peak == 1_808_437_599
    assert result.mdd == -19.53
    assert result.cagr == pytest.approx(0.6907810985258158, rel=1e-15)
    assert result.buy_and_hold_cagr == pytest.approx(0.07987347937894729, rel=1e-15)
