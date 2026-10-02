"""Deterministic domestic-equity cross-sectional stock selection."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from datetime import datetime
from math import isfinite

_ALLOWED_MARKETS = frozenset({"KOSPI", "KOSDAQ"})


@dataclass(frozen=True, slots=True)
class DomesticEquitySelectionCandidate:
    """Point-in-time candidate values used by the domestic-equity selector."""

    stock_code: str
    market: str
    data_available_at: datetime
    market_cap_won: float | None
    per: float | None
    pcr: float | None
    psr: float | None
    gross_profit_to_assets_ratio: float | None


@dataclass(frozen=True, slots=True)
class DomesticEquitySelectionConfig:
    """Explicit selection instant and requested number of stocks."""

    selection_at: datetime
    selected_count: int


@dataclass(frozen=True, slots=True)
class DomesticEquityRankedCandidate:
    """Eligible candidate with deterministic component and composite ranks."""

    stock_code: str
    market: str
    market_cap_rank: int
    per_rank: int
    pcr_rank: int
    psr_rank: int
    gpa_rank: int
    composite_rank_sum: int
    selected: bool


@dataclass(frozen=True, slots=True)
class DomesticEquityExcludedCandidate:
    """Candidate excluded from ranking together with all applicable reasons."""

    stock_code: str
    market: str
    reasons: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class DomesticEquitySelectionResult:
    """Ranked universe, exclusions, selected codes, and requested-count shortfall."""

    ranking: tuple[DomesticEquityRankedCandidate, ...]
    excluded: tuple[DomesticEquityExcludedCandidate, ...]
    selected_stock_codes: tuple[str, ...]
    eligible_count: int
    excluded_count: int
    requested_count: int
    actual_selected_count: int
    shortfall: int


def _require_aware_datetime(name: str, value: datetime) -> None:
    if not isinstance(value, datetime):
        raise ValueError(f"{name} must be a datetime")
    if value.tzinfo is None or value.utcoffset() is None:
        raise ValueError(f"{name} must be timezone-aware")


def _validate_optional_number(name: str, value: float | None) -> None:
    if value is None:
        return
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name} must be a real number or None")
    if not isfinite(value):
        raise ValueError(f"{name} must be finite when provided")


def _validate_config(config: DomesticEquitySelectionConfig) -> None:
    _require_aware_datetime("selection_at", config.selection_at)
    if isinstance(config.selected_count, bool) or not isinstance(config.selected_count, int):
        raise ValueError("selected_count must be an integer")
    if config.selected_count <= 0:
        raise ValueError("selected_count must be positive")


def _validate_candidate_structure(candidate: DomesticEquitySelectionCandidate) -> None:
    if not isinstance(candidate.stock_code, str) or not (
        len(candidate.stock_code) == 6 and candidate.stock_code.isdigit()
    ):
        raise ValueError("stock_code must be a six-digit numeric string")
    if candidate.market not in _ALLOWED_MARKETS:
        raise ValueError("market must be KOSPI or KOSDAQ")
    _require_aware_datetime("data_available_at", candidate.data_available_at)

    for field_name in (
        "market_cap_won",
        "per",
        "pcr",
        "psr",
        "gross_profit_to_assets_ratio",
    ):
        _validate_optional_number(field_name, getattr(candidate, field_name))


def _exclusion_reasons(
    candidate: DomesticEquitySelectionCandidate,
    *,
    selection_at: datetime,
) -> tuple[str, ...]:
    reasons: list[str] = []

    if candidate.data_available_at > selection_at:
        reasons.append("NOT_YET_AVAILABLE")

    field_rules = (
        ("market_cap_won", "MARKET_CAP"),
        ("per", "PER"),
        ("pcr", "PCR"),
        ("psr", "PSR"),
        ("gross_profit_to_assets_ratio", "GPA"),
    )
    for field_name, reason_suffix in field_rules:
        value = getattr(candidate, field_name)
        if value is None:
            reasons.append(f"MISSING_{reason_suffix}")
        elif value <= 0:
            reasons.append(f"NONPOSITIVE_{reason_suffix}")

    return tuple(reasons)


def _competition_ranks(
    candidates: Sequence[DomesticEquitySelectionCandidate],
    field_name: str,
    *,
    descending: bool,
) -> dict[str, int]:
    values = sorted(
        (getattr(candidate, field_name) for candidate in candidates),
        reverse=descending,
    )
    rank_by_value: dict[float, int] = {}
    for position, value in enumerate(values, start=1):
        if value is None:  # Defensive: excluded candidates never reach this helper.
            raise RuntimeError(f"eligible candidate has missing {field_name}")
        rank_by_value.setdefault(value, position)

    return {
        candidate.stock_code: rank_by_value[getattr(candidate, field_name)]
        for candidate in candidates
    }


def select_domestic_equities(
    candidates: Sequence[DomesticEquitySelectionCandidate],
    config: DomesticEquitySelectionConfig,
) -> DomesticEquitySelectionResult:
    """Select stocks under the approved renewal domestic-equity ranking contract."""

    _validate_config(config)
    candidate_list = tuple(candidates)
    if not candidate_list:
        raise ValueError("candidates must not be empty")

    seen_stock_codes: set[str] = set()
    for candidate in candidate_list:
        _validate_candidate_structure(candidate)
        if candidate.stock_code in seen_stock_codes:
            raise ValueError(f"duplicate stock_code: {candidate.stock_code}")
        seen_stock_codes.add(candidate.stock_code)

    eligible: list[DomesticEquitySelectionCandidate] = []
    excluded: list[DomesticEquityExcludedCandidate] = []
    for candidate in candidate_list:
        reasons = _exclusion_reasons(candidate, selection_at=config.selection_at)
        if reasons:
            excluded.append(
                DomesticEquityExcludedCandidate(
                    stock_code=candidate.stock_code,
                    market=candidate.market,
                    reasons=reasons,
                )
            )
        else:
            eligible.append(candidate)

    market_cap_ranks = _competition_ranks(eligible, "market_cap_won", descending=False)
    per_ranks = _competition_ranks(eligible, "per", descending=False)
    pcr_ranks = _competition_ranks(eligible, "pcr", descending=False)
    psr_ranks = _competition_ranks(eligible, "psr", descending=False)
    gpa_ranks = _competition_ranks(
        eligible,
        "gross_profit_to_assets_ratio",
        descending=True,
    )

    score_rows: list[
        tuple[DomesticEquitySelectionCandidate, int, int, int, int, int, int]
    ] = []
    for candidate in eligible:
        market_cap_rank = market_cap_ranks[candidate.stock_code]
        per_rank = per_ranks[candidate.stock_code]
        pcr_rank = pcr_ranks[candidate.stock_code]
        psr_rank = psr_ranks[candidate.stock_code]
        gpa_rank = gpa_ranks[candidate.stock_code]
        composite_rank_sum = (
            market_cap_rank + per_rank + pcr_rank + psr_rank + gpa_rank
        )
        score_rows.append(
            (
                candidate,
                market_cap_rank,
                per_rank,
                pcr_rank,
                psr_rank,
                gpa_rank,
                composite_rank_sum,
            )
        )

    score_rows.sort(key=lambda row: (row[6], row[0].stock_code))
    actual_selected_count = min(config.selected_count, len(score_rows))

    ranking = tuple(
        DomesticEquityRankedCandidate(
            stock_code=candidate.stock_code,
            market=candidate.market,
            market_cap_rank=market_cap_rank,
            per_rank=per_rank,
            pcr_rank=pcr_rank,
            psr_rank=psr_rank,
            gpa_rank=gpa_rank,
            composite_rank_sum=composite_rank_sum,
            selected=position <= actual_selected_count,
        )
        for position, (
            candidate,
            market_cap_rank,
            per_rank,
            pcr_rank,
            psr_rank,
            gpa_rank,
            composite_rank_sum,
        ) in enumerate(score_rows, start=1)
    )
    selected_stock_codes = tuple(row.stock_code for row in ranking if row.selected)

    excluded.sort(key=lambda row: row.stock_code)

    return DomesticEquitySelectionResult(
        ranking=ranking,
        excluded=tuple(excluded),
        selected_stock_codes=selected_stock_codes,
        eligible_count=len(ranking),
        excluded_count=len(excluded),
        requested_count=config.selected_count,
        actual_selected_count=actual_selected_count,
        shortfall=max(config.selected_count - actual_selected_count, 0),
    )
