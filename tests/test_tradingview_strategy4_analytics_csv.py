from pathlib import Path

import pytest

from stockexercise.tradingview_strategy4_analytics_csv import (
    load_tradingview_strategy4_analytics_csv,
)


def test_csv_adapter_loads_normalized_state(tmp_path: Path) -> None:
    path = tmp_path / "state.csv"
    path.write_text(
        "Date,Event,Cash,BTC,BTCPrice\n"
        "2017-01-01,LONG,3.15,1,996.35\n"
        "2017-01-02,NONE,3.15,1,1015.5\n",
        encoding="utf-8",
    )

    rows = load_tradingview_strategy4_analytics_csv(path)

    assert rows[0].date.isoformat() == "2017-01-01"
    assert rows[0].event == "LONG"
    assert rows[0].cash == 3.15
    assert rows[0].btc == 1.0
    assert rows[0].btc_price == 996.35


def test_csv_adapter_requires_all_columns(tmp_path: Path) -> None:
    path = tmp_path / "state.csv"
    path.write_text("Date,Event,Cash,BTC\n2017-01-01,LONG,3.15,1\n", encoding="utf-8")

    with pytest.raises(ValueError, match="BTCPrice"):
        load_tradingview_strategy4_analytics_csv(path)


def test_csv_adapter_rejects_legacy_corrupted_event_token(tmp_path: Path) -> None:
    path = tmp_path / "state.csv"
    path.write_text(
        "Date,Event,Cash,BTC,BTCPrice\n2017-01-01,氛,3.15,1,996.35\n",
        encoding="utf-8",
    )

    with pytest.raises(ValueError, match="event"):
        load_tradingview_strategy4_analytics_csv(path)


def test_csv_adapter_rejects_invalid_numeric_contract(tmp_path: Path) -> None:
    path = tmp_path / "state.csv"
    path.write_text(
        "Date,Event,Cash,BTC,BTCPrice\n2017-01-01,NONE,1000,nan,100\n",
        encoding="utf-8",
    )

    with pytest.raises(ValueError, match="non-finite"):
        load_tradingview_strategy4_analytics_csv(path)


def test_csv_adapter_rejects_duplicate_or_non_monotonic_dates(tmp_path: Path) -> None:
    path = tmp_path / "state.csv"
    path.write_text(
        "Date,Event,Cash,BTC,BTCPrice\n"
        "2017-01-02,NONE,1000,0,100\n"
        "2017-01-01,NONE,1000,0,100\n",
        encoding="utf-8",
    )

    with pytest.raises(ValueError, match="strictly increasing"):
        load_tradingview_strategy4_analytics_csv(path)
