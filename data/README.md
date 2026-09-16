# Data policy

Large raw or generated market datasets are not committed to Git.

- `raw/`: source data as acquired locally.
- `processed/`: derived datasets generated from raw data.
- Small deterministic fixtures needed by tests should live under
  `tests/fixtures/`.

When a legacy dataset is migrated, document its provenance, acquisition method,
date range, schema, and any redistribution constraints.
