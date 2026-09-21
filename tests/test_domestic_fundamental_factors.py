from dataclasses import replace

import pytest

from stockexercise.domestic_fundamental_factors import (
    DomesticFundamentalFactorInput,
    calculate_domestic_fundamental_factors,
)


def _sample_input() -> DomesticFundamentalFactorInput:
    return DomesticFundamentalFactorInput(
        market_cap_won=1_000_000_000.0,
        operating_cash_flow_4qtr_eok_krw=1.0,
        operating_cash_flow_3qtr_eok_krw=2.0,
        operating_cash_flow_2qtr_eok_krw=3.0,
        operating_cash_flow_1qtr_eok_krw=4.0,
        sales_5qtr_eok_krw=100.0,
        sales_4qtr_eok_krw=110.0,
        sales_3qtr_eok_krw=120.0,
        sales_2qtr_eok_krw=130.0,
        sales_1qtr_eok_krw=140.0,
        gross_profit_4qtr_eok_krw=10.0,
        gross_profit_3qtr_eok_krw=20.0,
        gross_profit_2qtr_eok_krw=30.0,
        gross_profit_1qtr_eok_krw=40.0,
        net_income_5qtr_eok_krw=0.5,
        net_income_4qtr_eok_krw=1.0,
        net_income_3qtr_eok_krw=2.0,
        net_income_2qtr_eok_krw=3.0,
        net_income_1qtr_eok_krw=4.0,
        total_assets_1qtr_eok_krw=200.0,
    )


def test_primary_path_formulas_and_explicit_legacy_names() -> None:
    result = calculate_domestic_fundamental_factors(_sample_input())

    assert result.trailing_operating_cash_flow_eok_krw == 10.0
    assert result.trailing_net_income_eok_krw == 10.0
    assert result.sales_qoq_percent == pytest.approx(100 * 10 / 130)
    assert result.sales_yoy_percent == 40.0
    assert result.net_income_qoq_percent == pytest.approx(100 / 3)
    assert result.net_income_yoy_percent == 700.0

    assert result.per == 1.0
    assert result.pcr == 1.0
    assert result.psr == 0.02
    assert result.legacy_market_cap_to_assets_ratio == 0.05
    assert result.legacy_trailing_net_income_to_assets_percent == 5.0
    assert result.gross_profit_to_assets_ratio == 0.5

    assert not hasattr(result, "pbr")
    assert not hasattr(result, "roe")


def test_nonfinite_and_non_numeric_inputs_are_rejected() -> None:
    inputs = _sample_input()

    with pytest.raises(ValueError, match="market_cap_won must be finite"):
        calculate_domestic_fundamental_factors(
            replace(inputs, market_cap_won=float("nan"))
        )

    with pytest.raises(ValueError, match="sales_1qtr_eok_krw must be finite"):
        calculate_domestic_fundamental_factors(
            replace(inputs, sales_1qtr_eok_krw=float("inf"))
        )

    with pytest.raises(ValueError, match="must be a real number"):
        calculate_domestic_fundamental_factors(
            replace(inputs, total_assets_1qtr_eok_krw="200")  # type: ignore[arg-type]
        )


@pytest.mark.parametrize(
    ("replacement", "message"),
    [
        ({"sales_2qtr_eok_krw": 0.0}, "sales_2qtr_eok_krw"),
        ({"sales_5qtr_eok_krw": 0.0}, "sales_5qtr_eok_krw"),
        ({"net_income_2qtr_eok_krw": 0.0}, "net_income_2qtr_eok_krw"),
        ({"net_income_5qtr_eok_krw": 0.0}, "net_income_5qtr_eok_krw"),
        (
            {
                "operating_cash_flow_4qtr_eok_krw": 1.0,
                "operating_cash_flow_3qtr_eok_krw": -1.0,
                "operating_cash_flow_2qtr_eok_krw": 2.0,
                "operating_cash_flow_1qtr_eok_krw": -2.0,
            },
            "trailing operating cash flow",
        ),
        (
            {
                "net_income_4qtr_eok_krw": 1.0,
                "net_income_3qtr_eok_krw": -1.0,
                "net_income_2qtr_eok_krw": 2.0,
                "net_income_1qtr_eok_krw": -2.0,
            },
            "trailing net income",
        ),
        (
            {
                "sales_4qtr_eok_krw": 1.0,
                "sales_3qtr_eok_krw": -1.0,
                "sales_2qtr_eok_krw": 2.0,
                "sales_1qtr_eok_krw": -2.0,
            },
            "trailing sales",
        ),
        ({"total_assets_1qtr_eok_krw": 0.0}, "total_assets_1qtr_eok_krw"),
    ],
)
def test_required_zero_denominators_are_rejected(
    replacement: dict[str, float],
    message: str,
) -> None:
    with pytest.raises(ValueError, match=message):
        calculate_domestic_fundamental_factors(replace(_sample_input(), **replacement))
