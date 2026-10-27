"""Historical equity-curve composition only; no executable multi-strategy portfolio claim."""

import csv
from datetime import date
from math import isfinite
from pathlib import Path
from statistics import pstdev

import pytest

from stockexercise.constrained_portfolio_search import (
    NoEligiblePortfolioError,
    PortfolioEquityCurve,
    PortfolioSearchConfig,
    run_constrained_portfolio_search,
)
from stockexercise.kfac import run_kfac_backtest
from stockexercise.kfac_csv import load_kfac_csv
from stockexercise.volatility_breakout import run_volatility_breakout
from stockexercise.volatility_breakout_csv import load_volatility_breakout_csv

FIXTURES = Path(__file__).parent / "fixtures"
START = date(2017, 9, 25)
END = date(2023, 6, 12)
INITIAL_ASSET = 250_000


def _frozen_equity(name: str) -> tuple[tuple[date, float], ...]:
    with (FIXTURES / name / "expected_equity.csv").open(
        encoding="utf-8", newline=""
    ) as handle:
        return tuple(
            (date.fromisoformat(f"{row['Date'][:4]}-{row['Date'][4:6]}-{row['Date'][6:]}"),
             float(row["Asset"]))
            for row in csv.DictReader(handle)
        )


@pytest.fixture(scope="module")
def actual_curves() -> tuple[PortfolioEquityCurve, PortfolioEquityCurve]:
    kfac_prices = load_kfac_csv(FIXTURES / "kfac" / "input.csv")
    breakout_bars = load_volatility_breakout_csv(
        FIXTURES / "volatility_breakout" / "input.csv"
    )
    assert len(kfac_prices) == len(breakout_bars) == 2_087
    assert tuple((row.date, row.close) for row in kfac_prices) == tuple(
        (row.date, bar.close) for row, bar in zip(kfac_prices, breakout_bars, strict=True)
    )

    kfac = run_kfac_backtest(kfac_prices)
    breakout = run_volatility_breakout(breakout_bars)
    return (
        PortfolioEquityCurve(
            name="kfac",
            dates=tuple(row.date for row in kfac.rows),
            assets=tuple(row.equity for row in kfac.rows),
        ),
        PortfolioEquityCurve(
            name="btc_volatility_breakout",
            dates=tuple(row.date for row in breakout.rows),
            assets=tuple(row.equity for row in breakout.rows),
        ),
    )


def test_actual_runner_curves_match_separate_frozen_references(
    actual_curves: tuple[PortfolioEquityCurve, PortfolioEquityCurve],
) -> None:
    kfac, breakout = actual_curves
    expected_kfac = _frozen_equity("kfac")
    expected_breakout = _frozen_equity("volatility_breakout")

    for curve, frozen in ((kfac, expected_kfac), (breakout, expected_breakout)):
        assert len(curve.dates) == len(curve.assets) == len(frozen) == 2_087
        assert curve.dates == tuple(row[0] for row in frozen)
        for actual, (_, expected) in zip(curve.assets, frozen, strict=True):
            assert actual == pytest.approx(expected, abs=1e-9, rel=0)
        assert curve.dates[0] == START
        assert curve.dates[-1] == END
        assert curve.assets[0] == INITIAL_ASSET
        assert all(isfinite(value) and value > 0 for value in curve.assets)

    assert kfac.dates == breakout.dates
    assert kfac.assets[-1] == 800_356.55
    assert breakout.assets[-1] == pytest.approx(971_838.5, abs=1e-9, rel=0)


def test_independently_frozen_half_weight_composite_anchor() -> None:
    """Check the source's integer composite convention without calling its evaluator."""
    kfac = _frozen_equity("kfac")
    breakout = _frozen_equity("volatility_breakout")
    assert tuple(point[0] for point in kfac) == tuple(point[0] for point in breakout)
    composite = [
        INITIAL_ASSET if i == 0 else int(0.5 * k[1] + 0.5 * b[1])
        for i, (k, b) in enumerate(zip(kfac, breakout, strict=True))
    ]

    assert composite[:5] == [250_000, 250_000, 258_887, 254_779, 255_203]
    assert composite[-1] == 886_097
    years = (END - START).days / 365
    assert (composite[-1] / INITIAL_ASSET) ** (1 / years) - 1 == pytest.approx(
        0.2478332333234472, abs=1e-12, rel=0
    )
    peak = 0
    worst_drawdown = 0.0
    for equity in composite:
        peak = max(peak, equity)
        worst_drawdown = min(worst_drawdown, round(100 * (equity - peak) / peak, 2))
    assert worst_drawdown == -50.21


def test_default_cagr_floor_has_no_eligible_portfolio(
    actual_curves: tuple[PortfolioEquityCurve, PortfolioEquityCurve],
) -> None:
    """0.543 cannot be met by any long-only blend of the two frozen final assets."""
    config = PortfolioSearchConfig(seed=0)
    with pytest.raises(NoEligiblePortfolioError) as exc:
        run_constrained_portfolio_search(actual_curves, config)
    assert exc.value.trials == config.trials == 1_751
    assert exc.value.cagr_floor == config.cagr_floor == 0.543
    assert exc.value.max_sampled_cagr <= 0.2681637426495731 + 1e-12


def test_explicit_research_floor_reproduces_seeded_analytical_curve(
    actual_curves: tuple[PortfolioEquityCurve, PortfolioEquityCurve],
) -> None:
    """The lower floor is test-only; it does not change production defaults."""
    config = PortfolioSearchConfig(seed=0, trials=32, cagr_floor=0.20)
    first = run_constrained_portfolio_search(actual_curves, config)
    second = run_constrained_portfolio_search(actual_curves, config)
    assert first == second
    assert len(first.candidates) == first.eligible_count == 32
    assert all(candidate.eligible for candidate in first.candidates)
    assert all(weight >= 0 for weight in first.selected_weights)
    assert sum(first.selected_weights) == pytest.approx(1.0, abs=1e-15, rel=0)

    # Independent replay from frozen source equity rather than an internal search helper.
    kfac = _frozen_equity("kfac")
    breakout = _frozen_equity("volatility_breakout")
    wk, wv = first.selected_weights
    expected = (
        INITIAL_ASSET,
        *(
            int(wk * kfac[i][1] + wv * breakout[i][1])
            for i in range(1, len(kfac))
        ),
    )
    points = first.selected_points
    assert len(points) == len(expected) == 2_087
    assert tuple(point.date for point in points) == actual_curves[0].dates
    assert tuple(point.asset for point in points) == expected
    assert points[0].daily_return is None
    assert points[-1].asset == first.selected_candidate.final_asset

    annualized = (expected[-1] / INITIAL_ASSET) ** (365 / (END - START).days) - 1
    assert first.selected_candidate.cagr == pytest.approx(annualized, abs=1e-12, rel=0)
    daily_returns = [
        (expected[i] - expected[i - 1]) / expected[i - 1]
        for i in range(1, len(expected))
    ]
    assert first.selected_candidate.daily_std == pytest.approx(
        pstdev(daily_returns), abs=1e-12, rel=0
    )
    peak = 0
    worst_drawdown = 0.0
    for point in points:
        peak = max(peak, point.asset)
        worst_drawdown = min(
            worst_drawdown, round(100 * (point.asset - peak) / peak, 2)
        )
    assert first.selected_candidate.mdd_percent == worst_drawdown
    assert points[-1].worst_mdd_percent == worst_drawdown
