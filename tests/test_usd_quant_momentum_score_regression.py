import csv
import json
from collections import Counter
from pathlib import Path

import pytest

from stockexercise.usd_quant_50_50_csv import load_fx_rates_csv, load_quant_equity_csv
from stockexercise.usd_quant_momentum_score import run_usd_quant_momentum_score

FIXTURE_ROOT = Path(__file__).parent / "fixtures"
INPUT_DIR = FIXTURE_ROOT / "usd_quant_50_50"
EXPECTED_DIR = FIXTURE_ROOT / "usd_quant_momentum_score"
FLOAT_ABS_TOLERANCE = 1e-9
SCORE_ABS_TOLERANCE = 1e-15


def _read_expected_states() -> list[dict[str, str]]:
    with (EXPECTED_DIR / "expected_states.csv").open(
        encoding="utf-8",
        newline="",
    ) as handle:
        return list(csv.DictReader(handle))


def _read_metadata() -> dict[str, object]:
    with (EXPECTED_DIR / "metadata.json").open(encoding="utf-8") as handle:
        return json.load(handle)


def _optional_int(value: str) -> int | None:
    return None if value == "" else int(value)


def _optional_float(value: str) -> float | None:
    return None if value == "" else float(value)


def test_usd_quant_momentum_score_full_source_derived_regression() -> None:
    fx_rows = load_fx_rates_csv(INPUT_DIR / "fx_input.csv")
    quant_rows = load_quant_equity_csv(INPUT_DIR / "quant_input.csv")
    result = run_usd_quant_momentum_score(fx_rows, quant_rows)
    expected = _read_expected_states()
    metadata = _read_metadata()
    frozen = metadata["expected"]

    assert len(fx_rows) == 4_117
    assert len(quant_rows) == len(result.rows) == len(expected) == 3_897

    for actual, row in zip(result.rows, expected, strict=True):
        assert actual.date.isoformat() == row["Date"]
        assert actual.event == row["Event"]
        assert actual.monthly_return_count == _optional_int(row["MonthlyReturnCount"])
        assert actual.positive_horizon_count == _optional_int(row["PositiveHorizonCount"])

        expected_raw_score = _optional_float(row["RawMomentumScore"])
        if expected_raw_score is None:
            assert actual.raw_momentum_score is None
        else:
            assert actual.raw_momentum_score == pytest.approx(
                expected_raw_score,
                rel=0,
                abs=SCORE_ABS_TOLERANCE,
            )

        assert actual.quant_weight == pytest.approx(
            float(row["QuantWeight"]),
            rel=0,
            abs=SCORE_ABS_TOLERANCE,
        )
        assert actual.fx_weight == pytest.approx(
            float(row["FXWeight"]),
            rel=0,
            abs=SCORE_ABS_TOLERANCE,
        )
        assert actual.usd_trade_qty == int(row["USDTradeQty"])
        assert actual.sma == int(row["SMA"])
        assert actual.dma == pytest.approx(
            float(row["DMA"]),
            rel=0,
            abs=FLOAT_ABS_TOLERANCE,
        )
        assert actual.residual_krw == pytest.approx(
            float(row["ResidualKRW"]),
            rel=0,
            abs=FLOAT_ABS_TOLERANCE,
        )
        assert actual.usd_holdings == int(row["USDHoldings"])
        assert actual.asset == pytest.approx(
            float(row["Asset"]),
            rel=0,
            abs=FLOAT_ABS_TOLERANCE,
        )
        assert actual.running_peak == int(row["RunningPeak"])
        assert actual.worst_mdd_percent == float(row["WorstMDDPercent"])

    counts = Counter(row.event for row in result.rows)
    assert counts == frozen["events"]
    assert result.rebalance_count == frozen["rebalance_count"]
    assert result.dynamic_update_count == frozen["dynamic_update_count"]
    assert result.negative_residual_rows == frozen["negative_residual_krw_rows"]

    dynamic_rows = [row for row in result.rows if row.raw_momentum_score is not None]
    assert len(dynamic_rows) == frozen["dynamic_update_count"]

    first = dynamic_rows[0]
    first_expected = frozen["first_dynamic_rebalance"]
    assert first.date.isoformat() == first_expected["date"]
    assert first.monthly_return_count == first_expected["monthly_return_count"]
    assert first.positive_horizon_count == first_expected["positive_horizon_count"]
    assert first.raw_momentum_score == pytest.approx(
        first_expected["raw_momentum_score"],
        rel=0,
        abs=SCORE_ABS_TOLERANCE,
    )
    assert first.quant_weight == pytest.approx(
        first_expected["quant_weight"],
        rel=0,
        abs=SCORE_ABS_TOLERANCE,
    )
    assert first.fx_weight == pytest.approx(
        first_expected["fx_weight"],
        rel=0,
        abs=SCORE_ABS_TOLERANCE,
    )
    assert first.event == first_expected["event"]
    assert first.usd_trade_qty == first_expected["usd_trade_qty"]

    last = dynamic_rows[-1]
    last_expected = frozen["last_dynamic_rebalance"]
    assert last.date.isoformat() == last_expected["date"]
    assert last.monthly_return_count == last_expected["monthly_return_count"]
    assert last.positive_horizon_count == last_expected["positive_horizon_count"]
    assert last.raw_momentum_score == pytest.approx(
        last_expected["raw_momentum_score"],
        rel=0,
        abs=SCORE_ABS_TOLERANCE,
    )
    assert last.quant_weight == pytest.approx(
        last_expected["quant_weight"],
        rel=0,
        abs=SCORE_ABS_TOLERANCE,
    )
    assert last.fx_weight == pytest.approx(
        last_expected["fx_weight"],
        rel=0,
        abs=SCORE_ABS_TOLERANCE,
    )
    assert last.event == last_expected["event"]
    assert last.usd_trade_qty == last_expected["usd_trade_qty"]

    assert result.final_sma == frozen["final_sma_krw"]
    assert result.final_dma == frozen["final_dma_krw"]
    assert result.final_residual_krw == pytest.approx(
        frozen["final_residual_krw"],
        rel=0,
        abs=FLOAT_ABS_TOLERANCE,
    )
    assert result.final_usd_holdings == frozen["final_usd_holdings"]
    assert result.final_asset == frozen["final_asset_krw"]
    assert result.rows[-1].running_peak == frozen["running_peak_krw"]
    assert result.mdd == frozen["legacy_mdd_percent"]
    assert result.legacy_cagr == pytest.approx(
        frozen["legacy_cagr"],
        rel=0,
        abs=1e-15,
    )
    assert result.daily_return_population_std == pytest.approx(
        frozen["daily_return_population_std"],
        rel=0,
        abs=1e-15,
    )


def test_cell5_dynamic_summary_matches_the_frozen_result() -> None:
    fx_rows = load_fx_rates_csv(INPUT_DIR / "fx_input.csv")
    quant_rows = load_quant_equity_csv(INPUT_DIR / "quant_input.csv")
    result = run_usd_quant_momentum_score(fx_rows, quant_rows)
    metadata = _read_metadata()
    secondary = metadata["secondary_summary_evidence"]

    assert secondary["exact_match"] is True
    assert result.legacy_cagr == pytest.approx(
        secondary["hard_coded_cagr"],
        rel=0,
        abs=1e-15,
    )
    assert result.daily_return_population_std == pytest.approx(
        secondary["hard_coded_daily_std"],
        rel=0,
        abs=1e-15,
    )
