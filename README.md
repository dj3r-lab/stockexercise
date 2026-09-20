# stockexercise

[한국어 버전](README.ko.md)

A renewed quantitative research and backtesting project.

## Project status

This repository is the clean successor to the private `stockexercise-legacy`
archive. Legacy code, data, and research notes are treated as historical
evidence and are migrated only after their behavior, assumptions, and reference
outputs are understood.

Two legacy-compatible migration slices are complete through Gate G:

1. **KFAC BTC backtest**
   - full 2,087-row equity regression;
   - 500 exact trade events;
   - validated same-row-close compatibility semantics.
2. **BTC volatility breakout (`k=0.2`)**
   - full 2,087-row equity regression;
   - 1,491 entries / 1,490 next-row liquidations;
   - validated target/tick/quantity/Decimal(float) compatibility semantics.

The current repository validation result is:

```text
17 passed
All checks passed!
```

The second migration provided enough evidence to extract only the shared
calendar CAGR and running-peak MDD functions. Execution and portfolio
accounting remain strategy-specific.

The next selected migration target is **code cell 1 of
`stockexercise-legacy/실험용/인버스 백테스트.ipynb`**. It is selected for Gate B
inspection, not yet classified or migrated. The notebook stores a candidate
final result of `POCKET=5,501,100` and `OUTPUTRATE=10.022%`, but its exact
input provenance must be resolved before baseline capture because the source
references a root-level `코스피지수 내역.csv` that is not present at that exact
legacy path.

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
    └─ volatility-breakout OHLC CSV
            ↓
strategy-specific calculation
    ├─ stockexercise.kfac
    └─ stockexercise.volatility_breakout
            ↓
strategy-produced equity series
            ↓
stockexercise.metrics
    ├─ calendar_cagr
    └─ running_peak_mdd
```

KFAC and volatility breakout intentionally preserve different execution,
accounting, and equity-precision semantics. The shared metric layer does not
erase those differences.

## Development setup

Python 3.12 or later is required.

```bash
python -m pip install -e ".[dev]"
python -m pytest -q
python -m ruff check .
```

Latest completed validation:

```text
17 passed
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
