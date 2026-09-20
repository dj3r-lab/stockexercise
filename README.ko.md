# stockexercise

[English version](README.md)

정량 연구와 백테스트를 재구축하는 renewal 프로젝트다.

## 프로젝트 상태

이 repository는 private `stockexercise-legacy` archive의 clean successor다.
Legacy code, data, research note는 역사적 근거로 취급하며 behavior, assumption,
reference output을 이해한 뒤에만 migration한다.

현재 legacy-compatible migration slice 세 개가 Gate G까지 완료되었다.

1. **KFAC BTC backtest**
   - 2,087-row equity full regression;
   - exact trade event 500개;
   - same-row-close compatibility semantics 검증 완료.
2. **BTC volatility breakout (`k=0.2`)**
   - 2,087-row equity full regression;
   - entry 1,491개 / next-row liquidation 1,490개;
   - target/tick/quantity/Decimal(float) compatibility semantics 검증 완료.
3. **Inverse ETF backtest**
   - 301-row state full regression;
   - BUY 88 / SELL 44 / HOLD 169;
   - final `CASH=1,650`, `STOCK=1,010`, `POCKET=5,501,100`,
     `OUTPUTRATE=10.022%`;
   - legacy PMA100/look-ahead/counter/execution semantics를 compatibility
     path에만 격리.

현재 repository validation 결과:

```text
26 passed in 0.24s
All checks passed!
```

세 completed slice에서 반복 evidence로 project-wide 공통화를 정당화한 계산
boundary는 calendar CAGR와 running-peak MDD뿐이다. Execution, portfolio
accounting, multi-series alignment는 계속 strategy-specific으로 유지한다.

다음 migration target은
**`stockexercise-legacy/실험용/양방향백테스트_코드만.ipynb`의 code cell 0**으로
선정했다. Gate B inspection 대상으로만 선정한 상태다. 이 cell은 leverage/inverse
두 상품을 사용하는 breakout path이며 exact archived input
`실험용/코스피지수 내역20040102-20230125실험용.csv`를 참조한다. 네 번째
target에 대한 compatibility claim은 아직 없다.

## 목표

- economically meaningful legacy behavior를 보존하거나 의도적으로 교체한다.
- backtest를 reproducible, testable, auditable하게 만든다.
- reusable calculation logic을 data I/O 및 presentation side effect와 분리한다.
- credential, machine-specific path, large/local raw artifact를 source code에서
  배제한다.
- 여러 concrete migration target이 필요성을 입증한 뒤에만 shared abstraction을
  도입한다.
- research notebook과 reusable library code를 분리한다.

## Repository 구조

```text
stockexercise/
├── src/stockexercise/        # reusable Python package
├── tests/                    # unit and regression tests
│   └── fixtures/             # deterministic regression fixtures
├── notebooks/                # exploratory research only
├── data/                     # local data policy/documentation
└── docs/                     # architecture, migration, assumptions, validation
```

## 현재 구현 구조

```text
normalized strategy input
    ├─ KFAC Date/close CSV
    │       ↓
    │   stockexercise.kfac
    ├─ volatility-breakout OHLC CSV
    │       ↓
    │   stockexercise.volatility_breakout
    └─ inverse-ETF aligned Date/inverse/KOSPI CSV
            ↓
        stockexercise.inverse_etf

strategy-produced equity series
    ├─ KFAC ───────────────────────────┐
    └─ volatility breakout ────────────┤
                                      ↓
                            stockexercise.metrics
                                ├─ calendar_cagr
                                └─ running_peak_mdd
```

세 compatibility core는 서로 다른 execution, sizing, accounting, precision
semantics를 의도적으로 보존한다. Inverse ETF slice를 shared metric이나 generic
execution engine에 억지로 맞추지 않는다. 현재 generic execution/accounting 또는
multi-series alignment abstraction을 만들 evidence는 부족하다.

## 개발 환경

Python 3.12 이상이 필요하다.

```bash
python -m pip install -e ".[dev]"
python -m pytest -q
python -m ruff check .
```

가장 최근 완료된 validation:

```text
26 passed in 0.24s
All checks passed!
```

## 문서

Canonical project documentation:

- `docs/architecture.md`
- `docs/data-flow.md`
- `docs/backtest-assumptions.md`
- `docs/validation.md`
- `docs/migration/legacy-inventory.md`
- `docs/migration/migration-map.md`

각 canonical English 문서는 synchronized Korean counterpart를 가진다.

## Legacy reference

Historical implementation은 별도의 private `stockexercise-legacy` repository에
보존한다. Renewal repository는 legacy tree를 통째로 복사하지 않고 inventory,
as-is tracing, baseline capture, migration decision, implementation, validation,
handoff 순으로 component를 점진적으로 migration한다.
