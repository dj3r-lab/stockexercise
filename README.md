# stockexercise

[한국어 버전](README.ko.md)

A renewed quantitative research and backtesting project.

## Project status

This repository is the clean successor to the private `stockexercise-legacy`
archive. Legacy code, data, and research notes are treated as historical
evidence and are migrated only after their behavior, assumptions, and reference
outputs are understood.

Sixteen migration slices are complete through Gate G and integrated into `main`:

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
9. **Domestic-equity fundamental factor calculation**
   - five-row / twelve-output frozen primary-path regression;
   - explicit compatibility names isolate the legacy total-assets-based PBR/ROE formulas;
   - live Selenium acquisition, exact notebook-version provenance, and unsupported fallback paths remain deferred.
10. **KOSPI/KOSDAQ Small composite market timing**
   - 2,107 aligned observations -> 2,098 exact signal-oracle rows;
   - `BUY_CONDITION` 1,500 / `SELL_CONDITION` 598;
   - live acquisition, execution timing, and downstream portfolio semantics remain deferred.
11. **Dynamic quant/USD inverse-volatility compatibility**
   - full 3,897-row source-derived state/weight regression;
   - 189 monthly rebalances = 103 USD-buy / 86 USD-sell;
   - final Asset 696,941,464 KRW; legacy MDD -6.04%; legacy CAGR 0.18196112182709445;
   - inverse-volatility naming replaces the broader legacy `리스크패리티` label; corrected cash accounting remains deferred.
12. **Momentum-score quant/USD compatibility**
   - full 3,897-row source-derived score/weight/accounting regression;
   - 189 monthly rebalances = 126 USD-buy / 63 USD-sell; 178 dynamic score updates;
   - final Asset 3,495,957,225 KRW; legacy MDD -10.62%; legacy CAGR 0.3093112519046879;
   - preserves current-first 1..12-month cumulative-horizon scoring and source binary64 accounting order; corrected cash accounting and canonical calendar CAGR remain deferred.

13. **Domestic-equity factor-ranking/selection redesign**
   - validated against the approved synthetic selection contract; exact historical selection
     equivalence is not claimed; integrated through PR #10.
14. **Weighted-momentum (WMA) quant/USD allocation**
   - target-specific source-derived compatibility/regression with the shared accounting kernel;
     integrated through PR #11.
15. **SmallMT dollar-market timing (corrected)**
   - target-local correction for same-row entry/exit and negative-USD holdings;
     validated against separate source and corrected references; integrated through PR #12.
16. **Constrained portfolio random search (Gate D redesign)**
   - target-local seeded Dirichlet(1,...,1) sampler with strict aligned-curve validation;
   - source-evaluator regression and separate redesigned acceptance; integrated through PR #13.

**Current integration and validation snapshot (2026-10-26):** `main` contains 16 integrated
migration targets. Target #16 merged through PR #13 on 2026-10-26 (merge commit
`75b2875c07bfea5dd7eec1f095d9d3aafd68b004`). The last user-reported complete `main` suite **before** this merge
was `165 passed in 2.59s`; the user-local target-16 source-branch suite passed
`195 passed in 3.70s` and Ruff before integration. No separate post-merge
`main` pytest/Ruff run or GitHub-hosted CI pass is asserted. See
`docs/validation.md` section 60.8 and `docs/migration/migration-map.md` section 26.9.

Historical validation at PR #8 shared-accounting integration was:

```text
135 passed in 1.96s
All checks passed!
```

Across the first twelve completed slices, the implemented shared calculation boundaries
now include the metrics layer and the narrow fifth/eleventh/twelfth quant/USD
monetary transition in `stockexercise.usd_quant_accounting`. The three allocation
policies remain strategy-local, while the shared kernel is regression-validated
against all three frozen oracles. Corrected/non-negative cash accounting,
canonical calendar CAGR, broader execution semantics, multi-series alignment,
and monetary precision remain outside this shared boundary.

The fifth migration target, **code cell 0 of
`stockexercise-legacy/실험용/달러+퀀트 백테스트_코드만.ipynb`**, is complete
through Gate G. The narrow `usd_quant_50_50` compatibility core reproduces the
frozen 3,897-row source-derived path. At fifth-slice closure, complete repository
validation passed with `50 passed in 1.07s` and Ruff `All checks passed!`. Corrected
non-negative FX accounting and canonical calendar CAGR remain intentionally
deferred. No generic portfolio/rebalancing engine has been introduced.

The sixth migration target, **code cell 2 of
`stockexercise-legacy/실험용/변동성돌파/변동성 돌파.ipynb`**, is complete
through Gate G. The separate `etf_volatility_breakout` compatibility core
reproduces the frozen 4,181-row state path. At sixth-slice closure, complete
repository validation passed with `61 passed in 1.07s` and Ruff `All checks passed!`. Corrected
`open == high` execution and broader volatility-breakout execution/accounting
abstractions remain intentionally deferred.

The seventh selected target, the legacy TradingView strategy-4
accounting/analytics workbook, is complete through Gate G. The narrow
`tradingview_strategy4_accounting_analytics` slice preserves the frozen 2,237-row
Asset/running-peak/drawdown/MDD path, intentionally replaces the stale legacy
CAGR with shared `calendar_cagr`, and keeps upstream signal/execution/fee/sizing
semantics explicitly deferred. At seventh-slice closure, complete repository
validation passed with `70 passed in 1.04s` and Ruff `All checks passed!`.

The eighth selected target, the fixed-return `Kriskmanagement` transformation
inside the legacy Upbit/TradingView notebook, is complete through Gate G. The
target-specific `upbit_risk_management` core reproduces the frozen 65-input /
66-state / 65-managed-return path and preserves the 38 / 27 branch split.
At eighth-slice closure, complete repository validation passed with
`79 passed in 1.14s` and Ruff `All checks passed!`. Historical trade provenance, stale notebook MDD output,
and generic risk-management abstractions remain explicitly outside the
compatibility claim.

The ninth domestic-equity fundamental-factor slice is complete through Gate G
and integrated into `main` via PR #4. Its target-specific pure calculator
reproduces the frozen five-row / twelve-output primary-path fixture while using
explicit compatibility names for the observed legacy total-assets-based PBR/ROE
formulas. At ninth-slice closure, complete repository validation passed with
`90 passed in 0.98s` and Ruff `All checks passed!`.

The tenth KOSPI/KOSDAQ Small composite market-timing slice is complete through
Gate G and integrated into `main` via PR #5. Its pure signal core reproduces the
2,098-row frozen oracle exactly from 2,107 normalized aligned closes, with
1,500 `BUY_CONDITION` and 598 `SELL_CONDITION` states. At tenth-slice closure,
complete repository validation passed with `99 passed in 1.01s` and Ruff `All checks passed!`.

The eleventh dynamic quant/USD inverse-volatility slice is complete through Gate G and integrated into `main` via PR #6 (merge commit `0a2b0b1a78f85c64425e33c2654b5aba12aec1a1`). Its target-specific compatibility core reproduces the frozen 3,897-row state/weight oracle, including source-specific binary64 rebalance arithmetic. User-local validation passed with `13 passed in 0.35s` for the focused target suite, `112 passed in 1.25s` for the complete repository, and Ruff `All checks passed!`.

The twelfth momentum-score quant/USD slice is complete through Gate G and integrated into `main` via PR #7 (merge commit `63efd6257fc385aa57a454f1ddbdbbf0864c9d83`). Its target-specific `usd_quant_momentum_score` core reproduces the frozen 3,897-row score/weight/accounting oracle, including the source-defined 50:50 warm-up, current-first 1..12-month cumulative-horizon score, endpoint caps, initial-zero-return daily population standard deviation, and source-specific binary64 rebalance arithmetic. User-local validation passed with `15 passed in 0.72s` for the focused target suite, `127 passed in 3.23s` for the complete repository, and Ruff `All checks passed!`. Post-validation review approves a narrow fifth/eleventh/twelfth quant/USD accounting-kernel candidate for a separate later refactor; no such extraction is included in this slice.

A separate behavior-preserving refactor subsequently extracted that approved
boundary into `stockexercise.usd_quant_accounting` and integrated it into `main`
via PR #8 (merge commit `6ebaf4c983b4ca210b6b1fe88e2840cc8b0108a9`).
The fifth, eleventh, and twelfth runners now delegate their monetary state
transitions to the shared kernel while keeping allocation-policy logic local.
Final user-local acceptance was `13 passed in 1.24s` for the selected refactor
plus the three strategy regressions, `135 passed in 1.96s` for the complete
repository, and Ruff `All checks passed!`. Frozen fixtures and tolerances were
unchanged.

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
    ├─ ordered return CSV ──────────────→ stockexercise.upbit_risk_management
    ├─ normalized fundamental input ────→ stockexercise.domestic_fundamental_factors
    ├─ aligned small-cap closes ────────→ stockexercise.small_cap_market_timing
    ├─ locked FX/quant rows ────────────→ stockexercise.usd_quant_inverse_volatility
    ├─ locked FX/quant rows ────────────→ stockexercise.usd_quant_momentum_score
    ├─ domestic selection candidates ──→ stockexercise.domestic_equity_selection
    ├─ WMA FX/quant rows ──────────────→ stockexercise.usd_quant_wma
    ├─ aligned SmallMT/FX/quant rows ─→ stockexercise.usd_quant_smallmt
    └─ aligned strategy equity curves → stockexercise.constrained_portfolio_search (branch)

quant/USD family runners
    ├─ usd_quant_50_50 ────────────────┐
    ├─ usd_quant_inverse_volatility ───┼─→ stockexercise.usd_quant_accounting
    ├─ usd_quant_momentum_score ───────┤
    └─ usd_quant_wma ─────────────────┘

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

The sixteen main-integrated migration slices intentionally retain different execution, sizing,
accounting, alignment, and precision semantics. Shared abstractions are limited
to behavior that repeated migration evidence has actually justified.

## Development setup

Python 3.12 or later is required.

```bash
python -m pip install -e ".[dev]"
python -m pytest -q
python -m ruff check .
```

Target #16 **user-local source-branch** acceptance (before PR #13 merge; not a post-merge rerun):

```text
195 passed in 3.70s
All checks passed!
```

Last recorded `main` acceptance **before PR #13**: `165 passed in 2.59s`, Ruff clean.
A fresh post-merge `main` validation has not yet been reported.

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
