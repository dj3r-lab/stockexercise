# stockexercise

[한국어 버전](README.ko.md)

A renewed quantitative research and backtesting project.

## Project status

This repository is the clean successor to the private `stockexercise-legacy`
archive. Legacy code, data, and research notes are treated as historical
evidence and are migrated only after their behavior, assumptions, and reference
outputs are understood.

Three legacy-compatible migration slices are now complete through Gate G:

1. **KFAC BTC backtest**
   - full 2,087-row equity regression;
   - 500 exact trade events;
   - validated same-row-close compatibility semantics.
2. **BTC volatility breakout (`k=0.2`)**
   - full 2,087-row equity regression;
   - 1,491 entries / 1,490 next-row liquidations;
   - validated target/tick/quantity/Decimal(float) compatibility semantics.
3. **Inverse ETF backtest**
   - full 301-row state regression;
   - BUY 88 / SELL 44 / HOLD 169;
   - final `CASH=1,650`, `STOCK=1,010`, `POCKET=5,501,100`,
     `OUTPUTRATE=10.022%`;
   - legacy PMA100/look-ahead/counter/execution semantics isolated to the
     compatibility path.

The current repository validation result is:

```text
26 passed in 0.24s
All checks passed!
```

Across the three completed slices, the only project-wide calculation boundary
supported by repeated evidence remains calendar CAGR and running-peak MDD.
Execution, portfolio accounting, and multi-series alignment remain
strategy-specific.

The next selected migration target is **code cell 0 of
`stockexercise-legacy/실험용/양방향백테스트_코드만.ipynb`**. It is selected for
Gate B inspection. The cell introduces a two-product leverage/inverse breakout
path and uses the exact archived input
`실험용/코스피지수 내역20040102-20230125실험용.csv`. No compatibility claim has
yet been made for this fourth target.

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
    ├─ KFAC Date/close CSV
    │       ↓
    │   stockexercise.kfac
    ├─ volatility-breakout OHLC CSV
    │       ↓
    │   stockexercise.volatility_breakout
    └─ inverse-ETF aligned Date/inverse/KOSPI CSV
            ↓
        stockexercise.inverse_etf

strategy-produced equity series
    ├─ KFAC ───────────────────────────┐
    └─ volatility breakout ────────────┤
                                      ↓
                            stockexercise.metrics
                                ├─ calendar_cagr
                                └─ running_peak_mdd
```

The three compatibility cores intentionally preserve different execution,
sizing, accounting, and precision semantics. The inverse-ETF slice does not
force its state model through the shared metrics or a generic execution engine.
No generic execution/accounting or multi-series alignment abstraction is
currently justified.

## Development setup

Python 3.12 or later is required.

```bash
python -m pip install -e ".[dev]"
python -m pytest -q
python -m ruff check .
```

Latest completed validation:

```text
26 passed in 0.24s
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
