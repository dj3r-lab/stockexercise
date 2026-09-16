# Architecture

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

## Migration principle

Do not mechanically move legacy files. For each migrated component:

1. identify the legacy source and dependencies;
2. state the intended behavior;
3. create a small reproducible fixture;
4. write tests;
5. implement the renewed module;
6. compare renewed output with the frozen legacy reference;
7. document deliberate behavior changes.
