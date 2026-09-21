import csv
from pathlib import Path

import pytest

from stockexercise.upbit_risk_management import run_upbit_risk_management
from stockexercise.upbit_risk_management_csv import (
    load_upbit_risk_management_csv,
)

FIXTURE_DIR = Path(__file__).parent / "fixtures" / "upbit_risk_management"


def _read_expected_states() -> list[dict[str, str]]:
    with (FIXTURE_DIR / "expected_states.csv").open(
        encoding="utf-8",
        newline="",
    ) as handle:
        return list(csv.DictReader(handle))


def test_upbit_risk_management_full_regression() -> None:
    inputs = load_upbit_risk_management_csv(FIXTURE_DIR / "input_returns.csv")
    result = run_upbit_risk_management(inputs)
    expected = _read_expected_states()

    assert len(inputs) == 65
    assert len(result.rows) == len(expected) == 66

    for actual, row in zip(result.rows, expected, strict=True):
        assert actual.step == int(row["Step"])
        assert actual.cash == pytest.approx(float(row["Cash"]), rel=0, abs=1e-15)
        assert actual.invested == pytest.approx(
            float(row["Invested"]), rel=0, abs=1e-15
        )
        assert actual.total_account == pytest.approx(
            float(row["TotalAccount"]), rel=0, abs=1e-15
        )

        expected_managed = row["ManagedGrossReturn"]
        if expected_managed:
            assert actual.managed_gross_return == pytest.approx(
                float(expected_managed), rel=0, abs=1e-15
            )
        else:
            assert actual.managed_gross_return is None

    assert result.nonnegative_branch_count == 38
    assert result.negative_branch_count == 27

    final = result.final_state
    assert final.step == 65
    assert final.cash == pytest.approx(5.772139005015864, rel=0, abs=1e-15)
    assert final.invested == pytest.approx(22.378562058401503, rel=0, abs=1e-15)
    assert final.total_account == pytest.approx(
        28.150701063417365, rel=0, abs=1e-15
    )
    assert final.managed_gross_return == pytest.approx(
        1.5225692750450512, rel=0, abs=1e-15
    )
    assert result.managed_return_population_std == pytest.approx(
        0.14927252104811034, rel=0, abs=1e-15
    )
