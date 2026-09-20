from pathlib import Path

import pytest

from stockexercise.volatility_breakout_csv import load_volatility_breakout_csv


def test_csv_adapter_requires_all_ohlc_columns(tmp_path: Path) -> None:
    path = tmp_path / "missing.csv"
    path.write_text("Date,open,high,low\n20240101,100,110,90\n", encoding="utf-8")

    with pytest.raises(ValueError, match="close"):
        load_volatility_breakout_csv(path)


def test_csv_adapter_rejects_non_integer_ohlc(tmp_path: Path) -> None:
    path = tmp_path / "invalid.csv"
    path.write_text(
        "Date,open,high,low,close\n20240101,100.5,110,90,100\n",
        encoding="utf-8",
    )

    with pytest.raises(ValueError, match="CSV line 2"):
        load_volatility_breakout_csv(path)
