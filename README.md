# stockexercise

[한국어](README.ko.md) · [Runnable example](examples/review_backtests.py) · [Validation](docs/validation.md) · [Backtest assumptions](docs/backtest-assumptions.md)

This is my quantitative research project covering equities, ETFs, bitcoin and USD/KRW. During the renewal, we moved backtests into Python modules and compared trades, holdings and cash balances day by day. The project keeps historical reproductions and deliberate changes to the financial rules separate.

**Authorship**

I ([@dj3r-lab](https://github.com/dj3r-lab)) carried out the entire original project (`stockexercise-legacy`) independently. I chose the research questions, designed the strategies, wrote the code, ran the backtests and analyzed the results. **I worked with ChatGPT on the renewal in this repository.** We collaborated on tracing prior behavior, restructuring the code, writing tests and documenting the results.

**16 migration targets** · **204 tests passed** · **Python 3.12+**

The [16 targets](docs/migration/migration-map.md) cover strategies, analytics, data processing and allocation logic. The [tests](tests/) and example run the [Python modules](src/stockexercise/) on [fixed inputs](tests/fixtures/).

## Reproduce both examples

Run these commands from the repository root in an active virtual environment. After installation the example and tests run offline using bundled data, without API keys or access to the original repository.

```bash
python -m pip install -e ".[dev]"
python examples/review_backtests.py
```

The example compares stored legacy results with fresh runs of the current code. It leaves the original notebooks and all reference files untouched.

## 1. Why every new USD position closed on its entry date

The SmallMT currency strategy checked newly opened positions for stop signals immediately. All 83 entries in the legacy reference closed that same day.

The revised rule checks stops only for positions already held at the start of the day. When a monthly rebalance would sell more USD than available, it uses residual KRW first and caps the sale at the USD balance.

| 3,897 trading dates from 2007-01-02 to 2022-10-07 | Legacy reference | Corrected run |
|---|---:|---:|
| New entries | 83 | 44 |
| Exits on the entry date | 83 | 0 |
| Days with negative USD holdings | 3 | 0 |

After fees, the corrected run still had a negative KRW balance on three days, reaching about −13,575 KRW. USD holdings and KRW balances need separate checks.

[Strategy](src/stockexercise/usd_quant_smallmt.py) · [Full 3,897-row regression](tests/test_usd_quant_smallmt_regression.py) · [Correction rationale](docs/migration/legacy-deviations.md)

## 2. How input order influenced portfolio candidates

The original search combined four strategy equity curves by drawing uniform angles and converting them to weights. The first input had an expected weight of 50% and the last just 12.5%. Input order influenced allocations before the search considered any returns.

The revised sampler uses a `Dirichlet(1, 1, 1, 1)` distribution, giving each input an expected weight of 25%. The chart shows **mean weights across all 1,751 candidates per method** with seed 0.

![The four mean weights were 50.11%, 25.21%, 12.62% and 12.06% in the original sampler, then 24.93%, 25.05%, 25.09% and 24.94% after redesign.](docs/figures/portfolio-weights.svg)

The 25% figure is an expectation. Individual allocations vary, and changing input order can still change the selected portfolio in a finite sample.

[Search code](src/stockexercise/constrained_portfolio_search.py) · [Separate reference tests](tests/test_constrained_portfolio_search_regression.py) · [Sampling rationale](docs/migration/legacy-deviations.md)

## Validation scope

```bash
python -m pytest -q
python -m ruff check .
```

Tests check legacy behavior and intentional corrections separately. KFAC uses the same close for signals and fills. The inverse ETF reproduction retains look-ahead bias by using the day's close to decide on a purchase at that day's open. Combining equity curves alone cannot establish funded-account rebalancing costs or out-of-sample profitability.

| Topic | Evidence |
|---|---|
| From inputs to results | [Architecture](docs/architecture.md) · [Data flow](docs/data-flow.md) |
| Korean equity factors and selection timing | [Synthetic integration test](tests/test_domestic_factor_selection_integration.py) |
| Calendar and equity checks for two bitcoin strategies | [Integration test](tests/test_kfac_volatility_portfolio_integration.py) |
| Original materials and sharing scope | [Legacy inventory](docs/migration/legacy-inventory.md) · [Data sources and sharing considerations](data/README.md) |
