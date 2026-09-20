from pathlib import Path

import pytest

from stockexercise.usd_quant_50_50_csv import load_fx_rates_csv, load_quant_equity_csv


def test_fx_csv_adapter_loads_normalized_rows(tmp_path: Path) -> None:
    path = tmp_path / "fx.csv"
    path.write_text(
        "Date,Open,Close\n"
        "2007-01-01,930,930\n"
        "2007-01-02,927.15,925.65\n",
        encoding="utf-8",
    )

    rows = load_fx_rates_csv(path)

    assert rows[1].date.isoformat() == "2007-01-02"
    assert rows[1].open == 927.15
    assert rows[1].close == 925.65


def test_quant_csv_adapter_loads_normalized_rows(tmp_path: Path) -> None:
    path = tmp_path / "quant.csv"
    path.write_text(
        "Date,TotalAsset\n"
        "2007-01-02,25000000.00\n"
        "2007-01-03,25000000.00\n",
        encoding="utf-8",
    )

    rows = load_quant_equity_csv(path)

    assert rows[0].date.isoformat() == "2007-01-02"
    assert rows[0].total_asset == 25_000_000.0


def test_fx_csv_adapter_requires_columns(tmp_path: Path) -> None:
    path = tmp_path / "fx.csv"
    path.write_text("Date,Open\n2007-01-02,927.15\n", encoding="utf-8")

    with pytest.raises(ValueError, match="Close"):
        load_fx_rates_csv(path)


def test_quant_csv_adapter_rejects_duplicate_dates(tmp_path: Path) -> None:
    path = tmp_path / "quant.csv"
    path.write_text(
        "Date,TotalAsset\n"
        "2007-01-02,25000000\n"
        "2007-01-02,25000001\n",
        encoding="utf-8",
    )

    with pytest.raises(ValueError, match="strictly increasing"):
        load_quant_equity_csv(path)
