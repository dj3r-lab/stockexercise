import pytest

from stockexercise.upbit_risk_management import (
    UpbitRiskManagementInput,
    run_upbit_risk_management,
)


def _input(index: int, return_percent: float) -> UpbitRiskManagementInput:
    return UpbitRiskManagementInput(index=index, return_percent=return_percent)


def test_branch_equations_and_total_identity() -> None:
    result = run_upbit_risk_management(
        [
            _input(1, 10.0),
            _input(2, -10.0),
        ]
    )

    assert len(result.rows) == 3
    assert result.nonnegative_branch_count == 1
    assert result.negative_branch_count == 1

    initial, positive, negative = result.rows
    assert initial.cash == 0.5
    assert initial.invested == 0.5
    assert initial.total_account == 1.0
    assert initial.managed_gross_return is None

    assert positive.cash == pytest.approx(0.525)
    assert positive.invested == pytest.approx(0.525)
    assert positive.total_account == pytest.approx(0.5 + 1.1 * 0.5)
    assert positive.managed_gross_return == pytest.approx(1.05)

    assert negative.cash == pytest.approx(0.2625)
    assert negative.invested == pytest.approx(0.2625 + 0.9 * 0.525)
    assert negative.total_account == pytest.approx(0.525 + 0.9 * 0.525)
    assert negative.managed_gross_return == pytest.approx(0.95)
    assert result.managed_return_population_std == pytest.approx(0.05)


def test_zero_percent_return_uses_nonnegative_branch_without_state_change() -> None:
    result = run_upbit_risk_management([_input(1, 0.0)])

    assert result.nonnegative_branch_count == 1
    assert result.negative_branch_count == 0
    assert result.final_state.cash == 0.5
    assert result.final_state.invested == 0.5
    assert result.final_state.total_account == 1.0
    assert result.final_state.managed_gross_return == 1.0
    assert result.managed_return_population_std == 0.0


def test_invalid_input_contract_is_rejected() -> None:
    with pytest.raises(ValueError, match="at least one"):
        run_upbit_risk_management([])

    with pytest.raises(ValueError, match="contiguous"):
        run_upbit_risk_management([_input(2, 1.0)])

    with pytest.raises(ValueError, match="finite"):
        run_upbit_risk_management([_input(1, float("nan"))])
