"""Target-local, seeded constrained search over aligned strategy equity curves.

The candidate evaluator retains the legacy integer composite-equity convention;
the sampling distribution, data validation, and post-selection semantics follow
the approved sixteenth-target Gate D redesign, not a historical search replay.
"""

from __future__ import annotations

import math
import random
from collections.abc import Sequence
from dataclasses import dataclass
from datetime import date, datetime

from stockexercise.metrics import calendar_cagr, running_peak_mdd


@dataclass(frozen=True, slots=True)
class PortfolioSearchConfig:
    seed: int  # No implicit historical seed exists.
    trials: int = 1_751
    cagr_floor: float = 0.543
    initial_asset: int = 250_000


@dataclass(frozen=True, slots=True)
class PortfolioEquityCurve:
    name: str
    dates: tuple[date, ...]
    assets: tuple[float, ...]


@dataclass(frozen=True, slots=True)
class PortfolioSearchCandidate:
    trial: int
    weights: tuple[float, ...]
    final_asset: int
    cagr: float
    daily_std: float
    mdd_percent: float
    eligible: bool


@dataclass(frozen=True, slots=True)
class PortfolioSearchPoint:
    date: date
    asset: int
    daily_return: float | None
    running_peak: int
    worst_mdd_percent: float


@dataclass(frozen=True, slots=True)
class PortfolioSearchResult:
    candidates: tuple[PortfolioSearchCandidate, ...]
    selected_candidate: PortfolioSearchCandidate
    selected_points: tuple[PortfolioSearchPoint, ...]
    eligible_count: int
    max_sampled_cagr: float

    @property
    def selected_trial(self) -> int:
        return self.selected_candidate.trial

    @property
    def selected_weights(self) -> tuple[float, ...]:
        return self.selected_candidate.weights


class NoEligiblePortfolioError(ValueError):
    """No candidate among the explicit number of seeded trials reached the floor."""

    def __init__(self, trials: int, cagr_floor: float, max_sampled_cagr: float) -> None:
        self.trials = trials
        self.cagr_floor = cagr_floor
        self.max_sampled_cagr = max_sampled_cagr
        super().__init__(
            "no eligible portfolio: "
            f"trials={trials}, cagr_floor={cagr_floor!r}, "
            f"max_sampled_cagr={max_sampled_cagr!r}"
        )


def _validate_config(config: PortfolioSearchConfig) -> None:
    if isinstance(config.seed, bool) or not isinstance(config.seed, int):
        raise ValueError("seed must be an explicitly supplied integer")
    if (
        isinstance(config.trials, bool)
        or not isinstance(config.trials, int)
        or config.trials < 1
    ):
        raise ValueError("trials must be a positive integer")
    if (
        isinstance(config.cagr_floor, bool)
        or not isinstance(config.cagr_floor, (int, float))
        or not math.isfinite(config.cagr_floor)
    ):
        raise ValueError("cagr_floor must be a finite number")
    if (
        isinstance(config.initial_asset, bool)
        or not isinstance(config.initial_asset, int)
        or config.initial_asset <= 0
    ):
        raise ValueError("initial_asset must be a positive integer")


def _validate_curves(
    curves: Sequence[PortfolioEquityCurve], config: PortfolioSearchConfig
) -> None:
    if len(curves) < 2:
        raise ValueError("at least two equity curves are required")

    reference_dates: tuple[date, ...] | None = None
    names: set[str] = set()
    for curve in curves:
        if not isinstance(curve, PortfolioEquityCurve):
            raise ValueError("each curve must be a PortfolioEquityCurve")
        if not isinstance(curve.name, str) or not curve.name.strip():
            raise ValueError("curve names must be non-empty strings")
        if curve.name in names:
            raise ValueError(f"duplicate curve name: {curve.name}")
        names.add(curve.name)

        if len(curve.dates) < 2 or len(curve.assets) < 2:
            raise ValueError(f"curve {curve.name}: at least two observations are required")
        if len(curve.dates) != len(curve.assets):
            raise ValueError(f"curve {curve.name}: date/asset length mismatch")
        previous_date: date | None = None
        for timestamp in curve.dates:
            if not isinstance(timestamp, date) or isinstance(timestamp, datetime):
                raise ValueError(f"curve {curve.name}: dates must be calendar dates")
            if previous_date is not None and timestamp <= previous_date:
                raise ValueError(
                    f"curve {curve.name}: dates must be strictly increasing and unique"
                )
            previous_date = timestamp
        if reference_dates is None:
            reference_dates = tuple(curve.dates)
        elif tuple(curve.dates) != reference_dates:
            raise ValueError(f"curve {curve.name}: calendar/date-vector mismatch")

        for asset in curve.assets:
            if isinstance(asset, bool) or not isinstance(asset, (int, float)):
                raise ValueError(
                    f"curve {curve.name}: asset values must be positive finite numbers"
                )
            if not math.isfinite(asset) or asset <= 0:
                raise ValueError(
                    f"curve {curve.name}: asset values must be positive finite numbers"
                )
        if curve.assets[0] != config.initial_asset:
            raise ValueError(f"curve {curve.name}: initial capital mismatch")


def _sample_weights(rng: random.Random, count: int) -> tuple[float, ...]:
    """One exchangeable Dirichlet(1,...,1) sample, in input-coordinate order."""
    exponentials = [-math.log1p(-rng.random()) for _ in range(count)]
    total = sum(exponentials)
    if total <= 0:  # All-zero PRNG draws are astronomically unlikely but not impossible.
        raise ValueError("simplex sampler produced zero normalization")
    return tuple(value / total for value in exponentials)


def _equity_for_weights(
    curves: Sequence[PortfolioEquityCurve],
    weights: tuple[float, ...],
    initial_asset: int,
) -> tuple[int, ...]:
    equity = [initial_asset]
    for row_index in range(1, len(curves[0].dates)):
        amount = int(sum(weights[i] * curves[i].assets[row_index] for i in range(len(curves))))
        if amount <= 0:
            raise ValueError(f"computed portfolio asset is non-positive on row {row_index}")
        equity.append(amount)
    return tuple(equity)


def _evaluate_candidate(
    curves: Sequence[PortfolioEquityCurve],
    weights: tuple[float, ...],
    config: PortfolioSearchConfig,
    trial: int,
) -> PortfolioSearchCandidate:
    """Preserved evaluator anchor; independent of the redesigned random sampler."""
    equity = _equity_for_weights(curves, weights, config.initial_asset)
    returns = [
        (equity[i] - equity[i - 1]) / equity[i - 1]
        for i in range(1, len(equity))
    ]
    mean = sum(returns) / len(returns)
    daily_std = math.sqrt(sum((value - mean) ** 2 for value in returns) / len(returns))
    cagr = calendar_cagr(config.initial_asset, equity[-1], curves[0].dates[0], curves[0].dates[-1])
    return PortfolioSearchCandidate(
        trial=trial,
        weights=weights,
        final_asset=equity[-1],
        cagr=cagr,
        daily_std=daily_std,
        mdd_percent=running_peak_mdd(equity),
        eligible=cagr >= config.cagr_floor,
    )


def _selected_points(
    curves: Sequence[PortfolioEquityCurve],
    selected: PortfolioSearchCandidate,
    config: PortfolioSearchConfig,
) -> tuple[PortfolioSearchPoint, ...]:
    equity = _equity_for_weights(curves, selected.weights, config.initial_asset)
    points: list[PortfolioSearchPoint] = []
    peak = 0
    worst_mdd = 0.0
    for index, asset in enumerate(equity):
        if asset >= peak:
            peak = asset
        drawdown = 100 * (asset - peak) / peak
        if drawdown <= worst_mdd:
            worst_mdd = round(drawdown, 2)
        daily_return = None if index == 0 else (asset - equity[index - 1]) / equity[index - 1]
        points.append(
            PortfolioSearchPoint(
                date=curves[0].dates[index],
                asset=asset,
                daily_return=daily_return,
                running_peak=peak,
                worst_mdd_percent=worst_mdd,
            )
        )
    return tuple(points)


def run_constrained_portfolio_search(
    curves: Sequence[PortfolioEquityCurve], config: PortfolioSearchConfig
) -> PortfolioSearchResult:
    """Search sampled long-only allocations; no global optimality is implied."""
    _validate_config(config)
    _validate_curves(curves, config)
    rng = random.Random(config.seed)
    candidates: list[PortfolioSearchCandidate] = []
    best: PortfolioSearchCandidate | None = None
    eligible_count = 0
    max_sampled_cagr = -math.inf

    for trial in range(config.trials):
        weights = _sample_weights(rng, len(curves))
        candidate = _evaluate_candidate(curves, weights, config, trial)
        candidates.append(candidate)
        max_sampled_cagr = max(max_sampled_cagr, candidate.cagr)
        if candidate.eligible:
            eligible_count += 1
            # A tie is settled by the first sampled candidate, as in source min(...).
            if best is None or candidate.daily_std < best.daily_std:
                best = candidate

    if best is None:
        raise NoEligiblePortfolioError(config.trials, config.cagr_floor, max_sampled_cagr)

    points = _selected_points(curves, best, config)
    if points[-1].asset != best.final_asset or points[-1].worst_mdd_percent != best.mdd_percent:
        raise AssertionError("selected portfolio accounting did not reconcile")
    return PortfolioSearchResult(
        candidates=tuple(candidates),
        selected_candidate=best,
        selected_points=points,
        eligible_count=eligible_count,
        max_sampled_cagr=max_sampled_cagr,
    )
