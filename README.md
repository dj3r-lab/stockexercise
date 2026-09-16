# stockexercise

A renewed quantitative research and backtesting project.

## Project status

This repository is the clean successor to the private `stockexercise-legacy`
archive. Legacy code, data, and research notes are treated as historical
references and are migrated only after their behavior and dependencies are
understood.

## Initial goals

- Separate data acquisition, strategy logic, execution, portfolio accounting,
  and performance measurement.
- Make backtests reproducible and testable.
- Keep credentials and machine-specific paths out of source code.
- Preserve legacy behavior through explicit regression tests when strategies
  are migrated.
- Keep research notebooks separate from reusable library code.

## Repository layout

```text
stockexercise/
├── src/stockexercise/   # reusable Python package
├── tests/               # unit and regression tests
├── notebooks/           # exploratory research only
├── data/                # local data policy/documentation
└── docs/                # strategy specifications and migration notes
```

## Legacy reference

The historical implementation is preserved separately in the private
`stockexercise-legacy` repository. This repository should not copy the legacy
tree wholesale; code is migrated module by module after validation.
