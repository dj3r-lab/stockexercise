from pathlib import Path

import pytest

from stockexercise.inverse_etf_csv import load_inverse_etf_csv


def test_csv_adapter_normalizes_reverse_chronology(tmp_path: Path) -> None:
    path = tmp_path / "inverse.csv"
    path.write_text(
        "Date,InverseOpen,InverseClose,KOSPIOpen,KOSPIClose\n"
        "2024-01-03,4000,4010,100.0,101.0\n"
        "2024-01-02,3990,4000,99.0,100.0\n",
        encoding="utf-8",
    )
    rows = load_inverse_etf_csv(path)
    assert [row.date.isoformat() for row in rows] == ["2024-01-02", "2024-01-03"]


def test_csv_adapter_requires_active_columns(tmp_path: Path) -> None:
    path = tmp_path / "missing.csv"
    path.write_text(
        "Date,InverseOpen,InverseClose,KOSPIOpen\n2024-01-01,4000,4000,100.0\n",
        encoding="utf-8",
    )
    with pytest.raises(ValueError, match="KOSPIClose"):
        load_inverse_etf_csv(path)


def test_csv_adapter_rejects_non_monotonic_dates(tmp_path: Path) -> None:
    path = tmp_path / "unordered.csv"
    path.write_text(
        "Date,InverseOpen,InverseClose,KOSPIOpen,KOSPIClose\n"
        "2024-01-01,4000,4000,100.0,100.0\n"
        "2024-01-03,4000,4000,100.0,100.0\n"
        "2024-01-02,4000,4000,100.0,100.0\n",
        encoding="utf-8",
    )
    with pytest.raises(ValueError, match="strictly monotonic"):
        load_inverse_etf_csv(path)
