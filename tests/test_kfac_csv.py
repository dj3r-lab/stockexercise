from pathlib import Path

import pytest

from stockexercise.kfac_csv import load_kfac_csv


def test_csv_adapter_requires_date_and_close(tmp_path: Path) -> None:
    path = tmp_path / "missing.csv"
    path.write_text("Date,open\n20240101,100\n", encoding="utf-8")

    with pytest.raises(ValueError, match="close"):
        load_kfac_csv(path)


def test_csv_adapter_rejects_invalid_rows(tmp_path: Path) -> None:
    path = tmp_path / "invalid.csv"
    path.write_text("Date,close\n2024-01-01,100\n", encoding="utf-8")

    with pytest.raises(ValueError, match="CSV line 2"):
        load_kfac_csv(path)
