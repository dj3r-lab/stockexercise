# 마이그레이션 맵

[English version](migration-map.md)

## 1. 목적과 범위

이 문서는 `stockexercise` 리뉴얼 프로젝트의 canonical migration-decision/status map이다.

첫 번째로 분류한 target은 다음과 같다.

- legacy source: `stockexercise-legacy/KFAC/백테스트.py`
- legacy revision: `7574aea6b09207b9704261338c3da10071d9cc95`
- verified baseline: `docs/validation.md`
- Gate D 범위: financially meaningful behavior를 조용히 바꾸지 않으면서 구현 및 regression test가 가능한 첫 **legacy-compatible KFAC vertical slice**를 정의한다.

첫 slice는 compatibility migration이며, 모든 legacy assumption을 미래의 canonical trading model로 승인하는 것이 아니다. 이후 change에서 보존한 assumption을 의도적으로 교체할 수 있지만, 그 경우 새로운 migration decision으로 기록하고 financially 또는 behaviorally meaningful한 차이라면 intentional legacy deviation으로도 기록해야 한다.

## 2. 첫 slice의 결정 규칙

첫 KFAC renewal slice에서는 다음 원칙을 사용한다.

1. 검증된 Gate C baseline 재현에 필요한 financially meaningful behavior를 보존한다.
2. baseline 결과를 바꾸지 않으면서 machine-specific path, hidden global state, 비효율적인 lookup 구조, I/O/reporting 책임 혼합을 제거한다.
3. 모호하거나 위험한 legacy assumption을 realistic trading assumption처럼 제시하지 않고 명시적으로 드러낸다.
4. 두 번째 concrete use case가 필요성을 입증하기 전에는 generalized execution framework를 설계하지 않는다.
5. 미래의 canonical execution-timing model을 compatibility slice와 분리한다.

## 3. KFAC migration decision

| Legacy component / behavior | Evidence | Classification | Planned destination | Compatibility impact | Validation method | Rationale | Status |
|---|---|---|---|---|---|---|---|
| Machine-specific `os.chdir(.../stockexercise/KFAC)` | Legacy source | **DROP** | 없음; caller/data boundary가 input을 명시적으로 공급 | 금융 영향 없음 | repository-independent working directory에서 실행 | 개인 absolute path는 strategy semantics가 아님 | dropped |
| Backtest와 직접 결합된 Excel file loading | Legacy source + verified input workbook | **REDESIGN** | Data-adapter boundary; exact module path는 Gate E에서 결정 | I/O interface 변경; input value는 동일해야 함 | frozen fixture load 후 normalized value 및 checksum-backed source identity 비교 | I/O와 reusable calculation path 분리 | implemented — normalized CSV adapter |
| Implicit row-order / duplicate-date behavior 및 반복 `.iloc[0]` lookup | Legacy source + verified fixture는 unique strictly increasing date | **REDESIGN** | ordering/uniqueness contract가 명시된 normalized data boundary | invalid/ambiguous input은 첫 row를 조용히 쓰는 대신 fail할 수 있음; verified baseline은 영향 없음 | positive fixture test + duplicate/non-monotonic/missing required data negative test | silent ambiguity는 위험하며 current baseline은 더 엄격한 contract를 이미 만족 | implemented |
| `close`의 5-row rolling mean | Legacy source + Gate C intermediate reproduction | **KEEP SEMANTICS / REIMPLEMENT** | Factor/signal calculation | compatible | representative SMA value 및 full regression output 비교 | core strategy feature이며 재현 가능하고 economically meaningful | implemented |
| Warm-up: 5-row SMA가 존재할 때까지 no trade | Legacy source + Gate C warm-up reproduction | **KEEP SEMANTICS / REIMPLEMENT** | numeric-zero sentinel 대신 explicit validity를 사용하는 factor/signal calculation | compatible | 첫 4개 row flat, 첫 valid SMA 및 첫 trade가 baseline과 일치 | sentinel coupling을 제거하면서 결과 보존 | implemented |
| `close >= sma`이면 buy, `close < sma`이면 sell | Legacy source + Gate C trade reproduction | **KEEP SEMANTICS / REIMPLEMENT** | Strategy signal rule | compatible | trade-event date/direction 및 total 500 event가 baseline과 일치 | inspected script의 defining KFAC rule | implemented |
| Long/flat only; flat일 때만 buy; position 전체 sell | Legacy source | **KEEP SEMANTICS / REIMPLEMENT** | Strategy + execution/accounting state transition | compatible | position state 및 trade event baseline 비교 | historical position-state semantics 보존 | implemented |
| Initial cash `250000`, fixed trade notional `100000` | Legacy source + Gate C reproduction | **KEEP SEMANTICS / REIMPLEMENT** | execution/accounting이 소비하는 explicit KFAC configuration | baseline parameter 기준 compatible | baseline final state 및 representative trade cash/BTC state | semantics는 보존하되 calculation logic의 hidden constant는 제거 | implemented |
| Buy/sell fee `F = 0.0005`를 notional/proceeds에 적용 | Legacy source + Gate C reproduction | **KEEP SEMANTICS / REIMPLEMENT** | execution/accounting의 explicit KFAC cost configuration | compatible | representative trade cash state 및 full equity regression | fee는 PnL에 materially 영향을 주며 완전히 재현 가능 | implemented |
| Spread, slippage, market impact, borrow, financing, shorting, leverage 없음 | Legacy source | compatibility slice에서 **KEEP SEMANTICS / REIMPLEMENT** | execution/accounting boundary의 explicit compatibility assumption | compatible; live-trading realism claim은 아님 | 추가 cost/exposure가 0인 상태의 baseline regression | baseline 재현에 필요하며 limitation을 명시적으로 유지해야 함 | implemented |
| Same-row `close`를 signal, execution, mark-to-market에 모두 사용 | Legacy source + Gate C reproduction | compatibility slice에서 **KEEP SEMANTICS / REIMPLEMENT** | KFAC compatibility execution rule | compatible하지만 optimistic/look-ahead-sensitive할 수 있음 | exact trade date/price 및 2,087-row equity regression | 지금 timing을 바꾸면 frozen comparison이 깨짐; 보존은 canonical 승인 의미가 아님 | implemented |
| KFAC compatibility mode 이후 future canonical execution timing | Legacy ambiguity; approved target timing 없음 | **DEFER** | Future execution-policy decision | 향후 intentional incompatibility 가능성이 큼 | timing rule 승인 후 별도 baseline/experiment 필요 | evidence만으로 next-open, next-close, MOC 또는 다른 convention 중 무엇이 intended인지 결정 불가 | deferred |
| Cash/BTC accounting; open BTC를 current close로 mark; final forced liquidation 없음 | Legacy source + Gate C reproduction | **KEEP SEMANTICS / REIMPLEMENT** | Execution + portfolio accounting | compatible | representative cash/BTC state, final position, full equity regression | financially meaningful하고 재현 가능; final baseline은 우연히 flat | implemented |
| 저장 및 MDD tracking 전에 equity를 소수점 2자리로 round | Legacy source + Gate C reproduction | compatibility slice에서 **KEEP SEMANTICS / REIMPLEMENT** | Compatibility accounting/metrics path | compatible; future precision policy는 의도적으로 달라질 수 있음 | exact `Asset` 및 MDD row 비교 | baseline이 이 numerical convention에 의존하며 변경은 이후 explicit deviation으로 처리해야 함 | implemented |
| Running MDD convention | Legacy source + Gate C reproduction | **KEEP SEMANTICS / REIMPLEMENT** | Metrics | compatible | final MDD `-14.48%` 및 representative worst-drawdown state | reproducible reference metric | implemented |
| CAGR = `(final_equity / 250000) ** (1 / ((last-first).days/365)) - 1` | Legacy source + Gate C reproduction | **KEEP SEMANTICS / REIMPLEMENT** | Metrics | compatible | CAGR `0.2258095453047788`을 documented tolerance 내 비교 | reproducible reference metric이며 다른 annualization convention을 조용히 대체하지 않음 | implemented |
| Signal function 내부의 global mutable state 및 per-date DataFrame filtering | Legacy source | **REDESIGN** | explicit input/state를 사용하는 pure/sequential calculation | financial output은 compatible해야 함 | full baseline regression + representative intermediate-state 비교 | semantics 변경 없이 testability 향상 및 hidden state 제거 | implemented |
| Result workbook shape: pandas index + row별 `Date/Asset/CAGR/MDD`에 summary metric 반복 | Legacy source + verified output workbook | **REDESIGN** | Core result에서 time-series state와 summary metric 분리; reporting adapter가 legacy-comparable table을 생성할 수 있음 | Core API는 의도적으로 변경; financial value는 비교 가능 | equity path와 summary metric을 verified workbook과 비교 | repeated summary value와 implicit pandas index는 core domain state가 아니라 persistence artifact | implemented |
| Backtest script 내부 mandatory Excel write, console print, `plt.show()` | Legacy source | **REDESIGN** | Reusable core 밖 optional reporting/presentation boundary | side-effect behavior는 의도적으로 변경; financial result 영향 없음 | core headless 실행; reporting은 구현 시 별도 test | calculation이 filesystem/GUI side effect를 요구하면 안 됨 | implemented in core; optional reporting not implemented |
| Inspected script로 provenance가 확립되지 않은 기존 PNG artifact | KFAC directory + source에 `savefig` 없음 | **DEFER** | First slice에서는 없음 | first-slice financial compatibility 영향 없음 | Gate E acceptance requirement 없음 | evidence 부족으로 해당 source path 결과라고 귀속할 수 없음 | deferred |
| Unused `FS`, unused import, unused `date = []` 등 dead local state | Legacy source | **DROP** | 없음 | 금융 영향 없음 | static review + regression output 불변 | active inspected path에서 demonstrably unused | dropped |

## 4. Compatibility boundary

첫 KFAC vertical slice에서 **compatibility**는 다음을 의미한다.

- `docs/validation.md`에서 동결한 input으로 동일한 2,087-row equity path 생성;
- representative SMA value와 trade event 일치;
- 250 BUY 및 250 SELL event의 date와 execution price가 모두 일치;
- final cash/BTC state 일치;
- final equity = `800356.55`;
- CAGR = `0.2258095453047788`;
- MDD = `-14.48%`.

다음은 core compatibility에 필요하지 않다.

- machine-specific working directory;
- global-variable structure;
- repeated DataFrame lookup implementation;
- implicit pandas index persistence;
- mandatory Excel write;
- console text formatting;
- interactive matplotlib display.

## 5. Gate E acceptance evidence

첫 implementation slice는 final CAGR/MDD만 맞는다는 이유로 validated 처리하지 않는다. 계획된 acceptance path는 다음과 같다.

1. verified KFAC input에서 파생되거나 그 identity에 연결된 deterministic fixture;
2. 5-row SMA와 warm-up behavior unit check;
3. representative transition 주변 signal/trade-event check;
4. buy fee, sell fee, cash, BTC units, equity accounting check;
5. MDD 및 CAGR metric check;
6. verified Gate C reference output과 full 2,087-row regression;
7. intentional financial deviation이 도입되지 않았다는 explicit confirmation.

Exact module/file name과 test-file name은 Gate E design에서 정하며 이 migration map에서는 고정하지 않는다.

## 6. Deferred decision

가장 중요한 deferred decision은 **future canonical execution-timing convention**이다. Legacy-compatible slice에서는 historical result를 재현하기 위한 목적으로만 same-row close execution을 보존한다.

향후 strategy result를 더 realistic하거나 live-oriented한 backtest로 제시하기 전에는 signal timestamp와 executable price/timing convention을 별도로 결정하고 문서화해야 한다. 그 이후 결정은 `docs/migration/legacy-deviations.md` / `.ko.md`, backtest assumption update, 새로운 validation baseline을 요구할 수 있다.

## 7. Gate D / Gate E / Gate F 상태

**첫 legacy-compatible KFAC migration slice의 Gate D decision, Gate E implementation, Gate F validation은 모두 완료되었다.**

현재 renewal implementation:
- `src/stockexercise/kfac.py`: compatibility backtest core;
- `src/stockexercise/kfac_csv.py`: normalized CSV input adapter;
- `tests/fixtures/kfac/`: verified legacy source/output에서 파생한 deterministic regression fixture;
- `tests/test_kfac*.py`: unit 및 full regression test.

사용자가 local environment에서 실행한 전체 pytest suite 결과는 `8 passed in 0.55s`였다. 이 suite에는 2,087-row / 500-trade full regression test가 포함되므로 첫 KFAC slice는 frozen Gate C baseline에 대해 validated 상태다.

Future canonical execution timing은 계속 deferred 상태이며 이번 compatibility validation으로 변경되지 않는다.


## 8. 두 번째 target baseline 확보 — migration classification 대기

다음 Gate B target으로 legacy revision `7574aea6b09207b9704261338c3da10071d9cc95`의
`실험용/변동성돌파/변동성 돌파.ipynb`에 있는 **BTC volatility-breakout backtest path**를 선정했다.

초기 inspection/configuration scope:

- source: notebook의 `BTC ver` backtest code cell;
- input candidate: `실험용/변동성돌파/KRW-BTC_20230613.xlsx`;
- input Git blob: `db2c9ff361f5e972e7d8b016deed028652c2a600`;
- representative parameter: `k = 0.2`;
- candidate stored output:
  `KRW-BTC_20230613_Asset_20170925-20230612_k=0.2.xlsx`;
- candidate output Git blob:
  `142dd587019eea8adf40818a94a70ff7d3b554bd`.

이 target의 Gate B와 Gate C는 완료되었다. `k=0.2` stored workbook은 `docs/validation.ko.md`에 기록된 verified regression reference로 승격되었다. 아직 `KEEP`, `REDESIGN`, `DROP` 등의 Gate D migration classification은 하지 않았다. `k=0.2` 선택은 계속 representative compatibility configuration일 뿐 전략 parameter 승인 또는 optimization 결과가 아니다.
