# stockexercise

[한국어 버전](README.ko.md)

A renewed quantitative research and backtesting project.

## Project status

This repository is the clean successor to the private `stockexercise-legacy`
archive. Legacy code, data, and research notes are treated as historical
evidence and are migrated only after their behavior, assumptions, and reference
outputs are understood.

The first end-to-end migration target, the KFAC BTC backtest, is complete
through Gate G:

- legacy behavior traced and documented;
- frozen input/reference output captured;
- migration decisions and financial assumptions recorded;
- legacy-compatible renewal implementation added;
- complete local pytest suite passed: `8 passed in 0.55s`;
- the suite includes the full 2,087-row / 500-trade regression;
- canonical documentation and handoff review are complete.

The next selected migration target is the BTC volatility-breakout backtest in
`stockexercise-legacy/실험용/변동성돌파/변동성 돌파.ipynb`. It has been selected
for Gate B inspection but has not yet been classified or migrated.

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

## Implemented KFAC slice

```text
normalized Date,close CSV
    ↓
stockexercise.kfac_csv.load_kfac_csv
    ↓
list[KFACPrice]
    ↓
stockexercise.kfac.run_kfac_backtest
    ↓
KFACResult
```

The KFAC slice intentionally preserves the validated legacy compatibility
semantics, including same-row close execution. This is a regression-compatible
historical convention, not the approved future canonical execution model.

## Development setup

Python 3.12 or later is required.

```bash
python -m pip install -e ".[dev]"
python -m pytest -q
```

At the latest completed KFAC validation, the full suite reported:

```text
8 passed in 0.55s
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
