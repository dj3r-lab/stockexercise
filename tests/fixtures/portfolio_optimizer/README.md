# Portfolio optimizer Gate C characterization

Run from the renewal repository:

```bash
python tests/fixtures/portfolio_optimizer/build_fixture.py --legacy-root ../stockexercise-legacy
```

This is a deterministic **characterization** baseline, not a recovered historical run.

Fixed parameters: explicit archived four-ETF input order, seed 0, 1,751 source-form trials,
CAGR floor 0.543, initial Asset 250,000 KRW.

Generated files: `input.csv`, `expected_trials.csv`,
`expected_selected_equity.csv`, `metadata.json`.
