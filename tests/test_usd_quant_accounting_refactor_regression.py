import csv
from collections.abc import Callable
from pathlib import Path

import pytest

from stockexercise.usd_quant_50_50 import run_usd_quant_50_50
from stockexercise.usd_quant_50_50_csv import load_fx_rates_csv, load_quant_equity_csv
from stockexercise.usd_quant_inverse_volatility import run_usd_quant_inverse_volatility
from stockexercise.usd_quant_momentum_score import run_usd_quant_momentum_score
from stockexercise.usd_quant_wma import run_usd_quant_wma

FIXTURE_ROOT = Path(__file__).parent / "fixtures"
INPUT_DIR = FIXTURE_ROOT / "usd_quant_50_50"

Runner = Callable[..., object]


def _read_expected_states(name: str) -> list[dict[str, str]]:
    with (FIXTURE_ROOT / name / "expected_states.csv").open(
        encoding="utf-8",
        newline="",
    ) as handle:
        return list(csv.DictReader(handle))


@pytest.mark.parametrize(
    ("fixture_name", "runner"),
    [
        ("usd_quant_50_50", run_usd_quant_50_50),
        ("usd_quant_inverse_volatility", run_usd_quant_inverse_volatility),
        ("usd_quant_momentum_score", run_usd_quant_momentum_score),
        ("usd_quant_wma", run_usd_quant_wma),
    ],
)
def test_shared_accounting_kernel_preserves_all_four_frozen_oracles(
    fixture_name: str,
    runner: Runner,
) -> None:
    fx_rows = load_fx_rates_csv(INPUT_DIR / "fx_input.csv")
    quant_rows = load_quant_equity_csv(INPUT_DIR / "quant_input.csv")
    result = runner(fx_rows, quant_rows)
    expected = _read_expected_states(fixture_name)

    assert len(result.rows) == len(expected) == 3_897

    for actual, frozen in zip(result.rows, expected, strict=True):
        assert actual.date.isoformat() == frozen["Date"]
        assert actual.event == frozen["Event"]
        assert actual.usd_trade_qty == int(frozen["USDTradeQty"])
        assert actual.sma == float(frozen["SMA"])
        assert actual.dma == float(frozen["DMA"])
        assert actual.residual_krw == float(frozen["ResidualKRW"])
        assert actual.usd_holdings == int(frozen["USDHoldings"])
        assert actual.asset == float(frozen["Asset"])
