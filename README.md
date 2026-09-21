# stockexercise

[한국어 버전](README.ko.md)

A renewed quantitative research and backtesting project.

## Project status

This repository is the clean successor to the private `stockexercise-legacy`
archive. Legacy code, data, and research notes are treated as historical
evidence and are migrated only after their behavior, assumptions, and reference
outputs are understood.

Eight migration slices are now complete through Gate G:

1. **KFAC BTC backtest**
   - full 2,087-row equity regression;
   - 500 exact trade events.
2. **BTC volatility breakout (`k=0.2`)**
   - full 2,087-row equity regression;
   - 1,491 entries / 1,490 next-row liquidations.
3. **Inverse ETF backtest**
   - full 301-row state regression;
   - BUY 88 / SELL 44 / HOLD 169;
   - legacy PMA100/look-ahead/counter semantics isolated to compatibility.
4. **Bidirectional leverage/inverse breakout**
   - full 4,717-row source-derived state regression;
   - LONG 1,782 / INVERSE 2,903 / FLAT 30 / SKIP 2;
   - 48 simultaneous triggers locked to LONG priority;
   - Decimal precision-28 and 431 negative-cash events preserved only for
     compatibility.
5. **USD/quant fixed 50:50 monthly rebalance**
   - full 3,897-row source-derived state regression;
   - USD-buy 123 / USD-sell 66 / HOLD 3,706;
   - 2,188 negative residual-KRW rows preserved only for compatibility;
   - final Asset 865,489,650 KRW and MDD -6.35%.
6. **KODEX semiconductor ETF volatility breakout (`k=0.2`)**
   - full 4,181-row exact state regression;
   - entries 2,559 / held-position exits 2,558;
   - same-row exit/re-entry 1,579;
   - `open == high` two-tick penalty exits 493;
   - final Asset 1,808,437,599 KRW and MDD -19.53%.
7. **TradingView strategy-4 account-state analytics**
   - full 2,237-row analytics regression;
   - LONG 172 / CLOSE 171 / NONE 1,894;
   - stale legacy CAGR intentionally corrected to shared calendar CAGR;
   - upstream signal/execution/fee/sizing remains explicitly deferred.
8. **Upbit fixed-return risk-management compatibility**
   - full 65-input / 66-state / 65-managed-return regression;
   - non-negative 38 / negative 27 branches;
   - final TotalAccount 28.150701063417365;
   - historical return provenance and stale notebook MDD remain deferred.

The current repository validation result is:

```text
79 passed in 1.14s
All checks passed!
```

Across the eight completed slices, the repeatedly evidenced shared calculation
boundary remains the metrics layer, especially running-peak MDD and approved
calendar CAGR usage. Execution, portfolio accounting, multi-series alignment,
and monetary precision remain strategy-specific.

The fifth migration target, **code cell 0 of
`stockexercise-legacy/실험용/달러+퀀트 백테스트_코드만.ipynb`**, is complete
through Gate G. The narrow `usd_quant_50_50` compatibility core reproduces the
frozen 3,897-row source-derived path, and the complete repository validation now
passes with `61 passed in 1.07s` and Ruff `All checks passed!`. Corrected
non-negative FX accounting and canonical calendar CAGR remain intentionally
deferred. No generic portfolio/rebalancing engine has been introduced.

The sixth migration target, **code cell 2 of
`stockexercise-legacy/실험용/변동성돌파/변동성 돌파.ipynb`**, is complete
through Gate G. The separate `etf_volatility_breakout` compatibility core
reproduces the frozen 4,181-row state path, and complete current-main validation
passes with `61 passed in 1.07s` and Ruff `All checks passed!`. Corrected
`open == high` execution and broader volatility-breakout execution/accounting
abstractions remain intentionally deferred.

The seventh selected target, the legacy TradingView strategy-4
accounting/analytics workbook, is complete through Gate G. The narrow
`tradingview_strategy4_accounting_analytics` slice preserves the frozen 2,237-row
Asset/running-peak/drawdown/MDD path, intentionally replaces the stale legacy
CAGR with shared `calendar_cagr`, and keeps upstream signal/execution/fee/sizing
semantics explicitly deferred. Complete repository validation passes with
`79 passed in 1.14s` and Ruff `All checks passed!`.

The eighth selected target, the fixed-return `Kriskmanagement` transformation
inside the legacy Upbit/TradingView notebook, is complete through Gate G. The
target-specific `upbit_risk_management` core reproduces the frozen 65-input /
66-state / 65-managed-return path and preserves the 38 / 27 branch split.
Complete repository validation passes with `79 passed in 1.14s` and Ruff
`All checks passed!`. Historical trade provenance, stale notebook MDD output,
and generic risk-management abstractions remain explicitly outside the
compatibility claim.

## Goals

- Preserve or deliberately replace economically meaningful legacy behavior.
- Make backtests reproducible, testable, and auditable.
- Separate reusable calculation logic from data I/O and presentation side
  effects.
- Keep credentials, machine-specific paths, and large/local raw artifacts out
  of source code.
- Introduce shared abstractions only when multiple concrete migration targets
  justify them.
- Keep research notebooks separate from reusable library code.

## Repository layout

```text
stockexercise/
├── src/stockexercise/        # reusable Python package
├── tests/                    # unit and regression tests
│   └── fixtures/             # deterministic regression fixtures
├── notebooks/                # exploratory research only
├── data/                     # local data policy/documentation
└── docs/                     # architecture, migration, assumptions, validation
```

## Current implemented structure

```text
normalized strategy input
    ├─ KFAC Date/close CSV ─────────────→ stockexercise.kfac
    ├─ volatility-breakout OHLC CSV ───→ stockexercise.volatility_breakout
    ├─ inverse-ETF aligned CSV ─────────→ stockexercise.inverse_etf
    ├─ bidirectional aligned OHLC CSV ──→ stockexercise.bidirectional_breakout
    ├─ USD/quant normalized CSV pair ───→ stockexercise.usd_quant_50_50
    ├─ ETF volatility-breakout OHLC CSV → stockexercise.etf_volatility_breakout
    ├─ TradingView account-state CSV ───→ stockexercise.tradingview_strategy4_analytics
    └─ ordered return CSV ──────────────→ stockexercise.upbit_risk_management

strategy-produced equity series
    ├─ KFAC ───────────────────────────┐
    ├─ volatility breakout ────────────┤
    ├─ bidirectional breakout ─────────┤
    └─ ETF volatility breakout ─────────┤
                                      ↓
                            stockexercise.metrics
                                ├─ calendar_cagr
                                └─ running_peak_mdd
```

The eight implemented migration slices intentionally retain different execution, sizing,
accounting, alignment, and precision semantics. Shared abstractions are limited
to behavior that repeated migration evidence has actually justified.

## Development setup

Python 3.12 or later is required.

```bash
python -m pip install -e ".[dev]"
python -m pytest -q
python -m ruff check .
```

Latest completed validation:

```text
79 passed in 1.14s
All checks passed!
```

## Documentation

Canonical project documentation includes:

- `docs/architecture.md`
- `docs/data-flow.md`
- `docs/backtest-assumptions.md`
- `docs/validation.md`
- `docs/migration/legacy-inventory.md`
- `docs/migration/migration-map.md`

Each canonical English document has a synchronized Korean counterpart.

## Legacy reference

The historical implementation is preserved separately in the private
`stockexercise-legacy` repository. The renewal repository does not copy the
legacy tree wholesale; components are migrated incrementally through inventory,
as-is tracing, baseline capture, migration decision, implementation, validation,
and handoff.
