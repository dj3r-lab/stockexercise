from pathlib import Path

import pytest

from stockexercise.upbit_risk_management_csv import (
    load_upbit_risk_management_csv,
)


def test_csv_adapter_loads_ordered_returns(tmp_path: Path) -> None:
    path = tmp_path / "returns.csv"
    path.write_text(
        "Index,ReturnPercent\n"
        "1,-1.51\n"
        "2,19.99\n",
        encoding="utf-8",
    )

    rows = load_upbit_risk_management_csv(path)

    assert rows[0].index == 1
    assert rows[0].return_percent == -1.51
    assert rows[1].index == 2
    assert rows[1].return_percent == 19.99


def test_csv_adapter_requires_all_columns(tmp_path: Path) -> None:
    path = tmp_path / "returns.csv"
    path.write_text("Index\n1\n", encoding="utf-8")

    with pytest.raises(ValueError, match="ReturnPercent"):
        load_upbit_risk_management_csv(path)


def test_csv_adapter_rejects_nonfinite_return(tmp_path: Path) -> None:
    path = tmp_path / "returns.csv"
    path.write_text("Index,ReturnPercent\n1,nan\n", encoding="utf-8")

    with pytest.raises(ValueError, match="non-finite"):
        load_upbit_risk_management_csv(path)


def test_csv_adapter_rejects_reordered_or_gapped_indices(tmp_path: Path) -> None:
    path = tmp_path / "returns.csv"
    path.write_text(
        "Index,ReturnPercent\n"
        "1,1.0\n"
        "3,2.0\n",
        encoding="utf-8",
    )

    with pytest.raises(ValueError, match="contiguous"):
        load_upbit_risk_management_csv(path)


def test_csv_adapter_rejects_empty_input(tmp_path: Path) -> None:
    path = tmp_path / "returns.csv"
    path.write_text("Index,ReturnPercent\n", encoding="utf-8")

    with pytest.raises(ValueError, match="at least one"):
        load_upbit_risk_management_csv(path)
