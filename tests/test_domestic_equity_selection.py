from dataclasses import replace
from datetime import datetime, timedelta, timezone

import pytest

from stockexercise.domestic_equity_selection import (
    DomesticEquitySelectionCandidate,
    DomesticEquitySelectionConfig,
    select_domestic_equities,
)

SELECTION_AT = datetime(2026, 9, 30, 18, 0, tzinfo=timezone(timedelta(hours=9)))
AVAILABLE_AT = datetime(2026, 9, 30, 17, 0, tzinfo=timezone(timedelta(hours=9)))


def _candidate(
    stock_code: str = "123456", **changes: object
) -> DomesticEquitySelectionCandidate:
    candidate = DomesticEquitySelectionCandidate(
        stock_code=stock_code,
        market="KOSPI",
        data_available_at=AVAILABLE_AT,
        market_cap_won=100_000_000_000.0,
        per=5.0,
        pcr=4.0,
        psr=0.5,
        gross_profit_to_assets_ratio=0.25,
    )
    return replace(candidate, **changes)


def _config(
    selected_count: int = 1, **changes: object
) -> DomesticEquitySelectionConfig:
    config = DomesticEquitySelectionConfig(
        selection_at=SELECTION_AT,
        selected_count=selected_count,
    )
    return replace(config, **changes)


def test_competition_rank_and_stock_code_tie_break() -> None:
    candidates = [
        _candidate("100003", market_cap_won=100.0, per=1.0, pcr=1.0, psr=1.0),
        _candidate("100001", market_cap_won=100.0, per=1.0, pcr=1.0, psr=1.0),
        _candidate("100002", market_cap_won=200.0, per=2.0, pcr=2.0, psr=1.0),
    ]

    result = select_domestic_equities(candidates, _config(selected_count=3))

    assert [row.market_cap_rank for row in result.ranking] == [1, 1, 3]
    assert result.selected_stock_codes == ("100001", "100003", "100002")


def test_all_applicable_exclusion_reasons_are_preserved() -> None:
    candidate = _candidate(
        per=-1.0,
        psr=None,
        data_available_at=SELECTION_AT + timedelta(minutes=1),
    )

    result = select_domestic_equities([candidate], _config())

    assert result.ranking == ()
    assert result.excluded[0].reasons == (
        "NOT_YET_AVAILABLE",
        "NONPOSITIVE_PER",
        "MISSING_PSR",
    )
    assert result.shortfall == 1


def test_eligible_count_shortfall_selects_every_eligible_candidate() -> None:
    candidates = [_candidate("100001"), _candidate("100002", per=6.0)]

    result = select_domestic_equities(candidates, _config(selected_count=3))

    assert result.selected_stock_codes == ("100001", "100002")
    assert result.eligible_count == 2
    assert result.actual_selected_count == 2
    assert result.requested_count == 3
    assert result.shortfall == 1


@pytest.mark.parametrize(
    ("candidates", "config", "message"),
    [
        ([], _config(), "candidates must not be empty"),
        ([_candidate("12345")], _config(), "six-digit numeric string"),
        ([_candidate(market="KONEX")], _config(), "market must be KOSPI or KOSDAQ"),
        (
            [_candidate(data_available_at=datetime(2026, 9, 30, 17, 0))],
            _config(),
            "data_available_at must be timezone-aware",
        ),
        (
            [_candidate()],
            _config(selection_at=datetime(2026, 9, 30, 18, 0)),
            "selection_at must be timezone-aware",
        ),
        ([_candidate(market_cap_won=float("nan"))], _config(), "must be finite"),
        ([_candidate(per="5")], _config(), "must be a real number or None"),
        ([_candidate()], _config(selected_count=0), "selected_count must be positive"),
        ([_candidate()], _config(selected_count=True), "selected_count must be an integer"),
    ],
)
def test_structural_contract_violations_are_rejected(
    candidates: list[DomesticEquitySelectionCandidate],
    config: DomesticEquitySelectionConfig,
    message: str,
) -> None:
    with pytest.raises(ValueError, match=message):
        select_domestic_equities(candidates, config)


def test_duplicate_stock_code_is_rejected() -> None:
    with pytest.raises(ValueError, match="duplicate stock_code: 123456"):
        select_domestic_equities([_candidate(), _candidate()], _config())
