# 아키텍처

[English version](architecture.md)

## 기본 원칙

재사용 가능한 backtest/research core는 notebook, Selenium, broker GUI
automation, messaging integration 또는 machine-specific filesystem path에
의존하지 않는다.

## 계획된 layer

```text
data adapters
    ↓
normalized data models
    ↓
factor / signal logic
    ↓
strategy
    ↓
execution + portfolio accounting
    ↓
metrics
```

Broker 및 notification integration은 optional boundary adapter로 둔다.

## 현재 구현된 slice — KFAC

첫 renewal implementation은 전체 planned layer 구조보다 의도적으로 작다.
KFAC migration use case가 실제로 요구하는 boundary만 구현한다.

```text
CSV fixture / normalized research input
    ↓
stockexercise.kfac_csv.load_kfac_csv
    ↓
list[KFACPrice]
    ↓
stockexercise.kfac.run_kfac_backtest
    ↓
KFACResult
    ├─ rows: row별 SMA/action/cash/BTC/equity state
    ├─ trades: BUY/SELL execution event
    └─ summary: final cash/BTC, CAGR, MDD
```

책임은 다음과 같다.

- `src/stockexercise/kfac_csv.py`는 I/O boundary이며 이 compatibility
  slice에 필요한 normalized `Date`, `close` field만 parse한다.
- `src/stockexercise/kfac.py`는 deterministic compatibility calculation을
  담당한다. Explicit configuration, SMA/warm-up, signal state transition,
  same-close execution, fee/accounting behavior, row equity, CAGR, MDD가 여기에
  포함된다.
- Calculation core는 filesystem path assumption, pandas dependency, plotting
  side effect, Excel write, broker integration, network dependency를 갖지 않는다.
- Regression fixture는 `tests/fixtures/kfac/`에 있으며 runtime package data가
  아니다.

현재 slice만으로 shared generic strategy, execution, portfolio, metrics
framework를 만들 근거는 아직 없다. 두 번째 concrete use case가 reusable
boundary를 입증할 때까지 이러한 abstraction은 defer한다.

## Compatibility boundary

KFAC core는 `docs/migration/migration-map.ko.md`와
`docs/backtest-assumptions.ko.md`에서 승인한 financial semantics를
의도적으로 보존한다. 특히 same-row close execution은 compatibility rule이며
future canonical execution model로 승인된 것이 아니다.

Normalized input boundary는 legacy Excel script와 의도적으로 다르다.
Duplicate 또는 non-monotonic date는 반복적인 first-match DataFrame lookup으로
조용히 처리하지 않고 reject한다.

## Migration 원칙

Legacy file을 기계적으로 옮기지 않는다. 각 migrated component에 대해:

1. legacy source와 dependency를 확인한다;
2. intended behavior를 명시한다;
3. 작은 reproducible fixture를 만든다;
4. test를 작성한다;
5. renewal module을 구현한다;
6. frozen legacy reference와 renewal output을 비교한다;
7. deliberate behavior change를 문서화한다.


## 두 번째 migration target 이후 planned shared boundary

BTC volatility breakout은 두 번째 concrete migration target이다. Gate B/C/D evidence를 통해 KFAC 하나만으로는 정당화할 수 없었던 shared abstraction 하나가 이제 근거를 갖게 되었다.

- calendar-day CAGR 계산을 shared metrics function으로 추출;
- running-peak drawdown 계산을 shared metrics function으로 추출.

Shared metric layer는 각 strategy가 이미 생성한 equity value를 입력받아야 하며 하나의 portfolio precision policy를 모든 strategy에 강제하면 안 된다. KFAC는 drawdown tracking 전에 row equity를 소수 둘째 자리로 round하지만 volatility breakout은 자체 unrounded equity path를 유지한다. 이 strategy-specific equity production은 shared metric boundary 밖에 둔다.

Execution과 portfolio accounting은 두 번째 slice에서도 strategy-specific으로 유지한다. KFAC와 volatility breakout은 holding period, sizing, execution price, quantity precision, integer truncation, ending-position semantics가 materially 다르므로 generic execution/accounting engine은 계속 deferred 상태다.
