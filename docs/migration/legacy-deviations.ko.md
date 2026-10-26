# Legacy Deviations

[English version](legacy-deviations.md)

## 1. SmallMT 달러 마켓타이밍 — corrected semantics

**Status:** accepted

15번째 target은 검증된 두 legacy defect를 의도적으로 재현하지 않는다.

1. Legacy는 SmallMT position 83개를 열고 83개 모두 같은 row에서 청산한다. Replacement: 새로 연 position은 이후 row부터 stop 대상이며 row 시작 시 이미 보유한 position은 previous-mark DMA stop timing을 유지한다.
2. Legacy에는 negative USD holdings row가 3개 있으며 첫 row는 2017-12-01, `D = -165`다. Replacement: monthly sell이 holdings를 초과하면 residual KRW를 먼저 사용하고 실제 USD holdings 이하만 매도하며 USD holdings를 0 아래로 내리지 않는다.

Legacy characterization은 `expected_states.csv`, corrected acceptance는 `expected_corrected_states.csv`에 별도로 유지한다.


## 2. Portfolio constrained random-search — redesigned semantics

**Status:** target #16 Gate D accepted

16번째 target은 intended prior evidence 없이 input order에 의존하거나 input boundary에서 안전하지
않거나 내부적으로 서로 일치하지 않는 source behavior를 의도적으로 재현하지 않는다.

1. **Order-biased candidate sampling 교체.** Source hyperspherical-angle construction은 input
   position별 expected weight가 다르다. Renewal은 explicit seed를 갖는 exchangeable
   Dirichlet(1, ..., 1) simplex sampler를 사용한다. 이는 deliberate redesign이며 해당 distribution이
   복구 불가능한 historical intent였다고 주장하지 않는다.
2. **Positional calendar alignment 거부.** Renewal은 row number로 서로 다른 date를 조용히 합치지
   않고 exact equal date vector와 explicit validation을 요구한다.
3. **Post-selection asymmetric rounding을 financial state에서 제거.** Renewal은 selected
   full-precision weight vector 하나를 일관되게 report/evaluate한다. Source rounded replay는
   characterization evidence로만 유지한다.
4. **No-feasible-candidate failure를 explicit하게 변경.** Renewal은 uncaught empty-list/minimum/index
   failure 대신 `NoEligiblePortfolioError`를 raise한다.

Original Gate C characterization file은 immutable하게 유지해 source-form sampler와 rounded replay를
계속 기록한다. Gate F 전에 Gate-D-approved seeded sampler에 대한 별도 renewal acceptance
reference를 freeze해야 한다.
