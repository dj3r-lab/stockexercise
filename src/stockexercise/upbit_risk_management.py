"""Legacy-compatible fixed-return risk-management transformation."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from math import isfinite, sqrt


@dataclass(frozen=True, slots=True)
class UpbitRiskManagementInput:
    index: int
    return_percent: float


@dataclass(frozen=True, slots=True)
class UpbitRiskManagementRow:
    step: int
    cash: float
    invested: float
    total_account: float
    managed_gross_return: float | None


@dataclass(frozen=True, slots=True)
class UpbitRiskManagementResult:
    rows: tuple[UpbitRiskManagementRow, ...]
    nonnegative_branch_count: int
    negative_branch_count: int
    managed_return_population_std: float

    @property
    def final_state(self) -> UpbitRiskManagementRow:
        return self.rows[-1]


def _validate_inputs(inputs: Sequence[UpbitRiskManagementInput]) -> None:
    if not inputs:
        raise ValueError("at least one return observation is required")

    for expected_index, observation in enumerate(inputs, start=1):
        if (
            isinstance(observation.index, bool)
            or not isinstance(observation.index, int)
            or observation.index != expected_index
        ):
            raise ValueError("return indices must be contiguous and start at 1")
        if not isfinite(observation.return_percent):
            raise ValueError("return_percent must be finite")


def _population_standard_deviation(values: Sequence[float]) -> float:
    mean = sum(values) / len(values)
    variance = 0.0
    for value in values:
        variance += (value - mean) ** 2
    return sqrt(variance / len(values))


def run_upbit_risk_management(
    inputs: Sequence[UpbitRiskManagementInput],
) -> UpbitRiskManagementResult:
    """Run the Gate-D-approved fixed-return compatibility transformation."""

    _validate_inputs(inputs)

    cash = 0.5
    invested = 0.5
    total_account = 1.0
    nonnegative_branch_count = 0
    negative_branch_count = 0
    rows = [
        UpbitRiskManagementRow(
            step=0,
            cash=cash,
            invested=invested,
            total_account=total_account,
            managed_gross_return=None,
        )
    ]

    for observation in inputs:
        gross_return = 1 + observation.return_percent / 100
        if not isfinite(gross_return):
            raise ValueError("gross return must be finite")

        previous_cash = cash
        previous_invested = invested
        previous_total = total_account

        if gross_return >= 1:
            invested = previous_invested * (gross_return + 1) / 2
            cash = previous_cash + previous_invested * (gross_return - 1) / 2
            nonnegative_branch_count += 1
        else:
            cash = previous_cash / 2
            invested = cash + gross_return * previous_invested
            negative_branch_count += 1

        total_account = cash + invested
        managed_gross_return = total_account / previous_total

        rows.append(
            UpbitRiskManagementRow(
                step=observation.index,
                cash=cash,
                invested=invested,
                total_account=total_account,
                managed_gross_return=managed_gross_return,
            )
        )

    managed_returns = [
        row.managed_gross_return
        for row in rows[1:]
        if row.managed_gross_return is not None
    ]

    return UpbitRiskManagementResult(
        rows=tuple(rows),
        nonnegative_branch_count=nonnegative_branch_count,
        negative_branch_count=negative_branch_count,
        managed_return_population_std=_population_standard_deviation(managed_returns),
    )
