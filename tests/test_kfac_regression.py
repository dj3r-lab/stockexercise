import csv
from pathlib import Path

import pytest

from stockexercise.kfac import run_kfac_backtest
from stockexercise.kfac_csv import load_kfac_csv

FIXTURE_DIR = Path(__file__).parent / "fixtures" / "kfac"


def _read_expected_equity() -> list[tuple[str, float]]:
    with (FIXTURE_DIR / "expected_equity.csv").open(encoding="utf-8", newline="") as handle:
        return [(row["Date"], float(row["Asset"])) for row in csv.DictReader(handle)]


def _read_expected_trades() -> list[tuple[str, str, float]]:
    with (FIXTURE_DIR / "expected_trades.csv").open(encoding="utf-8", newline="") as handle:
        return [
            (row["Date"], row["Action"], float(row["Price"]))
            for row in csv.DictReader(handle)
        ]


def test_kfac_full_legacy_regression() -> None:
    prices = load_kfac_csv(FIXTURE_DIR / "input.csv")
    result = run_kfac_backtest(prices)
    expected_equity = _read_expected_equity()
    expected_trades = _read_expected_trades()

    assert len(prices) == 2087
    assert len(result.rows) == len(expected_equity) == 2087
    assert len(result.trades) == len(expected_trades) == 500

    for actual, (expected_date, expected_asset) in zip(
        result.rows, expected_equity, strict=True
    ):
        assert actual.date.strftime("%Y%m%d") == expected_date
        assert actual.equity == expected_asset

    for actual, (expected_date, expected_side, expected_price) in zip(
        result.trades, expected_trades, strict=True
    ):
        assert actual.date.strftime("%Y%m%d") == expected_date
        assert actual.side == expected_side
        assert actual.price == expected_price

    assert sum(trade.side == "BUY" for trade in result.trades) == 250
    assert sum(trade.side == "SELL" for trade in result.trades) == 250

    first_buy = result.trades[0]
    first_sell = result.trades[1]
    assert first_buy.date.strftime("%Y%m%d") == "20170929"
    assert first_buy.price == 4_657_000
    assert first_buy.cash_after == pytest.approx(149_950.0, abs=1e-12)
    assert first_buy.btc_after == pytest.approx(0.021473051320592657, abs=1e-15)

    assert first_sell.date.strftime("%Y%m%d") == "20171004"
    assert first_sell.price == 4_895_000
    assert first_sell.cash_after == pytest.approx(255_008.03092119392, abs=1e-9)
    assert first_sell.btc_after == 0.0

    assert result.final_cash == pytest.approx(800_356.5522959797, abs=1e-9)
    assert result.final_btc == 0.0
    assert result.final_equity == 800_356.55
    assert result.cagr == pytest.approx(0.2258095453047788, abs=1e-12)
    assert result.mdd == -14.48
