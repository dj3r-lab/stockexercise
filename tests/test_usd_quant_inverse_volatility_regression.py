import csv
import json
from collections import Counter
from pathlib import Path

import pytest

from stockexercise.usd_quant_50_50_csv import load_fx_rates_csv, load_quant_equity_csv
from stockexercise.usd_quant_inverse_volatility import run_usd_quant_inverse_volatility

FIXTURE_ROOT = Path(__file__).parent / "fixtures"
INPUT_DIR = FIXTURE_ROOT / "usd_quant_50_50"
EXPECTED_DIR = FIXTURE_ROOT / "usd_quant_inverse_volatility"
FLOAT_ABS_TOLERANCE = 1e-9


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


def test_usd_quant_inverse_volatility_full_source_derived_regression() -> None:
    fx_rows = load_fx_rates_csv(INPUT_DIR / "fx_input.csv")
    quant_rows = load_quant_equity_csv(INPUT_DIR / "quant_input.csv")
    result = run_usd_quant_inverse_volatility(fx_rows, quant_rows)
    expected = _read_expected_states()
    metadata = _read_metadata()
    frozen = metadata["expected"]

    assert len(fx_rows) == 4_117
    assert len(quant_rows) == len(result.rows) == len(expected) == 3_897

    for actual, row in zip(result.rows, expected, strict=True):
        assert actual.date.isoformat() == row["Date"]
        assert actual.event == row["Event"]
        assert actual.window_count == _optional_int(row["WindowCount"])
        assert actual.quant_weight == pytest.approx(
            float(row["QuantWeight"]),
            rel=0,
            abs=FLOAT_ABS_TOLERANCE,
        )
        assert actual.fx_weight == pytest.approx(
            float(row["FXWeight"]),
            rel=0,
            abs=FLOAT_ABS_TOLERANCE,
        )

        expected_quant_std = _optional_float(row["QuantStd"])
        if expected_quant_std is None:
            assert actual.quant_std is None
        else:
            assert actual.quant_std == pytest.approx(
                expected_quant_std,
                rel=0,
                abs=FLOAT_ABS_TOLERANCE,
            )

        expected_fx_std = _optional_float(row["FXStd"])
        if expected_fx_std is None:
            assert actual.fx_std is None
        else:
            assert actual.fx_std == pytest.approx(
                expected_fx_std,
                rel=0,
                abs=FLOAT_ABS_TOLERANCE,
            )

        assert actual.usd_trade_qty == int(row["USDTradeQty"])
        assert float(actual.sma) == float(row["SMA"])
        assert float(actual.dma) == float(row["DMA"])
        assert actual.residual_krw == pytest.approx(
            float(row["ResidualKRW"]),
            rel=0,
            abs=FLOAT_ABS_TOLERANCE,
        )
        assert actual.usd_holdings == int(row["USDHoldings"])
        assert float(actual.asset) == float(row["Asset"])
        assert float(actual.running_peak) == float(row["RunningPeak"])
        assert actual.worst_mdd_percent == float(row["WorstMDDPercent"])

    counts = Counter(row.event for row in result.rows)
    assert counts == frozen["events"]
    assert result.rebalance_count == frozen["rebalance_count"]
    assert result.negative_residual_rows == frozen["negative_residual_krw_rows"]

    rebalances = [row for row in result.rows if row.event.startswith("REBAL_")]
    first = rebalances[0]
    last = rebalances[-1]

    first_expected = frozen["first_dynamic_rebalance"]
    assert first.date.isoformat() == first_expected["date"]
    assert first.window_count == first_expected["window_count"]
    assert first.quant_weight == pytest.approx(
        first_expected["quant_weight"],
        rel=0,
        abs=FLOAT_ABS_TOLERANCE,
    )
    assert first.fx_weight == pytest.approx(
        first_expected["fx_weight"],
        rel=0,
        abs=FLOAT_ABS_TOLERANCE,
    )
    assert first.quant_std == pytest.approx(
        first_expected["quant_std"],
        rel=0,
        abs=FLOAT_ABS_TOLERANCE,
    )
    assert first.fx_std == pytest.approx(
        first_expected["fx_std"],
        rel=0,
        abs=FLOAT_ABS_TOLERANCE,
    )

    last_expected = frozen["last_dynamic_rebalance"]
    assert last.date.isoformat() == last_expected["date"]
    assert last.window_count == last_expected["window_count"]
    assert last.quant_weight == pytest.approx(
        last_expected["quant_weight"],
        rel=0,
        abs=FLOAT_ABS_TOLERANCE,
    )
    assert last.fx_weight == pytest.approx(
        last_expected["fx_weight"],
        rel=0,
        abs=FLOAT_ABS_TOLERANCE,
    )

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


def test_cell5_hard_coded_daily_std_is_not_the_acceptance_target() -> None:
    fx_rows = load_fx_rates_csv(INPUT_DIR / "fx_input.csv")
    quant_rows = load_quant_equity_csv(INPUT_DIR / "quant_input.csv")
    result = run_usd_quant_inverse_volatility(fx_rows, quant_rows)
    metadata = _read_metadata()
    secondary = metadata["secondary_summary_evidence"]

    assert result.legacy_cagr == pytest.approx(
        secondary["hard_coded_cagr"],
        rel=0,
        abs=1e-15,
    )
    assert result.daily_return_population_std != pytest.approx(
        secondary["hard_coded_daily_std"],
        rel=0,
        abs=1e-12,
    )
