"""Compare saved legacy references with two current runs, using only bundled fixtures."""

import csv
from datetime import date
from pathlib import Path
from statistics import fmean

from stockexercise.constrained_portfolio_search import (
    PortfolioEquityCurve,
    PortfolioSearchConfig,
    run_constrained_portfolio_search,
)
from stockexercise.usd_quant_50_50_csv import load_fx_rates_csv, load_quant_equity_csv
from stockexercise.usd_quant_smallmt import run_usd_quant_smallmt
from stockexercise.usd_quant_smallmt_csv import load_smallmt_signal_csv

FIXTURES = Path(__file__).resolve().parents[1] / "tests" / "fixtures"


def read_rows(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def review_smallmt() -> None:
    base = FIXTURES / "usd_quant_50_50"
    timing = FIXTURES / "usd_quant_smallmt"
    legacy = read_rows(timing / "expected_states.csv")
    current = run_usd_quant_smallmt(
        load_fx_rates_csv(base / "fx_input.csv"),
        load_quant_equity_csv(base / "quant_input.csv"),
        load_smallmt_signal_csv(timing / "smallmt_input.csv"),
    ).rows
    if [date.fromisoformat(r["Date"]) for r in legacy] != [r.date for r in current]:
        raise ValueError("SmallMT trading dates differ")

    old_entries = [r for r in legacy if r["SmallMTEntry"] == "1"]
    new_entries = [r for r in current if r.smallmt_entry]
    old_exits = sum(r["Liquidation"] == "1" for r in old_entries)
    new_exits = sum(r.event == "STOP_LIQUIDATE" for r in new_entries)
    old_shorts = sum(int(r["USDHoldings"]) < 0 for r in legacy)
    new_shorts = sum(r.usd_holdings < 0 for r in current)
    shortfalls = [r for r in current if r.residual_krw < 0]

    print(f"SmallMT | {len(current):,} dates | {current[0].date} to {current[-1].date}")
    print(
        f"Same-day exits / entries: {old_exits}/{len(old_entries)} -> "
        f"{new_exits}/{len(new_entries)}"
    )
    print(f"Negative USD holding days: {old_shorts} -> {new_shorts}")
    print(f"Negative KRW balance days after correction: {len(shortfalls)}")
    for row in shortfalls:
        print(f"  {row.date}  {row.residual_krw:,.2f} KRW")


def review_sampling() -> None:
    root = FIXTURES / "portfolio_optimizer"
    equities = read_rows(root / "input.csv")
    dates = tuple(date.fromisoformat(row["Date"]) for row in equities)
    curves = tuple(
        PortfolioEquityCurve(name, dates, tuple(float(row[name]) for row in equities))
        for name in equities[0]
        if name != "Date"
    )
    config = PortfolioSearchConfig(seed=0, trials=1_751)
    legacy = read_rows(root / "expected_trials.csv")
    candidates = run_constrained_portfolio_search(curves, config).candidates
    if len(legacy) != len(candidates):
        raise ValueError("Portfolio trial counts differ")

    # Include every draw. Filtering for returns would confound sampling with performance.
    print(f"\nMean weight before selection | {len(candidates):,} draws | seed {config.seed}")
    print("Input   Legacy   Dirichlet")
    for i in range(len(curves)):
        old = fmean(float(row[f"Weight{i + 1}"]) for row in legacy)
        new = fmean(c.weights[i] for c in candidates)
        print(f"{i + 1:>5}  {old:>7.2%}  {new:>10.2%}")


if __name__ == "__main__":
    review_smallmt()
    review_sampling()
