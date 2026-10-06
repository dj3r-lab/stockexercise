# Legacy Deviations

[English version](legacy-deviations.md)

## 1. SmallMT 달러 마켓타이밍 — corrected semantics

**Status:** accepted

15번째 target은 검증된 두 legacy defect를 의도적으로 재현하지 않는다.

1. Legacy는 SmallMT position 83개를 열고 83개 모두 같은 row에서 청산한다. Replacement: 새로 연 position은 이후 row부터 stop 대상이며 row 시작 시 이미 보유한 position은 previous-mark DMA stop timing을 유지한다.
2. Legacy에는 negative USD holdings row가 3개 있으며 첫 row는 2017-12-01, `D = -165`다. Replacement: monthly sell이 holdings를 초과하면 residual KRW를 먼저 사용하고 실제 USD holdings 이하만 매도하며 USD holdings를 0 아래로 내리지 않는다.

Legacy characterization은 `expected_states.csv`, corrected acceptance는 `expected_corrected_states.csv`에 별도로 유지한다.
