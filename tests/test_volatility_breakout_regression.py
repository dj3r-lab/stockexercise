import csv
from pathlib import Path

import pytest

from stockexercise.volatility_breakout import run_volatility_breakout
from stockexercise.volatility_breakout_csv import load_volatility_breakout_csv

FIXTURE_DIR = Path(__file__).parent / "fixtures" / "volatility_breakout"


def _read_expected_equity() -> list[tuple[str, float]]:
    with (FIXTURE_DIR / "expected_equity.csv").open(
        encoding="utf-8",
        newline="",
    ) as handle:
        return [
            (row["Date"], float(row["Asset"]))
            for row in csv.DictReader(handle)
        ]


def test_volatility_breakout_full_legacy_regression() -> None:
    bars = load_volatility_breakout_csv(FIXTURE_DIR / "input.csv")
    result = run_volatility_breakout(bars)
    expected_equity = _read_expected_equity()

    assert len(bars) == 2087
    assert len(result.rows) == len(expected_equity) == 2087

    for actual, (expected_date, expected_asset) in zip(
        result.rows,
        expected_equity,
        strict=True,
    ):
        assert actual.date.strftime("%Y%m%d") == expected_date
        assert actual.equity == pytest.approx(expected_asset, abs=1e-9)

    entries = [trade for trade in result.trades if trade.side == "BUY"]
    liquidations = [trade for trade in result.trades if trade.side == "SELL"]

    assert len(entries) == 1491
    assert len(liquidations) == 1490

    first_entry = entries[0]
    assert first_entry.date.strftime("%Y%m%d") == "20170927"
    assert first_entry.price == 4_343_000
    assert first_entry.cash_after == 2_326
    assert first_entry.btc_after == pytest.approx(0.057, abs=1e-15)

    first_liquidation = liquidations[0]
    assert first_liquidation.date.strftime("%Y%m%d") == "20170928"
    assert first_liquidation.price == 4_657_000
    assert first_liquidation.cash_after == 267_642
    assert first_liquidation.btc_after == 0.0

    assert result.rows[-1].entered is True
    assert result.final_cash == 1_157
    assert result.final_btc == pytest.approx(0.0285, abs=1e-15)
    assert result.final_equity == pytest.approx(971_838.5, abs=1e-9)
    assert result.cagr == pytest.approx(0.2681637426495731, abs=1e-12)
    assert result.mdd == -66.79
