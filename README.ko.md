# stockexercise

[English version](README.md)

정량 연구와 백테스트를 재구축하는 renewal 프로젝트다.

## 프로젝트 상태

이 repository는 private `stockexercise-legacy` archive의 clean successor다.
Legacy code, data, research note는 역사적 근거로 취급하며 behavior, assumption,
reference output을 이해한 뒤에만 migration한다.

현재 legacy-compatible migration slice 두 개가 Gate G까지 완료되었다.

1. **KFAC BTC backtest**
   - 2,087-row equity full regression;
   - exact trade event 500개;
   - same-row-close compatibility semantics 검증 완료.
2. **BTC volatility breakout (`k=0.2`)**
   - 2,087-row equity full regression;
   - entry 1,491개 / next-row liquidation 1,490개;
   - target/tick/quantity/Decimal(float) compatibility semantics 검증 완료.

현재 repository validation 결과:

```text
17 passed
All checks passed!
```

두 번째 migration에서 충분한 evidence가 확보되어 calendar CAGR와 running-peak
MDD만 shared function으로 추출했다. Execution과 portfolio accounting은 계속
strategy-specific으로 유지한다.

다음 migration target은
**`stockexercise-legacy/실험용/인버스 백테스트.ipynb`의 code cell 1**로
선정했다. 현재 Gate B inspection 대상으로 선정된 상태이며 아직 migration
classification 또는 implementation을 수행하지 않았다. Notebook에는 candidate
final result로 `POCKET=5,501,100`, `OUTPUTRATE=10.022%`가 저장되어 있지만,
source가 참조하는 root-level `코스피지수 내역.csv`가 legacy tree의 정확한 해당
path에 존재하지 않으므로 baseline capture 전에 input provenance를 해결해야 한다.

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
    └─ volatility-breakout OHLC CSV
            ↓
strategy-specific calculation
    ├─ stockexercise.kfac
    └─ stockexercise.volatility_breakout
            ↓
strategy-produced equity series
            ↓
stockexercise.metrics
    ├─ calendar_cagr
    └─ running_peak_mdd
```

KFAC와 volatility breakout은 서로 다른 execution, accounting,
equity-precision semantics를 의도적으로 보존한다. Shared metric layer는 이 차이를
없애지 않는다.

## 개발 환경

Python 3.12 이상이 필요하다.

```bash
python -m pip install -e ".[dev]"
python -m pytest -q
python -m ruff check .
```

가장 최근 완료된 validation:

```text
17 passed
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
