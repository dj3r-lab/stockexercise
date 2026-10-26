# Legacy Deviations

[한국어 버전](legacy-deviations.ko.md)

## 1. SmallMT dollar-market timing — corrected semantics

**Status:** accepted

The fifteenth target intentionally does not reproduce two verified legacy defects.

1. Legacy opens 83 SmallMT positions and liquidates all 83 on the same row. Replacement: a newly opened position is not stop-eligible until a later row; positions held at row start retain previous-mark DMA stop timing.
2. Legacy produces three negative-USD-holding rows, first 2017-12-01 with `D = -165`. Replacement: when a monthly sell would exceed holdings, use residual KRW first, then sell at most actual USD holdings; never permit USD holdings below zero.

Legacy characterization remains frozen in `expected_states.csv`; corrected acceptance remains separately frozen in `expected_corrected_states.csv`.


## 2. Portfolio constrained random-search — redesigned semantics

**Status:** accepted for target #16 Gate D

The sixteenth target intentionally does not reproduce several source behaviors that are either
order-dependent without evidence of intended priors, unsafe at the input boundary, or internally
inconsistent.

1. **Order-biased candidate sampling is replaced.** The source hyperspherical-angle construction gives
   different expected weights by input position. Renewal uses an exchangeable Dirichlet(1, ..., 1)
   simplex sampler with an explicit seed. This is a deliberate redesign; the repository does not claim
   that this distribution was the unrecoverable historical intent.
2. **Positional calendar alignment is rejected.** Renewal requires exact equal date vectors and explicit
   validation instead of silently combining different dates by row number.
3. **Post-selection asymmetric rounding is removed from financial state.** Renewal reports and evaluates
   the selected full-precision weight vector consistently. The source rounded replay remains
   characterization evidence only.
4. **No-feasible-candidate failure becomes explicit.** Renewal raises `NoEligiblePortfolioError` rather
   than relying on an uncaught empty-list/minimum/index failure.

The original Gate C characterization files remain immutable and continue to document the source-form
sampler and rounded replay. A separate renewal acceptance reference must be frozen for the Gate-D-approved
seeded sampler before Gate F.
