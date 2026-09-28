import csv
from pathlib import Path

import pytest

from stockexercise.domestic_fundamental_factors import (
    DomesticFundamentalFactorInput,
    calculate_domestic_fundamental_factors,
)

FIXTURE_DIR = Path(__file__).parent / "fixtures" / "domestic_fundamental_factors"
REL_TOL = 1e-12
ABS_TOL = 1e-12


def _read_rows(name: str) -> list[dict[str, str]]:
    with (FIXTURE_DIR / name).open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def _input_from_row(row: dict[str, str]) -> DomesticFundamentalFactorInput:
    return DomesticFundamentalFactorInput(
        market_cap_won=float(row["MarketCapWon"]),
        operating_cash_flow_4qtr_eok_krw=float(row["OperatingCashFlow4QtrEokKRW"]),
        operating_cash_flow_3qtr_eok_krw=float(row["OperatingCashFlow3QtrEokKRW"]),
        operating_cash_flow_2qtr_eok_krw=float(row["OperatingCashFlow2QtrEokKRW"]),
        operating_cash_flow_1qtr_eok_krw=float(row["OperatingCashFlow1QtrEokKRW"]),
        sales_5qtr_eok_krw=float(row["Sales5QtrEokKRW"]),
        sales_4qtr_eok_krw=float(row["Sales4QtrEokKRW"]),
        sales_3qtr_eok_krw=float(row["Sales3QtrEokKRW"]),
        sales_2qtr_eok_krw=float(row["Sales2QtrEokKRW"]),
        sales_1qtr_eok_krw=float(row["Sales1QtrEokKRW"]),
        gross_profit_4qtr_eok_krw=float(row["GrossProfit4QtrEokKRW"]),
        gross_profit_3qtr_eok_krw=float(row["GrossProfit3QtrEokKRW"]),
        gross_profit_2qtr_eok_krw=float(row["GrossProfit2QtrEokKRW"]),
        gross_profit_1qtr_eok_krw=float(row["GrossProfit1QtrEokKRW"]),
        net_income_5qtr_eok_krw=float(row["NetIncome5QtrEokKRW"]),
        net_income_4qtr_eok_krw=float(row["NetIncome4QtrEokKRW"]),
        net_income_3qtr_eok_krw=float(row["NetIncome3QtrEokKRW"]),
        net_income_2qtr_eok_krw=float(row["NetIncome2QtrEokKRW"]),
        net_income_1qtr_eok_krw=float(row["NetIncome1QtrEokKRW"]),
        total_assets_1qtr_eok_krw=float(row["TotalAssets1QtrEokKRW"]),
    )


def _assert_factor(actual: float, expected: str) -> None:
    assert actual == pytest.approx(float(expected), rel=REL_TOL, abs=ABS_TOL)


def test_domestic_fundamental_factor_gate_c_regression() -> None:
    input_rows = _read_rows("input_fundamentals.csv")
    expected_rows = _read_rows("expected_factors.csv")

    assert len(input_rows) == len(expected_rows) == 5

    for input_row, expected in zip(input_rows, expected_rows, strict=True):
        assert input_row["CaseId"] == expected["CaseId"]
        assert input_row["SourceWorkbookRow"] == expected["SourceWorkbookRow"]
        assert input_row["StockCode"] == expected["StockCode"]

        result = calculate_domestic_fundamental_factors(_input_from_row(input_row))

        _assert_factor(result.per, expected["LegacyPER"])
        _assert_factor(
            result.legacy_market_cap_to_assets_ratio,
            expected["LegacyPBR"],
        )
        _assert_factor(result.pcr, expected["LegacyPCR"])
        _assert_factor(result.psr, expected["LegacyPSR"])
        _assert_factor(
            result.legacy_trailing_net_income_to_assets_percent,
            expected["LegacyROEPercent"],
        )
        _assert_factor(
            result.gross_profit_to_assets_ratio,
            expected["LegacyGPARatio"],
        )
        _assert_factor(result.sales_qoq_percent, expected["SalesQoQPercent"])
        _assert_factor(result.sales_yoy_percent, expected["SalesYoYPercent"])
        _assert_factor(result.net_income_qoq_percent, expected["NetIncomeQoQPercent"])
        _assert_factor(result.net_income_yoy_percent, expected["NetIncomeYoYPercent"])
        _assert_factor(
            result.trailing_operating_cash_flow_eok_krw,
            expected["TrailingOperatingCashFlowEokKRW"],
        )
        _assert_factor(
            result.trailing_net_income_eok_krw,
            expected["TrailingNetIncomeEokKRW"],
        )
