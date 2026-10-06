import csv
import json
from collections import Counter
from pathlib import Path

import pytest

from stockexercise.usd_quant_50_50_csv import load_fx_rates_csv, load_quant_equity_csv
from stockexercise.usd_quant_smallmt import run_usd_quant_smallmt
from stockexercise.usd_quant_smallmt_csv import load_smallmt_signal_csv

FIXTURE_ROOT = Path(__file__).parent / "fixtures"
BASE_INPUT_DIR = FIXTURE_ROOT / "usd_quant_50_50"
SMALLMT_DIR = FIXTURE_ROOT / "usd_quant_smallmt"


def _read_expected() -> list[dict[str, str]]:
    with (SMALLMT_DIR / "expected_corrected_states.csv").open(
        encoding="utf-8",
        newline="",
    ) as handle:
        return list(csv.DictReader(handle))


def _read_metadata() -> dict[str, object]:
    with (SMALLMT_DIR / "corrected_metadata.json").open(encoding="utf-8") as handle:
        return json.load(handle)


def test_corrected_smallmt_full_regression() -> None:
    fx_rows = load_fx_rates_csv(BASE_INPUT_DIR / "fx_input.csv")
    quant_rows = load_quant_equity_csv(BASE_INPUT_DIR / "quant_input.csv")
    signal_rows = load_smallmt_signal_csv(SMALLMT_DIR / "smallmt_input.csv")

    result = run_usd_quant_smallmt(fx_rows, quant_rows, signal_rows)
    expected = _read_expected()
    metadata = _read_metadata()["expected"]

    assert len(result.rows) == len(expected) == 3_897

    for actual, row in zip(result.rows, expected, strict=True):
        assert actual.date.isoformat() == row["Date"]
        assert actual.event == row["Event"]
        assert actual.smallmt_remaining_count == int(row["SmallMTRemainingCount"])
        assert actual.smallmt_entry is bool(int(row["SmallMTEntry"]))
        assert actual.entry_stop is bool(int(row["EntryStop"]))
        assert actual.running_dma_stop is bool(int(row["RunningDMAStop"]))
        assert actual.long_only_fallback is bool(int(row["LongOnlyFallback"]))
        assert actual.usd_trade_qty == int(row["USDTradeQty"])
        assert actual.sma == float(row["SMA"])
        assert actual.dma == float(row["DMA"])
        assert actual.residual_krw == float(row["ResidualKRW"])
        assert actual.usd_holdings == int(row["USDHoldings"])
        assert actual.asset == float(row["Asset"])
        assert actual.running_peak == float(row["RunningPeak"])
        assert actual.worst_mdd_percent == float(row["WorstMDDPercent"])

    assert Counter(row.event for row in result.rows) == metadata["events"]
    assert result.rebalance_count == metadata["rebalance_count"]
    assert result.smallmt_entry_count == metadata["smallmt_entries"]
    assert result.stop_liquidation_count == metadata["stop_liquidations"]
    assert result.long_only_fallback_count == metadata["long_only_fallbacks"]
    assert result.negative_usd_holding_rows == metadata["negative_usd_holding_rows"]
    assert result.final_sma == metadata["final_sma"]
    assert result.final_dma == metadata["final_dma"]
    assert result.final_residual_krw == metadata["final_residual_krw"]
    assert result.final_usd_holdings == metadata["final_usd_holdings"]
    assert result.final_asset == metadata["final_asset"]
    assert result.mdd == metadata["mdd_percent"]
    assert result.legacy_cagr == pytest.approx(metadata["legacy_cagr"], rel=0, abs=1e-15)
    assert result.daily_return_population_std == pytest.approx(
        metadata["daily_return_population_std"],
        rel=0,
        abs=1e-15,
    )

    same_row = [
        row
        for row in result.rows
        if row.smallmt_entry and row.event == "STOP_LIQUIDATE"
    ]
    assert same_row == []
    assert all(row.usd_holdings >= 0 for row in result.rows)
