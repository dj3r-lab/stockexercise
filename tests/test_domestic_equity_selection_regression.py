import csv
import json
from datetime import datetime
from pathlib import Path

from stockexercise.domestic_equity_selection import (
    DomesticEquitySelectionCandidate,
    DomesticEquitySelectionConfig,
    select_domestic_equities,
)

FIXTURE_DIR = Path(__file__).parent / "fixtures" / "domestic_equity_selection"


def _read_csv(name: str) -> list[dict[str, str]]:
    with (FIXTURE_DIR / name).open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def _optional_float(value: str) -> float | None:
    return None if value == "" else float(value)


def _load_candidates() -> list[DomesticEquitySelectionCandidate]:
    return [
        DomesticEquitySelectionCandidate(
            stock_code=row["StockCode"],
            market=row["Market"],
            data_available_at=datetime.fromisoformat(row["DataAvailableAt"]),
            market_cap_won=_optional_float(row["MarketCapWon"]),
            per=_optional_float(row["PER"]),
            pcr=_optional_float(row["PCR"]),
            psr=_optional_float(row["PSR"]),
            gross_profit_to_assets_ratio=_optional_float(
                row["GrossProfitToAssetsRatio"]
            ),
        )
        for row in _read_csv("input.csv")
    ]


def _load_config() -> DomesticEquitySelectionConfig:
    with (FIXTURE_DIR / "metadata.json").open(encoding="utf-8") as handle:
        metadata = json.load(handle)
    config = metadata["selection_config"]
    return DomesticEquitySelectionConfig(
        selection_at=datetime.fromisoformat(config["selection_at"]),
        selected_count=config["selected_count"],
    )


def _assert_fixture_result(
    candidates: list[DomesticEquitySelectionCandidate],
) -> None:
    result = select_domestic_equities(candidates, _load_config())
    expected_ranking = _read_csv("expected_ranking.csv")
    expected_exclusions = _read_csv("expected_exclusions.csv")

    assert result.eligible_count == 6
    assert result.excluded_count == 3
    assert result.actual_selected_count == 3
    assert result.shortfall == 0
    assert result.selected_stock_codes == ("990002", "990004", "990006")

    assert len(result.ranking) == len(expected_ranking)
    for actual, expected in zip(result.ranking, expected_ranking, strict=True):
        assert actual.stock_code == expected["StockCode"]
        assert actual.market == expected["Market"]
        assert actual.market_cap_rank == int(expected["MarketCapRank"])
        assert actual.per_rank == int(expected["PERRank"])
        assert actual.pcr_rank == int(expected["PCRRank"])
        assert actual.psr_rank == int(expected["PSRRank"])
        assert actual.gpa_rank == int(expected["GPARank"])
        assert actual.composite_rank_sum == int(expected["CompositeRankSum"])
        assert actual.selected is (expected["Selected"] == "true")

    flattened_exclusions = [
        (excluded.stock_code, reason)
        for excluded in result.excluded
        for reason in excluded.reasons
    ]
    assert flattened_exclusions == [
        (row["StockCode"], row["Reason"]) for row in expected_exclusions
    ]


def test_approved_redesign_fixture() -> None:
    _assert_fixture_result(_load_candidates())


def test_fixture_result_is_invariant_to_input_order() -> None:
    _assert_fixture_result(list(reversed(_load_candidates())))
