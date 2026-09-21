import csv
from collections import Counter
from pathlib import Path

import pytest

from stockexercise.tradingview_strategy4_analytics import (
    run_tradingview_strategy4_analytics,
)
from stockexercise.tradingview_strategy4_analytics_csv import (
    load_tradingview_strategy4_analytics_csv,
)

FIXTURE_DIR = Path(__file__).parent / "fixtures" / "tradingview_strategy4_accounting_analytics"


def _read_expected_analytics() -> list[dict[str, str]]:
    with (FIXTURE_DIR / "expected_analytics.csv").open(
        encoding="utf-8",
        newline="",
    ) as handle:
        return list(csv.DictReader(handle))


def test_tradingview_strategy4_full_analytics_regression() -> None:
    states = load_tradingview_strategy4_analytics_csv(FIXTURE_DIR / "state_input.csv")
    result = run_tradingview_strategy4_analytics(states)
    expected = _read_expected_analytics()

    assert len(states) == len(result.rows) == len(expected) == 2_237

    for state, actual, row in zip(states, result.rows, expected, strict=True):
        assert actual.date == state.date
        assert actual.event == state.event
        assert actual.cash == state.cash
        assert actual.btc == state.btc
        assert actual.btc_price == state.btc_price
        assert actual.date.isoformat() == row["Date"]
        assert actual.asset == pytest.approx(float(row["Asset"]), rel=0, abs=1e-9)
        assert actual.running_peak == pytest.approx(
            float(row["RunningPeak"]), rel=0, abs=1e-9
        )
        assert actual.drawdown_percent == pytest.approx(
            float(row["DrawdownPercent"]), rel=0, abs=1e-9
        )
        assert actual.running_mdd_percent == pytest.approx(
            float(row["RunningMDDPercent"]), rel=0, abs=1e-9
        )

    counts = Counter(row.event for row in result.rows)
    assert counts == {"LONG": 172, "CLOSE": 171, "NONE": 1_894}

    final = result.rows[-1]
    assert final.date.isoformat() == "2023-02-15"
    assert final.event == "LONG"
    assert final.cash == 294.9
    assert final.btc == 1.6
    assert final.btc_price == 24_330.81
    assert final.asset == pytest.approx(39_224.196, rel=0, abs=1e-9)
    assert final.running_peak == pytest.approx(48_501.04, rel=0, abs=1e-9)
    assert final.drawdown_percent == pytest.approx(-19.127103254, rel=0, abs=1e-9)
    assert final.running_mdd_percent == pytest.approx(-39.312488969, rel=0, abs=1e-9)
    assert result.cagr == pytest.approx(0.8203877816202603, rel=0, abs=1e-12)
