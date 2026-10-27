"""Synthetic factor-to-selection integration contract; not historical/PIT proof."""

from dataclasses import replace
from datetime import datetime, timedelta, timezone

import pytest

from stockexercise.domestic_equity_selection import (
    DomesticEquitySelectionCandidate,
    DomesticEquitySelectionConfig,
    select_domestic_equities,
)
from stockexercise.domestic_fundamental_factors import (
    DomesticFundamentalFactorInput,
    calculate_domestic_fundamental_factors,
)

KST = timezone(timedelta(hours=9))
SELECTION_AT = datetime(2026, 9, 30, 18, 0, tzinfo=KST)
AVAILABLE_AT = datetime(2026, 9, 30, 17, 0, tzinfo=KST)


def _fundamental_input(
    market_cap_won: float, *, last_quarter_net_income: float = 4.0
) -> DomesticFundamentalFactorInput:
    # Every field below is synthetic. Monetary statements use 100 million KRW units;
    # market_cap_won uses KRW. No historical availability is inferred.
    return DomesticFundamentalFactorInput(
        market_cap_won=market_cap_won,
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
        net_income_1qtr_eok_krw=last_quarter_net_income,
        total_assets_1qtr_eok_krw=200.0,
    )


def _candidate(
    stock_code: str,
    market: str,
    market_cap_won: float,
    *,
    last_quarter_net_income: float = 4.0,
    available_at: datetime = AVAILABLE_AT,
) -> DomesticEquitySelectionCandidate:
    inputs = _fundamental_input(
        market_cap_won, last_quarter_net_income=last_quarter_net_income
    )
    factors = calculate_domestic_fundamental_factors(inputs)
    # The calculation result does not carry security identity or availability:
    # these must be supplied and validated by an upstream source in real research.
    return DomesticEquitySelectionCandidate(
        stock_code=stock_code,
        market=market,
        data_available_at=available_at,
        market_cap_won=inputs.market_cap_won,
        per=factors.per,
        pcr=factors.pcr,
        psr=factors.psr,
        gross_profit_to_assets_ratio=factors.gross_profit_to_assets_ratio,
    )


def _universe() -> list[DomesticEquitySelectionCandidate]:
    return [
        _candidate("100003", "KOSPI", 3_000_000_000.0),
        _candidate("100001", "KOSPI", 1_000_000_000.0),
        _candidate("100002", "KOSDAQ", 2_000_000_000.0),
        _candidate("100004", "KOSDAQ", 1_500_000_000.0, last_quarter_net_income=-20.0),
        _candidate(
            "100005", "KOSDAQ", 500_000_000.0,
            available_at=SELECTION_AT + timedelta(minutes=1),
        ),
    ]


def test_factor_output_enters_joint_market_selection_with_expected_ranks() -> None:
    result = select_domestic_equities(
        _universe(), DomesticEquitySelectionConfig(selection_at=SELECTION_AT, selected_count=2)
    )

    assert result.selected_stock_codes == ("100001", "100002")
    assert result.eligible_count == 3
    assert result.excluded_count == 2
    assert result.shortfall == 0
    assert [row.stock_code for row in result.ranking] == ["100001", "100002", "100003"]
    assert [row.composite_rank_sum for row in result.ranking] == [5, 9, 13]
    assert [row.market_cap_rank for row in result.ranking] == [1, 2, 3]
    assert [row.gpa_rank for row in result.ranking] == [1, 1, 1]
    assert [(row.stock_code, row.reasons) for row in result.excluded] == [
        ("100004", ("NONPOSITIVE_PER",)),
        ("100005", ("NOT_YET_AVAILABLE",)),
    ]

    reversed_result = select_domestic_equities(
        list(reversed(_universe())),
        DomesticEquitySelectionConfig(selection_at=SELECTION_AT, selected_count=2),
    )
    assert reversed_result == result


def test_krw_market_cap_and_financial_100m_krw_units_cross_boundary() -> None:
    original = _fundamental_input(1_000_000_000.0)
    factors = calculate_domestic_fundamental_factors(original)
    assert factors.per == pytest.approx(1.0)
    assert factors.pcr == pytest.approx(1.0)
    assert factors.psr == pytest.approx(0.02)
    assert factors.gross_profit_to_assets_ratio == pytest.approx(0.5)

    # A mislabeled source amount amplified by 1,000 passes numeric type checks;
    # the factor API cannot infer the unit from a float. This must be checked upstream.
    wrong_units = calculate_domestic_fundamental_factors(
        replace(original, market_cap_won=1_000_000_000_000.0)
    )
    assert wrong_units.per == pytest.approx(1_000.0)
    assert wrong_units.psr == pytest.approx(20.0)


def test_missing_input_is_not_silently_treated_as_a_valid_factor() -> None:
    with pytest.raises(ValueError, match="market_cap_won must be a real number"):
        calculate_domestic_fundamental_factors(
            replace(_fundamental_input(1_000_000_000.0), market_cap_won=None)
        )

    candidate = _candidate("100001", "KOSPI", 1_000_000_000.0)
    # Explicit nullable candidate fields are a separate selector-level contract.
    result = select_domestic_equities(
        [replace(candidate, psr=None)],
        DomesticEquitySelectionConfig(selection_at=SELECTION_AT, selected_count=1),
    )
    assert result.selected_stock_codes == ()
    assert result.excluded[0].reasons == ("MISSING_PSR",)
    assert result.shortfall == 1


def test_synthetic_availability_must_be_timezone_aware() -> None:
    candidate = _candidate("100001", "KOSPI", 1_000_000_000.0)
    with pytest.raises(ValueError, match="data_available_at must be timezone-aware"):
        select_domestic_equities(
            [replace(candidate, data_available_at=AVAILABLE_AT.replace(tzinfo=None))],
            DomesticEquitySelectionConfig(selection_at=SELECTION_AT, selected_count=1),
        )
