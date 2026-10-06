# Legacy Deviations

[한국어 버전](legacy-deviations.ko.md)

## 1. SmallMT dollar-market timing — corrected semantics

**Status:** accepted

The fifteenth target intentionally does not reproduce two verified legacy defects.

1. Legacy opens 83 SmallMT positions and liquidates all 83 on the same row. Replacement: a newly opened position is not stop-eligible until a later row; positions held at row start retain previous-mark DMA stop timing.
2. Legacy produces three negative-USD-holding rows, first 2017-12-01 with `D = -165`. Replacement: when a monthly sell would exceed holdings, use residual KRW first, then sell at most actual USD holdings; never permit USD holdings below zero.

Legacy characterization remains frozen in `expected_states.csv`; corrected acceptance remains separately frozen in `expected_corrected_states.csv`.
