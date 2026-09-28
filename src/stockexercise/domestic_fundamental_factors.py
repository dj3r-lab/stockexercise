"""Domestic-equity fundamental factor compatibility calculations."""

from __future__ import annotations

from dataclasses import dataclass
from math import isfinite


@dataclass(frozen=True, slots=True)
class DomesticFundamentalFactorInput:
    """Named numeric inputs for the Gate-D-approved primary calculation path."""

    market_cap_won: float
    operating_cash_flow_4qtr_eok_krw: float
    operating_cash_flow_3qtr_eok_krw: float
    operating_cash_flow_2qtr_eok_krw: float
    operating_cash_flow_1qtr_eok_krw: float
    sales_5qtr_eok_krw: float
    sales_4qtr_eok_krw: float
    sales_3qtr_eok_krw: float
    sales_2qtr_eok_krw: float
    sales_1qtr_eok_krw: float
    gross_profit_4qtr_eok_krw: float
    gross_profit_3qtr_eok_krw: float
    gross_profit_2qtr_eok_krw: float
    gross_profit_1qtr_eok_krw: float
    net_income_5qtr_eok_krw: float
    net_income_4qtr_eok_krw: float
    net_income_3qtr_eok_krw: float
    net_income_2qtr_eok_krw: float
    net_income_1qtr_eok_krw: float
    total_assets_1qtr_eok_krw: float


@dataclass(frozen=True, slots=True)
class DomesticFundamentalFactorResult:
    """Gate-D-approved outputs with misleading legacy labels made explicit."""

    per: float
    legacy_market_cap_to_assets_ratio: float
    pcr: float
    psr: float
    legacy_trailing_net_income_to_assets_percent: float
    gross_profit_to_assets_ratio: float
    sales_qoq_percent: float
    sales_yoy_percent: float
    net_income_qoq_percent: float
    net_income_yoy_percent: float
    trailing_operating_cash_flow_eok_krw: float
    trailing_net_income_eok_krw: float


_INPUT_FIELDS = (
    "market_cap_won",
    "operating_cash_flow_4qtr_eok_krw",
    "operating_cash_flow_3qtr_eok_krw",
    "operating_cash_flow_2qtr_eok_krw",
    "operating_cash_flow_1qtr_eok_krw",
    "sales_5qtr_eok_krw",
    "sales_4qtr_eok_krw",
    "sales_3qtr_eok_krw",
    "sales_2qtr_eok_krw",
    "sales_1qtr_eok_krw",
    "gross_profit_4qtr_eok_krw",
    "gross_profit_3qtr_eok_krw",
    "gross_profit_2qtr_eok_krw",
    "gross_profit_1qtr_eok_krw",
    "net_income_5qtr_eok_krw",
    "net_income_4qtr_eok_krw",
    "net_income_3qtr_eok_krw",
    "net_income_2qtr_eok_krw",
    "net_income_1qtr_eok_krw",
    "total_assets_1qtr_eok_krw",
)
_EOK_KRW_TO_KRW = 100_000_000.0


def _validate_finite_inputs(inputs: DomesticFundamentalFactorInput) -> None:
    for field_name in _INPUT_FIELDS:
        value = getattr(inputs, field_name)
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise ValueError(f"{field_name} must be a real number")
        if not isfinite(value):
            raise ValueError(f"{field_name} must be finite")


def _require_nonzero(name: str, value: float) -> None:
    if value == 0:
        raise ValueError(f"{name} must be non-zero")


def calculate_domestic_fundamental_factors(
    inputs: DomesticFundamentalFactorInput,
) -> DomesticFundamentalFactorResult:
    """Calculate the frozen Gate-C primary-path legacy factor semantics."""

    _validate_finite_inputs(inputs)

    # The historical helper emitted trailing values in newest-to-oldest addition order.
    trailing_operating_cash_flow = (
        inputs.operating_cash_flow_1qtr_eok_krw
        + inputs.operating_cash_flow_2qtr_eok_krw
        + inputs.operating_cash_flow_3qtr_eok_krw
        + inputs.operating_cash_flow_4qtr_eok_krw
    )
    trailing_net_income = (
        inputs.net_income_1qtr_eok_krw
        + inputs.net_income_2qtr_eok_krw
        + inputs.net_income_3qtr_eok_krw
        + inputs.net_income_4qtr_eok_krw
    )

    # Ratio helpers used oldest-to-newest addition order in the legacy source.
    ratio_operating_cash_flow = (
        inputs.operating_cash_flow_4qtr_eok_krw
        + inputs.operating_cash_flow_3qtr_eok_krw
        + inputs.operating_cash_flow_2qtr_eok_krw
        + inputs.operating_cash_flow_1qtr_eok_krw
    )
    ratio_net_income = (
        inputs.net_income_4qtr_eok_krw
        + inputs.net_income_3qtr_eok_krw
        + inputs.net_income_2qtr_eok_krw
        + inputs.net_income_1qtr_eok_krw
    )
    ratio_sales = (
        inputs.sales_4qtr_eok_krw
        + inputs.sales_3qtr_eok_krw
        + inputs.sales_2qtr_eok_krw
        + inputs.sales_1qtr_eok_krw
    )
    gross_profit = (
        inputs.gross_profit_1qtr_eok_krw
        + inputs.gross_profit_2qtr_eok_krw
        + inputs.gross_profit_3qtr_eok_krw
        + inputs.gross_profit_4qtr_eok_krw
    )

    _require_nonzero("sales_2qtr_eok_krw", inputs.sales_2qtr_eok_krw)
    _require_nonzero("sales_5qtr_eok_krw", inputs.sales_5qtr_eok_krw)
    _require_nonzero("net_income_2qtr_eok_krw", inputs.net_income_2qtr_eok_krw)
    _require_nonzero("net_income_5qtr_eok_krw", inputs.net_income_5qtr_eok_krw)
    _require_nonzero("trailing operating cash flow", ratio_operating_cash_flow)
    _require_nonzero("trailing net income", ratio_net_income)
    _require_nonzero("trailing sales", ratio_sales)
    _require_nonzero("total_assets_1qtr_eok_krw", inputs.total_assets_1qtr_eok_krw)

    sales_qoq = (
        100
        * (inputs.sales_1qtr_eok_krw - inputs.sales_2qtr_eok_krw)
        / inputs.sales_2qtr_eok_krw
    )
    sales_yoy = (
        100
        * (inputs.sales_1qtr_eok_krw - inputs.sales_5qtr_eok_krw)
        / inputs.sales_5qtr_eok_krw
    )
    net_income_qoq = (
        100
        * (inputs.net_income_1qtr_eok_krw - inputs.net_income_2qtr_eok_krw)
        / inputs.net_income_2qtr_eok_krw
    )
    net_income_yoy = (
        100
        * (inputs.net_income_1qtr_eok_krw - inputs.net_income_5qtr_eok_krw)
        / inputs.net_income_5qtr_eok_krw
    )

    per = inputs.market_cap_won / (_EOK_KRW_TO_KRW * ratio_net_income)
    legacy_market_cap_to_assets_ratio = inputs.market_cap_won / (
        _EOK_KRW_TO_KRW * inputs.total_assets_1qtr_eok_krw
    )
    pcr = inputs.market_cap_won / (_EOK_KRW_TO_KRW * ratio_operating_cash_flow)
    psr = inputs.market_cap_won / (_EOK_KRW_TO_KRW * ratio_sales)
    legacy_trailing_net_income_to_assets_percent = (
        100 * ratio_net_income / inputs.total_assets_1qtr_eok_krw
    )
    gross_profit_to_assets_ratio = gross_profit / inputs.total_assets_1qtr_eok_krw

    return DomesticFundamentalFactorResult(
        per=per,
        legacy_market_cap_to_assets_ratio=legacy_market_cap_to_assets_ratio,
        pcr=pcr,
        psr=psr,
        legacy_trailing_net_income_to_assets_percent=(
            legacy_trailing_net_income_to_assets_percent
        ),
        gross_profit_to_assets_ratio=gross_profit_to_assets_ratio,
        sales_qoq_percent=sales_qoq,
        sales_yoy_percent=sales_yoy,
        net_income_qoq_percent=net_income_qoq,
        net_income_yoy_percent=net_income_yoy,
        trailing_operating_cash_flow_eok_krw=trailing_operating_cash_flow,
        trailing_net_income_eok_krw=trailing_net_income,
    )
