# Deliberate changes to legacy behavior

[한국어](legacy-deviations.ko.md) · [Run both comparisons](../../examples/review_backtests.py)

## 1. SmallMT currency timing

**Accepted corrections for target 15**

The [legacy reference](../../tests/fixtures/usd_quant_smallmt/expected_states.csv) and the [corrected reference](../../tests/fixtures/usd_quant_smallmt/expected_corrected_states.csv) remain separate. The [regression test](../../tests/test_usd_quant_smallmt_regression.py) checks the corrected path for each trading date.

1. **Stop timing.** All 83 new SmallMT positions closed on their entry date in the legacy reference. The [current runner](../../src/stockexercise/usd_quant_smallmt.py) records whether USD was held at the start of the day. Only those existing positions undergo the stop check using the previous valuation. A new entry becomes eligible on a later date.
2. **Sale limit.** The legacy path had negative USD holdings on three days, first reaching −165 USD on 2017-12-01. When the monthly sale would exceed holdings, the corrected rule draws on residual KRW first and caps the sale at the available USD. The amount actually transferred determines the new equity allocation. See [§25 of the assumptions](../backtest-assumptions.md) for the separate KRW shortfall.

## 2. Constrained random portfolio search

**Accepted redesign for target 16**

### Why the first input received more weight on average

The [original four-input sampler](../../tests/fixtures/portfolio_optimizer/build_fixture.py) gives each successive input a squared cosine fraction of the weight left over. Its angles are independent and the mean of each squared cosine is 1/2. The first input therefore receives half the total in expectation, the second receives half of the remaining half, and the final pair splits the rest in expectation.

| Input position | 1 | 2 | 3 | 4 |
|---|---:|---:|---:|---:|
| Original expected weight | 50% | 25% | 12.5% | 12.5% |
| Redesigned expected weight | 25% | 25% | 25% | 25% |

There was no evidence that the input order expressed a deliberate preference. The [current sampler](../../src/stockexercise/constrained_portfolio_search.py) normalizes independent exponential draws to obtain a `Dirichlet(1, …, 1)` vector. By symmetry, each of the four weights has mean 1/4. The seed and input order still matter for a finite run.

### Other changes

- Require identical date vectors to prevent combining values from different dates at the same row number.
- Evaluate and report the selected weights at full precision. The original asymmetric rounding is retained only in the historical comparison.
- Raise `NoEligiblePortfolioError` with diagnostics when no candidate meets the constraint.

The [original comparison](../../tests/fixtures/portfolio_optimizer/metadata.json) records a replay of the old sampling and rounding rules. The [new acceptance reference](../../tests/fixtures/portfolio_optimizer/renewal_acceptance_seed0.json) covers the redesigned search. The [regression tests](../../tests/test_constrained_portfolio_search_regression.py) check the preserved evaluator and the new sampler separately.
