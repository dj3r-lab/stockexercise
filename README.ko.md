# stockexercise

[English version](README.md)

정량 연구와 백테스트를 재구축하는 renewal 프로젝트다.

## 프로젝트 상태

이 repository는 private `stockexercise-legacy` archive의 clean successor다.
Legacy code, data, research note는 역사적 근거로 취급하며 behavior, assumption,
reference output을 이해한 뒤에만 migration한다.

첫 end-to-end migration target인 KFAC BTC backtest는 Gate G까지 완료되었다.

- legacy behavior 추적 및 문서화 완료;
- frozen input/reference output 확보;
- migration decision 및 financial assumption 기록;
- legacy-compatible renewal implementation 추가;
- 전체 local pytest suite `8 passed in 0.55s`;
- suite에는 full 2,087-row / 500-trade regression 포함;
- canonical documentation 및 handoff review 완료.

다음 migration target으로
`stockexercise-legacy/실험용/변동성돌파/변동성 돌파.ipynb`의 BTC volatility-breakout
backtest를 선정했다. 현재는 Gate B inspection 대상으로 선정된 상태이며 아직
migration classification 또는 implementation을 수행하지 않았다.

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

## 구현된 KFAC slice

```text
normalized Date,close CSV
    ↓
stockexercise.kfac_csv.load_kfac_csv
    ↓
list[KFACPrice]
    ↓
stockexercise.kfac.run_kfac_backtest
    ↓
KFACResult
```

KFAC slice는 validated legacy compatibility semantics를 의도적으로 보존하며
same-row close execution도 포함한다. 이는 regression compatibility를 위한
historical convention이지 future canonical execution model로 승인된 것은 아니다.

## 개발 환경

Python 3.12 이상이 필요하다.

```bash
python -m pip install -e ".[dev]"
python -m pytest -q
```

가장 최근 완료된 KFAC validation에서 전체 suite 결과는 다음과 같았다.

```text
8 passed in 0.55s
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
