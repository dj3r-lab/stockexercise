from datetime import date

import pytest

from stockexercise.metrics import calendar_cagr, running_peak_mdd


def test_calendar_cagr_matches_legacy_formula() -> None:
    actual = calendar_cagr(250.0, 229.91, date(2024, 1, 1), date(2024, 1, 6))
    expected = (229.91 / 250.0) ** (1 / (5 / 365)) - 1
    assert actual == pytest.approx(expected, abs=1e-12)


def test_running_peak_mdd_uses_strategy_supplied_equity_precision() -> None:
    assert running_peak_mdd([250.0, 249.95, 230.01, 260.0]) == -8.0
