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

첫 KFAC slice 시점에는 하나의 use case만으로 shared strategy, execution,
portfolio, metric abstraction을 만들 근거가 없었다. 이후 두 번째 migrated
strategy에서 CAGR와 drawdown metric boundary만 공통화할 evidence가 확보되어
아래와 같이 추출했다. Shared strategy, execution, portfolio abstraction은 계속
deferred 상태다.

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


## 구현된 두 번째 slice — volatility breakout 및 shared metrics

두 번째 concrete migration target은 evidence가 뒷받침하는 최소 shared boundary와 함께 구현되었다.

```text
normalized OHLC CSV
    ↓
stockexercise.volatility_breakout_csv.load_volatility_breakout_csv
    ↓
list[VolatilityBreakoutBar]
    ↓
stockexercise.volatility_breakout.run_volatility_breakout
    ↓
VolatilityBreakoutResult
```

Shared metrics:

```text
strategy-produced equity series
    ├─ stockexercise.metrics.calendar_cagr
    └─ stockexercise.metrics.running_peak_mdd
```

`stockexercise.kfac`도 이제 동일 shared metric function을 사용하지만 KFAC는 metric에 전달하기 전에 자체 2-decimal row equity를 만든다. Volatility breakout은 자체 unrounded equity path를 유지하므로 shared metric layer는 하나의 portfolio precision policy를 강제하지 않는다.

Volatility-breakout execution/accounting은 `stockexercise.volatility_breakout`에 strategy-specific으로 유지한다. Gate D에서 승인한 target-price, quantity-step, next-open liquidation, same-day re-entry, fee, Decimal(float) truncation, final-open-position semantics를 보존한다.

Generic execution/accounting engine은 계속 deferred 상태다. 두 번째 slice의 regression fixture는 `tests/fixtures/volatility_breakout/`에 존재한다.

## 구현된 세 번째 slice — inverse ETF compatibility

세 번째 migration slice는 inverse-ETF-specific normalized/aligned input
boundary와 compatibility core를 추가했다.

```text
normalized Date / inverse open-close / KOSPI open-close CSV
    ↓
stockexercise.inverse_etf_csv.load_inverse_etf_csv
    ↓
strictly increasing unique date의 list[InverseETFBar]
    ↓
stockexercise.inverse_etf.run_inverse_etf_backtest
    ↓
InverseETFResult
```

이 slice의 execution/accounting state는 KFAC와 volatility breakout과 분리해서
유지한다. Gate D에서 승인한 legacy PMA100 arithmetic,
current-day-close-dependent BUY condition, whole-share sizing, +/- KRW 5/10
execution-price adjustment, anomalous legacy counter, explicit fee 없음,
final open-position mark-to-market을 compatibility path에서 보존한다.

Adapter는 reverse chronology를 normalize하고 ambiguous date ordering을
reject한다. Dead KOSPI/KOSDAQ Small moving-average calculation, inactive
stop-loss, notebook presentation은 core에 포함하지 않는다.

세 번째 use case까지도 generic execution/accounting engine을 정당화하지 않는다.
또한 migrated multi-series strategy는 아직 하나뿐이므로 generic multi-series
alignment abstraction 역시 premature하다. 현재 evidence-backed shared boundary는
KFAC와 volatility breakout에서 이미 확립된 CAGR/MDD metric layer다.

Gate F에서 repository test 26개와 Ruff가 모두 통과했다. 세 번째 slice는 Gate G까지
완료되었다.

## 구현된 네 번째 slice — 양방향 breakout compatibility

Gate E에서 strategy-specific 네 번째 compatibility slice를 구현했다.

Implemented boundary:

```text
normalized bidirectional OHLC fixture
    ↓
bidirectional-specific CSV adapter
    ↓
typed date/leverage/inverse row sequence
    ↓
bidirectional compatibility core
    ↓
structured 4,717-row state result
    └─ exact regression 이후 optional shared running_peak_mdd
```

Generic execution/accounting engine은 도입하지 않는다. 네 번째 target의 liquidation timing, tie priority, large-integer state, Decimal precision-28 behavior, negative residual cash는 기존 strategy core와 materially 다르다.

Generic multi-series alignment engine도 도입하지 않는다. Inverse ETF는 distinct source series 사이 alignment가 필요했지만 bidirectional source는 이미 한 row에 두 product series를 함께 저장한다. Gate E에서 behavior-identical duplication이 실제로 드러날 때만 common date-sequence validation helper를 검토한다.

Generic Decimal/monetary precision engine도 승인하지 않는다. 네 번째 core가 frozen compatibility baseline에 필요한 explicit local Decimal context를 자체 소유한다.

Gate F에서 repository test **37개**와 Ruff가 모두 통과했다. Shared
`running_peak_mdd` 호출도 full regression 안에서 frozen `-38.78%` target을
재현했다. 네 번째 slice는 Gate G까지 완료되었다.

## 구현된 다섯 번째 slice — USD/quant 50:50 compatibility

Deterministic fixed-50:50 quant/USD compatibility slice를 Gate E에서 구현했다.
Boundary는 strategy/domain-specific으로 유지한다.

```text
normalized FX CSV ──────→ FXRateRow sequence ───┐
                                                ├─→ usd_quant_50_50 compatibility core
normalized quant CSV ───→ QuantEquityRow sequence┘
                                                     ↓
                                           structured 3,897-row state result
                                                     ├─ legacy_cagr(15.76 years)
                                                     └─ shared running_peak_mdd
```

Core는 source binary64/int/ceil arithmetic, quant-driven exact-date FX
alignment, first-row/second-row initialization, first-quant-row monthly
rebalance, integer USD holding, negative value를 포함한 residual KRW, source
legacy CAGR reporting을 보존한다. Machine-specific path, pandas notebook I/O,
date-string slicing, dead `TDC`, print side effect는 architecture-level
compatibility requirement가 아니다.

이는 여전히 첫 번째 deep-inspected portfolio-rebalancing/FX-account case다.
따라서 generic portfolio, rebalancing, execution, FX-accounting,
monetary-precision engine은 도입하지 않는다. Corrected non-negative accounting과
canonical calendar CAGR는 별도 evidence를 요구하는 deferred path로 유지한다.


Gate E implementation:

- `src/stockexercise/usd_quant_50_50.py`;
- `src/stockexercise/usd_quant_50_50_csv.py`;
- focused core test;
- normalized CSV adapter test;
- full 3,897-row regression test.

현재 sandbox에서 실행 가능한 focused test는 `12 passed in 0.04s`로 통과했다.
Committed Gate C normalized input을 date-aware month-transition rule로 독립
replay한 결과 frozen state 3,897개 전부 mismatch 0건이었다. Complete
current-main pytest/Ruff는 Gate F 작업으로 남아 있다. 현재 sandbox에는 complete
repository checkout이 없고 Ruff가 설치되어 있지 않으며 network도 차단되어 있어
이 세션에서 전체 suite를 실행하지 못했다.


다섯 번째 slice Gate F/G 종료:

- 사용자 local current-main pytest: `50 passed in 1.07s`;
- Ruff: `All checks passed!`;
- complete suite에 full 3,897-row regression이 포함됨;
- 따라서 다섯 번째 slice는 Gate G까지 완료.

다섯 번째 concrete case가 추가되었지만 accounting, alignment, precision
semantics는 여전히 strategy-specific이므로 generic portfolio/rebalancing
engine을 정당화하지 않는다. 다음 architecture 작업은 broader portfolio
framework extraction이 아니라 새 migration target 선정/inspection이다.


## 구현된 여섯 번째 slice — ETF volatility-breakout compatibility

Gate E에서 KODEX 반도체 ETF path용 **별도 named compatibility core**를 구현했다.
기존 BTC `volatility_breakout` core는 generic execution engine으로 확장하지 않는다.

Planned boundary:

```text
tests/fixtures/etf_volatility_breakout/input.csv
    ↓
ETF-specific normalized CSV adapter
    ↓
ETFVolatilityBreakoutBar sequence
    ↓
etf_volatility_breakout compatibility core
    ↓
structured 4,181-row state result
    ├─ shared calendar_cagr
    ├─ shared running_peak_mdd
    └─ buy-and-hold CAGR summary
```

ETF core에서 보존:

- two-row warm-up;
- previous-row range와 `k` breakout formula;
- strict `high > goal` trigger;
- 5-KRW ETF target grid;
- three-tick(+15 KRW) entry offset;
- source fee/truncation arithmetic과 whole-share sizing;
- same-row re-entry 판단 전에 next-row open liquidation;
- source `open == high` two-tick liquidation penalty;
- final open-position mark-to-market;
- source days/365 CAGR와 running-peak MDD.

BTC execution/accounting state machine은 재사용하지 않는다. BTC는 fractional
quantity stepping과 다른 price ladder를 사용하지만 ETF path는 whole shares,
고정 5-KRW tick, special liquidation penalty, mixed Decimal/float truncation을
사용한다.

BTC/ETF 반복 evidence로 **conceptual** volatility-breakout family는 확인되지만
generic execution engine이나 새 shared signal framework를 만들 근거로는
충분하지 않다. One-line raw breakout formula를 추출하면 meaningful
responsibility를 제거하지 않으면서 indirection만 늘어난다. 따라서 승인된 shared
runtime boundary는 기존 metric layer만 유지한다.

Generic OHLC data model도 deferred다. ETF source의 explicit zero-open guard는
기존 BTC input-validation contract와 다르다.

`open == high` penalty의 corrected market-execution behavior는 intended
corrected rule이 입증되지 않았으므로 별도 deferred path로 남긴다.


Gate E implementation:

- `src/stockexercise/etf_volatility_breakout.py`;
- `src/stockexercise/etf_volatility_breakout_csv.py`;
- `tests/test_etf_volatility_breakout.py`;
- `tests/test_etf_volatility_breakout_csv.py`;
- `tests/test_etf_volatility_breakout_regression.py`.

현재 sandbox에서 수행한 implementation validation:

- focused core/CSV test: `10 passed in 0.10s`;
- Python syntax compile: 통과;
- 새 파일 100자 초과 line scan: 통과;
- committed implementation/test blob SHA가 local validated source와 모두 일치.

Complete current-main pytest와 Ruff는 Gate F 작업으로 남아 있다. 현재 sandbox에는
private repository 전체 checkout이 없고 Ruff도 설치되어 있지 않다.


여섯 번째 slice Gate F/G 종료:

- 사용자 local complete current-main pytest: `61 passed in 1.07s`;
- Ruff: `All checks passed!`;
- committed 4,181-row ETF full regression이 passing suite에 포함됨;
- tolerance 완화나 financial-semantic 변경 없이 통과;
- 따라서 여섯 번째 slice는 Gate G까지 완료.

이 validation 결과는 Gate D architecture boundary를 다시 확인한다. ETF
compatibility core는 BTC execution/accounting state machine과 분리된 상태를
유지하고, shared metric layer만 cross-slice abstraction으로 유지한다.

## 구현된 일곱 번째 slice — TradingView strategy-4 analytics boundary

Gate D는 upstream TradingView strategy를 복원하는 대신 narrow state-to-analytics
slice를 승인한다.

```text
normalized account-state CSV
Date / Event / Cash / BTC / BTCPrice
    ↓
tradingview_strategy4_analytics_csv adapter
    ↓
typed state sequence
    ↓
tradingview_strategy4_analytics core
    ↓
row analytics
Asset / RunningPeak / DrawdownPercent / RunningMDDPercent
    ↓
summary
calendar_cagr
```

Architecture decision:

- account-state boundary를 명시적으로 유지;
- upstream signal/execution behavior를 발명하거나 추정 구현하지 않음;
- corrected summary에는 existing shared `calendar_cagr` reuse;
- row-level running peak/drawdown/MDD는 이 slice 내부에 유지. 현재 shared
  `running_peak_mdd` API는 rounded final summary만 반환하기 때문;
- 하나의 새 row-path use case만으로 shared metrics API를 확장하지 않음;
- generic account-state analytics engine, execution engine, position engine,
  TradingView abstraction을 도입하지 않음.

일곱 번째 target은 프로젝트의 기존 abstraction 규칙을 유지하면서
**post-execution analytics boundary**에 대한 새 architecture evidence를 제공한다.

Legacy CAGR 값은 evidence로만 유지하며, 승인된 renewal summary는 first/last
active row에 existing calendar-day CAGR convention을 적용한다.

### 일곱 번째 slice Gate E implementation

Shared execution/accounting abstraction을 확장하지 않고 계획된 일곱 번째 slice
boundary를 구현했다.

```text
normalized account-state CSV
    ↓
load_tradingview_strategy4_analytics_csv
    ↓
list[TradingViewStrategy4State]
    ↓
run_tradingview_strategy4_analytics
    ↓
TradingViewStrategy4AnalyticsResult
    ├─ full row analytics path
    └─ corrected shared calendar_cagr summary
```

Core가 unrounded row-level running peak/drawdown/MDD path를 소유한다. Existing
summary-only `running_peak_mdd` API는 변경하지 않았다.

이번 구현은 post-execution analytics boundary에 대한 concrete evidence를
추가하지만 generic account-state analytics framework를 정당화하지는 않는다.

## 구현된 여덟 번째 slice — fixed-return risk-management compatibility

여덟 번째 Gate E slice는 다음 narrow transformation boundary를 추가한다.

```text
ordered ReturnPercent CSV
    ↓ upbit_risk_management_csv
typed ordered observations
    ↓ upbit_risk_management
structured Cash / Invested / TotalAccount state path
    ├─ managed gross returns
    └─ local population standard deviation
```

이 boundary는 execution, portfolio, market-data engine이 아니다. Date, symbol,
OHLCV, order, fee, fill, exchange semantics를 갖지 않는다. Input order는
explicit하게 검증하며 historical provenance는 runtime contract 밖에 둔다.

새 shared abstraction은 도입하지 않았다. 하나의 fixed-return reallocation
transformation만으로 project-wide risk-management/portfolio API를 정당화할
근거가 부족하므로 named target-specific implementation으로 유지한다.


## 구현된 아홉 번째 slice — domestic-equity fundamental-factor compatibility

아홉 번째 slice는 frozen historical workbook evidence에서 재현 가능한 primary-path factor formula를 target-specific pure calculation boundary로 추가한다.

```text
명시적 unit을 가진 named finite fundamental input
    ↓ domestic_fundamental_factors
named compatibility factor output
    ↓
five-row / twelve-output frozen regression
```

이 boundary는 Selenium/network acquisition, browser state, positional scraping, exact historical notebook-version recovery, unsupported fallback path를 포함하지 않는다. Legacy에서 PBR/ROE라고 부른 observed formula는 total assets를 denominator로 사용하므로 renewal에서는 conventional factor name이 아니라 explicit compatibility name으로만 노출한다.

Generic factor framework는 도입하지 않는다. 하나의 deterministic domestic-equity calculation slice만으로 project-wide factor engine을 정당화할 evidence가 부족하다.

## 구현된 열 번째 slice — small-cap composite market timing

```text
chronological SmallCapMarketTimingObservation sequence
    ↓
current-inclusive MA3 / MA5 / MA10
    ↓
BUY_CONDITION / SELL_CONDITION
```

Compatibility를 위해 primary legacy current-first binary64 accumulation order를 보존한다. Live provider/browser acquisition, raw provider parsing, timezone/session-close/freshness semantics, execution timing, downstream portfolio logic, source-download provenance는 이 boundary 밖에 둔다. 하나의 signal family만으로 shared market-regime 또는 generic time-series abstraction을 도입하지 않는다.

## 구현된 열한 번째 slice — dynamic quant/USD inverse-volatility compatibility

열한 번째 slice는 USD/quant notebook family의 legacy code cell 8을 target-specific compatibility boundary로 추가한다.

```text
locked normalized FX/quant rows
    ↓
usd_quant_inverse_volatility
    ├─ previous-month reverse-order adjacent returns
    ├─ quant / FX sleeve population std
    ├─ two-sleeve inverse-volatility allocation
    ├─ legacy monthly USD accounting / close marking
    └─ legacy CAGR + daily population std + shared final MDD
```

Architecture decision:

- fifth-slice normalized row/input contract와 exact-date alignment semantics 재사용;
- generic risk-parity API가 아니라 named inverse-volatility compatibility slice로 유지;
- regression에서 material함이 확인된 source-specific binary64 operation order 보존;
- existing shared final running-peak MDD metric만 재사용;
- post-validation review 후에도 fifth/eleventh monthly accounting loop는 local 유지;
- shared accounting/rebalancing kernel은 별도 refactor baseline과 가능하면 세 번째 validated allocation-policy implementation 이후 재검토.

Gate F evidence는 focused target validation `13 passed in 0.35s`, complete repository validation `112 passed in 1.25s`, Ruff `All checks passed!`다. Initial residual-KRW regression failure는 frozen fixture/tolerance 변경 없이 legacy `1 - b` rebalance arithmetic을 복원하여 해결했다.


## 열두 번째 slice Gate D architecture decision — narrow quant/USD accounting candidate

열두 번째 Gate D review로 deferred quant/USD accounting abstraction의 상태를 갱신한다.

이제 **narrow family-specific accounting transition**을 정의할 evidence threshold는 충족한다.

- fifth fixed-50:50과 eleventh inverse-volatility는 validated renewal implementation;
- twelfth momentum-score는 full-state Gate C oracle freeze 완료;
- cell 6/8은 post-policy accounting block이 동일하고 cell 7도 breadth-survey evidence를 추가;
- monthly target quant weight만 policy output으로 공급하는 common transition diagnostic replay가 fifth/eleventh/twelfth 각각의 3,897 frozen row에서 accounting field 0 mismatch;
- same common dynamic-form arithmetic이 fifth의 source-specialized 50:50 formula도 full oracle에서 exact 재현.

Candidate boundary는 의도적으로 좁게 제한한다.

```text
allocation policy
(fixed / momentum score / inverse volatility)
            ↓ target quant weight
quant/USD compatibility accounting transition
    ├─ established initialization
    ├─ legacy b = 1 - a and trade-side 1 - b arithmetic
    ├─ USD buy/sell + fee + int/ceil
    ├─ residual KRW + current-close FX mark
    └─ quant sleeve rescaling
            ↓
target-local row/result + shared final MDD
```

Allocation-policy history/statistics는 accounting boundary 밖에 둔다. Corrected cash accounting, canonical CAGR, project-wide execution model도 포함하지 않는다.

**Initial twelfth Gate E에서는 extraction하지 않는다.** 먼저 twelfth 자체 focused/full 3,897-row regression을 통과시킨다. 그 뒤 별도 refactor에서 all-three frozen oracle 무변경을 acceptance contract로 하여 fifth/eleventh/twelfth를 narrow kernel로 이동할 수 있다. Target migration risk와 refactor risk를 분리하고 regression locality를 보존하기 위한 sequencing이다.

결론:

- architectural candidate boundary: **approved**;
- immediate extraction: **post-twelfth Gate F까지 deferred**;
- generic project-wide portfolio/rebalancing engine: **승인하지 않음**.


## 열두 번째 post-validation architecture review

USER-VERIFIED validation은 focused `15 passed in 0.72s`, full repository `127 passed in 3.23s`, Ruff `All checks passed!`다. 따라서 Gate D sequencing condition, 즉 shared accounting extraction 전에 세 번째 allocation-policy implementation을 regression-validated 상태로 만드는 조건이 충족됐다.

Narrow quant/USD accounting boundary는 기존 정의 그대로 approved 상태를 유지한다. Gate F에서는 실제 refactor를 수행하지 않는다. 이후 별도 behavior-preserving refactor에서 fifth fixed-50:50, eleventh inverse-volatility, twelfth momentum-score frozen oracle을 동시에 acceptance contract로 사용해야 한다. Allocation-policy generation, corrected cash accounting, canonical CAGR, project-wide execution semantics는 shared kernel 밖에 둔다.


## Narrow quant/USD accounting-kernel refactor — implementation pending validation

승인된 fifth/eleventh/twelfth shared accounting candidate를 별도 behavior-preserving refactor branch에서 실제 module로 추출했다.

추출된 shared boundary:

```text
target-specific allocation policy
        ↓ target quant weight
usd_quant_accounting
    ├─ initial two-sleeve accounting state
    ├─ source-compatible second-row USD purchase
    ├─ monthly buy/sell rebalance
    ├─ legacy b = 1 - a / trade-side 1 - b binary64 order
    ├─ fee + integer USD + int/ceil + residual KRW
    └─ intra-month quant rescaling + FX-close mark
        ↓
target-specific row/result + metrics
```

Public strategy runner/result API와 allocation-policy logic은 각 fifth/eleventh/twelfth module에 남긴다.

특히 first FX initialization의 quant-side SMA는 caller가 계산하여 kernel에 전달한다.
- fifth: archived source form과 동일하게 `TotalAsset`;
- eleventh/twelfth: `2 * TotalAsset * quant_weight`.

따라서 shared kernel이 strategy-specific source expression까지 일반화하지 않는다.

이번 refactor는 corrected cash accounting, canonical CAGR, allocation policy, project-wide execution engine을 포함하지 않는다.

Acceptance contract는 세 frozen oracle을 동시에 유지하는 것이다. Refactor-specific all-three regression, direct kernel unit tests, complete repository suite, Ruff가 모두 통과하여 executable validation을 완료했다.


### Refactor validation closure

USER-VERIFIED:

```text
selected refactor + fifth/eleventh/twelfth regressions: 13 passed in 1.24s
complete repository: 135 passed in 1.96s
Ruff: All checks passed!
```

따라서 previously approved narrow quant/USD accounting candidate는 이제 **implemented and regression-validated shared boundary**다.

Architecture consequence:

- `usd_quant_accounting`는 fifth/eleventh/twelfth family의 validated shared monetary transition;
- allocation-policy layer는 strategy-local 유지;
- corrected accounting/canonical CAGR/project-wide execution 일반화는 여전히 승인하지 않음.


## 46. Shared accounting refactor — main integration closure

PR #8이 merge commit `6ebaf4c983b4ca210b6b1fe88e2840cc8b0108a9`로 `main`에 통합되었다.

최신 executable acceptance는 merge 전 USER-VERIFIED 결과를 그대로 사용한다.

```text
selected refactor + fifth/eleventh/twelfth regressions: 13 passed in 1.24s
complete repository: 135 passed in 1.96s
Ruff: All checks passed!
```

Merge 이후 executable code change는 없고, post-merge 변경은 documentation synchronization only다.

## 47. 승인된 13번째 slice 설계 — domestic-equity cross-sectional stock selection

2026-10-01 사용자 승인에 따라 13번째 migration target은 legacy final-selection rule을 복제하지 않고, renewal 전용 canonical selection contract로 REDESIGN한다.

이 boundary는 **국내주식 cross-sectional selection만** 담당한다. Market timing, order execution, portfolio sizing/accounting, transaction costs, performance analytics, data acquisition은 포함하지 않는다.

### 47.1 Target module boundary

Gate E 구현 target:

```text
src/stockexercise/domestic_equity_selection.py
```

승인된 public concept:

```text
DomesticEquitySelectionCandidate
DomesticEquitySelectionConfig
DomesticEquityRankedCandidate
DomesticEquityExcludedCandidate
DomesticEquitySelectionResult
select_domestic_equities(...)
```

이 API는 project-wide generic ranking engine이 아니다. 현재 확인된 domestic-equity factor-selection use case에만 scope를 둔다.

### 47.2 Universe와 point-in-time contract

Selection universe는 **KOSPI + KOSDAQ을 하나의 joint cross-sectional pool**로 취급한다. 시장별 quota는 두지 않는다.

Upstream snapshot builder는 다음을 보장해야 한다.

- selection 시점에 실제로 universe에 속하는 KOSPI/KOSDAQ common equity만 전달한다;
- 현재 생존종목을 과거로 backfill하는 survivorship reconstruction을 하지 않는다;
- 사용 factor와 market cap의 최신 availability를 결합한 `data_available_at`을 각 candidate에 제공한다;
- `data_available_at <= selection_at`인 정보만 selection에 사용한다.

`selection_at`과 `data_available_at`은 timezone-aware timestamp여야 한다. Selector는 trading calendar나 rebalance cadence를 추론하지 않는다. Caller가 selection 시점을 명시한다.

Market cap이 selection-date close를 포함할 수 있으므로 selection output은 **`selection_at` 이후의 downstream decision/execution**에만 사용한다. Same-close execution semantics는 이 contract에 포함하지 않는다.

### 47.3 Required candidate fields

각 candidate는 최소 다음 field를 가진다.

```text
stock_code: str
market: KOSPI | KOSDAQ
data_available_at: timezone-aware datetime
market_cap_won: float | None
per: float | None
pcr: float | None
psr: float | None
gross_profit_to_assets_ratio: float | None
```

Factor 값은 upstream `domestic_fundamental_factors` output 중 다음만 사용한다.

- `per`
- `pcr`
- `psr`
- `gross_profit_to_assets_ratio`

추가로 size factor로 `market_cap_won`을 사용한다.

다음 legacy-labeled output은 initial selection score에 사용하지 않는다.

- `legacy_market_cap_to_assets_ratio` — historical label은 PBR이었지만 denominator가 total assets이므로 conventional PBR이 아니다;
- `legacy_trailing_net_income_to_assets_percent` — historical label은 ROE였지만 denominator가 total assets이므로 conventional ROE가 아니다.

Growth factor와 다른 fundamental output도 initial Gate E slice에는 포함하지 않는다. 이는 향후 별도 evidence/decision 없이 자동 확장하지 않는다.

### 47.4 Eligibility policy

Structural validation failure는 snapshot 전체를 reject한다.

- candidate sequence가 비어 있음;
- `selected_count <= 0`;
- `stock_code`가 6자리 숫자 문자열이 아님;
- duplicate `stock_code`;
- market이 KOSPI/KOSDAQ이 아님;
- timezone-naive `selection_at` 또는 `data_available_at`;
- 제공된 numeric value가 NaN 또는 infinity.

정상 형식의 candidate라도 다음 조건이면 ranking universe에서 제외하고 reason을 결과에 남긴다.

- required numeric field missing;
- `data_available_at > selection_at`;
- `market_cap_won <= 0`;
- `per <= 0`;
- `pcr <= 0`;
- `psr <= 0`;
- `gross_profit_to_assets_ratio <= 0`.

한 candidate가 여러 조건을 위반하면 모든 applicable exclusion reason을 보존한다. Sector/industry 기반 exclusion은 이번 contract에 없다.

### 47.5 Ranking semantics

Eligible candidate 전체를 joint KOSPI/KOSDAQ pool에서 ranking한다.

5개 factor는 **동일 가중치**로 취급한다.

| Factor | Direction |
|---|---|
| market cap | ascending — smaller is better |
| PER | ascending |
| PCR | ascending |
| PSR | ascending |
| GP/A | descending — larger is better |

각 factor rank는 competition rank를 사용한다.

```text
ascending_rank(x)  = 1 + count(value < x)
descending_rank(x) = 1 + count(value > x)
```

따라서 동률 값은 같은 rank를 가지며 다음 rank는 건너뛴다. 예: `1, 1, 3`.

Composite score:

```text
composite_rank_sum =
    market_cap_rank
    + per_rank
    + pcr_rank
    + psr_rank
    + gpa_rank
```

**낮을수록 우수**하다. 별도의 legacy weight, z-score, percentile transform, market quota는 적용하지 않는다.

Final ordering:

1. `composite_rank_sum` ascending;
2. 완전 동률이면 `stock_code` ascending.

두 번째 기준은 경제적 factor가 아니라 deterministic exact-N tie break다.

### 47.6 selected_count semantics

`selected_count`는 **required explicit configuration**이며 library default를 두지 않는다. 따라서 top-20, top-35 등을 legacy에서 추정하여 hard-code하지 않는다.

- eligible count >= selected_count: 정확히 selected_count개 선택;
- eligible count < selected_count: eligible 전부 선택하고 shortfall을 result metadata로 노출;
- ranking order와 selected set은 input row order에 의존하지 않아야 한다.

### 47.7 Deterministic Gate E acceptance fixture

Synthetic fixture를 다음에 고정한다.

```text
tests/fixtures/domestic_equity_selection/
    input.csv
    expected_ranking.csv
    expected_exclusions.csv
    metadata.json
```

Fixture는 legacy compatibility oracle이 아니라 **approved redesigned semantics의 acceptance evidence**다.

Config:

```text
selection_at   = 2026-09-30T18:00:00+09:00
selected_count = 3
```

Expected selected order:

```text
1. 990002
2. 990004
3. 990006
```

`990004`와 `990006`은 composite score 17로 동률이며 `stock_code` tie-break로 `990004`가 먼저 온다.

Expected exclusions:

```text
990007 -> NONPOSITIVE_PER
990008 -> NOT_YET_AVAILABLE
990009 -> MISSING_PSR
```

Gate E implementation acceptance는 최소 다음을 검증한다.

- fixture 전체 component rank / composite score / final order exact match;
- selected_count=3 exact selection;
- exclusion reason exact match;
- input row permutation에 selection/ranking 결과가 불변;
- duplicate stock code, malformed code, invalid market, naive datetime, non-finite numeric, non-positive selected_count를 명시적으로 reject;
- eligible count < selected_count shortfall behavior;
- external network 또는 pandas dependency 없음.

### 47.8 Compatibility 및 scope

이 contract는 `20221004추천종목.txt` 35개를 재현하는 legacy-compatible rule이 아니다.

- historical 35-name set은 diagnostic evidence로만 유지;
- legacy exact final-selection semantics는 DEFER 상태 유지;
- upstream `domestic_fundamental_factors` compatibility semantics는 변경하지 않음;
- small-cap market timing, execution, portfolio/accounting과 자동 결합하지 않음;
- generic cross-asset ranking abstraction을 만들지 않음.

이 section이 13번째 slice의 canonical redesign contract다.

### 47.9 Gate E implementation status

승인된 contract를 target-specific pure Python module로 구현했다.

Production:

```text
src/stockexercise/domestic_equity_selection.py
```

Focused tests:

```text
tests/test_domestic_equity_selection.py
tests/test_domestic_equity_selection_regression.py
```

구현된 behavior:

- timezone-aware `selection_at` / `data_available_at` validation;
- 6자리 stock code, KOSPI/KOSDAQ market, duplicate code validation;
- finite numeric validation과 missing/non-positive exclusion 분리;
- candidate별 모든 applicable exclusion reason 보존;
- joint KOSPI/KOSDAQ competition rank;
- market cap/PER/PCR/PSR ascending, GP/A descending;
- equal-weight rank sum;
- composite tie의 stock-code ascending deterministic ordering;
- explicit `selected_count`, eligible shortfall metadata;
- input row order에 독립적인 ranking/selection/exclusion ordering.

승인된 synthetic fixture와 focused boundary test를 isolated checkout-equivalent scratch에서 실행한 결과:

```text
15 passed in 0.09s
```

Python compile check도 통과했고 implementation/test 파일에서 100자를 넘는 line은 없었다. 현재 실행 환경에는 Ruff module이 설치되어 있지 않아 targeted Ruff는 실행하지 못했다.

따라서 Gate E 구현은 **implemented**다. Complete repository pytest와 Ruff를 포함한 Gate F validation은 아직 수행되지 않았다.

## 48. 14번째 slice Gate D architecture — WMA quant/USD compatibility

Frozen WMA target을 validated narrow `usd_quant_accounting` kernel을 재사용하는 **named legacy-compatibility slice**로 분류한다.

Approved boundary:

```text
normalized FX / quant rows
  -> target-local WMA policy
  -> target quant weight
  -> usd_quant_accounting
  -> WMA row/result + compatibility metrics
```

### 48.1 KEEP SEMANTICS / REIMPLEMENT

다음을 보존한다.

- initial 50,000,000 KRW와 50:50 split;
- FX fee `0.00175`, 2007-01-02 / 2007-01-03 initialization;
- quant-row chronology와 exact FX-date alignment;
- monthly gross-return formula;
- monthly return 12개 이전 warm-up weight `0.5`;
- current-first cumulative horizon 1..12;
- cumulative gross return >= 1이면 `I_h = 1`;
- source order대로 각 `h * I_h / 78` term을 더하는 literal WMA accumulation;
- `RawWMA == 0 -> 1/12`, 그 외 `quant_weight = RawWMA`;
- RawWMA 1 cap 없음; 실제 quant weight 1을 compatibility behavior로 보존;
- integer USD, `int`, `ceil`, fee, negative residual KRW를 포함한 기존 legacy accounting semantics;
- fixed-15.76-year legacy CAGR, initial zero return을 포함한 source daily population std, compatibility MDD.

### 48.2 REUSE — existing accounting kernel

Frozen WMA target weight를 현재 `usd_quant_accounting` transition에 공급한 full Gate D diagnostic 결과:

```text
rows compared:       3,897
month rebalances:      189
exact mismatches:        0

fields:
Event
USDTradeQty
SMA
DMA
ResidualKRW
USDHoldings
Asset
```

**결정:** Gate E는 `usd_quant_accounting`을 재사용하며 legacy accounting loop를 복사하지 않는다.

### 48.3 REDESIGN / DROP

Machine-specific path, pandas notebook I/O, string/numeric month parsing, dead import/state, unused `TDC`, print/plot side effect, 결과 contract에 필요하지 않은 exploratory annual-statistics state는 보존하지 않는다.

Typed normalized row, explicit validation, `datetime.date` chronology, deterministic result dataclass를 사용한다.

### 48.4 DEFER / NOT APPROVED

계속 범위 밖:

- corrected non-negative cash accounting;
- canonical calendar CAGR;
- generic allocation-policy framework;
- project-wide portfolio/execution engine;
- 별도 `SmallMT.csv` dollar-market-timing policy.

WMA policy는 target-local로 유지한다.

### 48.5 Approved Gate E target

```text
src/stockexercise/usd_quant_wma.py

USDQuantWMAConfig
USDQuantWMARowResult
USDQuantWMAResult
run_usd_quant_wma(...)
```

Gate E는 full 3,897-row oracle에 regression해야 한다. `RawWMA`, `QuantWeight`, `FXWeight`는 exact binary64 값을 보존한다. Constructed test는 warm-up, raw-WMA-zero -> 1/12, uncapped raw-WMA-one -> 1, nontrivial floating-order case, input/missing-FX validation을 포함한다.

### 48.6 Gate E implementation

Approved WMA compatibility slice 구현을 완료했다.

Production:

```text
src/stockexercise/usd_quant_wma.py
```

Implemented public type/function:

```text
USDQuantWMAConfig
USDQuantWMARowResult
USDQuantWMAResult
run_usd_quant_wma(...)
```

구현은 approved target-local policy boundary를 보존하고 monetary transition 전체를 `usd_quant_accounting`에 위임한다. WMA-specific accounting fork는 추가하지 않았다.

구현된 policy detail:

- monthly observation 12개 이전 warm-up weight 0.5;
- current-first 1..12 cumulative-horizon flag;
- exact weighted numerator 노출;
- literal source-order term-wise WMA accumulation;
- raw-WMA-zero -> 1/12 mapping;
- uncapped raw-WMA-one -> quant weight 1;
- source-form legacy CAGR / daily population std / compatibility MDD.

Focused test에는 binary64-order case, zero endpoint, uncapped-one endpoint, warm-up, year transition, input validation, missing-FX rejection이 명시적으로 포함된다.



### 49.1 Gate E implementation

Approved corrected SmallMT slice를 target-local module로 구현했다.

```text
src/stockexercise/usd_quant_smallmt.py
src/stockexercise/usd_quant_smallmt_csv.py
```

Implementation은 normalized `FXRateRow` / `QuantEquityRow` type과 shared final MDD semantics를 재사용하지만 `usd_quant_accounting`은 변경하지 않는다. Corrected monthly long-only fallback과 intra-month SmallMT stop handling은 이번 target 내부에 유지한다.

Focused test:

```text
tests/test_usd_quant_smallmt.py
tests/test_usd_quant_smallmt_regression.py
```

Gate E는 **implemented**다. Repository-backed pytest/Ruff 실행은 Gate F pending이다.


## 50. Planned 16번째 slice Gate D architecture — constrained portfolio search

16번째 target은 project-wide portfolio optimization framework가 아니라 **target-local constrained
random-search component**를 도입한다.

승인된 planned flow:

```text
normalized aligned strategy-equity curves
        ↓
strict curve/calendar/initial-capital validation
        ↓
exchangeable seeded simplex candidate sampler
        ↓
target-local static portfolio evaluator
        ├─ integer composite equity
        ├─ daily population std
        ├─ calendar CAGR
        └─ running-peak MDD
        ↓
CAGR-floor filter
        ↓
minimum-daily-std eligible candidate
        ↓
full-precision selected result
```

Planned module boundary:

```text
stockexercise.constrained_portfolio_search
    PortfolioSearchConfig
    PortfolioEquityCurve
    PortfolioSearchCandidate
    PortfolioSearchPoint
    PortfolioSearchResult
    NoEligiblePortfolioError
    run_constrained_portfolio_search
```

Normalized matrix CSV adapter는
`stockexercise.constrained_portfolio_search_csv`로 추가할 수 있지만 Excel/pandas/Plotly/notebook
behavior는 reusable core 밖에 둔다.

Module은 `stockexercise.metrics.calendar_cagr`,
`stockexercise.metrics.running_peak_mdd`를 재사용할 수 있다. 새로운 generic portfolio engine,
execution model, optimizer hierarchy, sampler mode flag는 도입하지 않는다. Sampler는 Gate D가
정당화한 하나의 explicit target-local renewal rule이다.

Gate C source sampler와 rounded replay는 characterization evidence로만 유지하며 alternate runtime
mode로 제공하지 않는다.


### 50.1 Gate E 구현 boundary — Gate F 검증 전

`stockexercise.constrained_portfolio_search`에 승인된 여섯 type/exception 및
`run_constrained_portfolio_search(curves, config)`를 구현했다. Normalized calendar-date curve를
명시적으로 입력받으며 XLSX/pandas에는 의존하지 않는다. 샘플링과 평가 회계는 target 내부에
유지하고 CAGR/MDD는 기존 `stockexercise.metrics` 함수를 재사용한다. Internal evaluator와
seeded sampler는 각각 별도로 테스트할 수 있다. Generic optimizer hierarchy, execution engine,
persistence adapter는 도입하지 않았다. 현재는 **implemented이며 Gate F validation 전**이다.

### 50.2 Gate F 검증 상태

50.1절의 target-local module boundary는 2026-10-26 사용자 환경에서 전체 pytest
(195 passed)와 Ruff (all checks passed)로 **검증**되었다.
이는 검증 상태 기록이며 새로운 shared portfolio framework나 architecture decision은 아니다.
Executable acceptance 기록은 `docs/validation.ko.md` 60.7절을 참조한다.
