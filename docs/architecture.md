# Architecture

[한국어 버전](architecture.ko.md)

## Guiding rule

The reusable backtest/research core must not depend on notebooks, Selenium,
broker GUI automation, messaging integrations, or machine-specific filesystem
paths.

## Planned layers

```text
data adapters
    ↓
normalized data models
    ↓
factor / signal logic
    ↓
strategy
    ↓
execution + portfolio accounting
    ↓
metrics
```

Broker and notification integrations will be optional boundary adapters.

## Current implemented slice — KFAC

The first renewal implementation is intentionally smaller than the full planned
layer structure. It implements only the boundaries justified by the migrated
KFAC use case:

```text
CSV fixture / normalized research input
    ↓
stockexercise.kfac_csv.load_kfac_csv
    ↓
list[KFACPrice]
    ↓
stockexercise.kfac.run_kfac_backtest
    ↓
KFACResult
    ├─ rows: per-row SMA/action/cash/BTC/equity state
    ├─ trades: BUY/SELL execution events
    └─ summary: final cash/BTC, CAGR, MDD
```

Responsibilities:

- `src/stockexercise/kfac_csv.py` is an I/O boundary. It parses only the
  normalized `Date` and `close` fields required by this compatibility slice.
- `src/stockexercise/kfac.py` contains the deterministic compatibility
  calculation: explicit configuration, SMA/warm-up, signal state transition,
  same-close execution, fee/accounting behavior, row equity, CAGR, and MDD.
- The calculation core has no filesystem-path assumption, pandas dependency,
  plotting side effect, Excel write, broker integration, or network dependency.
- Regression fixtures live under `tests/fixtures/kfac/` and are not runtime
  package data.

This slice does not yet justify shared generic strategy, execution, portfolio,
or metrics frameworks. Those abstractions remain deferred until another
concrete use case demonstrates a reusable boundary.

## Compatibility boundary

The KFAC core deliberately preserves the financial semantics approved in
`docs/migration/migration-map.md` and
`docs/backtest-assumptions.md`. In particular, same-row close execution is a
compatibility rule, not the approved future canonical execution model.

The normalized input boundary intentionally differs from the legacy Excel
script: duplicate or non-monotonic dates are rejected rather than silently
resolved through repeated first-match DataFrame lookup.

## Migration principle

Do not mechanically move legacy files. For each migrated component:

1. identify the legacy source and dependencies;
2. state the intended behavior;
3. create a small reproducible fixture;
4. write tests;
5. implement the renewed module;
6. compare renewed output with the frozen legacy reference;
7. document deliberate behavior changes.


## Planned shared boundary after second migration target

BTC volatility breakout is the second concrete migration target. Gate B/C/D evidence now justifies one shared abstraction that was not justified after KFAC alone:

- extract the calendar-day CAGR calculation into a shared metrics function;
- extract the running-peak drawdown calculation into a shared metrics function.

The shared metric layer must consume strategy-produced equity values and must **not** impose one portfolio precision policy on all strategies. KFAC rounds row equity to two decimals before drawdown tracking; volatility breakout preserves its own unrounded equity path. That strategy-specific equity production remains outside the shared metric boundary.

Execution and portfolio accounting remain strategy-specific for the second slice. KFAC and volatility breakout differ materially in holding period, sizing, execution price, quantity precision, integer truncation, and ending-position semantics, so a generic execution/accounting engine is still deferred.
