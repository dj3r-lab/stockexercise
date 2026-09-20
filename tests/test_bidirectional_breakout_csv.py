from pathlib import Path

import pytest

from stockexercise.bidirectional_breakout_csv import load_bidirectional_breakout_csv


HEADER = (
    "Date,LeverageOpen,LeverageHigh,LeverageLow,LeverageClose,"
    "InverseOpen,InverseHigh,InverseLow,InverseClose\n"
)


def test_csv_adapter_preserves_first_row_missing_fields(tmp_path: Path) -> None:
    path = tmp_path / "bidirectional.csv"
    path.write_text(
        HEADER
        + "2004-01-02,,,,100000,,,,100000\n"
        + "2004-01-05,99,101,98,100,101,99,102,100\n",
        encoding="utf-8",
    )
    rows = load_bidirectional_breakout_csv(path)
    assert rows[0].leverage_open is None
    assert rows[0].inverse_low is None
    assert rows[1].leverage_open == 99.0


def test_csv_adapter_requires_all_normalized_columns(tmp_path: Path) -> None:
    path = tmp_path / "missing.csv"
    path.write_text(
        "Date,LeverageOpen,LeverageHigh,LeverageLow,LeverageClose,"
        "InverseOpen,InverseHigh,InverseLow\n",
        encoding="utf-8",
    )
    with pytest.raises(ValueError, match="InverseClose"):
        load_bidirectional_breakout_csv(path)


def test_csv_adapter_rejects_non_increasing_dates(tmp_path: Path) -> None:
    path = tmp_path / "unordered.csv"
    path.write_text(
        HEADER
        + "2004-01-05,99,101,98,100,101,99,102,100\n"
        + "2004-01-02,,,,100000,,,,100000\n",
        encoding="utf-8",
    )
    with pytest.raises(ValueError, match="strictly increasing"):
        load_bidirectional_breakout_csv(path)
