from pathlib import Path

import pytest

from stockexercise.etf_volatility_breakout_csv import load_etf_volatility_breakout_csv


def test_csv_adapter_loads_normalized_rows_and_zero_open(tmp_path: Path) -> None:
    path = tmp_path / "input.csv"
    path.write_text(
        "Date,Open,High,Low,Close\n"
        "20240101,100,110,90,100\n"
        "20240102,0,110,90,100\n",
        encoding="utf-8",
    )

    rows = load_etf_volatility_breakout_csv(path)

    assert rows[0].date.isoformat() == "2024-01-01"
    assert rows[1].open == 0


def test_csv_adapter_requires_columns(tmp_path: Path) -> None:
    path = tmp_path / "input.csv"
    path.write_text("Date,Open,High,Low\n20240101,100,110,90\n", encoding="utf-8")

    with pytest.raises(ValueError, match="Close"):
        load_etf_volatility_breakout_csv(path)


def test_csv_adapter_rejects_non_integer_ohlc(tmp_path: Path) -> None:
    path = tmp_path / "input.csv"
    path.write_text(
        "Date,Open,High,Low,Close\n20240101,100.5,110,90,100\n",
        encoding="utf-8",
    )

    with pytest.raises(ValueError, match="CSV line 2"):
        load_etf_volatility_breakout_csv(path)


def test_csv_adapter_rejects_duplicate_or_non_monotonic_dates(tmp_path: Path) -> None:
    path = tmp_path / "input.csv"
    path.write_text(
        "Date,Open,High,Low,Close\n"
        "20240102,100,110,90,100\n"
        "20240101,100,110,90,100\n",
        encoding="utf-8",
    )

    with pytest.raises(ValueError, match="strictly increasing"):
        load_etf_volatility_breakout_csv(path)
