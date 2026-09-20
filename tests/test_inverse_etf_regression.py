import csv
from pathlib import Path

import pytest

from stockexercise.inverse_etf import run_inverse_etf_backtest
from stockexercise.inverse_etf_csv import load_inverse_etf_csv

FIXTURE_DIR = Path(__file__).parent / "fixtures" / "inverse_etf"


def _read_expected_states() -> list[dict[str, str]]:
    with (FIXTURE_DIR / "expected_states.csv").open(
        encoding="utf-8",
        newline="",
    ) as handle:
        return list(csv.DictReader(handle))


def test_inverse_etf_full_legacy_regression() -> None:
    bars = load_inverse_etf_csv(FIXTURE_DIR / "input.csv")
    result = run_inverse_etf_backtest(bars)
    expected = _read_expected_states()

    assert len(bars) == 400
    assert len(result.rows) == len(expected) == 301

    for actual, row in zip(result.rows, expected, strict=True):
        assert actual.date.isoformat() == row["Date"]
        assert actual.action == row["Action"]
        assert actual.inverse_open == int(row["InverseOpen"])
        assert actual.inverse_close == int(row["InverseClose"])
        assert actual.cash == int(row["Cash"])
        assert actual.stock == int(row["Stock"])
        assert actual.equity == int(row["Pocket"])
        assert actual.legacy_counter == int(row["HoldingLength"])

    assert sum(row.action == "BUY" for row in result.rows) == 88
    assert sum(row.action == "SELL" for row in result.rows) == 44
    assert sum(row.action == "HOLD" for row in result.rows) == 169

    assert result.final_cash == 1_650
    assert result.final_stock == 1_010
    assert result.final_equity == 5_501_100
    assert result.output_rate_percent == pytest.approx(10.022, abs=1e-12)
