"""Keep source-evaluator regression separate from redesigned sampled-search regression."""

import csv
import json
from datetime import datetime
from pathlib import Path

import pytest

from stockexercise.constrained_portfolio_search import (
    PortfolioEquityCurve,
    PortfolioSearchConfig,
    _evaluate_candidate,
    run_constrained_portfolio_search,
)

FIXTURES = Path(__file__).parent / "fixtures" / "portfolio_optimizer"


def _curves_from_frozen_input() -> tuple[PortfolioEquityCurve, ...]:
    with (FIXTURES / "input.csv").open(encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        assert reader.fieldnames is not None
        names = reader.fieldnames[1:]
        rows = list(reader)
    dates = tuple(datetime.strptime(row["Date"], "%Y%m%d").date() for row in rows)
    return tuple(
        PortfolioEquityCurve(
            name=name,
            dates=dates,
            assets=tuple(float(row[name]) for row in rows),
        )
        for name in names
    )


def test_frozen_gate_c_source_evaluator_anchor() -> None:
    with (FIXTURES / "metadata.json").open(encoding="utf-8") as handle:
        frozen = json.load(handle)
    selected = frozen["selection"]
    expected = selected["full_precision_metrics"]
    config = PortfolioSearchConfig(seed=0)
    candidate = _evaluate_candidate(
        _curves_from_frozen_input(),
        tuple(selected["full_precision_weights"]),
        config,
        trial=selected["selected_trial"],
    )
    assert candidate.final_asset == expected["final_asset"]
    assert candidate.mdd_percent == expected["mdd_percent"]
    assert candidate.cagr == pytest.approx(expected["cagr"], abs=5e-14, rel=0)
    assert candidate.daily_std == pytest.approx(expected["daily_std"], abs=5e-14, rel=0)


def test_frozen_gate_d_redesigned_seed0_acceptance() -> None:
    with (FIXTURES / "renewal_acceptance_seed0.json").open(encoding="utf-8") as handle:
        expected = json.load(handle)
    config = PortfolioSearchConfig(
        seed=expected["seed"],
        trials=expected["trials"],
        cagr_floor=expected["cagr_floor"],
        initial_asset=expected["initial_asset"],
    )
    result = run_constrained_portfolio_search(_curves_from_frozen_input(), config)
    selected = result.selected_candidate

    assert len(result.candidates) == config.trials
    assert result.selected_trial == expected["selected_trial"]
    assert result.eligible_count == expected["eligible_count"]
    assert result.max_sampled_cagr == pytest.approx(
        expected["max_sampled_cagr"], abs=5e-14, rel=0
    )
    assert selected.weights == pytest.approx(expected["selected"]["weights"], abs=5e-14, rel=0)
    assert selected.final_asset == expected["selected"]["final_asset"]
    assert selected.cagr == pytest.approx(expected["selected"]["cagr"], abs=5e-14, rel=0)
    assert selected.daily_std == pytest.approx(
        expected["selected"]["daily_std"], abs=5e-14, rel=0
    )
    assert selected.mdd_percent == expected["selected"]["mdd_percent"]
    assert len(result.selected_points) == expected["rows"]
    assert [point.asset for point in result.selected_points] == expected["selected_equity"]
    assert result.selected_points[-1].worst_mdd_percent == selected.mdd_percent
