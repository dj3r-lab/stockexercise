from dataclasses import replace
from datetime import date, timedelta
from math import isclose, log1p
from random import Random

import pytest

from stockexercise.constrained_portfolio_search import (
    NoEligiblePortfolioError,
    PortfolioEquityCurve,
    PortfolioSearchConfig,
    _sample_weights,
    run_constrained_portfolio_search,
)

START = date(2022, 1, 1)
DATES = (START, START + timedelta(days=1), START + timedelta(days=2))


def _curves() -> tuple[PortfolioEquityCurve, ...]:
    return (
        PortfolioEquityCurve("alpha", DATES, (250_000, 252_000, 254_000)),
        PortfolioEquityCurve("beta", DATES, (250_000, 255_000, 260_000)),
        PortfolioEquityCurve("gamma", DATES, (250_000, 254_000, 256_000)),
    )


def _cfg(**kwargs: object) -> PortfolioSearchConfig:
    return replace(PortfolioSearchConfig(seed=0, trials=20, cagr_floor=-1.0), **kwargs)


def test_same_seed_and_same_order_reproduce_full_candidate_sequence() -> None:
    a = run_constrained_portfolio_search(_curves(), _cfg())
    b = run_constrained_portfolio_search(_curves(), _cfg())
    assert a == b
    assert [candidate.trial for candidate in a.candidates] == list(range(20))
    assert all(candidate.eligible for candidate in a.candidates)
    assert a.eligible_count == 20


def test_sampler_uses_exponential_transform_identically_per_coordinate() -> None:
    rng = Random(7)
    expected_rng = Random(7)
    draws = [-log1p(-expected_rng.random()) for _ in range(4)]
    expected = tuple(value / sum(draws) for value in draws)
    actual = _sample_weights(rng, 4)
    assert actual == expected
    assert all(value >= 0 for value in actual)
    assert isclose(sum(actual), 1.0, abs_tol=1e-15, rel_tol=0)


def test_selected_points_and_metrics_reconcile() -> None:
    result = run_constrained_portfolio_search(_curves(), _cfg())
    chosen = result.selected_candidate
    assert result.selected_weights == chosen.weights
    assert result.selected_trial == chosen.trial
    assert chosen.final_asset == result.selected_points[-1].asset
    assert chosen.mdd_percent == result.selected_points[-1].worst_mdd_percent
    assert all(point.running_peak >= point.asset for point in result.selected_points)
    assert result.selected_points[0].daily_return is None
    assert len(result.selected_points) == len(DATES)


def test_no_eligible_candidate_raises_domain_error_with_diagnostics() -> None:
    with pytest.raises(NoEligiblePortfolioError) as error:
        run_constrained_portfolio_search(_curves(), _cfg(cagr_floor=1e100))
    assert error.value.trials == 20
    assert error.value.cagr_floor == 1e100
    assert error.value.max_sampled_cagr < error.value.cagr_floor
    assert "max_sampled_cagr=" in str(error.value)


@pytest.mark.parametrize(
    ("changed_config", "message"),
    [
        ({"seed": True}, "seed must be an explicitly supplied integer"),
        ({"seed": "0"}, "seed must be an explicitly supplied integer"),
        ({"trials": 0}, "trials must be a positive integer"),
        ({"trials": True}, "trials must be a positive integer"),
        ({"cagr_floor": float("nan")}, "cagr_floor must be a finite number"),
        ({"cagr_floor": float("inf")}, "cagr_floor must be a finite number"),
        ({"initial_asset": 0}, "initial_asset must be a positive integer"),
        ({"initial_asset": True}, "initial_asset must be a positive integer"),
    ],
)
def test_invalid_config_fails_explicitly(changed_config: dict[str, object], message: str) -> None:
    with pytest.raises(ValueError, match=message):
        run_constrained_portfolio_search(_curves(), _cfg(**changed_config))


@pytest.mark.parametrize(
    ("curves", "message"),
    [
        ((), "at least two equity curves"),
        ((PortfolioEquityCurve("a", DATES, (250000, 251000, 252000)),), "at least two"),
        ((replace(_curves()[0], name=""), *_curves()[1:]), "non-empty"),
        ((replace(_curves()[0], name="beta"), *_curves()[1:]), "duplicate curve name"),
        (
            (replace(_curves()[0], dates=DATES[:1], assets=(250000,)), *_curves()[1:]),
            "two observations",
        ),
        ((replace(_curves()[0], assets=(250000, 251000)), *_curves()[1:]), "length mismatch"),
        (
            (replace(_curves()[0], dates=(DATES[0], DATES[0], DATES[2])), *_curves()[1:]),
            "strictly increasing",
        ),
        (
            (replace(_curves()[0], dates=(DATES[1], DATES[0], DATES[2])), *_curves()[1:]),
            "strictly increasing",
        ),
        (
            (replace(_curves()[0], dates=(DATES[0], DATES[2], DATES[2])), *_curves()[1:]),
            "strictly increasing",
        ),
        (
            (
                replace(
                    _curves()[0],
                    dates=(DATES[0], DATES[1], DATES[2] + timedelta(days=1)),
                ),
                *_curves()[1:],
            ),
            "calendar/date-vector mismatch",
        ),
        ((replace(_curves()[0], assets=(250000, 0, 255000)), *_curves()[1:]), "positive finite"),
        (
            (replace(_curves()[0], assets=(250000, float("nan"), 255000)), *_curves()[1:]),
            "positive finite",
        ),
        (
            (replace(_curves()[0], assets=(250000, float("inf"), 255000)), *_curves()[1:]),
            "positive finite",
        ),
        ((replace(_curves()[0], assets=(250000, -1, 255000)), *_curves()[1:]), "positive finite"),
        (
            (replace(_curves()[0], assets=(249999, 252000, 254000)), *_curves()[1:]),
            "initial capital mismatch",
        ),
    ],
)
def test_input_contract_violations_fail_explicitly(
    curves: tuple[PortfolioEquityCurve, ...], message: str
) -> None:
    with pytest.raises(ValueError, match=message):
        run_constrained_portfolio_search(curves, _cfg())


def test_no_hidden_order_invariance_claim_for_finite_seed() -> None:
    curves = _curves()
    a = run_constrained_portfolio_search(curves, _cfg())
    b = run_constrained_portfolio_search(tuple(reversed(curves)), _cfg())
    # Distribution is exchangeable; fixed-seed coordinate assignments need not be invariant.
    assert a.candidates[0].weights == b.candidates[0].weights
    assert a.candidates[0].final_asset != b.candidates[0].final_asset
