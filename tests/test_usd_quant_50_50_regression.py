import csv
from collections import Counter
from pathlib import Path

import pytest

from stockexercise.usd_quant_50_50 import run_usd_quant_50_50
from stockexercise.usd_quant_50_50_csv import load_fx_rates_csv, load_quant_equity_csv

FIXTURE_DIR = Path(__file__).parent / "fixtures" / "usd_quant_50_50"


def _read_expected_states() -> list[dict[str, str]]:
    with (FIXTURE_DIR / "expected_states.csv").open(
        encoding="utf-8",
        newline="",
    ) as handle:
        return list(csv.DictReader(handle))


def test_usd_quant_50_50_full_source_derived_regression() -> None:
    fx_rows = load_fx_rates_csv(FIXTURE_DIR / "fx_input.csv")
    quant_rows = load_quant_equity_csv(FIXTURE_DIR / "quant_input.csv")
    result = run_usd_quant_50_50(fx_rows, quant_rows)
    expected = _read_expected_states()

    assert len(fx_rows) == 4_117
    assert len(quant_rows) == len(result.rows) == len(expected) == 3_897

    for actual, row in zip(result.rows, expected, strict=True):
        assert actual.date.isoformat() == row["Date"]
        assert actual.event == row["Event"]
        assert actual.usd_trade_qty == int(row["USDTradeQty"])
        assert actual.sma == int(row["SMA"])
        assert actual.dma == pytest.approx(float(row["DMA"]), rel=0, abs=1e-8)
        assert actual.residual_krw == pytest.approx(
            float(row["ResidualKRW"]),
            rel=0,
            abs=1e-8,
        )
        assert actual.usd_holdings == int(row["USDHoldings"])
        assert actual.asset == pytest.approx(float(row["Asset"]), rel=0, abs=1e-8)
        assert actual.running_peak == int(row["RunningPeak"])
        assert actual.worst_mdd_percent == float(row["WorstMDDPercent"])

    counts = Counter(row.event for row in result.rows)
    assert counts == {
        "INIT": 1,
        "FX_INIT_BUY": 1,
        "REBAL_BUY_USD": 123,
        "REBAL_SELL_USD": 66,
        "HOLD": 3_706,
    }
    assert result.rebalance_count == 189
    assert result.negative_residual_rows == 2_188

    assert result.final_sma == 436_851_266
    assert result.final_dma == 428_638_384
    assert result.final_residual_krw == pytest.approx(
        -224_341.87842994693,
        rel=0,
        abs=1e-8,
    )
    assert result.final_usd_holdings == 302_974
    assert result.final_asset == 865_489_650
    assert result.rows[-1].running_peak == 879_502_375
    assert result.mdd == -6.35
    assert result.legacy_cagr == pytest.approx(0.19831727297872437, rel=1e-15)
