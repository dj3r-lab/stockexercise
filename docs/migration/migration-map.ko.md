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


## 8. 두 번째 target — Gate G까지 완료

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

이 target은 Gate B/C/D/E/F/G까지 완료되었다. `k=0.2` stored workbook은 verified regression reference이며 renewal implementation과 shared metric extraction까지 최종 regression으로 검증되었다. `k=0.2`는 계속 representative compatibility configuration일 뿐 전략 parameter 승인 또는 optimization 결과가 아니다.


## 9. BTC 변동성 돌파 Gate D migration decision

### 9.1 두 번째 slice의 결정 규칙

두 번째 implementation slice도 우선 **legacy-compatible migration**으로 진행한다.

Gate C에서 stored `k=0.2` output이 재현 가능하며, Python `Decimal(float)`와 integer truncation까지 numerical behavior에 영향을 준다는 것이 확인되었다. 따라서 더 깨끗하거나 현실적으로 보이는 대안이 있더라도 frozen baseline 재현에 필요한 financially material behavior는 compatibility path에서 먼저 보존한다.

두 번째 concrete use case가 생겼으므로 이제 일부 reuse는 evidence에 근거해 결정할 수 있다.

- **shared metric은 이제 정당화됨**: KFAC와 volatility breakout 모두 strategy 자체의 equity series가 만들어진 이후 동일한 calendar-day CAGR formula와 running-peak drawdown formula를 사용한다.
- **shared execution/accounting은 아직 정당화되지 않음**: 두 target은 sizing, holding period, execution price, rounding, final-position semantics가 materially 다르다.

### 9.2 Classification

| Legacy component / behavior | Classification | Planned treatment | Compatibility / rationale | Status |
|---|---|---|---|---|
| Notebook parameter/input prompt 및 direct Excel loading | **REDESIGN** | Explicit config + normalized OHLC input adapter/fixture | I/O는 strategy semantics가 아님; frozen value는 그대로 재현 | implemented / validated |
| Implicit row order / duplicate-date validation 없음 | **REDESIGN** | Strictly increasing unique-date input contract 명시 | Verified baseline은 stricter contract를 이미 만족 | implemented / validated |
| 반복적인 OHLC `int(...)` conversion | **REDESIGN** | BTC OHLC를 input boundary에서 positive integer-KRW value로 normalize | Verified input은 integer-valued; calculation core의 hidden coercion 제거 | implemented / validated |
| Initial cash `250000` | **KEEP SEMANTICS / REIMPLEMENT** | Explicit configuration | Financially material baseline parameter | implemented / validated |
| Breakout parameter `k`, representative baseline `0.2` | **KEEP SEMANTICS / REIMPLEMENT** | Explicit strategy parameter; fixture는 `0.2` 사용 | `0.2`는 compatibility configuration이지 optimized recommendation이 아님 | implemented / validated |
| 첫 두 row는 cash 유지, row 2에서 첫 trading/benchmark initialization | compatibility slice에서 **KEEP SEMANTICS / REIMPLEMENT** | Explicit warm-up rule | Baseline이 의존하며 source intent가 불명확하므로 임의로 1-row warm-up으로 수정하지 않음 | implemented / validated |
| Previous-row range `k * (high[-1] - low[-1])` | **KEEP SEMANTICS / REIMPLEMENT** | Strategy signal calculation | Volatility-breakout defining feature | implemented / validated |
| `AP()` price-band table | compatibility slice에서 **KEEP SEMANTICS / REIMPLEMENT** | Boundary test가 있는 explicit legacy price-step helper | BTC baseline은 1,000 KRW step 사용; 외부 exchange-rule 의미/version은 미검증 | implemented / validated |
| Future canonical exchange tick-size policy | **DEFER** | 별도 market-microstructure policy | Legacy table을 외부 검증 없이 current exchange truth로 제시하지 않음 | deferred |
| `Goal()`의 active price grid 아래 방향 절삭 | **KEEP SEMANTICS / REIMPLEMENT** | Pure target-price helper | Entry와 baseline에 직접 영향 | implemented / validated |
| Strict entry condition `high > goal` | compatibility slice에서 **KEEP SEMANTICS / REIMPLEMENT** | Strict inequality 보존 | `>=` 변경은 trade를 바꿀 수 있고 intent를 안전하게 추론할 수 없음 | implemented / validated |
| Daily OHLC crossing assumption: full-day high로 target fill 여부 판정 | compatibility slice에서 **KEEP SEMANTICS / REIMPLEMENT** | Explicit compatibility execution rule | Frozen result에 필요; realistic intraday execution 주장 아님 | implemented / validated |
| Future canonical intraday/execution-fill model | **DEFER** | 별도 execution-policy decision | OHLC만으로 queue/path/fill realism을 확립할 수 없음 | deferred |
| Carry BTC를 current open에서 0.05% sell fee 반영해 start-of-day liquidation | **KEEP SEMANTICS / REIMPLEMENT** | Strategy-specific execution/accounting | Overnight holding interval과 baseline PnL 정의 | implemented / validated |
| Start-of-day liquidation 후 same-day re-entry | **KEEP SEMANTICS / REIMPLEMENT** | Strategy-specific state transition | Baseline에 존재 | implemented / validated |
| `current_open == current_high`에서 `0 * tick`을 쓰는 special liquidation branch | **DROP** | Ordinary liquidation price 사용 | Inspected source에서 numerically identical하므로 compatibility 영향 없음 | dropped |
| Zero-open / previous-zero-open fallback branch | **REDESIGN** | Normalized BTC input boundary에서 non-positive required OHLC reject | Frozen BTC input에 zero OHLC 없음; unreachable ambiguity 보존보다 fail-fast가 안전 | implemented / validated |
| Fee `F = 0.0005` | **KEEP SEMANTICS / REIMPLEMENT** | Explicit cost configuration | Material하고 reproducible | implemented / validated |
| Additional sell-cost variable `FS = 0` | **DROP** | 별도 compatibility parameter 없음 | 항상 0으로 영향 없음; future slippage/impact는 명시적 model로 처리 | dropped |
| `5000 / price` 기반 `MinimumOrder(current_open)` quantity-step formula | compatibility slice에서 **KEEP SEMANTICS / REIMPLEMENT** | Branch test가 있는 explicit legacy quantity-step helper | Position sizing에 material; 외부 의미는 미확인 | implemented / validated |
| Future canonical minimum-order / quantity-precision rule | **DEFER** | 별도 venue-rule policy | Legacy formula는 historical behavior evidence이지 verified current venue policy가 아님 | deferred |
| Fee-adjusted integer `LGoal = int((1 + Decimal(F)) * goal)` | **KEEP SEMANTICS / REIMPLEMENT** | Exact float-to-Decimal truncation을 보존하는 encapsulated legacy-compatibility helper | Gate C에서 ordinary float arithmetic은 장기 integer KRW divergence를 생성함 | implemented / validated |
| `MinimumOrder` step으로 BTC quantity floor 및 residual-cash 계산 | **KEEP SEMANTICS / REIMPLEMENT** | Strategy-specific sizing/accounting | Material하고 baseline-sensitive | implemented / validated |
| `Decimal(Lbudget) * Decimal(LGoal)` 이후 integer cash truncation | **KEEP SEMANTICS / REIMPLEMENT** | 동일 explicit compatibility numerical policy/helper | Row-by-row reproduction에 필요 | implemented / validated |
| Future project-wide monetary precision / rounding model | **DEFER** | 별도 numerical/accounting policy | KFAC와 volatility breakout이 이미 서로 다른 precision path를 보임 | deferred |
| Spread, slippage, impact, financing, borrow, shorting, leverage 없음 | compatibility slice에서 **KEEP SEMANTICS / REIMPLEMENT** | Explicit limitation | Regression에 필요하며 realism 주장 아님 | implemented / validated |
| Equity = residual cash + BTC를 same-row close로 mark, KFAC식 2-decimal rounding 없음 | **KEEP SEMANTICS / REIMPLEMENT** | Strategy-specific portfolio state | Baseline이 unrounded equity path에 의존 | implemented / validated |
| Final open BTC position, forced final liquidation/hypothetical exit fee 없음 | compatibility slice에서 **KEEP SEMANTICS / REIMPLEMENT** | Open ending state 보존 | Baseline은 0.0285 BTC open 상태로 종료 | implemented / validated |
| KFAC와 동일한 calendar-day CAGR formula | **REDESIGN — EXTRACT SHARED** | Final/initial equity와 date를 받는 shared metrics function | 두 번째 독립 target에서 동일 formula 확인 | implemented / validated |
| KFAC와 동일한 running-peak drawdown formula | **REDESIGN — EXTRACT SHARED** | Strategy가 만든 equity series를 입력받고 reported worst drawdown을 2-decimal로 round하는 shared metric | Common formula는 재사용 가능하지만 각 strategy equity precision은 별도 유지 | implemented / validated |
| KFAC와 volatility breakout을 아우르는 generic shared execution/accounting engine | **DEFER** | 두 번째 slice에서도 strategy-specific 유지 | 두 target의 차이가 material하여 안전한 generic engine 근거가 아직 없음 | deferred |
| Plot에 사용하는 Buy-and-Hold account curve | **REDESIGN** | Strategy core 밖 optional, 명시적 이름의 benchmark/reporting helper | 분석용 output이지만 persisted regression reference는 아님 | first Gate E slice에서는 deferred |
| 별도로 print하는 close-to-close Buy-and-Hold CAGR | **REDESIGN** | 유지한다면 account-curve benchmark와 다른 명시적 이름 사용 | Legacy source의 benchmark 정의 두 개를 조용히 합치면 안 됨 | first Gate E slice에서는 deferred |
| Mandatory plotting, Malgun Gothic, console print, Excel write | **REDESIGN** | Optional presentation/reporting boundary | Core는 headless 실행 가능해야 함 | implemented / validated |
| `MonthList`, `date`, `Ibudget`, unused import 등 dead state | **DROP** | 없음 | Active financial effect 없음 | dropped |

### 9.3 Gate E/F compatibility boundary

첫 volatility-breakout renewal slice는 frozen `k=0.2` fixture에서 다음을 재현하면 compatible하다.

- 2,087개 date와 strategy equity를 Gate C tolerance 내 재현;
- entry event 1,491개;
- next-row liquidation event 1,490개;
- representative target, `LGoal`, quantity-step, cash, BTC, equity state;
- final cash `1157`;
- final BTC `0.0285`;
- final equity `971838.5`;
- CAGR `0.2681637426495731`;
- MDD `-66.79`.

Optional benchmark curve/console reporting은 첫 core compatibility slice의 필수 기준이 아니다.

### 9.4 Gate E implementation direction

가장 작은 coherent implementation은:

1. volatility-breakout 전용 normalized OHLC/config/result path 추가;
2. legacy target/tick/quantity/numerical helper를 explicit하게 구현;
3. execution 및 portfolio accounting은 strategy-specific으로 유지;
4. 이제 evidence가 확보된 shared CAGR/drawdown metric만 KFAC에서 추출하되 KFAC result는 변경하지 않음;
5. verified Gate C reference에 연결된 deterministic volatility-breakout fixture/test 추가;
6. shared metric extraction 후 KFAC와 volatility-breakout regression suite를 모두 실행.

**BTC volatility-breakout `k=0.2` compatibility slice의 Gate D는 완료되었다.**

### 9.5 Gate E implementation 상태

**`k=0.2` compatibility slice의 Gate E implementation은 완료되었다.**

구현됨:

- `src/stockexercise/volatility_breakout.py`: strategy-specific compatibility core;
- `src/stockexercise/volatility_breakout_csv.py`: normalized OHLC CSV adapter;
- `src/stockexercise/metrics.py`: shared calendar CAGR 및 running-peak MDD;
- `src/stockexercise/kfac.py`: shared metrics를 사용하도록 최소 refactor;
- `tests/fixtures/volatility_breakout/`: deterministic input/equity fixture 및 provenance;
- `tests/test_metrics.py`, `tests/test_volatility_breakout*.py`: unit/regression test.

Generic execution/accounting engine은 도입하지 않았다.

Gate F는 완료되었다. 최종 repository validation에서 pytest 17개와 Ruff가 모두 통과하여 shared metric 추출 이후 KFAC와 volatility-breakout compatibility를 함께 확인했다.

### 9.6 Gate F validation 상태

**`k=0.2` compatibility slice의 Gate F는 완료되었다.**

Ruff cleanup 이후 최종 user-local check:

```text
17 passed
All checks passed!
```

Shared metric 추출 이후 두 full regression suite와 Ruff quality gate가 모두 통과했음을 확인했다.

Validated compatibility evidence:

- KFAC frozen baseline 유지;
- volatility-breakout 2,087-row equity baseline 재현;
- entry 1,491개, next-row liquidation 1,490개;
- final cash `1157`, BTC `0.0285`, equity `971838.5`;
- CAGR `0.2681637426495731`;
- MDD `-66.79`;
- shared CAGR/MDD function이 두 migrated strategy path에서 모두 검증됨.

다음 단계는 Gate G documentation 및 handoff다. Deferred canonical execution/venue/precision decision은 계속 deferred 상태다.

## 10. 세 번째 선정 target — 인버스 ETF backtest cell 1

다음 Gate B target은 legacy revision
`7574aea6b09207b9704261338c3da10071d9cc95`의
**`stockexercise-legacy/실험용/인버스 백테스트.ipynb` code cell 2**이다.

선정 이유:

- live web scraping이 아니라 local data 기반 deterministic backtest다;
- notebook에 candidate final result로 `POCKET=5,501,100`,
  `OUTPUTRATE=10.022%`가 저장되어 있다;
- multi-series date alignment, inverse ETF whole-share trading,
  holding-duration state, moving-average filter, explicit buy/sell price
  adjustment라는 새로운 문제를 추가하면서도 달러+퀀트 family보다 범위가 작다;
- 세 번째 strategy를 통해 shared metric 외에 data/alignment 또는 portfolio
  boundary를 더 공통화할 근거가 실제로 생기는지 검증할 수 있다.

Cell이 참조하는 초기 source dependency:

- `인버스 가격.csv` — blob `2df2fa794bb0ee34eb86d13ed203759c4561f1dc`;
- `KOSPI Small Sized 내역.csv` — blob `6da3c27db2a871725691c1ae7eafa5f485379787`;
- `KOSDAQ Small 내역.csv` — blob `7c78ac287b8cc8dec6719483d5397dd47a3cab53`;
- source text는 root-level `코스피지수 내역.csv`를 참조하지만 archived tree의 정확한 해당 path에는 파일이 없다.

유사한 column/date coverage를 가진 candidate file
`코인전략/코스피지수 내역.csv`
(blob `26a0e70d9711d93e17ccfc0d3229cf34a9b5fa21`)가 존재한다. 현재는 notebook stored state 301개를 전부 정확히 재현한다는 근거로 **Gate C 재현용 KOSPI input content로 인정**한다. 다만 당시 root path의 실제 파일과 동일한 물리적 file identity였다는 provenance는 검증되지 않았다.

Gate B에서 400-row dependency window의 date mismatch가 0개임을 확인하고 selected cell의 exact state transition을 문서화했다. Gate C에서는 `tests/fixtures/inverse_etf/`에 deterministic fixture를 고정하고 notebook stored daily state 301개를 mismatch 0건으로 재현했으며 final `POCKET=5,501,100`, `OUTPUTRATE=10.022%`도 일치했다.

현재 상태: **Gate G까지 완료**.

Migration classification은 아래에 기록한다.

## 11. 인버스 ETF Gate D migration decision

### 11.1 세 번째 slice의 decision rule

세 번째 implementation slice도 **legacy-compatible migration first** 원칙을 적용한다.

Gate C에서 선택한 notebook의 301-row state sequence가 archived content로 정확히 재현됨을 확인했다. 따라서 frozen baseline에 필요한 financially material behavior는, 금융 결과를 바꾸지 않고 제거하거나 구조적으로 개선할 수 있음이 입증된 경우를 제외하면 compatibility path에서 보존한다.

이는 의심스러운 legacy behavior가 경제적으로 옳다는 의미가 아니다. Compatibility path는 historical result 재현만을 위해 look-ahead나 비정상적인 state arithmetic을 보존할 수 있다. Corrected/live-oriented strategy는 별도 baseline과 문서화를 가져야 한다.

### 11.2 Classification

| Legacy component / behavior | Classification | Planned treatment | Compatibility / rationale | Status |
|---|---|---|---|---|
| Hard-coded local CSV path 및 direct pandas loading | **REDESIGN** | Normalized explicit input adapter/fixture | File-system layout은 strategy semantics가 아님 | implemented |
| 동일 row index에 의존하는 implicit multi-series alignment | **REDESIGN** | Explicit date-keyed/aligned input contract; required date missing/duplicate/mismatch reject | Gate C에서 필요한 400/400 date가 이미 일치하므로 stricter validation으로 baseline 보존 가능 | implemented |
| KOSPI Small 3/5/10-row MA 계산 | **DROP** | Compatibility core에서 구현하지 않음 | 계산되지만 active condition에서 사용되지 않음 | implemented |
| KOSDAQ Small 3/5/10-row MA 계산 | **DROP** | 구현하지 않고 실제 필요한 date/calendar 정보만 유지 | Price MA는 dead computation이고 date만 legacy loop/calendar anchor 역할 | implemented |
| KOSPI Small price series의 runtime strategy dependency | **DROP** | Compatibility execution core에서 제외 | 유일한 active 사용처가 dead MA 계산 | implemented |
| Legacy `PMA100 = sum(99 closes) + open/100` arithmetic | **KEEP SEMANTICS / REIMPLEMENT** for compatibility slice | Legacy-specific 이름으로 명시 구현; conventional 100-day MA로 표현하지 않음 | Financially material하고 frozen baseline에 필요하며 intended formula는 증명할 수 없음 | implemented |
| Corrected conventional 100-observation moving average | **DEFER** | 필요 시 별도 intentional-deviation strategy/baseline으로 구현 | 지금 교체하면 trade가 변하고 Gate C가 무효화됨 | deferred |
| BUY gap denominator의 current-day KOSPI close 사용 | **KEEP SEMANTICS / REIMPLEMENT** for compatibility slice | Exact formula 유지 및 look-ahead dependency 명시 | Baseline 재현에 필요하며 current open 시점에는 current close를 알 수 없음 | implemented |
| Future causal signal/execution timing | **DEFER** | 별도 backtest timing policy와 새 validation baseline | Compatibility result를 realistic executable strategy로 제시하면 안 됨 | deferred |
| Initial cash `5,000,000` KRW | **KEEP SEMANTICS / REIMPLEMENT** | Compatibility fixture의 explicit config/default | Material baseline parameter | implemented |
| `int(CASH / adjusted_open)` whole-share sizing | **KEEP SEMANTICS / REIMPLEMENT** | Explicit integer-share sizing | Position과 residual cash를 직접 결정 | implemented |
| BUY execution: inverse open < 5,000이면 + KRW 5, 그 외 + KRW 10 | **KEEP SEMANTICS / REIMPLEMENT** for compatibility slice | Boundary test를 가진 explicit legacy buy-price helper | Financially material; external slippage/tick 의미는 unverified | implemented |
| SELL execution: inverse open < 5,000이면 - KRW 5, 그 외 - KRW 10 | **KEEP SEMANTICS / REIMPLEMENT** for compatibility slice | Boundary test를 가진 explicit legacy sell-price helper | Financially material; external slippage/tick 의미는 unverified | implemented |
| Future canonical spread/slippage/tick model | **DEFER** | 별도 execution-cost policy | Legacy +/-5/10 rule은 historical behavior이지 검증된 market truth가 아님 | deferred |
| Exact `HOLDINGLENGTH` counter behavior | **KEEP SEMANTICS / REIMPLEMENT** for compatibility slice | True holding days로 해석하지 않고 explicit legacy-state 이름으로 transition 보존 | Flat/failed BUY에서도 증가하고 successful BUY에서 reset되지 않으며 baseline이 이에 의존 | implemented |
| `HOLDINGLENGTH`를 실제 days-in-position으로 재정의 | **DEFER** | 별도 corrected state model/baseline | Intent를 안전하게 복구할 수 없고 semantic change가 exit을 바꿀 수 있음 | deferred |
| Commented-out stop-loss block | **DROP** | Compatibility core에 구현하지 않음 | Selected source cell에서 inactive이며 Gate C effect 0 | implemented |
| Explicit transaction fee | **KEEP SEMANTICS: none** | Compatibility core에 fee 추가 안 함 | Fee 추가 시 frozen baseline 변경; +/-5/10 execution adjustment와 별개 | implemented |
| Daily `POCKET = CASH + STOCK * inverse_close` mark-to-market | **KEEP SEMANTICS / REIMPLEMENT** | Explicit portfolio-equity calculation | Stored daily equity 전체를 정의 | implemented |
| Final open position 유지 및 close mark | **KEEP SEMANTICS / REIMPLEMENT** | 마지막 row에서 강제 청산하지 않음 | Final `POCKET=5,501,100`에 필요 | implemented |
| Notebook console 출력 및 exploratory presentation | **DROP / REDESIGN** | Core는 structured result 반환; optional reporting은 strategy logic 밖에 둠 | Presentation은 financial semantics가 아님 | implemented |
| Unused import / unused OHLC column | **DROP** | Compatibility core/input contract에서 제거 | Active financial effect 없음 | implemented |

### 11.3 Gate E/F compatibility boundary

Inverse ETF compatibility slice는 다음 frozen Gate C reference를 재현하면 accepted로 본다.

- chronological daily state 301개;
- action sequence: BUY 88, SELL 44, HOLD 169;
- daily inverse open/close reference;
- 모든 row의 cash, integer share count, POCKET;
- fixture에 기록된 exact legacy counter state;
- final cash `1,650`;
- final stock `1,010`;
- final POCKET `5,501,100`;
- final OUTPUTRATE `10.022%`.

Explicit date alignment와 dead calculation 제거는 Gate C에서 selected baseline에 financial effect가 0임을 확인했으므로 financial deviation으로 보지 않는다.

### 11.4 세 번째 use case abstraction review

세 번째 target도 generic execution/accounting engine을 정당화하지 않는다. KFAC, volatility breakout, inverse ETF는 position sizing, execution, fee, holding, final-position semantics가 materially 다르다.

Generic multi-series alignment abstraction도 하나의 multi-series strategy만으로는 아직 정당화되지 않는다. Gate E에서는 가장 작은 inverse-specific normalized/aligned input boundary를 구현하고, 또 다른 concrete multi-series use case 이후 재사용 여부를 검토한다.

### 11.5 Gate E implementation direction

가장 작은 coherent Gate E slice는:

1. explicit unique-date alignment를 가진 inverse-ETF-specific normalized input model/adapter 추가;
2. exact legacy PMA100 arithmetic과 BUY/SELL signal formula 구현;
3. whole-share sizing 및 +/-5/10 open-price adjustment 명시 구현;
4. misleading하지 않은 compatibility 이름 아래 exact legacy counter transition 보존;
5. dead small-index MA, inactive stop-loss, unused column, notebook presentation 제거;
6. price-adjustment boundary, counter transition, PMA100 arithmetic, look-ahead-dependent signal case unit test 추가;
7. `tests/fixtures/inverse_etf/expected_states.csv`에 대한 full 301-row regression 추가;
8. 기존 KFAC와 volatility-breakout test 함께 재실행.

이 slice에서는 shared execution/accounting abstraction을 도입하지 않는다.

### 11.6 Gate D 결론

**인버스 ETF backtest cell 1의 Gate D는 완료되었다.**

Gate E를 막는 사용자 decision은 없다. 의심스럽지만 financially material한 semantics는 명시적인 legacy-compatible path에서만 보존하며, Gate C에서 compatibility 영향이 0임이 입증된 structural input weakness와 dead computation은 redesign/drop한다.


### 11.7 Gate E implementation 상태

**Gate E implementation은 완료되었다.**

구현됨:

- `src/stockexercise/inverse_etf.py`: strategy-specific compatibility core;
- `src/stockexercise/inverse_etf_csv.py`: chronology-normalizing CSV adapter;
- `tests/test_inverse_etf.py`: legacy helper/state unit test;
- `tests/test_inverse_etf_csv.py`: adapter validation test;
- `tests/test_inverse_etf_regression.py`: frozen 301-row state regression.

Implementation은 Gate D boundary를 그대로 따른다. Dead small-index MA와 inactive stop-loss는 구현하지 않았고, anomalous PMA100/look-ahead/counter/+/-5/10 semantics는 compatibility path에만 명시적으로 보존했다.

Isolated unit test는 `8 passed in 0.07s`, compileall은 PASS였다. Gate C fixture에 대한 독립 state comparison도 301/301 mismatch 0건이었다.

Historical Gate-E note: 당시에는 current main 전체 pytest/Ruff가 아직 실행되지 않았다. 이후 Gate F는 아래 기록대로 통과했다.

### 11.8 Gate F validation 상태

**인버스 ETF compatibility slice의 Gate F는 완료되었다.**

Current main에서 사용자 local 최종 check:

```text
26 passed in 0.24s
All checks passed!
```

새 inverse ETF full regression과 기존 KFAC/volatility-breakout regression suite가 함께 통과했고 Ruff quality gate도 clean함을 확인했다.

Validated compatibility boundary:

- daily state 301개;
- BUY 88 / SELL 44 / HOLD 169;
- final cash `1,650`;
- final stock `1,010`;
- final POCKET `5,501,100`;
- final OUTPUTRATE `10.022%`.

다음 단계는 Gate G documentation/handoff다. Deferred corrected-strategy semantics는 이번 validation으로 변경하지 않는다.

## 12. 네 번째 선정 target — 양방향 leverage/inverse breakout cell 0

다음 Gate B target은 legacy revision
`7574aea6b09207b9704261338c3da10071d9cc95`의
**`stockexercise-legacy/실험용/양방향백테스트_코드만.ipynb` code cell 0**이다.

Stable source identity:

- notebook blob: `31774e802c08c2796470c210c789a31382d8a723`;
- referenced archived input:
  `실험용/코스피지수 내역20040102-20230125실험용.csv`;
- input blob: `35cb1c161aa63908c57bd2bf26bb1012c649f686`.

선정 이유:

- 큰 exploratory notebook 안에서도 cell 0 자체는 bounded/self-contained backtest path다;
- 첫 세 slice에 없던 leverage/inverse 두 상품 data, long-vs-inverse breakout branch priority, 두 position state, liquidation/accounting rule을 추가한다;
- 여러 allocation variant, FX-account state, monthly rebalance, 복수 input을 포함하는 USD+quant portfolio family보다 다음 incremental slice로 작다;
- market-timer notebook은 live Selenium/web-scraping workflow이므로 deterministic migration target으로는 우선순위가 낮다.

Preliminary source observation:

- initial cash KRW 250,000;
- fee constant `F = 0.00153`;
- 첫 두 날짜 이후 carried leverage/inverse position을 current-day **low** price less fee로 liquidate;
- leverage/inverse 각각 current open + `0.5 * previous-day range` breakout goal 사용;
- `if ... elif` 구조로 leverage branch가 inverse branch보다 먼저 평가됨;
- quantity/residual cash에서 integer/Decimal truncation 사용;
- 해당 cell에는 stored output이 없어 아직 baseline claim 없음.

Gate B에서 exact input inspection과 selected-cell end-to-end source trace를 완료했다.

Verified:
- 2004-01-02~2023-01-25 strictly increasing unique 4,717 row;
- populated 4,716 row 전부 inverse `high < low`, 따라서 inverse previous-day range가 항상 음수;
- LONG 1,782 / INVERSE 2,903 / FLAT 30 / SKIP 2;
- leverage+inverse 동시 trigger 48건이며 branch priority 때문에 전부 LONG;
- next-row current-day-low liquidation + same-day re-entry로 daily-bar path ambiguity 존재;
- source-derived final cash 219, final equity `1,909,413,410,451,378,878,265,850,045,489,249,784`;
- hard-coded CAGR exponent `2.01`이 active 2004-2023 input과 불일치.

**현재 상태: Gate G까지 완료.**

Selected cell에는 stored output이 없으므로 Gate C frozen reference는 notebook-output-derived가 아니라 source-derived라고 명시해야 한다.

### 12.1 Gate C baseline 상태

Gate C에서 exact archived blob으로부터 `tests/fixtures/bidirectional_breakout/input.csv`, `expected_states.csv`, `metadata.json`을 **source-derived** reference로 동결했다.

Baseline은 4,717 row 전체와 Python Decimal default precision 28 semantics를 보존한다. 이 precision은 2018-05-30부터 financially material해지며 frozen source run에서 negative residual cash 431건을 만든다.

Frozen final equity는 `1,909,413,410,451,378,580,965,544,463,804,051,285`, branch count는 LONG 1,782 / INVERSE 2,903 / FLAT 30 / SKIP 2다.

Suspicious source semantics에 대한 migration classification은 아직 하지 않았다. 다음 단계는 Gate D다.

## 13. 양방향 breakout Gate D migration decision

### 13.1 네 번째 slice의 decision rule

네 번째 slice도 **legacy-compatible first** 원칙을 적용한다.

Gate C에서 exact archived input으로부터 source-derived 4,717-row state path를 동결했다. 따라서 suspicious, non-causal, numerically pathological, stale 가능성이 있더라도 frozen path에 필요한 financially material behavior는 compatibility implementation에서 보존한다.

보존은 해당 behavior가 경제적으로 옳다는 승인이 아니다. Corrected/live-oriented semantics는 별도 baseline이 필요하다.

### 13.2 Classification

| Legacy component / behavior | Classification | Planned treatment | Compatibility / rationale | Status |
|---|---|---|---|---|
| Hard-coded CP949 CSV path 및 direct pandas loading | **REDESIGN** | Frozen UTF-8 fixture를 읽는 explicit normalized input adapter | Path/encoding mechanics는 financial semantics가 아님 | planned |
| Date별 반복 DataFrame lookup | **REDESIGN** | Strict unique/increasing date validation을 가진 ordered typed row | 동일 exact row sequence를 deterministic하게 사용 | planned |
| Exact archived synthetic leverage/inverse OHLC value | **KEEP INPUT DATA** for compatibility | Frozen value를 opaque historical input으로 취급 | Upstream generation intent는 unverified | planned |
| Synthetic leverage/inverse series upstream reconstruction | **DEFER** | 별도 provenance/generator audit | Selected-cell reproduction에 필요 없음 | deferred |
| 2004-01-02 및 2004-01-05 explicit skip | **KEEP SEMANTICS / REIMPLEMENT** | Exact-date regression을 가진 compatibility warm-up/skip config | First active row와 previous-day reference를 결정 | planned |
| Breakout coefficient `0.5` | **KEEP SEMANTICS / REIMPLEMENT** | Explicit compatibility config | Material target parameter | planned |
| Range/target/mark 이전 OHLC integer truncation | **KEEP SEMANTICS / REIMPLEMENT** | Source `int(...)` boundary를 명시 보존 | 제거 시 target/trigger/price/equity 변경 | planned |
| Populated 모든 row의 inverse `high < low` 및 always-negative inverse range | **KEEP SEMANTICS / REIMPLEMENT** for compatibility slice | Frozen field를 그대로 사용; core에서 swap/relabel하지 않음 | Gate C baseline이 negative range에 의존하며 intended column semantics는 unverified | planned |
| Corrected/reinterpreted inverse high-low semantics | **DEFER** | Upstream intent가 확인되면 별도 corrected strategy/input baseline | Silent correction은 source-derived baseline을 무효화 | deferred |
| Next-row current-day low × `(1-F)` liquidation | **KEEP SEMANTICS / REIMPLEMENT** for compatibility slice | Explicit legacy liquidation helper | Non-causal/bar-path concern이 있어도 baseline-defining | planned |
| Execution 시점에 알 수 있는 정보만 사용하는 causal liquidation | **DEFER** | 별도 execution model/baseline | Daily bar로 legacy intraday order를 복구할 수 없음 | deferred |
| Current-day-low liquidation 후 same-day re-entry | **KEEP SEMANTICS / REIMPLEMENT** for compatibility slice | Exact source state order 보존 및 bar-path ambiguity 문서화 | Full state-path compatibility에 필요 | planned |
| LONG-first `if ... elif` priority | **KEEP SEMANTICS / REIMPLEMENT** | Simultaneous-trigger test를 가진 explicit priority | 다른 tie-break는 48 row를 변경 | planned |
| Intraday trigger order 기반 future simultaneous-trigger policy | **DEFER** | Higher-frequency/order-path evidence와 새 baseline 필요 | Daily OHLC로 actual first trigger를 알 수 없음 | deferred |
| Fee `F=0.00153` | **KEEP SEMANTICS / REIMPLEMENT** | Entry/liquidation에 사용하는 explicit compatibility config | Material baseline parameter | planned |
| Entry `int((1 + Decimal(F)) * target)` | **KEEP SEMANTICS / REIMPLEMENT** | Exact source operation 보존 | Share quantity와 residual cash 결정 | planned |
| Decimal default context precision 28 / ROUND_HALF_EVEN | **KEEP SEMANTICS / REIMPLEMENT EXPLICITLY** | Ambient process state에 의존하지 않고 explicit local Decimal context 사용 | 2018-05-30부터 quantity에 실제 영향 | planned |
| `int(Decimal(budget) / Decimal(entry_price))` quantity semantics | **KEEP SEMANTICS / REIMPLEMENT** | `int` 전에 precision-28 division 보존 | Large compounding 이후 exact integer floor와 divergence | planned |
| Decimal precision 때문에 발생하는 negative residual cash | **KEEP SEMANTICS** for compatibility slice | Compatibility core에서 non-negative cash assertion 금지; 431건 regression lock | Frozen source arithmetic의 직접 결과 | planned |
| Corrected exact-integer/non-negative-cash sizing | **DEFER** | 별도 corrected accounting policy/baseline | Gate C와 intentional divergence | deferred |
| End-of-row selected-product close mark | **KEEP SEMANTICS / REIMPLEMENT** | Explicit equity mark | Frozen daily equity 정의 | planned |
| Final open position 유지 / forced liquidation 없음 | **KEEP SEMANTICS / REIMPLEMENT** | Final state 보존 | Frozen final equity에 필요 | planned |
| Legacy running-peak MDD | **KEEP SEMANTICS / REUSE SHARED METRIC** | Full regression에서 `-38.78%` exact match일 때 `stockexercise.metrics.running_peak_mdd` 사용 | Evidence-backed shared metric algorithm과 구조적으로 일치 | planned |
| Hard-coded CAGR exponent `1/2.01` | **KEEP SEMANTICS / REIMPLEMENT AS LEGACY REPORTING ONLY** | Explicit legacy 이름으로 노출하고 canonical calendar CAGR로 부르지 않음 | Baseline/source behavior지만 active input에는 stale | planned |
| Correct 2004-2023 calendar-span CAGR | **DEFER** | 별도 corrected/reporting path에서만 shared `calendar_cagr` 사용 | Source CAGR를 silently replace하면 known legacy deviation 소실 | deferred |
| Notebook print/plot 및 unused exploratory variable/import | **DROP / REDESIGN** | Core는 structured result 반환; presentation은 core 밖 | Financial state effect 없음 | planned |

### 13.3 Gate E/F compatibility boundary

Compatibility implementation acceptance 기준:

- 4,717 row state 전체;
- LONG 1,782 / INVERSE 2,903 / FLAT 30 / SKIP 2;
- simultaneous-trigger 48 row 전부 LONG;
- 모든 row의 target, breakout flag, entry price, cash, 두 position quantity, equity;
- 2018-05-30 최초 divergence를 포함한 Decimal precision-28 behavior;
- negative residual cash **431건**;
- final cash `604,051,285`;
- final long shares `0`;
- final inverse shares `1,727,975,937,060,071,113,995,967,840,000,000`;
- final equity `1,909,413,410,451,378,580,965,544,463,804,051,285`;
- legacy MDD `-38.78%`;
- source exponent `1/2.01`을 사용하는 legacy CAGR.

### 13.4 네 번째 target 이후 abstraction review

네 번째 target도 generic execution/accounting engine을 정당화하지 않는다. Current-day-low liquidation, dual-product branch priority, huge integer state, Decimal precision dependency, negative-cash compatibility semantics가 KFAC/volatility breakout/inverse ETF와 materially 다르다.

두 번째 multi-product/multi-series 사례가 생겼지만 generic multi-series alignment engine도 아직 정당화되지 않는다.

- inverse ETF는 원래 서로 다른 series를 결합해 explicit alignment validation이 필요했다.
- bidirectional breakout은 source 자체가 한 date row에 leverage/inverse 값을 함께 보유한다.
- 따라서 source-boundary 문제가 서로 다르다.

Gate E에서는 strategy-specific typed row/adapter를 유지한다. Implementation에서 behavior-identical duplication이 실제로 확인될 때에만 작은 shared date-sequence validation helper를 재검토한다.

Shared `running_peak_mdd`는 regression을 전제로 재사용할 근거가 충분하다. 반면 stale source CAGR는 compatibility path에서 shared `calendar_cagr` 대상으로 취급하지 않는다.

Project-wide Decimal/accounting precision abstraction도 도입하지 않는다. Volatility breakout과 이번 slice 모두 Decimal을 사용하지만 operation과 material precision effect가 다르다.

### 13.5 Gate E implementation direction

가장 작은 coherent Gate E slice:

1. bidirectional-specific typed input model/CSV adapter 추가;
2. strictly increasing unique date 및 exact compatibility warm-up boundary 검증;
3. integer-truncated leverage/inverse target + `k=0.5` 구현;
4. supplied negative inverse range 그대로 보존;
5. current-day-low liquidation, same-day re-entry, LONG-first tie priority 명시 구현;
6. precision 28 / ROUND_HALF_EVEN explicit local Decimal context 사용;
7. precision-28 quantity/multiplication 및 compatibility negative cash 허용;
8. final open position 및 close mark 보존;
9. full regression이 exact match할 때 shared running-peak MDD 재사용;
10. `2.01` CAGR는 explicit legacy reporting으로만 노출;
11. negative inverse range, simultaneous trigger, liquidation order, Decimal precision divergence, negative cash focused unit test 추가;
12. `expected_states.csv` 전체 4,717-row regression 추가;
13. 기존 모든 migration regression 및 Ruff 재실행.

이 slice에서는 generic execution/accounting, multi-series alignment, monetary-precision engine을 도입하지 않는다.

### 13.6 Gate D 결론

**양방향 leverage/inverse breakout cell 0의 Gate D는 완료되었다.**

Gate E를 막는 사용자 decision은 없다. Suspicious financially material behavior는 explicit legacy-compatibility path에만 보존한다. Corrected inverse semantics, causal execution, non-negative accounting, correct calendar CAGR는 새 baseline이 필요한 future deviation으로 남긴다.

### 13.7 Gate E implementation 상태

**양방향 breakout cell 0의 Gate E implementation을 완료했다.**

Implemented:
- `src/stockexercise/bidirectional_breakout.py`;
- `src/stockexercise/bidirectional_breakout_csv.py`;
- focused core test;
- CSV adapter test;
- full 4,717-row source-derived regression.

Implementation은 precision 28 / ROUND_HALF_EVEN explicit local Decimal context를
사용하고 Gate D compatibility boundary를 따른다. Generic execution/accounting,
multi-series alignment, monetary-precision engine은 도입하지 않았다.

Historical Gate-E note: 이 시점에는 current-main pytest/Ruff가 pending이었다. 이후 Gate F는 아래 기록대로 통과했다.

### 13.8 Gate F validation 상태

**양방향 breakout cell 0의 Gate F는 완료되었다.**

사용자 local 최종 check:

```text
37 passed in 0.43s
All checks passed!
```

새 4,717-row bidirectional source-derived regression과 기존 모든 migration
regression이 함께 통과했고 Ruff quality gate도 clean함을 확인했다.

Remediation 과정에서 production compatibility semantics는 변경하지 않았다.
잘못 선택한 negative-cash focused-test example을 교체했고 Ruff I001
import-formatting 두 건만 수정했다.

다음 단계는 Gate G documentation and handoff다.

## 14. 다섯 번째 선정 target — fixed 50:50 quant/USD monthly rebalancing

다음 Gate B target은 legacy revision
`7574aea6b09207b9704261338c3da10071d9cc95`의
**`stockexercise-legacy/실험용/달러+퀀트 백테스트_코드만.ipynb` code cell 0**이다.

Stable source identity:

- notebook blob: `f827e2fdca8529faef499d22dad306a84e586b92`;
- FX input: `실험용/원달러환율.csv`, blob
  `6c036dc264b5cb1f65f0885c9fffc861a2afed73`;
- quant-account input: `실험용/2500거래내역.csv`, blob
  `8688993278a5ad071c5ee1ab203653202b7ee11a`.

선정 이유:

- cell 0은 deterministic하고 bounded하다. 뒤쪽 cell의 random allocation sweep,
  momentum weighting, risk parity, market-timing overlay가 없다;
- quant sleeve + FX/USD sleeve, monthly rebalance, integer USD holding, KRW
  residual cash, FX fee라는 새로운 portfolio layer를 추가한다;
- required input 두 개 모두 archive에 존재하고 직접 읽을 수 있다;
- quant input은 2007-01-02~2022-10-07 unique 3,897 date;
- FX input은 2007-01-01~2022-10-10 unique 4,117 date;
- quant date 3,897개 전부 FX input에 존재한다;
- selected cell에는 stored notebook output이 없어 Gate C reference는
  source-derived여야 한다.

Preliminary source observation:

- initial portfolio KRW 50,000,000;
- initial allocation quant 50% / FX 50%;
- FX fee `F=0.00175`;
- special initialization date 2007-01-02, 2007-01-03;
- 이후 month transition을 date string에서 감지해 rebalance;
- FX sleeve는 integer USD unit + KRW residual cash 보유;
- source CAGR는 `15.76` year exponent를 hard-code.

### Gate B 결과

Selected cell의 Gate B를 완료했다.

확인된 as-is evidence:

- FX input: 2007-01-01~2022-10-10 strictly increasing unique 4,117 date;
  selected cell은 date/open/close만 소비;
- quant-account input: 2007-01-02~2022-10-07 strictly increasing unique
  3,897 date; named field 모두 non-missing;
- quant date 3,897개 모두 matching FX row 보유; FX-only 220 date는 portfolio
  state path에 포함되지 않음;
- archived `남은 현금`은 `TDC`로 읽지만 selected cell에서는 dead;
- 2007-01-03에 integer USD 26,975와 residual KRW로 초기화;
- month transition은 `str(date)[4:-2]`와 December-to-January 특례를 사용하며
  rebalance 189회: USD-buy 123 / USD-sell 66;
- quant sleeve는 underlying holding을 재구성하지 않고 archived `총자산`으로
  rescale;
- sell-side residual formula는 negative KRW cash를 허용: 2008-12-01 최초,
  2,188 row 음수, final 약 `-224,341.878429...` KRW;
- independently replayed 2022-10-07 final:
  `SMA=436,851,266`, `DMA=428,638,384`, `D=302,974 USD`,
  `Asset=865,489,650`, running-peak MDD `-6.35%`;
- source CAGR `(Asset/50,000,000)**(1/15.76)-1`은 약
  `0.19831727297872437`; `15.76`은 active span과 약 0.66일 차이로
  수치상 일치.

여기서는 migration classification을 하지 않는다. Negative residual cash,
integer truncation, exact rebalance semantics, source CAGR reporting은 Gate D
판단 대상으로 남긴다.

Selected cell에는 stored output이 없다. 따라서 Gate C는 source-derived
characterization baseline을 동결해야 하며 historical notebook output
reproduction을 주장해서는 안 된다. 또한 이 사례는 첫 번째 deep-inspected
portfolio-rebalancing case 하나뿐이므로 generic portfolio/execution/FX-accounting
abstraction을 승인하지 않는다.


### Gate C 결과

다섯 번째 target의 Gate C를 완료했다.

Frozen baseline:

- `tests/fixtures/usd_quant_50_50/fx_input.csv` — normalized 4,117-row FX
  date/open/close fixture;
- `tests/fixtures/usd_quant_50_50/quant_input.csv` — normalized 3,897-row
  quant date/total-asset fixture;
- `tests/fixtures/usd_quant_50_50/expected_states.csv` — 전체 3,897-row
  source-derived state characterization;
- `tests/fixtures/usd_quant_50_50/metadata.json` — provenance, fixture blob
  identity, SHA-256 checksum, config, comparison contract, expected summary.

Frozen final characterization:

```text
SMA             = 436,851,266 KRW
DMA             = 428,638,384 KRW
Residual KRW    = -224,341.87842994693
USD holdings    = 302,974
Asset           = 865,489,650 KRW
Running peak    = 879,502,375 KRW
Legacy MDD      = -6.35%
Legacy CAGR     ≈ 0.19831727297872437
```

Event count는 `INIT=1`, `FX_INIT_BUY=1`, `REBAL_BUY_USD=123`,
`REBAL_SELL_USD=66`, `HOLD=3706`이다. State path에는 negative
residual-KRW row가 2,188개 있다.

Notebook cell에 stored output이 없으므로 baseline은 source-derived다.
Migration classification을 의미하지 않는다. Gate D에서 negative residual KRW,
source integer truncation, rebalance timing/accounting, hard-coded source CAGR,
future portfolio abstraction scope를 결정해야 한다.


### Gate D classification — 다섯 번째 target

다섯 번째 target은 **명시적인 legacy-compatibility slice**로 migration한다.
Verified defect와 intentional incompatibility가 별도로 승인되지 않는 한,
financially material source behavior를 이 slice 안에서 고치지 않는다.

| Legacy behavior / component | Decision | Renewal treatment | Compatibility / evidence |
|---|---|---|---|
| Machine-specific absolute path, notebook 내부 pandas raw-source loading, CP949/thousands handling | **REDESIGN** | Frozen normalized fixture를 읽는 narrow UTF-8 CSV adapter 사용; core는 typed row를 입력받음 | 구조만 교체. Gate C에서 값은 이미 normalize/freeze됨 |
| Dead `TDC = TD["남은 현금"]` assignment | **DROP** | Compatibility core에 unused field를 노출/보존하지 않음 | Gate B에서 selected cell 0이 사용하지 않음을 확인 |
| Initial KRW 50,000,000 및 nominal 50:50 sleeve split | **KEEP SEMANTICS / REIMPLEMENT** | Explicit config default | 모든 state에 material |
| 2007-01-02 initialization 및 2007-01-03 최초 USD 매수 | **KEEP SEMANTICS / REIMPLEMENT** | Explicit compatibility date + validation | Frozen first two state가 이 boundary에 의존 |
| Quant date가 loop를 drive, FX exact-date lookup, FX-only date 무시, interpolation/forward-fill 없음 | **KEEP SEMANTICS / REIMPLEMENT** | 모든 quant date의 FX row 존재를 검증하고 extra FX date 허용 | Gate C는 FX 4,117 row에서 quant state 3,897개를 고정 |
| Literal `str(date)[4:-2]`, mutable `MonthList`, `month_a + month_b == 13` mechanism | **REDESIGN** | Real date를 parse하고 `(year, month)` 변화로 감지 | Brittle string arithmetic 없이 first-quant-row-of-new-month behavior 보존 |
| 새 달 첫 available quant row에서 rebalance, December→January 포함 | **KEEP SEMANTICS / REIMPLEMENT** | Slice-local date-aware month-transition helper | Frozen path rebalance 정확히 189회 |
| Quant sleeve가 archived `TotalAsset`만 사용, month-start/intra-month rescaling, integer truncation | **KEEP SEMANTICS / REIMPLEMENT** | Operation order와 Python `int` truncation 보존 | 전체 3,897-row state path에 material |
| 최초 FX 매수 `(1 + F) * open`, integer USD floor, residual KRW 보존 | **KEEP SEMANTICS / REIMPLEMENT** | Python float를 사용하는 slice-specific compatibility arithmetic | Frozen `D=26,975`와 residual 생성 |
| USD-buy rebalance formula | **KEEP SEMANTICS / REIMPLEMENT** | Source formula와 operation order 보존 | Frozen branch 123회 |
| `ceil` 기반 USD-sell formula, residual-KRW update, fee deduction | Compatibility에서 **KEEP SEMANTICS / REIMPLEMENT** | Negative residual KRW 포함 literal 보존 | Sell 66회, negative residual row 2,188개. Source intent만으로 verified defect라고 단정할 근거 부족 |
| Corrected/non-negative FX cash-transfer accounting | **DEFER** | 별도 future corrected path + 별도 baseline | Frozen financial result를 의도적으로 바꿈 |
| Binary64 float + source `int` / `ceil` operation ordering | **KEEP SEMANTICS / REIMPLEMENT** | Python `float`, `int`, `math.ceil` 사용; Decimal/exact-rational accounting 도입 안 함 | Gate C에 material fractional residual-KRW state 존재 |
| Current close FX mark 및 이후 `DMA` integer truncation | **KEEP SEMANTICS / REIMPLEMENT** | Selected-cell operation order 보존 | Monthly/intra-month state에 material |
| Running-peak MDD semantics | **KEEP SEMANTICS / REUSE SHARED** | Full regression이 `-6.35%`를 재현할 때 final MDD에 `stockexercise.metrics.running_peak_mdd` 재사용; row-level peak/worst state는 regression localization을 위해 slice-local | Shared function이 동일 running-peak/2-decimal rule을 구현하고 이미 multi-slice evidence가 있음 |
| Hard-coded `15.76` CAGR | Explicit legacy reporting으로만 **KEEP SEMANTICS / REIMPLEMENT** | `legacy_cagr` / `legacy_cagr_years`로 노출; canonical calendar CAGR로 표현하지 않음 | Active span과 수치상 가깝지만 작성자 intent 미문서화 |
| 이 portfolio의 canonical calendar-span CAGR | **DEFER** | Approved calendar convention을 쓰는 future corrected/reporting path + 별도 expected result | Frozen source report를 조용히 교체하면 안 됨 |
| Per-row print, `"다음달로 넘어감"`, notebook presentation, result contract에 필요 없는 transient list bookkeeping | **DROP** | Structured state/result 반환, print side effect 없음 | Presentation/nonessential implementation detail |
| Generic portfolio, execution, FX-accounting, rebalancing, monetary-precision engine | **DEFER** | Fifth core를 strategy/domain-specific으로 유지 | Deep-inspected allocation/rebalancing case가 아직 하나뿐 |

이번 Gate D에서는 **KEEP WITH FIX** 결정을 사용하지 않는다. 특히 negative
residual KRW는 의심스럽지만 intended corrected semantics까지 입증된 verified
defect라고 보기는 근거가 부족하다.

### Gate E implementation direction — 다섯 번째 target

가장 작은 coherent Gate E slice:

1. `src/stockexercise/usd_quant_50_50.py`에 `FXRateRow`,
   `QuantEquityRow`, compatibility config, row state, result 같은 narrow typed
   model 추가;
2. `src/stockexercise/usd_quant_50_50_csv.py`에 normalized FX/quant CSV
   loader를 각각 추가;
3. Core를 pure하게 유지하고 pandas, notebook state, absolute path,
   file-system assumption에서 분리;
4. Strictly increasing unique date, positive finite numeric input, exact
   compatibility initialization date, 모든 quant date의 matching FX row를
   검증하되 extra FX date는 허용;
5. Initial 50:50 state, second-row USD initialization, quant-driven alignment,
   month-transition rebalance, 모든 buy/sell formula, integer USD holding,
   float residual KRW, integer truncation, close mark를 보존;
6. Source string slicing 대신 parsed `date`로 month change를 구현하되 frozen
   rebalance 189회를 모두 재현;
7. Explicit compatibility result에서 negative residual KRW를 허용하고
   regression diagnostic용 count를 노출;
8. Ordinary Python `float`으로 source binary64 operation order를 보존하고
   Decimal/generic monetary-precision layer는 도입하지 않음;
9. Hard-coded-period result는 explicit `legacy_cagr`로만 노출;
10. Full regression에서 exact `-6.35%`가 확인될 때 final MDD에 shared
    `running_peak_mdd` 사용;
11. Initialization, December→January transition, buy/sell rebalance branch,
    negative residual KRW, intra-month quant scaling, missing FX date,
    duplicate/non-monotonic date, invalid numeric value focused test 추가;
12. `tests/fixtures/usd_quant_50_50/expected_states.csv` 전체 3,897-row
    regression 추가;
13. Date/Event/trade quantity/integer state는 exact 비교하고
    `ResidualKRW`, floating `DMA`, floating `Asset`은
    `pytest.approx(rel=0, abs=1e-8)` 사용. Event count, negative-row count,
    final integer state, running peak, MDD는 exact. Legacy CAGR는 tight relative
    tolerance로 비교;
14. Complete repository pytest와 Ruff 재실행.

Notebook 대비 intentional difference는 structure/I/O에만 제한한다. 즉 normalized
UTF-8 fixture, typed row/result, date-aware month detection, explicit validation,
dead `TDC` 제거, print/notebook side effect 제거다. 이 차이는 frozen 3,897-row
financial state path를 바꾸면 안 된다.

### Gate D 결론 — 다섯 번째 target

**Fixed 50:50 quant/USD monthly-rebalancing cell 0의 Gate D를 완료했다.**

Gate E acceptance boundary를 명시했다. Suspicious accounting은 named
compatibility slice 안에서만 보존하며 corrected non-negative accounting과
canonical calendar CAGR는 별도 intentional-deviation evidence가 필요한
deferred 상태다. Generic portfolio/rebalancing engine은 승인하지 않는다.


### Gate E implementation 상태 — 다섯 번째 target

**Fixed 50:50 quant/USD cell 0의 Gate E implementation을 완료했다.**

Commit `a6f87549d47f94ca2186a27c08c20b8a95e33848`에 approved narrow
compatibility slice를 추가했다.

- `src/stockexercise/usd_quant_50_50.py`;
- `src/stockexercise/usd_quant_50_50_csv.py`;
- focused core/CSV test;
- full 3,897-row source-derived regression test.

Gate D financial compatibility semantics를 보존하고 generic
portfolio/rebalancing/accounting engine은 도입하지 않았다.

현재 sandbox에서 focused test `12 passed in 0.04s`, syntax, line-length check,
committed fixture 3,897-state 독립 replay mismatch 0건을 확인했다. Complete
repository pytest/Ruff는 이 환경에서 아직 실행하지 못했으므로 Gate F는
pending이다.


### Gate F/G 종료 — 다섯 번째 target

사용자 local current `main` complete validation:

```text
50 passed in 1.07s
All checks passed!
```

따라서 다섯 번째 `usd_quant_50_50` compatibility slice를 validated 처리하고
Gate G까지 완료한다. Gate D deferred item인 corrected non-negative FX
accounting, canonical calendar CAGR, generic portfolio/rebalancing/accounting
abstraction은 그대로 deferred다.


## 15. 여섯 번째 target 선정 — ETF volatility breakout

선정한 Gate B target:

- legacy revision: `7574aea6b09207b9704261338c3da10071d9cc95`;
- notebook: `실험용/변동성돌파/변동성 돌파.ipynb`;
- selected code cell: **cell 2**;
- notebook blob: `d900c1016b9b62ab6590aacf6b336b20d77db36c`;
- representative case: **KODEX 반도체 ETF**, full-period, `k=0.2`;
- candidate input workbook:
  `실험용/변동성돌파/KODEX 반도체_20230525.xlsx`,
  blob `2ecd0b60ab282bf0f26f03d39154af32a516ec3d`;
- candidate full-period output workbook:
  `실험용/변동성돌파/KODEX 반도체_Asset_20060627-20230525_k=0.2.xlsx`,
  blob `e05d0fe7c39ba17cd1e27dcc176ac51db3d9b9e7`.

### 선정 이유

남아 있는 국내주식 scraping, portfolio-theory, market-timer,
crypto/TradingView 후보보다 우선 선정한 이유:

1. deterministic archived market input 존재;
2. candidate archived full-period output 존재;
3. 이미 migration한 BTC volatility-breakout과 financially meaningful execution
   semantics가 다름;
4. signal/target calculation은 공유할 수 있는지, ETF execution/tick-size
   rounding/whole-share sizing/fee/liquidation은 strategy-specific이어야 하는지를
   검증할 architecture value가 큼.

Source cell에는 BTC compatibility slice에 없던 ETF-specific behavior가 보인다.
예를 들어 KRX-style price-step logic(`AP`), target-price rounding, whole-share
sizing, ETF fee `0.0000420870`, open-based liquidation logic이 있다.

### 선정 boundary

이 subsection은 **초기 target-selection 상태**를 기록한다. 아래 Gate B 결과가 이 open item들을 후속 검증으로 대체한다.

선정 시점에는 다음이 아직 미검증이었다:

- candidate input/output pair가 나타내는 exact row range;
- candidate output이 exact inspected cell/revision에서 생성되었는지;
- complete input schema/order/missingness;
- 모든 execution branch 및 special case;
- row-level baseline reproducibility;
- 기존 volatility-breakout abstraction을 behavior change 없이 재사용할 수 있는지.

Baseline/architecture decision 전에 Gate B에서 이 항목들을 먼저 확정한다.


### Gate B 결과 — 여섯 번째 target

KODEX 반도체 ETF full-period `k=0.2` path의 Gate B를 완료했다.

초기 target selection correction:

- exact archived output을 생성하는 executable evidence는 **notebook cell 2
  ("test ver")**이며 cell 1이 아니다;
- cell 1 stored execution은 interrupted 상태;
- cell 2는 ETF-mode branch를 포함하며 literal semantics가 archived full-period
  output을 정확히 재현한다.

검증 결과:

- input rows: **4,181**;
- output rows: **4,181**;
- date range: 2006-06-27~2023-05-25;
- strictly increasing date, duplicate 0;
- Date/Open/High/Low/Close/Volume missing 0;
- zero OHLC row 0;
- literal cell-2 replay archived Asset mismatch **0건**;
- entry **2,559회**;
- held-position next-row exit **2,558회**;
- same-row exit/re-entry **1,579회**;
- held-position `open == high` two-tick penalty exit **493회**;
- final holdings **61,095 shares**;
- final cash **25,599 KRW**;
- final Asset **1,808,437,599 KRW**;
- source CAGR **0.6907810985258158**;
- source MDD **-19.53%**.

Gate C에서는 normalized OHLC input과 row-level source state를 동결하고 archived
4,181-row workbook을 historical-output evidence로 함께 보존한다. Migration
classification은 아직 하지 않는다.


### Gate C 결과 — 여섯 번째 target

Gate C baseline capture를 완료했다.

Frozen fixture:

```text
tests/fixtures/etf_volatility_breakout/input.csv
tests/fixtures/etf_volatility_breakout/expected_states.csv
tests/fixtures/etf_volatility_breakout/metadata.json
```

Normalized 4,181-row OHLC input과 full row-level characterization state를
baseline으로 고정하고 exact archived input/output Git blob identity를 provenance로
보존했다.

핵심 verified result:

- literal cell-2 replay vs archived Asset: 4,181 / 4,181, mismatch 0;
- commit 후 input/state fixture checksum 재검증;
- entry 2,559;
- held-position exit 2,558;
- same-row exit/re-entry 1,579;
- `open == high` penalty exit 493;
- final cash 25,599 KRW;
- final holdings 61,095;
- final Asset 1,808,437,599 KRW;
- CAGR 0.6907810985258158;
- MDD -19.53%.

Gate C에서는 KEEP/REDESIGN/DROP/DEFER classification을 하지 않는다.
다음 단계는 Gate D다.


### Gate D classification — 여섯 번째 target

여섯 번째 target은 **별도 ETF legacy-compatibility slice**로 migration한다.
기존 BTC volatility-breakout core를 generic execution engine으로 확장하지 않는다.

| Legacy behavior / component | Decision | Renewal treatment | Compatibility / evidence |
|---|---|---|---|
| Machine-specific Excel path, pandas notebook I/O, prompt/input execution, plotting, Excel persistence | **REDESIGN / DROP** | normalized CSV adapter + pure core + structured result; core에는 prompt/plot/write side effect 없음 | 구조적 차이만 허용; Gate C가 consumed input/state를 고정 |
| Unnamed Excel index 및 unused Volume | **DROP** | normalized runtime contract에서 제외 | selected cell state transition이 사용하지 않음 |
| Initial cash 250,000 KRW | **KEEP SEMANTICS / REIMPLEMENT** | explicit compatibility config | 모든 state에 material |
| ETF mode fee `F=0.000042087`, sell tax `FS=0` | **KEEP SEMANTICS / REIMPLEMENT** | explicit config default | 4,181-row baseline에 material |
| Two-row warm-up | **KEEP SEMANTICS / REIMPLEMENT** | first two INIT row 보존 | frozen state contract INIT x2 |
| Previous-row `high-low`, `k=0.2`, current-open target calculation | **KEEP SEMANTICS / REIMPLEMENT** | slice-local target function | BTC와 conceptual family는 같지만 formula가 trivial하고 price-grid responsibility가 달라 shared runtime helper extraction은 **DEFER** |
| ETF `AP`: source price band 전체에서 5-KRW tick | **KEEP SEMANTICS / REIMPLEMENT** | slice-local ETF price-grid helper | target 및 exit penalty에 financially material |
| Legacy target grid rounding | **KEEP SEMANTICS / REIMPLEMENT** | source floor/truncation order 보존 | entry decision에 material |
| Fee/int truncation 전 entry basis `goal + 3 ticks` | **KEEP SEMANTICS / REIMPLEMENT** | +15 KRW compatibility offset 보존 | sizing/cash에 material |
| Strict trigger `current_high > goal` | **KEEP SEMANTICS / REIMPLEMENT** | strict inequality 보존 | frozen entry 2,559회 |
| `current_open != 0`, `previous_open != 0` guard | **KEEP SEMANTICS / REIMPLEMENT** | representative fixture에는 zero OHLC가 없지만 compatibility core에서 보존 | source branch semantics; BTC positive-price contract는 재사용하지 않음 |
| Whole-share sizing | **KEEP SEMANTICS / REIMPLEMENT** | integer ETF holdings | entry state 전체에 material |
| Decimal-based fee-adjusted entry/sizing + Python `int` truncation | **KEEP SEMANTICS / REIMPLEMENT** | observed Decimal(float) behavior와 operation order 보존 | numerical baseline에 material |
| Same-row re-entry 전에 next-row open liquidation | **KEEP SEMANTICS / REIMPLEMENT** | event order 보존 | actual exit 2,558, exit/re-entry 1,579 |
| Normal liquidation at open less fee | **KEEP SEMANTICS / REIMPLEMENT** | source arithmetic 보존 | cash path에 material |
| `open == high` liquidation basis `open - 2 ticks` (10 KRW) | Compatibility에서 **KEEP SEMANTICS / REIMPLEMENT** | named compatibility slice에서 literal 보존 | frozen penalty exit 493회; intended corrected rule 미입증 |
| Corrected/canonical `open == high` liquidation model | **DEFER** | 별도 corrected path + 새 baseline | financial result를 의도적으로 변경 |
| End-of-row current-close mark | **KEEP SEMANTICS / REIMPLEMENT** | source state timing 보존 | row Asset에 material |
| Final open position forced liquidation 없음 | **KEEP SEMANTICS / REIMPLEMENT** | final holdings/cash mark 보존 | final holdings 61,095 고정 |
| Running-peak MDD | **KEEP SEMANTICS / REUSE SHARED** | full regression에서 `-19.53%` 확인 후 `stockexercise.metrics.running_peak_mdd` 재사용 | 여러 validated slice에서 이미 shared |
| Days/365 CAGR | **KEEP SEMANTICS / REUSE SHARED** | `stockexercise.metrics.calendar_cagr` 재사용 | 동일 date convention 구현 |
| Buy-and-hold close CAGR | **KEEP SEMANTICS / REIMPLEMENT SUMMARY** | result summary로만 노출; generic benchmark engine은 만들지 않음 | source가 BnH comparison을 생성하나 persist하지 않음 |
| Historical output의 모든 row에 CAGR/MDD scalar broadcast | **DROP** | scalar summary 한 번만 반환 | persistence artifact |
| BTC와 generic OHLC bar class 공유 | **DEFER** | 현재는 ETF-specific bar/adapter | zero-open source guard가 기존 BTC positive-price runtime contract와 충돌 |
| Generic volatility-breakout signal framework | **DEFER** | target logic local 유지 | 반복 conceptual pattern은 있지만 독립 책임을 제거할 정도의 extraction 근거 부족 |
| Generic execution/accounting engine | **DEFER** | 별도 ETF compatibility core | BTC/ETF sizing, price grid, fee/precision, liquidation penalty, state type이 다름 |

이번 Gate D에서도 **KEEP WITH FIX**는 사용하지 않는다. `open == high` penalty는
이상해 보이지만 Gate B/C evidence만으로 verified defect 또는 intended corrected
rule이라고 볼 수 없다.

### Gate E implementation direction — 여섯 번째 target

가장 작은 coherent Gate E slice:

1. `src/stockexercise/etf_volatility_breakout.py`에 ETF-specific bar, config,
   row-state, event/result model 추가;
2. `src/stockexercise/etf_volatility_breakout_csv.py`에 normalized
   `Date/Open/High/Low/Close` adapter 추가;
3. Core를 pandas, Excel, prompt, plotting, filesystem assumption과 분리;
4. strictly increasing unique date 및 integer OHLC를 검증하되 source-compatible
   zero-open guard를 허용하여 BTC core의 strictly-positive price contract를
   강제하지 않음;
5. two-row warm-up, previous-row range, strict trigger, 5-KRW target grid,
   +3-tick entry basis, whole-share sizing, fee/truncation order, next-open
   liquidation, same-row re-entry, `open == high` two-tick penalty, close mark,
   final open position을 보존;
6. Gate C에서 material로 확인된 mixed Decimal/float/int operation order를 보존;
7. shared metric에서는 `calendar_cagr`, `running_peak_mdd`만 재사용;
8. Buy-and-hold CAGR는 ETF result summary로 노출하고 generic benchmark subsystem은
   만들지 않음;
9. target-grid boundary, strict trigger equality, +3-tick entry basis,
   whole-share sizing, normal liquidation, `open == high` penalty,
   exit/re-entry ordering, final open position, zero-open guard,
   invalid/non-monotonic input focused test 추가;
10. required field/parsing/duplicate/non-monotonic date/representative zero-open을
    위한 CSV adapter test 추가;
11. `tests/fixtures/etf_volatility_breakout/expected_states.csv` 전체
    4,181-row regression 추가;
12. Date/Event/Goal/EntryPriceBasis/ExitPriceBasis/TradeQty/Cash/Holdings/Asset/
    RunningPeak/WorstMDDPercent는 frozen path가 row-level integer-valued이므로
    **exact 비교**;
13. event count, penalty-exit count, final cash/holdings/Asset, MDD exact;
    CAGR는 tight floating tolerance;
14. Renewal Asset이 archived historical output 4,181 row와도 전부 일치하는지 검증;
15. complete repository pytest와 Ruff 실행.

Intentional difference는 structure/I/O/validation에만 제한한다. Normalized UTF-8
CSV, typed model, explicit config, structured result, interactive prompt 제거,
plot/persistence side effect 제거, explicit input validation은 허용하되 frozen
financial state path를 바꾸면 안 된다.

### Gate D 결론 — 여섯 번째 target

**KODEX 반도체 ETF full-period `k=0.2`, notebook cell 2의 Gate D를 완료했다.**

Gate E boundary는 shared metric만 재사용하는 별도 ETF compatibility core다.
Generic volatility-breakout execution engine, OHLC model, signal framework는
승인하지 않는다. Corrected `open == high` execution은 deferred다.


### Gate E implementation 상태 — 여섯 번째 target

**KODEX 반도체 ETF full-period `k=0.2` compatibility slice의 Gate E
implementation을 완료했다.**

Implementation commit:

```text
1ee6e1e39dd8abfdc23372556f7bdab8b47482cc
feat: implement ETF volatility breakout compatibility
```

추가:

- `src/stockexercise/etf_volatility_breakout.py`;
- `src/stockexercise/etf_volatility_breakout_csv.py`;
- focused core test;
- CSV adapter test;
- full 4,181-row Gate C regression test.

현재 sandbox validation:

- focused test: `10 passed in 0.10s`;
- Python syntax compile: 통과;
- 100자 line-length scan: 통과;
- committed implementation/test blob SHA가 local validated source와 모두 일치.

Full 4,181-row regression test는 commit되었지만 complete private repository suite와
Ruff는 현재 sandbox에서 실행할 수 없었다. 따라서 Gate F는 pending이다.

Generic volatility-breakout execution/accounting engine은 도입하지 않았다.


### Gate F/G 종료 — 여섯 번째 target

사용자 local current `main` complete validation:

```text
61 passed in 1.07s
All checks passed!
```

따라서 여섯 번째 `etf_volatility_breakout` compatibility slice를 validated
처리하고 Gate G까지 완료한다. Corrected `open == high` liquidation 및
broader generic volatility-breakout OHLC/signal/execution/accounting abstraction은
그대로 deferred다.

## 16. 일곱 번째 선정 target — TradingView strategy-4 accounting/analytics

선정 evidence:

```text
코인전략/트레이딩뷰 모의투자전략 4_170101-.cell
코인전략/트레이딩뷰 모의투자전략 4_170101-.csv
legacy revision 7574aea6b09207b9704261338c3da10071d9cc95
```

### 16.1 선정 boundary

Target은 전체 upstream TradingView strategy가 아니라 accounting/analytics
workbook으로 의도적으로 제한한다. Gate B에서 Date, position, cash, BTC units,
BTC price는 stored value이고 Asset/peak/drawdown/MDD는 workbook formula임을
확인했다. 이 artifact만으로 executable upstream signal/execution source는
확립되지 않는다.

### 16.2 Gate B 결과

검증됨:

- 2,342 consecutive calendar-date row를 가진 OLE/BIFF workbook;
- 2023-02-15까지 2,237 active state/analytics row;
- trailing date-only 105 row;
- LONG 172 / CLOSE 171 / NONE 1,894;
- downstream analytics formula 복원 및 replay;
- workbook/CSV state relation 전체 row 대조.

미해결:

- signal-generation logic;
- exact execution-price source;
- exact sizing rule;
- original TradingView symbol/timeframe/provider contract;
- stale/hard-coded CAGR behavior의 의도 여부.

### 16.3 Gate C 결과

Frozen baseline:

```text
tests/fixtures/tradingview_strategy4_accounting_analytics/
├── state_input.csv
├── expected_analytics.csv
└── metadata.json
```

Fixture SHA-256:

- state input:
  `a8ff17bda77a0a404c0095762c2be8cd7e27ecc3021d216ae2144b7e40001bd6`;
- expected analytics:
  `ba589e950a4eb316c2ea9a6f57a11a2386403048fb0ea8f8ffb4c2071742236c`.

Gate C는 precomputed account state와 downstream analytics만 freeze한다. Legacy
CAGR 값/formula는 reporting evidence로 유지하며 renewal semantics로 승인하지
않는다.

### 16.4 현재 migration 상태

```text
Gate A  target selection 완료
Gate B  완료
Gate C  완료 / baseline captured
Gate D  pending
Gate E  not started
Gate F  not started
Gate G  not started
```

아직 KEEP/FIX/REDESIGN/DROP decision은 없다.

### 16.5 다음 decision

Gate D에서 다음을 분리하여 classification해야 한다.

- Asset calculation;
- running-peak drawdown/MDD calculation;
- stale/hard-coded CAGR reporting formula;
- event/account-state adapter boundary;
- unrecovered upstream signal/execution semantics.

### 16.6 Gate D classification — 일곱 번째 target

선정한 accounting/analytics slice를 다음과 같이 분류한다.

| Component | Classification | Decision |
|---|---|---|
| Asset calculation | **KEEP SEMANTICS / REIMPLEMENT** | Normalized account-state input을 사용해 `Asset = Cash + BTC * BTCPrice`를 보존한다. |
| Running peak / drawdown / running MDD path | **KEEP SEMANTICS / REIMPLEMENT** | Exact row-level formula와 binary64 수준 precision을 보존한다. Existing summary-only shared MDD API를 변경하지 않고 named analytics slice 내부에 둔다. |
| Legacy CAGR reporting | **KEEP WITH FIX** | CAGR reporting 역할은 유지하지만 stale `(F2236/F2)^(1/6.01)-1` formula를 first/last active Asset/date 기반의 existing shared `calendar_cagr`로 교체한다. |
| Account-state input boundary | **REDESIGN** | OLE/BIFF/encoding-specific ingestion을 `Date,Event,Cash,BTC,BTCPrice` narrow normalized CSV adapter로 교체한다. Runtime은 canonical `LONG/CLOSE/NONE`만 받으며 깨진 legacy token과 trailing blank row는 extraction concern으로 둔다. |
| 복원되지 않은 upstream signal/execution logic | **DEFER** | Account-state artifact에서 signal, execution-price, fee, sizing rule을 추정 구현하지 않는다. Upstream compatibility claim을 하지 않는다. |

#### Compatibility 영향

일곱 번째 slice의 compatibility 범위:

- Gate C tolerance 안에서 2,237-row Asset / RunningPeak /
  DrawdownPercent / RunningMDDPercent path는 behavioral compatibility 대상;
- stale legacy CAGR 값은 의도적으로 behavioral compatibility 대상에서 제외;
- interface compatibility는 새 normalized account-state contract에만 한정;
- upstream signal/execution generation은 compatibility 미주장.

Legacy CAGR `0.8417149507`은 fixture metadata/evidence로만 유지한다. Corrected
renewal summary는 다음을 사용해야 한다.

```text
calendar_cagr(
    initial_equity = 999.5,
    final_equity   = 39224.196,
    start_date     = 2017-01-01,
    end_date       = 2023-02-15,
)
= 0.8203877816202603
```

이는 Gate D에서 승인한 intentional reporting correction이다.

#### Shared-abstraction review

Existing `stockexercise.metrics.calendar_cagr`는 여러 completed slice가 이미
days/365 contract를 뒷받침하고, 일곱 번째 target의 correction이 정확히 같은
convention을 요구하므로 reuse를 승인한다.

Existing `stockexercise.metrics.running_peak_mdd`는 row-path implementation으로
확장하거나 사용하지 않는다. 현재 contract는 rounded final MDD 하나를 반환하지만
이번 target은 full unrounded running-peak/drawdown/MDD path가 필요하다.
추가 row-analytics use case 하나만으로 shared API를 넓힐 근거는 부족하다.

Generic account-state, execution, position, analytics framework는 승인하지 않는다.
일곱 번째 target은 다음 boundary를 강화하지만 모든 legacy strategy가 여기에
맞는다고 주장하지 않는다.

```text
upstream strategy/execution state generation
    ↓
normalized stored account state
    ↓
narrow accounting/analytics calculation
```

### 16.7 Gate E implementation 및 acceptance boundary

승인된 Gate E 파일:

```text
src/stockexercise/tradingview_strategy4_analytics.py
src/stockexercise/tradingview_strategy4_analytics_csv.py
tests/test_tradingview_strategy4_analytics.py
tests/test_tradingview_strategy4_analytics_csv.py
tests/test_tradingview_strategy4_analytics_regression.py
```

Notebook, spreadsheet runtime dependency, pandas dependency, network dependency는
필요하지 않다.

Normalized input contract:

```text
Date,Event,Cash,BTC,BTCPrice
```

Boundary rule:

- date는 strictly increasing, unique;
- event는 `LONG`, `CLOSE`, `NONE` 중 하나;
- numeric field는 finite;
- BTC는 non-negative;
- BTCPrice는 positive;
- trailing date-only legacy row는 runtime input에서 제외;
- adapter는 깨진 legacy CSV action token을 받지 않는다.

필수 row calculation:

```text
Asset                 = Cash + BTC * BTCPrice
RunningPeak           = max(previous RunningPeak, Asset)
DrawdownPercent       = 100 * (Asset - RunningPeak) / RunningPeak
RunningMDDPercent     = min(previous RunningMDDPercent, DrawdownPercent)
```

필수 summary:

- corrected `calendar_cagr` = `0.8203877816202603`;
- final active date = `2023-02-15`;
- final Asset = `39224.196`;
- final RunningPeak = `48501.04`;
- final RunningMDDPercent = `-39.312488969`.

Regression acceptance:

- output exactly 2,237 rows;
- date는 fixture와 exact match;
- structured result에서 event/input state를 변경 없이 보존;
- 모든 row의 Asset / RunningPeak / DrawdownPercent / RunningMDDPercent를
  `pytest.approx(rel=0, abs=1e-9)`로 비교;
- `1e-9` tolerance는 implementation 전에 고정하며 Gate C의 최대 source-replay
  residual이 `5e-10` 미만이라는 evidence로 정당화;
- canonical CAGR는 `abs=1e-12`로 비교;
- Gate E 통과를 위해 Gate C fixture 또는 tolerance를 완화하는 것은 허용하지 않음.

Gate D 완료. 다음 active gate는 Gate E다.

### 16.8 Gate E implementation 상태

Named seventh-target boundary로 Gate E를 구현했다.

Production file:

```text
src/stockexercise/tradingview_strategy4_analytics.py
src/stockexercise/tradingview_strategy4_analytics_csv.py
```

Test:

```text
tests/test_tradingview_strategy4_analytics.py
tests/test_tradingview_strategy4_analytics_csv.py
tests/test_tradingview_strategy4_analytics_regression.py
```

구현 behavior:

- normalized `Date,Event,Cash,BTC,BTCPrice` adapter;
- strict date/event/numeric boundary validation;
- row Asset / RunningPeak / DrawdownPercent / RunningMDDPercent;
- structured row result에서 input account state 보존;
- corrected summary에 shared `calendar_cagr` 사용;
- upstream signal/execution reconstruction 없음;
- generic analytics/account-state abstraction 없음.

Gate E에서 가능한 validation:

- focused test: `8 passed in 0.06s`;
- independent 2,237-row fixture replay: mismatch 0;
- row residual은 fixed `abs=1e-9` contract 안;
- corrected CAGR `0.8203877816202603` exact match;
- Python syntax check 통과;
- new-file line-length scan 통과;
- 현재 sandbox에서 Ruff unavailable.

Gate E는 **implemented** 상태다. Complete repository pytest와 Ruff가 full
checkout에서 실행될 때까지 Gate F는 pending이다.

### 16.9 Gate F/G closure

Gate E implementation에 대한 complete user-local validation:

```text
70 passed in 1.04s
All checks passed!
```

Closure 결과:

- Gate F complete-repository pytest: PASS;
- Ruff: PASS;
- passing suite에 2,237-row full analytics regression 포함;
- Gate C fixture 변경 없음;
- regression tolerance 완화 없음;
- Gate E 이후 production semantic correction 필요 없음;
- canonical EN/KO documentation과 handoff synchronize 완료.

따라서 일곱 번째 slice는 Gate G까지 완료다.

최종 compatibility classification은 변경하지 않는다.

- **KEEP SEMANTICS / REIMPLEMENT** — Asset;
- **KEEP SEMANTICS / REIMPLEMENT** — row RunningPeak/Drawdown/MDD;
- **KEEP WITH FIX** — stale legacy CAGR를 shared `calendar_cagr`로 교체;
- **REDESIGN** — normalized account-state CSV input boundary;
- **DEFER** — upstream signal/execution/fee/sizing reconstruction.

Generic account-state analytics, execution, position, TradingView framework는
도입하지 않았다.

## 17. 여덟 번째 선정 target — Upbit fixed-return risk-management experiment

선정 evidence:

```text
legacy source: 코인전략/트레이딩뷰 업비트 비트코인 전략.ipynb
legacy revision: 7574aea6b09207b9704261338c3da10071d9cc95
notebook blob: f4512a46d810cf476b3e4f6f84a95cbecbb17926
selected cells: 6, 7, 9, 13, 14, 15
Gate C fixture: tests/fixtures/upbit_risk_management/
```

### 17.1 Gate D decision rule

여덟 번째 slice는 좁은 **fixed-return transformation compatibility slice**로
정의한다. Upbit execution model, TradingView strategy, 또는 historical
trade record 전체를 복원했다고 주장하지 않는다.

Gate D에는 다음 원칙을 적용한다.

1. Gate C fixture와 stored notebook output으로 직접 재현된 deterministic
   behavior를 보존한다.
2. Notebook 내부 embedded data와 interactive-state coupling은 explicit하고
   testable한 input/result boundary로 교체한다.
3. Legacy 이름 `Kriskmanagement`만으로 경제적 의도를 추론하지 않는다.
4. 비대칭 reallocation이 특이해 보인다는 이유만으로 intended alternative의
   evidence 없이 defect로 분류하지 않는다.
5. 이 하나의 transformation을 project-wide portfolio 또는 risk-management
   abstraction으로 승격하지 않는다.
6. 다른 state path를 참조한다고 확인된 stale notebook output은 이
   compatibility slice에서 조용히 수정하지 않고 제외한다.

### 17.2 Gate D classification — 여덟 번째 target

| Legacy component / behavior | Classification | Renewal treatment | Compatibility / evidence |
|---|---|---|---|
| Cell-6 embedded 65-return list를 implicit runtime input으로 사용하는 구조 | **REDESIGN** | Notebook literal을 explicit ordered return-input boundary로 교체한다. Frozen `Index,ReturnPercent` fixture를 compatibility input으로 사용하며 runtime에서 date, symbol, fill, market metadata를 만들어내지 않는다. | Exact 65 values/order는 freeze되어 있지만 historical provenance는 미확인이다. |
| Percentage-to-gross normalization `g = 1 + r / 100` | **KEEP SEMANTICS / REIMPLEMENT** | Explicit pure normalization step으로 구현한다. | 모든 frozen state의 직접 dependency이며 deterministic하게 완전 재현되었다. |
| Initial state `Cash=0.5, Invested=0.5, TotalAccount=1.0` | **KEEP SEMANTICS / REIMPLEMENT** | Named compatibility core에서 initial state를 명시한다. | Frozen 66 state 전체에 material하다. |
| `Kriskmanagement` branch condition `GrossReturn >= 1` vs `< 1` | **KEEP SEMANTICS / REIMPLEMENT** | Non-negative/negative-return branch split을 exact하게 보존한다. | Gate C는 non-negative 38회, negative 27회를 freeze한다. |
| `Kriskmanagement` cash/invested state transition equation | **KEEP SEMANTICS / REIMPLEMENT** | Narrow compatibility function에서 branch별 arithmetic와 operation order를 exact하게 보존한다. | Stored cell-14 output의 TotalAccount 66개가 전부 exact match하며 intended corrected rule은 입증되지 않았다. |
| Total-account identity `TotalAccount_next = Cash + GrossReturn * Invested` | **KEEP SEMANTICS / REIMPLEMENT** | Row-state calculation의 invariant로 노출/검증한다. | Frozen path에서 검증되었고 유용한 invariant다. |
| Cell-13 managed-return calculation `B_t / B_(t-1)` | **KEEP SEMANTICS / REIMPLEMENT** | 인접 total-account pair마다 managed gross return 하나를 계산한다. | Stored managed gross return 65개가 source replay와 전부 exact match한다. |
| Cell-7 `avg/var` helper와 cell-15 population standard deviation 역할 | **KEEP SEMANTICS / REIMPLEMENT** | Population-standard-deviation semantics를 explicit deterministic code로 보존하되 legacy helper 자체를 project-wide shared utility로 만들지 않는다. | Stored `0.14927252104811034`를 binary64 replay가 exact 재현하며 current Python/NumPy check 차이는 `2.7755575615628914e-17`뿐이다. |
| Cell-14 total-account vector print/display | Runtime behavior로 **DROP** | Frozen 값은 regression evidence로 유지하되 notebook display side effect를 재현하지 않고 structured state를 반환한다. | Display는 transformation semantics가 아니라 persistence/presentation behavior다. |
| Cell-24 `MDD(B)` stale-variable output | 이 slice에서 **DROP** | 이 output을 migration하거나 조용히 reinterpret하지 않는다. 선택한 cell-13 managed path가 아니라 이전 cell-5 `B` path를 참조한다. | Dependency tracing과 execution count로 selected coherent baseline 밖임이 확인되었다. |
| Selected managed path에 대해 새로 계산하는 corrected MDD | **DEFER** | 이후 requirement가 analytics responsibility와 baseline을 명시할 때만 추가한다. | Selected source path에는 이 state path에 대한 dependency-coherent stored MDD가 없다. |
| Embedded 65 return의 historical provenance | **DEFER** | Source/blob/fixture provenance만 보존하고 verified historical Upbit/TradingView trade라고 표시하지 않는다. | Selected path에 date, symbol, order, fee, OHLCV, external provenance가 없다. |
| Alternate 64-return experiment, random simulation, plot | **DEFER** | 여덟 번째 slice 밖에 두고 이후 별도 migration target으로 선정될 때만 검사한다. | 현재 baseline에 필요하지 않은 독립 exploratory path다. |
| Generic portfolio/risk-management abstraction | **DEFER** | 구현을 target-specific으로 유지한다. | 하나의 deterministic transformation만으로 project-wide abstraction을 정당화할 수 없다. |

이번 Gate D에서는 **KEEP WITH FIX**를 사용하지 않는다. 비대칭 reallocation
policy는 특이하지만 Gate B/C evidence는 reproducible behavior만 입증할 뿐
verified defect를 입증하지 않는다. Scope 안에서 명확히 잘못 연결된 결과는
stale cell-24 `MDD(B)`뿐이며, 이는 다른 state path의 값이므로 "수정"해서
legacy-compatible 결과처럼 제시하지 않고 이 slice에서 제거한다.

### 17.3 Compatibility boundary

여덟 번째 slice에서 compatibility는 다음을 의미한다.

- exact ordered 65 `ReturnPercent` input을 invented historical metadata 없이
  소비한다;
- 동일한 38/27 branch split을 만든다;
- `Cash`, `Invested`, `TotalAccount` 66개 state가 Gate C state fixture를
  재현한다;
- managed gross return 65개가 Gate C fixture를 재현한다;
- final state는
  `Cash=5.772139005015864`,
  `Invested=22.378562058401503`,
  `TotalAccount=28.150701063417365`를 유지한다;
- population standard deviation은 cell-15의 population-statistic semantics를
  보존하고 cross-environment last-bit variation은 behavioral deviation이 아니라
  numerical tolerance로 처리한다.

Compatibility 대상이 아닌 것:

- historical-trade provenance claim;
- Upbit/TradingView execution, fee, fill, order, market-data semantics;
- alternate cell-5 64-return path;
- stale cell-24 `MDD(B)`;
- random simulation 및 plotting behavior;
- generic risk-management/portfolio framework.

### 17.4 Shared-abstraction review

새 shared abstraction은 승인하지 않는다.

Project에는 calendar CAGR와 running-peak MDD에 대해 이미 evidence-backed shared
metric이 있지만 selected eighth-target state transition을 재현하는 데 둘 다
필요하지 않다. Legacy cell-7 statistic은 local population-standard-deviation
summary이며 이것만으로 project-wide statistics layer를 만들 근거는 없다.

따라서 Gate E에서는 existing execution/portfolio/analytics engine을 확장하지
않고 named narrow compatibility module을 사용해야 한다.

### 17.5 Gate E implementation 및 acceptance direction

가장 작은 coherent Gate E slice는 다음을 수행해야 한다.

1. explicit ordered return-input model과 pure `Kriskmanagement`
   compatibility calculation을 구현한다;
2. notebook, pandas, network, plotting, interactive-state dependency를
   calculation core 밖에 둔다;
3. exact initial state, branch condition, branch equation, total-account identity,
   adjacent managed-return calculation을 보존한다;
4. notebook print/display 대신 structured row state를 노출한다;
5. population-standard-deviation semantics를 local하게 보존한다;
6. non-finite return과 ambiguous/reordered CSV input을 silently coerce하지 않고
   reject한다;
7. 두 branch equation, `GrossReturn == 1`, total identity, input validation,
   summary-statistic semantics focused test를 추가한다;
8. 65 input / 66 state / 65 managed return 전체 regression을 추가한다;
9. branch count와 final state를 exact하게 검증한다;
10. Gate C fixture를 약화하지 않고 binary64-scale tolerance로 frozen
    state/managed-return을 비교하며 population standard deviation은 관찰된
    `2.78e-17` environment residual보다 넓지만 material drift를 잡을 수 있는
    fixed `abs=1e-15` tolerance를 사용한다;
11. Gate F 종료 전 complete repository pytest suite와 Ruff를 실행한다.

허용하는 intentional difference는 explicit input/output structure, validation,
notebook side effect 제거, stale/unrelated cell 제외로 제한한다.
Financial/state-transition semantic difference는 승인하지 않는다.

### 17.6 Gate D 결론 — 여덟 번째 target

**Fixed 65-return `Kriskmanagement` transformation의 Gate D를 완료했다.**

승인한 Gate E boundary:

- embedded notebook input을 explicit ordered return boundary로 **REDESIGN**;
- normalization, initial state, `Kriskmanagement` state transition,
  managed return, population-standard-deviation semantics를
  **KEEP SEMANTICS / REIMPLEMENT**;
- notebook display side effect와 stale cell-24 `MDD(B)`를 이 slice에서
  **DROP**;
- return provenance, corrected managed-path MDD, unrelated exploratory cell,
  generic risk-management abstraction을 **DEFER**.

다음 active gate는 Gate E다.

### 17.7 Gate E implementation status

Fixed 65-return compatibility boundary에 대한 Gate E를 **implemented** 상태로
완료했다.

추가 production module:

- `src/stockexercise/upbit_risk_management.py`;
- `src/stockexercise/upbit_risk_management_csv.py`.

추가 test:

- `tests/test_upbit_risk_management.py`;
- `tests/test_upbit_risk_management_csv.py`;
- `tests/test_upbit_risk_management_regression.py`.

구현 behavior는 Gate D decision과 일치한다.

- explicit ordered `Index,ReturnPercent` input boundary;
- exact initial state와 `GrossReturn >= 1` / `< 1` branch semantics;
- exact cash/invested state-transition arithmetic;
- structured 66-row state result;
- adjacent managed gross return 65개;
- local population-standard-deviation summary;
- stale cell-24 MDD 없음, notebook display side effect 없음, generic
  portfolio/risk-management abstraction 없음.

Committed fixture independent replay에서 66 state와 65 managed return 모두
mismatch 0, branch count 38 / 27, frozen final state exact match를 확인했다.
Complete repository pytest와 Ruff는 Gate F 작업으로 남긴다.

Gate E status: **implemented**. Gate F status: **pending**.

### 17.8 Gate F/G closure

사용자 local complete-checkout validation:

```text
79 passed in 1.14s
All checks passed!
```

Closure 결과:

- Gate F complete-repository pytest: PASS;
- Ruff: PASS;
- full 65-input / 66-state / 65-managed-return regression이 passing suite에 포함;
- Gate C fixture 또는 tolerance 변경 없음;
- Gate E 이후 state-transition semantic 변경 필요 없음;
- canonical EN/KO documentation과 handoff synchronize 완료.

따라서 여덟 번째 fixed-return risk-management compatibility slice를 Gate G까지
완료한다.

최종 classification은 변경하지 않는다.

- **REDESIGN** — embedded notebook return input -> explicit ordered CSV boundary;
- **KEEP SEMANTICS / REIMPLEMENT** — normalization, initial state,
  `Kriskmanagement` transition, managed return, population-standard-deviation
  semantics;
- **DROP** — notebook display side effect와 stale cell-24 `MDD(B)`;
- **DEFER** — historical return provenance, corrected managed-path MDD, unrelated
  exploratory cell, generic portfolio/risk-management abstraction.

## 18. 아홉 번째 선정 target — 국내주식 fundamental factor calculation

### 18.1 Gate B 결과

Selected boundary는 live web acquisition 전체가 아니라 normalized historical financial/market
input에서 factor를 계산하는 deterministic slice다.

Primary evidence:

- legacy revision `7574aea6b09207b9704261338c3da10071d9cc95`;
- `실험용/Values.py`;
- `실험용/stock program_ver_naver007KOSPI.ipynb`;
- historical workbook `kospi20220823.xlsx`.

Gate B에서 확인한 주요 discrepancy:

- standalone `Values.py::EPSGrowthYOY`에는 `return A`가 없지만 selected notebook에는 있다;
- legacy PBR/ROE label은 source formula에서 total-assets positional field를 denominator로 사용한다;
- share-count display/EPS indices와 labeled share-count-change indices가 서로 다르다.

이들은 Gate B observed behavior이며 아직 수정하지 않는다.

### 18.2 Gate C frozen baseline

Gate C fixture:

- `tests/fixtures/domestic_fundamental_factors/input_fundamentals.csv`;
- `tests/fixtures/domestic_fundamental_factors/expected_factors.csv`;
- `tests/fixtures/domestic_fundamental_factors/metadata.json`.

Historical source family provenance는 verified, exact generating notebook version은 unresolved다.

Five representative rows에서 12개 primary-path calculation을 freeze했다.

```text
PER / PBR / PCR / PSR
legacy ROE / GP/A
sales QoQ / YoY
net-income QoQ / YoY
trailing OCF
trailing net income
```

Fixture SHA-256:

- input: `2899935bc726c71aa1064c129baeb1d0e7cdb6c0f97b6bdc38490d1dd0703fad`;
- expected: `d443f163fcad72931b6abee0b28bdaf40fb752cfe745c7beccad874c01532a45`.

Five-row replay maximum residual:

- absolute: `2.2737367544323206e-13`;
- scale-adjusted relative: `4.4368519110436454e-16`.

Frozen replay policy: `rel_tol=1e-12`, `abs_tol=1e-12`.

EPS growth, share-count changes, annual fallback, live data acquisition, point-in-time filing
availability는 Gate C에서 제외한다.

### 18.3 현재 migration 상태

- Gate A: complete for ninth-target selection;
- Gate B: complete;
- Gate C: complete;
- Gate D: complete;
- Gate E: implemented;
- Gate F: validated;
- Gate G: complete;
- Integration: PR #4를 통해 `main`에 merge됨 (merge commit `ef89365cf0d9d44d6a7f7446a69685889b54b268`).

Gate D는 특히 legacy PBR/ROE label-formula mismatch를 compatibility로 보존할지,
corrected semantics를 별도 이름으로 설계할지, 또는 둘을 분리할지를 명시적으로 결정해야 한다.

### 18.4 Gate D classification — 아홉 번째 target

Gate D classification:

- **KEEP SEMANTICS / REIMPLEMENT**
  - sales QoQ / YoY;
  - net-income QoQ / YoY;
  - trailing operating cash flow;
  - trailing net income;
  - PER / PCR / PSR / GP/A;
  - legacy `PBR`의 `MarketCap / TotalAssets` numerical formula;
  - legacy `ROE`의 `100 * TrailingNetIncome / TotalAssets` numerical formula.
- **REDESIGN**
  - positional `fin_elementN*` + global `stock_tvalue` input을 named, unit-explicit target-specific record로 변경;
  - mixed float/`"NA"` output boundary를 finite numeric supported domain + explicit validation으로 변경;
  - legacy `PBR` output name -> `LegacyMarketCapToAssetsRatio`;
  - legacy `ROE` output name -> `LegacyTrailingNetIncomeToAssetsPercent`.
- **DEFER**
  - conventional PBR/ROE;
  - EPS growth;
  - share-count changes;
  - annual fallback;
  - standalone `Values.py::EPSGrowthYOY` missing-return fix;
  - live web acquisition;
  - point-in-time filing policy;
  - exact notebook-version provenance;
  - generic/shared factor abstraction.
- **DROP**
  - none at project-wide scope.

Gate C fixture는 변경하지 않는다. `LegacyPBR` / `LegacyROEPercent` historical column은 regression
oracle로 유지하고 renewal result의 explicit compatibility fields와 mapping한다.

Gate E acceptance:

- target-specific pure calculator;
- 5 fixture rows x 12 outputs regression;
- `rel_tol=1e-12`, `abs_tol=1e-12`;
- explicit input/result types and units;
- no Selenium/network/global state;
- non-finite/required-zero-denominator explicit reject;
- focused formula tests;
- no shared factor framework.

**Gate D complete. Gate E next.**

### 18.5 Gate E implementation status

Gate E를 **implemented** 상태로 완료했다.

Added production:

- `src/stockexercise/domestic_fundamental_factors.py`.

Added tests:

- `tests/test_domestic_fundamental_factors.py`;
- `tests/test_domestic_fundamental_factors_regression.py`.

Implementation은 Gate D classification과 일치한다.

- named/unit-explicit input;
- pure calculation core;
- 12 frozen numerical semantics;
- legacy PBR -> `legacy_market_cap_to_assets_ratio`;
- legacy ROE -> `legacy_trailing_net_income_to_assets_percent`;
- conventional `pbr` / `roe` public fields 없음;
- finite numeric input validation;
- required zero-denominator explicit reject;
- no network/Selenium/global state/shared factor framework.

Gate C fixture와 tolerance는 변경하지 않았다.

Isolated targeted pytest:

```text
11 passed in 0.06s
```

Python compile check는 PASS. Current execution environment에는 Ruff가 없어 lint는 아직 미실행이다.
Complete repository pytest/Ruff는 Gate F pending.

Gate E status: **implemented**. Gate F status: **pending**.

### 18.6 Gate F/G closure

사용자 complete local checkout validation:

```text
90 passed in 0.98s
All checks passed!
```

Closure 결과:

- Gate F complete-repository pytest: PASS;
- Ruff: PASS;
- five-row / twelve-output Gate C regression이 passing suite에 포함;
- fixture/tolerance 변경 없음;
- Gate D classification과 Gate E implementation 사이 semantic drift 없음;
- canonical documentation/worklog sync 완료.

따라서 아홉 번째 domestic-equity fundamental factor calculation slice를 Gate G까지 완료한다.

최종 classification은 section 18.4와 동일하다.

Gate A-G status: **complete**.

## 19. 열 번째 선정 target — KOSPI/KOSDAQ Small composite market-timing signal

### 19.1 Gate B 결과

Selected boundary:

```text
same-date KOSPI Small + KOSDAQ Small closes
    -> combined close
    -> current-inclusive MA3 / MA5 / MA10
    -> legacy BUY / SELL labels
```

Primary legacy evidence:

- `실험용/마켓타이머ver2.ipynb` blob `44880f0b168f117833f91811144231cdba8230ba`;
- `실험용/마켓타이머.ipynb` blob `1c866c4470c2bf20b9363252f2677fa350dd57a3`.

두 notebook은 live acquisition provider/parsing은 다르지만 downstream signal formula는 동일하다.

### 19.2 Gate C frozen baseline

Committed fixture:

- `tests/fixtures/small_cap_market_timing/aligned_closes.csv`;
- `tests/fixtures/small_cap_market_timing/expected_signals.csv`;
- `tests/fixtures/small_cap_market_timing/metadata.json`.

Source identity:

```text
KOSPI Small source
blob   6da3c27db2a871725691c1ae7eafa5f485379787
sha256 a23178d39e2dd8993e49a7b2d657ace75d13fde248ca4b503c6cf048fb1b0153

KOSDAQ Small source
blob   7c78ac287b8cc8dec6719483d5397dd47a3cab53
sha256 246e9c57c055c628528465a904c0cc6a835dfdb133b202c8ae67bce92310b8bb
```

Frozen normalized input:

```text
aligned_closes.csv
rows   2107
range  2014-03-10 .. 2022-09-30
sha256 dc86dbf81f2bd2bc87aa4728979e8a5cab772a8981749a1fe033c772dca144b0
```

Frozen expected oracle:

```text
expected_signals.csv
rows   2098
range  2014-03-21 .. 2022-09-30
sha256 0f67ea6c226c4982003898712e0eb3a76bb8634cdbb8ee6419d21494b0e02030

BUY          1500
DON'T BUY     598
SELL          598
DON'T SELL   1500
```

Parsing contract는 strict seven-field quoted CSV, date-space removal, close comma removal/binary64 parse,
strict newest-first source order, duplicate rejection, same-date alignment, oldest-first normalized fixture를
고정한다.

Signal contract는 current observation을 MA3/5/10에 포함하고 legacy current-first floating-point
summation order를 보존한다.

Excluded: live browser acquisition, provider DOM parsing, datetime output, missing/non-finite semantics,
trade execution timing, downstream portfolio logic, one-state API redesign.

### 19.3 현재 migration 상태

- Gate A: complete;
- Gate B: complete;
- Gate C: complete;
- Gate D: complete;
- Gate E: implemented;
- Gate F: validated;
- Gate G: complete;
- Integration: PR #5를 통해 `main`에 merge됨 (merge commit `66a5cad26acd00953c0c31083dd1ec5351ead847`).

Gate D는 특히 two complementary legacy labels를 그대로 보존할지 하나의 regime state로 redesign할지,
그리고 parsing/alignment를 production boundary에 어디까지 포함할지 결정해야 한다.

### 19.4 Gate D classification — 열 번째 target

- **KEEP SEMANTICS / REIMPLEMENT**
  - same-date combined close;
  - current-inclusive MA3/MA5/MA10;
  - current-first binary64 addition order;
  - nine-observation warm-up;
  - BUY `>= any MA`;
  - SELL `< all MAs`;
  - equality -> BUY side.
- **REDESIGN**
  - positional arrays -> chronological `SmallCapMarketTimingObservation` records;
  - duplicate two-label output -> one compatibility state:
    `BUY_CONDITION` or `SELL_CONDITION`;
  - non-finite/missing implicit behavior -> explicit validation;
  - minimum ten observations, strict increasing unique dates, finite closes as supported production domain.
- **DEFER**
  - raw legacy CSV parser as production adapter;
  - independent-series join/alignment adapter;
  - live SamsungPOP/Investing.com acquisition;
  - Selenium/provider DOM parsing;
  - timezone/session-close/freshness semantics;
  - source-download provenance recovery;
  - order execution timing;
  - downstream selection/portfolio logic;
  - generic market-regime/time-series abstraction.
- **DROP**
  - `datetime.now()` diagnostic output;
  - ad-hoc stdout/debug signal formatting.

Gate E core begins from normalized `aligned_closes.csv`; raw parsing contract remains Gate C provenance
evidence.

Gate E acceptance requires 2,107 inputs -> 2,098 outputs, exact date/numeric oracle regression,
1,500/598 state counts, focused boundary tests, no network/browser/global state, and unchanged fixtures.

**Gate D complete. Gate E next.**

### 19.5 Gate E implementation status

Gate E는 **implemented** 상태다.

Added production:

- `src/stockexercise/small_cap_market_timing.py`.

Added tests:

- `tests/test_small_cap_market_timing.py`;
- `tests/test_small_cap_market_timing_regression.py`.

Implementation matches Gate D:

- chronological named observations;
- pure current-inclusive MA3/5/10 signal core;
- primary legacy current-first accumulation order;
- one `BUY_CONDITION` / `SELL_CONDITION` compatibility state;
- explicit minimum-length/date-order/finite-close validation;
- no raw provider parser, browser/network, wall-clock state, execution behavior, or shared framework.

Gate C fixtures remain unchanged.

Validation:

```text
focused pytest       8 passed in 0.09s
Python compile       PASS
full oracle rows     2098
exact mismatches     0
BUY_CONDITION        1500
SELL_CONDITION        598
```

Complete-repository pytest and Ruff remain Gate F work.

**Gate E implemented. Gate F next.**

### 19.6 Gate F/G closure

사용자 complete local checkout validation:

```text
99 passed in 1.01s
All checks passed!
```

Closure 결과:

- complete-repository pytest PASS;
- Ruff PASS;
- focused tests + 2,098-row full Gate C regression passing suite 포함;
- frozen fixtures unchanged;
- Gate D classification과 Gate E implementation 사이 semantic drift 없음;
- deferred/drop 범위 유지;
- canonical documentation/worklog sync 완료.

따라서 열 번째 KOSPI/KOSDAQ Small composite market-timing slice를 Gate G까지 완료한다.

Gate A-G status: **complete**.  
Integration status: **PR #5를 통해 `main`에 merge됨; merge commit `66a5cad26acd00953c0c31083dd1ec5351ead847`**.



## 20. 열한 번째 selected target — dynamic quant/USD inverse-volatility allocation

### 20.1 Gate B 결과

Selected target은 `실험용/달러+퀀트 백테스트_코드만.ipynb` code cell 8이며 notebook blob은
`f827e2fdca8529faef499d22dad306a84e586b92`, legacy revision은
`7574aea6b09207b9704261338c3da10071d9cc95`이다.

Source는 이 path를 `리스크패리티`라고 부르지만 observed semantics는 previous-month population
standard deviation을 사용한 deterministic two-sleeve inverse-volatility allocation이다.

```text
a_quant = std_fx / (std_quant + std_fx)
b_fx    = 1 - a_quant
```

Cell은 fifth target과 동일한 archived FX/quant-account input을 사용한다. Gate B에서 volatility
window, dynamic weight, USD trade, quant-sleeve rescaling, FX marking, fee/truncation, residual-KRW,
MDD, reporting flow를 end-to-end 추적했다. Existing fifth-slice normalized input으로 full
source-derived replay가 가능하지만 eleventh-target Gate C fixture는 아직 freeze하지 않았다.

Cell 5의 hard-coded `RiskParity` point는 source-form CAGR `0.18196112182709445`와 exact
일치하지만 Gate B replay와 daily standard deviation이 조금 다르므로 baseline evidence로 승격하지 않는다.

### 20.2 현재 migration 상태

- Gate A: complete for eleventh-target selection;
- Gate B: complete;
- Gate C: complete;
- Gate D: complete;
- Gate E: validated;
- Gate F: complete;
- Gate G: **complete**;
- Integration: PR #6을 통해 `main`에 merge 완료; merge commit `0a2b0b1a78f85c64425e33c2654b5aba12aec1a1`.

Gate C는 `tests/fixtures/usd_quant_inverse_volatility/`에 3,897-row source-derived state/weight oracle을 freeze하고, fifth-slice normalized input은 stable Git blob/SHA-256 identity로 그대로 재사용한다. 별도 cell-5 hard-coded `RiskParity` CAGR는 baseline과 exact 일치하지만 daily standard deviation은 작은 unresolved secondary-summary discrepancy로 남기고 compatibility oracle에서 명시적으로 제외한다.

Gate D classification은 아래 section 20.4-20.6에 기록한다. Frozen inverse-volatility weighting과 legacy accounting path는 named compatibility slice에서 보존하고, brittle mechanics와 misleading naming은 redesign하며, unsupported/reporting-only behavior는 drop하고 corrected accounting 및 broad shared abstraction은 deferred로 유지한다.


### 20.3 Gate C baseline identity

```text
reused FX input
blob    69a6850eb89723eceac20e3656b1a2a26a4be87d
sha256  eb369d27d8024be771ebf1a4835bbb96bfddaa5ea4bb956fe5a6ab0e76c694e4

reused quant input
blob    89784b81f71556fa75976b5b75c0326b300d5903
sha256  9ea858ddd9cbc22cc9655244522b2b6dd398a26935d8b8c70d6a86b81b406da5

expected_states.csv
rows    3897
blob    f053a610d6b8085897023827906dc33f4a4d966c
sha256  553dd3bdb18a7ee18d651cf76f207186748b1722ac2b7a4dd3eb00981928a42f

metadata.json
blob    7c7b0889e9fac3cf8819a15bce9339e38a2af6d4
```

Frozen terminal summary: final Asset `696,941,464` KRW, MDD `-6.04%`, source-form CAGR `0.18196112182709445`, daily population std `0.004545056085639903`.

### 20.4 Gate D classification — 열한 번째 target

열한 번째 target은 named **legacy-compatibility inverse-volatility allocation slice**로 migration한다. Gate D는 observed allocation policy와 notebook의 더 넓은 `리스크패리티` label을 분리하며 covariance-aware/general risk-parity model을 추론하지 않는다.

| Legacy behavior / component | Decision | Renewal treatment | Compatibility / evidence |
|---|---|---|---|
| Machine-specific path, pandas notebook loading, CP949/thousands source parsing | **REDESIGN** | 이미 lock된 normalized FX/quant input contract를 재사용하고 core는 typed normalized row를 받음 | Structural only; Gate C는 exact fifth-slice normalized input 재사용 |
| Notebook label/comment `리스크패리티` | **REDESIGN** | Public/domain name은 **two-sleeve inverse-volatility quant/USD allocation**; generic `risk_parity` API를 만들지 않음 | Selected cell은 standalone volatility만 사용; covariance/risk-contribution solver 없음 |
| Initial KRW 50,000,000, initial 50:50 state, 2007-01-02 / 2007-01-03 initialization | **KEEP SEMANTICS / REIMPLEMENT** | Explicit compatibility config와 initialization validation | Frozen first states가 fifth-target boundary와 동일 |
| Quant date-driven loop, exact-date FX lookup, FX-only date 무시 | **KEEP SEMANTICS / REUSE CONTRACT** | Fifth-target alignment contract 재사용; interpolation/forward-fill 없음 | Same exact archived inputs/dates |
| Previous-calendar-month adjacent-return window sampled on quant dates | **KEEP SEMANTICS / REIMPLEMENT** | Adjacent quant observation 기반 date-aware previous-month window; FX close return도 같은 quant dates에서 sample | Gate C가 189개 window/count를 freeze |
| Previous-month window 내부 reverse/current-first source accumulation order | **KEEP SEMANTICS / REIMPLEMENT** | Mean/variance 계산의 binary64 accumulation order 보존 | Frozen volatility/weight 값에 영향 |
| Population standard deviation, denominator `N` | **KEEP SEMANTICS / REIMPLEMENT** | Quant/FX sleeve return volatility에 exact 보존 | Frozen `QuantStd` / `FXStd` fields |
| Empty/invalid window 또는 `std_quant + std_fx == 0` implicit failure | **REDESIGN** | Explicit validation으로 fail loudly; 한 sleeve만 zero-vol이고 합이 양수인 경우는 허용 | Gate C에는 zero-length/zero-denominator가 없어 baseline 불변 |
| Dynamic weight `a = std_fx / (std_quant + std_fx)`, `b = 1-a` | **KEEP SEMANTICS / REIMPLEMENT** | Named inverse-volatility allocation policy로 보존 | 189 frozen weights; quant-weight range `0.168748...` ~ `0.733836...` |
| Literal `DateList`/string slicing/month-list mechanics | **REDESIGN** | Parsed date와 explicit previous-month/window helper 사용 | Exact membership/order 및 first-quant-row month transition semantics 보존 |
| 새 달의 첫 available quant row에서 rebalance | **KEEP SEMANTICS / REIMPLEMENT** | Fifth compatibility slice와 같은 date-aware month-transition rule | 189 frozen rebalances |
| Weight 계산 후 pre-rebalance `SMA/DMA`로 USD trade를 결정하고 current quant return + new weight로 quant sleeve rescale | **KEEP SEMANTICS / REIMPLEMENT** | Exact ordering 보존 | 3,897-row oracle에 material |
| Archived `TotalAsset` 기반 exogenous quant sleeve, month-start/intra-month rescaling, integer truncation | **KEEP SEMANTICS / REIMPLEMENT** | Operation order와 Python `int` 보존 | State path에 material |
| Initial FX buy, integer USD, fee `0.00175`, USD buy/sell formula, sell `ceil`, current-close FX mark | **KEEP SEMANTICS / REIMPLEMENT** | Selected-cell arithmetic 보존 | 103 buy / 86 sell frozen branches |
| Negative residual KRW | **KEEP SEMANTICS / REIMPLEMENT** for compatibility | Diagnostic count/minimum을 노출하고 clamp/borrow-correct하지 않음 | 3,835 frozen negative-residual rows; corrected intent evidence 없음 |
| Corrected/non-negative FX cash-transfer accounting | **DEFER** | 별도 intentionally incompatible path + 별도 baseline | Financial result 변경 |
| Python binary64 + source `int` / `ceil` operation order | **KEEP SEMANTICS / REIMPLEMENT** | Compatibility path에서 Decimal/exact-rational로 변경하지 않음 | Weight/state fixture가 binary64-derived |
| Running-peak MDD | **KEEP SEMANTICS / REUSE SHARED FINAL METRIC** | Full regression이 `-6.04%`를 재현한 뒤 `stockexercise.metrics.running_peak_mdd`를 final MDD에 재사용; row-level peak/worst는 localization용 유지 | Multiple slices에서 동일 convention 검증됨 |
| Hard-coded `15.76` CAGR exponent | **KEEP SEMANTICS / REIMPLEMENT** only as explicit `legacy_cagr` reporting | Canonical calendar CAGR라고 부르지 않음 | Gate C source-form CAGR `0.18196112182709445` freeze |
| Canonical calendar CAGR | **DEFER** | 필요 시 separate corrected/reporting result | Compatibility slice의 legacy report를 silently replace하면 안 됨 |
| Cell-8 daily-return population std | **KEEP SEMANTICS / REIMPLEMENT** as explicit legacy/source-derived reporting | Produced Asset path에서 population denominator로 계산; broader metric convention 승인 전에는 target-local | Gate C baseline `0.004545056085639903` |
| Cell-5 hard-coded `RiskParity` daily std `0.004544486213524228` | **DROP FROM EXECUTABLE CONTRACT / RETAIN AS EVIDENCE** | Metadata/docs의 unresolved secondary historical evidence로만 유지 | Stored cell-8 output/recoverable environment 없음; CAGR만 일치 |
| `random`, NumPy/Matplotlib import, dead `TDC`, `MonthlyEarningRateList`, unused annual mean/std list, print/plot side effects | **DROP** | Runtime equivalent 없음 | Frozen state/weight path에 영향 없음 |
| Generic project-wide portfolio/execution/rebalancing engine | **DEFER** | 도입하지 않음 | Strategy 간 evidence가 heterogeneous |
| Fifth slice와 shared quant/USD accounting kernel | **DEFER EXTRACTION; REVIEW AFTER GATE F** | Initial Gate E는 existing input/metric contract만 재사용하고 new allocation/accounting implementation은 target-specific으로 유지; fifth/eleventh regression 모두 통과 후 behavior-preserving abstraction review | Cells 0/6/7/8은 strong common skeleton이지만 cell 10은 FX-state behavior를 추가 변경; second renewal implementation 미검증 |

**KEEP WITH FIX** financial decision은 없다. Negative residual cash는 의도된 corrected semantics가 확인되지 않았기 때문에 named compatibility path 내부에서만 보존한다.

#### Shared-abstraction review

Notebook cells 0, 6, 7, 8, 10 breadth survey 결과:

- cells 0/6/7/8은 같은 quant-driven monthly state loop, FX buy/sell arithmetic, quant-sleeve scaling, current-close marking, integer/truncation skeleton을 공유한다.
- cells 6/7은 momentum-style weight로 monthly allocation policy를 바꾼다.
- cell 8은 inverse-volatility policy로 바꾼다.
- cell 10은 많은 skeleton을 유지하지만 별도 dollar market-timing state path를 추가하므로 universal accounting engine 근거로 사용할 수 없다.

따라서 **existing normalized input/alignment contract와 shared final MDD metric 재사용**은 승인하지만 initial Gate E에서 generic/shared accounting kernel을 추출하지 않는다. Gate F 이후 두 renewal implementation을 비교해 policy-independent exact behavior만 별도 refactor로 추출한다.

### 20.5 Gate E implementation direction — 열한 번째 target

Smallest coherent Gate E slice:

1. generic `risk_parity` module 대신 `src/stockexercise/usd_quant_inverse_volatility.py` 같은 named module을 추가한다.
2. Raw-source parsing을 중복하지 않고 fifth-slice normalized FX/quant input contract와 exact-date alignment semantics를 재사용한다.
3. Adjacent quant-date return, same-date FX close, reverse/current-first binary64 accumulation, population standard deviation, explicit degenerate-window validation을 가진 pure previous-month volatility/weight policy를 구현한다.
4. Initial 50:50 state, compatibility dates, first USD buy, first-quant-row monthly rebalancing, pre-rebalance trade decision, current-return quant rescaling, integer USD, fee, `int`/`ceil` ordering, current-close FX mark, negative residual KRW를 보존한다.
5. Allocation policy는 explicit inverse-volatility terminology로 노출하고 notebook `리스크패리티` label은 provenance에만 유지한다.
6. Source-form `legacy_cagr`와 source-derived daily-return population std를 convention이 드러나는 이름으로 노출한다.
7. Full regression이 exact `-6.04%`를 재현한 뒤 shared `running_peak_mdd`를 final MDD에 재사용한다.
8. Cell-5 hard-coded daily std는 acceptance target으로 사용하지 않는다.
9. Previous-month window membership/order, population variance, one-zero-volatility sleeve, all-zero volatility rejection, first dynamic weight, buy/sell branches, December→January, negative residual KRW, missing FX date, invalid/non-finite data focused tests를 추가한다.
10. `tests/fixtures/usd_quant_inverse_volatility/expected_states.csv` 및 metadata summary에 대한 full regression을 추가한다.
11. Exact integer/event/date/window field는 exact 비교하고 binary64 weight/std/residual field는 predeclared tight tolerance를 사용한다. Cell 5에 맞추기 위해 tolerance를 넓히지 않는다.
12. Initial implementation은 target-specific으로 유지하고 같은 Gate E change에서 fifth-slice accounting core를 refactor하지 않는다.
13. Focused/full regression 통과 후 별도 abstraction review를 수행한다.
14. Gate F에서 complete repository pytest와 Ruff를 실행한다.

### 20.6 Gate D conclusion — 열한 번째 target

**Dynamic quant/USD inverse-volatility allocation target의 Gate D 완료.**

Compatibility boundary는 literal inverse-volatility allocation과 legacy accounting/numerical path를 보존하고 brittle source mechanics와 misleading naming을 redesign한다. Corrected non-negative cash accounting과 canonical calendar CAGR는 deferred다. Cell-5 hard-coded daily std는 executable compatibility에서 제외한다. Initial Gate E 내부에서는 generic/shared accounting kernel을 승인하지 않고 second renewal implementation regression validation 이후 abstraction review로 넘긴다.


### 20.7 Gate E implementation status — 열한 번째 target

Smallest target-specific implementation slice를 working branch에 추가했다.

추가 파일:

- `src/stockexercise/usd_quant_inverse_volatility.py`;
- `tests/test_usd_quant_inverse_volatility.py`;
- `tests/test_usd_quant_inverse_volatility_regression.py`.

Implementation은:

- `FXRateRow` / `QuantEquityRow` 및 existing normalized CSV adapter contract 재사용;
- `usd_quant_50_50.py` 수정/refactor 없음;
- reverse/current-first previous-month return accumulation 구현;
- population standard deviation 및 zero-total-volatility explicit rejection 구현;
- approved inverse-volatility weight와 legacy monthly accounting ordering 보존;
- integer USD, fee, `int`/`ceil`, current-close marking, negative residual KRW 보존;
- explicit `legacy_cagr`, source-derived daily-return population std, shared final running-peak MDD 제공;
- cell-5 hard-coded daily std를 executable acceptance에서 제외.

Focused test는 volatility convention, one-zero/all-zero volatility, previous-month window ordering, buy/sell branch, December→January, missing FX, non-finite input, negative residual compatibility, invalid initialization을 다룬다.

Full regression은 frozen 3,897 rows 전체를 비교한다. Date/event/window/integer state는 exact, binary64 weight/std/residual field는 사전 고정한 `rel=0, abs=1e-9`를 사용한다. 이 tolerance는 cell-5 discrepancy와 무관하게 execution 전에 고정했다.

Connector-side static review에서 >100-char Python line, tab, trailing whitespace, unintended fifth-slice production change가 없음을 확인했다. Repository에는 remote execution 가능한 CI workflow가 없다.

**Gate E validation 완료. User-local focused regression은 `13 passed in 0.35s`, complete repository validation은 `112 passed in 1.25s`, Ruff는 `All checks passed!`로 통과했다. Gate F 완료.**


### 20.8 Gate F validation and post-validation abstraction review

User-local post-fix complete working-branch validation:

```text
python -m pytest -q tests/test_usd_quant_inverse_volatility.py tests/test_usd_quant_inverse_volatility_regression.py
13 passed in 0.35s

python -m pytest -q
112 passed in 1.25s

python -m ruff check .
All checks passed!
```

Initial `12 passed, 1 failed` residual-KRW mismatch는 legacy `(1 - b)` rebalance arithmetic을 복원하여 수정했다. Frozen Gate C fixture와 사전 고정한 `abs=1e-9` row tolerance는 변경하지 않았다.

Gate F result:

- focused behavioral + 3,897-row regression: PASS;
- complete repository suite: PASS;
- Ruff: PASS;
- frozen final Asset / MDD / CAGR / daily population std: regression-validated;
- fifth-slice production core: unchanged.

#### Post-validation shared-abstraction review

Validated fifth/eleventh renewal implementation이 공유하는 요소:

- `FXRateRow` / `QuantEquityRow`;
- input validation shape와 exact-date FX alignment;
- initialization date와 initial FX purchase structure;
- first-quant-row monthly rebalance trigger;
- integer USD, fee, `int` / `ceil`, current-close marking;
- quant-sleeve month-start/intra-month rescaling;
- running-peak row diagnostics와 shared final MDD;
- legacy CAGR structure.

그러나 Gate F는 겉보기의 policy-independent 공통성만으로 shared accounting kernel을 정당화하기 어렵다는 evidence도 제공했다. Eleventh regression failure에서 dynamic path는 stored `a` 대신 `1 - b`를 재계산하는 source-specific binary64 detail에 의존한다는 것이 확인되었다. 지금 generic kernel을 도입하면 policy-specific arithmetic hook이 필요하거나 compatibility semantics를 지울 위험이 있다.

Gate F 이후 결정:

- shared row/input contract와 shared final MDD는 **KEEP**;
- 각 slice monthly accounting loop는 현재 **KEEP LOCAL**;
- shared accounting/rebalancing kernel extraction은 **DEFER**;
- 별도 refactor baseline을 만들고, 가능하면 세 번째 validated allocation-policy slice가 추가된 뒤 재검토.

Eleventh slice closure 안에서는 code refactor를 승인하지 않는다.

**Gate F 완료. 다음 gate: Gate G documentation/handoff 및 PR preparation.**


### 20.9 Gate G documentation and handoff

Working branch에서 Gate G를 완료했고 PR #6을 통해 현재 `main`에 통합되었다.

Current-state documentation 동기화 범위:

- README EN/KO: eleven-slice 상태 및 최신 `112 passed in 1.25s` validation;
- architecture EN/KO: 구현된 eleventh inverse-volatility boundary 및 post-validation abstraction decision;
- data-flow EN/KO: Gate E/F 완료와 current validation;
- validation EN/KO: Gate E failure/fix history 및 Gate F full-suite evidence;
- backtest-assumptions EN/KO: approved eleventh compatibility assumptions;
- legacy inventory EN/KO: migrated/validated 및 integrated;
- migration map EN/KO: Gate A-G complete;
- operational work log: final Gate F/G handoff.

User-local `112 passed in 1.25s` / Ruff PASS 이후 executable change는 없고 이후 변경은 documentation-only다.

**열한 번째 migration slice status: Gate G까지 완료되고 PR #6을 통해 `main`에 통합됨 (merge commit `0a2b0b1a78f85c64425e33c2654b5aba12aec1a1`).**


## 21. 열두 번째 selected target — momentum-score dynamic quant/USD allocation

### 21.1 Gate A 선정 및 Gate B 결과

Selected target은 legacy revision `7574aea6b09207b9704261338c3da10071d9cc95`, notebook `실험용/달러+퀀트 백테스트_코드만.ipynb` blob `f827e2fdca8529faef499d22dad306a84e586b92`, code cell 6 (`#동적자분`)이다.

동일 quant/USD source family에서 materially 다른 세 번째 allocation policy이며 이미 characterise된 two-sleeve accounting skeleton과 archived input을 재사용한다. Gate B를 완료했다.

Policy는 monthly quant-sleeve gross return을 append하고 12개 미만이면 50:50을 유지한다. 12개가 되면 최근 1~12개월 cumulative gross-return horizon을 평가하고, cumulative가 1 이상인 12개 flag의 평균을 `MomentumScore`로 사용한다. Score 0은 `1/12`, score 1은 `11/12`, 그 외에는 raw score를 quant weight로 사용한다.

Lock된 fifth-slice input 전체 source-derived replay 결과 3,897 row, 189 month transition, 178 dynamic update, USD-buy 126회, USD-sell 63회였다. 첫 dynamic allocation은 2008-01-02이다.

Final source-derived result는 Asset `3,495,957,225` KRW, legacy MDD `-10.62%`, CAGR `0.3093112519046879`, daily population std `0.00625807662553407`이다. CAGR와 daily std는 cell 5 hard-coded `dynamic` point와 exact 일치한다.

### 21.2 현재 migration 상태

- Gate A: twelfth-target selection 완료;
- Gate B: 완료;
- Gate C: **complete**;
- Gate D: **complete**;
- Gate E: **complete / validated**;
- Gate F: **complete**;
- Gate G: **complete — integrated into `main` via PR #7**;

Gate D classification은 아래에 기록한다. Narrow shared-accounting의 evidence threshold는 충족했지만 initial Gate E와 refactor를 섞지 않기 위해 extraction은 twelfth executable validation 이후로 순서를 분리한다.

### 21.3 현재 integration 상태

Gate A-G는 모두 완료되었고 PR #7을 통해 `main`에 통합되었다 (merge commit `63efd6257fc385aa57a454f1ddbdbbf0864c9d83`).


### 21.4 Gate C baseline identity

`expected_states.csv`: 3,897 rows; blob `545515ad2ed99d1296e830bd678fe799a4655061`; SHA-256 `e4602e27ee68bb69aa29fe42b30acf75142abfd6ea5b6c06bf78c2080c34e2b8`. `metadata.json` blob `b1f7b68ead997769f5bd1073e51205266ac2e374`. Locked fifth-slice input을 identity로 재사용한다. 현재 다음 gate는 **Gate D — migration classification**이며 이번 capture로 shared accounting/rebalancing kernel을 승인하지 않는다.


### 21.5 Gate D classification — 열두 번째 target

열두 번째 target은 named **legacy-compatibility momentum-score quant/USD allocation slice**로 migration한다. Notebook comment `#동적자분`은 provenance로만 남기고 renewal public/domain name은 관찰된 policy를 직접 표현한다.

| Legacy behavior / component | Decision | Renewal treatment | Compatibility / evidence |
|---|---|---|---|
| Machine-specific path, pandas notebook loading, CP949/thousands parsing | **REDESIGN** | Locked normalized FX/quant input contract 재사용; core는 typed normalized row 입력 | Structural only |
| Generic source label `#동적자분` | **REDESIGN** | **momentum-score quant/USD allocation** 명칭 사용 | 실제 rule은 1..12개월 cumulative-horizon score |
| Dead `TDC`, unused `random`/NumPy/Matplotlib import, print side effect | **DROP** | Runtime equivalent 없음 | Frozen state path에 영향 없음 |
| Initial 50,000,000 KRW, initial 50:50, 2007-01-02 / 2007-01-03 initialization | **KEEP SEMANTICS / REUSE CONTRACT** | 기존 quant/USD compatibility initialization contract 재사용 | Fifth/eleventh와 동일 boundary |
| Quant date driver, exact-date FX lookup, FX-only date 무시 | **KEEP SEMANTICS / REUSE CONTRACT** | Fifth-slice alignment contract 재사용; interpolation/forward-fill 없음 | 동일 locked input |
| String slicing / mutable `MonthList` transition mechanics | **REDESIGN** | Parsed date와 explicit year-month transition | First-quant-row-of-new-month outcome 보존 |
| 새 달 첫 quant row에서 rebalance | **KEEP SEMANTICS / REIMPLEMENT** | Date-aware monthly transition | 189 frozen transition |
| Monthly quant gross return formula | **KEEP SEMANTICS / REIMPLEMENT** | Target-local allocation-policy state | Score input 정의 |
| Monthly return 12개 미만 -> quant weight 0.5 | **KEEP SEMANTICS / REIMPLEMENT** | Explicit warm-up | 첫 11 transition |
| Current-first trailing 1..12 horizon cumulative product | **KEEP SEMANTICS / REIMPLEMENT** | Literal order와 binary64 multiplication order 보존 | Frozen score path 정의 |
| Horizon flag: cumulative gross return `>= 1` | **KEEP SEMANTICS / REIMPLEMENT** | Explicit predicate | Gate C positive-horizon count |
| Raw `MomentumScore = sum(flags) / 12` | **KEEP SEMANTICS / REIMPLEMENT** | Named policy output | 178 dynamic update |
| Raw score 0 -> `1/12` | **KEEP SEMANTICS / REIMPLEMENT WITH FOCUSED BOUNDARY TEST** | Source branch 보존 | Historical fixture occurrence 0 |
| Raw score 1 -> `11/12` | **KEEP SEMANTICS / REIMPLEMENT** | Endpoint cap 보존 | Gate C에서 137회 실행 |
| 기타 score -> raw score 그대로; FX weight = `1 - a` | **KEEP SEMANTICS / REIMPLEMENT** | Exact 보존 | Applied quant weight 0.25..11/12 |
| Weight update -> pre-rebalance SMA/DMA trade -> new weight로 quant rescale 순서 | **KEEP SEMANTICS / REIMPLEMENT** | Operation order 보존 | Row oracle에 material |
| Archived `TotalAsset` 기반 quant sleeve, month-start/intra-month rescaling, Python `int` | **KEEP SEMANTICS / REIMPLEMENT** | Literal numerical order 보존 | 3,897-row path에 material |
| Initial FX buy, fee 0.00175, integer USD, buy/sell formula, `ceil`, current-close mark | **KEEP SEMANTICS / REIMPLEMENT** | Quant/USD compatibility arithmetic 보존 | Buy 126 / sell 63 |
| Trade arithmetic에서 stored `a` 대신 `1 - b` 재계산 | **KEEP SEMANTICS / REIMPLEMENT** | Literal binary64 order 보존 | Eleventh regression에서 material함 확인 |
| Negative residual KRW | **KEEP SEMANTICS / REIMPLEMENT** for compatibility | Diagnostic 노출; clamp/correct 금지 | 3,651 frozen rows |
| Corrected/non-negative FX accounting | **DEFER** | 별도 intentionally incompatible path/baseline | Financial result 변경 |
| Running-peak MDD | **KEEP SEMANTICS / REUSE SHARED FINAL METRIC** | Regression 후 existing final MDD reuse | 이미 multi-slice validated |
| Daily-return population std | **KEEP SEMANTICS / REIMPLEMENT** as legacy/source report | Asset path에서 denominator N | Cell-5 `dynamic` exact match |
| Hard-coded `15.76` CAGR | **KEEP SEMANTICS / REIMPLEMENT** as explicit `legacy_cagr` | Canonical CAGR로 표현 금지 | Cell-5 `dynamic` exact match |
| Canonical calendar CAGR | **DEFER** | 별도 corrected/reporting result | Silent replacement 금지 |
| Final contract에서 사용되지 않는 annual `earningratelist` mean/std bookkeeping | **DROP** | 재현하지 않음 | State/CAGR/daily std에 영향 없음 |
| Generic project-wide portfolio/execution engine | **DEFER** | Source family 밖으로 일반화하지 않음 | 다른 strategy semantics가 heterogeneous |
| Narrow fifth/eleventh/twelfth quant/USD accounting transition | **DEFER EXTRACTION; POST-GATE-F REFACTOR CANDIDATE로 승인** | Initial twelfth Gate E는 target-specific. Regression validation 후 별도 behavior-preserving refactor에서만 추출 | Three-oracle diagnostic replay가 exact reproduction을 제공 |

**KEEP WITH FIX** financial decision은 없다. 의심스러운 legacy accounting/reporting은 named compatibility path에서 보존하거나 intentionally incompatible future path로 defer한다.

### 21.6 세 번째 frozen allocation policy 이후 shared-abstraction review

현재 evidence는 **narrow quant/USD-family accounting transition**을 정의하기에 충분하지만 project-wide portfolio engine을 정당화하지는 않는다.

근거:

- fifth/eleventh는 validated renewal implementation;
- twelfth는 3,897-row Gate C oracle freeze 완료;
- legacy cell 6과 8의 post-policy rebalance/accounting source block은 동일;
- breadth survey상 cell 7도 allocation policy만 바꾸고 동일 block을 유지;
- cell 10은 별도 dollar market-timing state를 추가하므로 boundary 확장 근거가 아님;
- monthly target quant weight를 외부 policy output으로 취급하는 하나의 common dynamic-form accounting transition을 fifth/eleventh/twelfth frozen path에 적용해 진단 replay 수행;
- 세 path 각각 3,897행에 대해 `Event`, `USDTradeQty`, `SMA`, `DMA`, `ResidualKRW`, `USDHoldings`, `Asset` **0 mismatch**;
- fifth fixed 50:50에서도 common `b*SMA` / `(1-b)*DMA` form은 전체 frozen oracle에서 source의 half-difference form과 binary64-identical했다.

Twelfth validation 이후 candidate shared responsibility:

1. typed FX/quant row contract와 exact-date alignment;
2. compatibility initialization 및 first USD purchase;
3. externally supplied target quant weight를 입력으로 하는 monthly/intra-month accounting transition;
4. `b = 1-a` 후 trade에서 `legacy_quant_weight = 1-b` 재계산;
5. integer USD, fee, `int`/`ceil`, residual KRW, current-close FX mark;
6. quant-sleeve rescaling과 accounting row state.

공유 범위에서 제외:

- fixed / momentum-score / inverse-volatility weight generation;
- momentum return history/horizon score;
- inverse-volatility window/statistics;
- corrected cash accounting;
- canonical CAGR;
- project-wide execution semantics.

**Timing:** initial twelfth Gate E에서는 kernel을 추출하지 않는다. Twelfth full regression이 통과한 뒤 all-three frozen oracle을 acceptance contract로 사용하는 별도 refactor를 수행한다. 이제 defer 이유는 architectural evidence 부족이 아니라 sequencing과 regression locality다.

### 21.7 Gate E implementation direction — 열두 번째 target

1. `src/stockexercise/usd_quant_momentum_score.py` 같은 named module 추가;
2. 기존 `FXRateRow`, `QuantEquityRow`, event/input validation 및 normalized input contract 재사용;
3. target-local monthly gross-return history와 exact current-first 1..12 cumulative-horizon score 구현;
4. <12 warm-up 50:50, raw-score endpoint mapping, `b=1-a` 보존;
5. trade-side `1-b` 재계산, fee, integer USD, `int`/`ceil`, residual KRW, quant rescaling, current-close mark 보존;
6. explicit `legacy_cagr`와 daily-return population std 제공;
7. full regression 후 shared final running-peak MDD reuse;
8. raw-score 0/1 endpoint, mixed score, warm-up, horizon order, month transition focused test;
9. buy/sell, negative residual, missing FX, invalid/non-finite input, December→January focused test;
10. `tests/fixtures/usd_quant_momentum_score/expected_states.csv` 3,897-row regression;
11. discrete/integer field exact compare, score/weight/residual binary64 field는 predeclared tight tolerance;
12. Gate C CAGR/daily std summary tight comparison;
13. 이 Gate E에서 fifth/eleventh production accounting loop는 변경하지 않음;
14. focused/full pytest와 Ruff 후 Gate F 진행;
15. Gate F 통과 뒤 별도 all-three-oracle shared-kernel refactor task 수행.

### 21.8 Gate D conclusion — 열두 번째 target

**Momentum-score dynamic quant/USD allocation의 Gate D 완료.**

Literal momentum-score policy와 legacy numerical/accounting path를 compatibility boundary에서 보존하고 brittle notebook mechanics와 dead/reporting-only state는 제거한다. Corrected non-negative FX accounting과 canonical calendar CAGR는 계속 deferred다.

세 번째 allocation-policy case로 narrow shared quant/USD accounting transition을 정의할 evidence는 충분해졌다. 세 frozen oracle 모두에 대한 zero-mismatch replay도 확보했다. 그러나 extraction은 twelfth executable regression validation 뒤 별도 behavior-preserving refactor로 수행하며 initial Gate E migration과 섞지 않는다.

**Next gate: Gate E — smallest coherent target-specific implementation.**


### 21.9 Gate E implementation status — 열두 번째 target

Gate E target-specific implementation을 working branch에 추가했다.

추가 파일:

- `src/stockexercise/usd_quant_momentum_score.py`;
- `tests/test_usd_quant_momentum_score.py`;
- `tests/test_usd_quant_momentum_score_regression.py`.

Gate D boundary를 그대로 따른다.

- `FXRateRow`, `QuantEquityRow`, `USDQuantEvent`, normalized CSV input, shared final MDD 재사용;
- momentum monthly-return history / cumulative-horizon scoring은 target-local 유지;
- <12개월 50:50 warm-up 보존;
- score 0 -> 1/12, score 1 -> 11/12 endpoint 보존;
- trade-side `legacy_quant_weight = 1 - fx_weight` binary64 order 보존;
- fee, integer USD, `int`/`ceil`, negative residual KRW, current-close marking, quant rescaling 보존;
- source cell 6처럼 initial 50,000,000 -> first row return까지 포함하여 daily population std 계산;
- fifth/eleventh production module은 수정하지 않았고 approved shared accounting candidate도 아직 추출하지 않음.

Focused test는 score floor/cap, current-first horizon, 12개월 requirement, initial-zero-return daily std, frozen initialization, warm-up, buy/sell, negative residual, December->January, missing FX, non-finite input, invalid initialization date를 포함한다.

Full regression test의 사전 tolerance:

```text
score / weight abs tolerance: 1e-15
other binary64 row fields:   1e-9
CAGR / daily std:            1e-15
```

3,897-row Gate C oracle 전체와 first/last dynamic state, final summary를 비교한다.

현재 환경에서 확보한 execution evidence:

- 새 module/test Python syntax compilation: PASS;
- score endpoint/order, initialization, warm-up buy, sell/negative residual, initial-zero-return std 직접 Python sanity: PASS;
- repository pytest: NOT RUN;
- full 3,897-row pytest regression command: NOT RUN;
- Ruff: NOT RUN (sandbox에 없음).

따라서 Gate E implementation 자체는 완료했지만 executable acceptance는 pending이다. Fifth/eleventh production loop는 unchanged다.

**Next action:** twelfth focused tests -> complete repository pytest -> Ruff를 실행하고 결과를 기록한다. 통과 전에는 Gate F로 진행하지 않는다.


### 21.10 Gate E acceptance 및 Gate F validation — 열두 번째 target

USER-VERIFIED executable validation:

```text
focused twelfth suite: 15 passed in 0.72s
complete repository: 127 passed in 3.23s
Ruff: All checks passed!
```

Frozen Gate C fixture와 사전 선언 tolerance는 변경하지 않았다. Tolerance widening, fixture 수정, post-run production correction 없이 full 3,897-row regression과 complete repository regression/lint가 통과했다.

Gate F review 결과 narrow quant/USD accounting-kernel candidate는 계속 approved 상태를 유지한다. 다만 extraction은 twelfth migration closure와 분리된 별도 behavior-preserving refactor로 남기며 fifth/eleventh/twelfth frozen oracle을 동시에 acceptance contract로 사용해야 한다.

**Gate E: PASS. Gate F: PASS. Next gate: Gate G.**


### 21.11 Gate G documentation / handoff closure — 열두 번째 target

Gate G canonical synchronization을 완료했다.

Updated/reviewed canonical pairs:

- `README.md` / `README.ko.md`;
- `docs/architecture.md` / `docs/architecture.ko.md`;
- `docs/data-flow.md` / `docs/data-flow.ko.md`;
- `docs/backtest-assumptions.md` / `docs/backtest-assumptions.ko.md`;
- `docs/validation.md` / `docs/validation.ko.md`;
- `docs/migration/legacy-inventory.md` / `docs/migration/legacy-inventory.ko.md`;
- `docs/migration/migration-map.md` / `docs/migration/migration-map.ko.md`;
- operational `docs/worklog/renewal-worklog.ko.md`.

새 intentional incompatibility나 verified legacy defect correction은 이번 slice에서 도입하지 않았으므로 별도 `legacy-deviations` 문서는 생성하지 않는다. Corrected/non-negative FX accounting과 canonical calendar CAGR는 여전히 deferred이며 현재 compatibility result를 silently 대체하지 않는다.

README는 eleven slices integrated to `main`, twelfth slice Gate G complete on working branch / integration pending 상태를 명확히 구분한다. Current complete-repository validation은 `127 passed in 3.23s`, Ruff `All checks passed!`로 동기화했다.

Twelfth slice는 Gate A-G를 모두 완료했다. Integration/merge는 별도 Git action이며 사용자 승인 없이 merge하지 않는다.


### 21.12 Integration review / PR #7

PR #7 `renewal: migrate momentum-score quant/USD allocation`을 `main` 대상으로 열었다.

Integration review 결과:

- changed files: 20;
- PR scope는 twelfth production module, Gate C fixture/metadata, focused/regression tests, canonical EN/KO docs, work log에 한정;
- fifth/eleventh production accounting module 변경 없음;
- GitHub `mergeable=true`;
- commit status checks는 `total_count=0`으로 자동 CI evidence 없음;
- USER-VERIFIED executable evidence는 focused `15 passed in 0.72s`, full `127 passed in 3.23s`, Ruff `All checks passed!`;
- blocking code/documentation finding 없음.

PR은 review-ready 상태이며 merge는 아직 수행하지 않았다. Merge는 별도 explicit approval이 필요하다.


### 21.13 Main integration closure — PR #7

PR #7이 merge commit `63efd6257fc385aa57a454f1ddbdbbf0864c9d83`로 `main`에 통합되었다.

- twelfth momentum-score quant/USD slice: Gate A-G complete / integrated;
- user-local executable evidence: focused `15 passed in 0.72s`, full `127 passed in 3.23s`, Ruff `All checks passed!`;
- merge 이후 executable code change 없음;
- post-merge 변경은 current-state documentation synchronization only;
- narrow fifth/eleventh/twelfth accounting-kernel extraction은 별도 후속 refactor로 유지.

## 22. Shared quant/USD accounting-kernel refactor

### 22.1 구현된 boundary

열두 번째 target이 Gate F를 통과한 뒤, 기존에 승인했던
fifth/eleventh/twelfth quant/USD accounting candidate를 별도
behavior-preserving refactor로 추출했다.

구현 destination:

- `src/stockexercise/usd_quant_accounting.py`.

공유 책임:

- initial two-sleeve accounting state;
- source-compatible second-row USD purchase;
- monthly USD buy/sell rebalance;
- literal binary64 `b = 1 - a`와 trade-side `1 - b` arithmetic;
- FX fee, integer USD, Python `int` / `ceil`, residual KRW;
- intra-month quant rescaling과 current-close FX marking.

다섯 번째 `usd_quant_50_50`, 열한 번째
`usd_quant_inverse_volatility`, 열두 번째 `usd_quant_momentum_score`
runner는 이제 해당 monetary transition을 shared module에 위임한다.

다음은 target-specific 또는 deferred 상태로 유지한다.

- fixed / inverse-volatility / momentum-score allocation-policy generation;
- policy-specific history/statistics와 public result/reporting contract;
- corrected/non-negative cash accounting;
- legacy quant/USD portfolio family의 canonical calendar CAGR;
- generic project-wide execution/rebalancing semantics.

이번 refactor는 section 21에서 승인한 boundary를 구현한 것이며 기존 legacy
compatibility classification을 변경하거나 generic portfolio engine으로
확장하지 않는다.

### 22.2 Validation 및 integration

초기 local validation에서 새 synthetic kernel unit test 3건과 Ruff import
warning 1건이 실패했다. 원인은 first rebalance 전에 source-like intra-month
mark를 생략한 test precondition이었다. Test helper와 lint import만 수정했고
production kernel code, strategy runner, frozen fixture, tolerance는 변경하지 않았다.

최종 USER-VERIFIED acceptance:

```text
selected refactor + fifth/eleventh/twelfth regressions: 13 passed in 1.24s
complete repository: 135 passed in 1.96s
Ruff: All checks passed!
```

PR #8 `refactor: extract shared quant/USD accounting kernel`은 merge commit
`6ebaf4c983b4ca210b6b1fe88e2840cc8b0108a9`로 `main`에 통합되었다.

현재 상태:

- shared accounting kernel: **implemented / validated / integrated**;
- allocation policy: **strategy-local**;
- corrected cash accounting과 canonical CAGR: **deferred**;
- generic project-wide execution/rebalancing abstraction: **승인하지 않음**;
- active migration target: **미선정**.

PR #8 merge 이후 executable code change는 없으며 post-merge reconciliation은
documentation-only다.

## 23. Remaining Legacy 재분류 및 13번째 Target 선정

### 23.1 재분류 결과

PR #9로 12번째 slice 및 accounting reconciliation이 끝난 뒤 remaining legacy landscape를 breadth-first로 다시 조사했다. 상세 candidate map은 `docs/migration/legacy-inventory.ko.md` 11절에 기록한다.

Gate A planning label은 `MIGRATE`, `INSPECT`, `ARCHIVE`, `DROP-CANDIDATE`이며 formal Gate D migration classification과 명시적으로 구분한다. 어떤 label도 삭제를 승인하지 않는다.

현재 가장 강한 remaining migration 후보는 다음 세 family다.

1. domestic cross-sectional factor ranking / stock selection
2. weighted-momentum/WMA quant/USD allocation
3. quant/USD dollar market timing

Portfolio optimization, lower-timeframe Pine/TradingView logic, 나머지 crypto `.cell` 전략, domestic acquisition provenance, local-only KOSPI/KOSDAQ archive는 INSPECT 대상으로 남긴다.

### 23.2 13번째 target

13번째 migration target은 다음으로 선정한다.

```text
domestic-equity cross-sectional factor ranking / stock selection
```

초기 boundary:

```text
normalized stock snapshot
(market cap + factor values)
        ↓
eligibility / filtering
        ↓
cross-sectional factor ranks / combined score
        ↓
selected stock identifiers / top-N set
```

Order pricing, fill, portfolio accounting, market timing, performance analytics는 초기 Gate B boundary에서 제외한다.

선정 근거:

- 9번째 integrated slice가 domestic fundamental-factor calculation을 이미 제공한다.
- 10번째 integrated slice가 domestic small-cap market timing을 이미 제공한다.
- 그 사이의 missing adjacent layer가 stock-level measurement를 selected set으로 변환하는 cross-sectional decision이다.
- 이 family에는 fixed-identity strategy/result/factor-analysis artifact가 존재한다.
- exact workbook formula는 아직 불명확하지만 historical OLE string evidence와 research note가 실제 ranking workflow를 뒷받침한다.

### 23.3 Working branch 및 과거 branch 처리

현재 working branch:

```text
renewal/domestic-factor-ranking-gate-b-v2
```

base:

```text
main@02d7a1f1700397aec881539861b89f9a1a8c7234
```

기존 `renewal/domestic-factor-ranking-gate-b` branch는 현재 `main`보다 168 commits 뒤에 있으며 `main`에 없는 변경도 documentation/work-log 5 commits뿐이다. 따라서 해당 branch는 evidence source로만 사용하며 wholesale merge하지 않는다. 기존 artifact identity와 조사 관찰은 현재 canonical state와 재조정한 뒤에만 재사용한다.

### 23.4 Gate B 질문

Gate B에서 다음을 확정해야 한다.

- selection rule의 authoritative source artifact
- exact factor filter와 rank direction
- rank-combination formula
- universe 및 eligibility exclusion
- top-N 및 tie handling
- rebalance-date semantics
- market timing이 selection의 upstream/downstream/orthogonal 중 어디에 위치하는지
- point-in-time / survivorship / statement-availability assumption
- Gate C에서 동결할 deterministic historical selected-stock oracle

아직 implementation이나 Gate D compatibility decision은 하지 않는다.

### 23.5 Gate B 진행 — textual source trace

Gate B에서는 factor archive를 하나의 rule로 취급하지 않고 최소 세 historical strategy variant를 분리했다: GP/A composite direction/filter variant, 별도 weighted PSR/PCR/PER/PBR/ROE rank formula, simple-PER top-20 path.

이는 verified source observation이지 하나의 migration contract가 아니다. Primary GPA composite `.cell` formula가 아직 unresolved이므로 Gate B는 **진행 중**이다. `docs/data-flow.ko.md` 29절을 참조한다.

Gate C baseline이나 Gate D classification은 아직 만들지 않았다.

### 23.6 Gate B binary inspection 결과

업로드 원본을 archived legacy blob과 hash-match한 뒤 직접 파싱했다.

핵심 결과: primary composite `.cell`과 직접 연결된 simple/GenPort result workbook은 **executable selection workbook이 아니라 performance export**다. Primary composite, simple trailing-PER, GenPort v1/v2 candidate에는 ranking과 관련된 BIFF FORMULA record가 없고 관련 XLSX result file에도 formula나 selected-stock identifier가 없다.

따라서 primary `.cell`에서 authoritative selection formula를 추출해 Gate B를 닫는 기존 계획은 폐기한다.

Gate B는 **진행 중**이다. 다음 필수 evidence는 local-only domestic archive에서 같은 historical date에 대응하는 다음 pair다.

```text
KOSPI/KOSDAQ stock snapshot
        +
recommendation / selected-stock output
        ↓
candidate rule replay
        ↓
actual selected identifier와 exact 비교
```

Candidate rule 하나가 안정적인 historical selected-stock set을 재현한 뒤에만 Gate C oracle을 freeze할 수 있다. 이번 단계에서는 Gate C/D로 전환하지 않는다.

### 23.7 Gate B dated-snapshot replay 결과

2022-01-06 local archive snapshot pair를 inspect하고 candidate ranking rule을 diagnostic replay했다.

`20220106추천종목.xlsx`는 selection oracle이 아니다. KOSDAQ 전체 row 뒤에 KOSPI 전체 row가 그대로 이어지며 hidden row, filter, formula, conditional formatting, selection flag가 없다.

Diagnostic replay에서도 surviving textual interpretation들이 서로 동치가 아님이 확인됐다. Plausible weighted-rank / equal-rank composite / lexicographic composite의 top-20 pairwise overlap은 각각 0 / 0 / 1이다.

따라서 이 날짜만으로 authoritative rule을 선정할 수 없다.

다음 preferred evidence는 local `kospi20221004.xlsx` + `kosdaq20221004.xlsx`다. Archived legacy repository에 `20221004추천종목.txt`가 이미 존재하므로 actual selected-output side와 exact replay comparison이 가능하다.

Gate C baseline은 아직 freeze하지 않는다.

### 23.8 Gate B 2022-10 partial replay

업로드된 KOSPI는 필요한 2022-10-04 snapshot이지만 KOSDAQ은 verified 2022-10-14 snapshot이다.

`20221004추천종목.txt`의 exact KOSPI half에서 selected KOSPI 11개를 식별했다. 그중 4개는 negative PER, 2개는 negative PCR, 11개 전부 ROE < 14이므로 이전에 관찰된 positive-PER / positive-PCR / ROE>=14 filter는 이 recommendation set 전체의 rule이 될 수 없다.

같은 11개는 low-market-cap tail에 집중되어 있으며 시가총액 오름차순 rank는 1, 4, 9, 10, 15, 16, 24, 29, 40, 43, 65다. 이는 market-cap preference를 지지하지만 unique formula를 확정하지는 않는다.

Gate B는 계속 **진행 중**이다. Exact joint/separate-market replay에는 `kosdaq20221004.xlsx`가 필요하다. Mixed-date bundle로 Gate C baseline을 만들지 않는다.

### 23.9 Gate B closure, Gate C limitation, Gate D classification

2022-10-04 exact same-date KOSPI/KOSDAQ snapshot pair와 archived `20221004추천종목.txt`를 결합하여 historical input/output pair를 완성했다.

Verified boundary:

```text
KOSPI 2022-10-04:   768 rows
KOSDAQ 2022-10-04: 1,494 rows
combined universe: 2,262 rows
historical selected names: 35 / 35 identifiable
```

그러나 final selection transform은 surviving code/result artifacts에서 복구되지 않는다. Visible GPA-composite eligibility는 historical 35개 중 13개를 제외하고, 별도 weighted-rank expression의 combined-universe top-35는 historical set과 1개만 일치한다. 따라서 현재 evidence로 exact legacy rule 하나를 선택하면 inferred intent를 compatibility behavior로 승격하는 오류가 된다.

Gate C compatibility baseline decision:

- same-date snapshot + 35-name output은 historical evidence로 보존한다;
- deterministic transform이 없으므로 exact legacy-selection compatibility baseline은 freeze하지 않는다;
- redesigned rule에 대해 35-name exact reproduction을 acceptance criterion으로 두지 않는다.

USER DECISION — 2026-10-01:

#### DEFER

다음을 exact legacy compatibility 대상으로 복원하는 작업을 미룬다.

- final cross-sectional score/rank-combination semantics;
- joint KOSPI/KOSDAQ vs market-separated ranking;
- exact eligibility/exclusion rules;
- top-N / tie handling;
- recommendation output을 생성한 외부 GenPort/manual step 여부;
- historical point-in-time / survivorship / statement-availability semantics.

Reason: input과 output은 확인되지만 중간 transformation을 재생할 executable/source evidence가 없다.

#### REDESIGN

Renewal에서는 domestic-equity cross-sectional stock selection을 새로운 explicit contract로 설계한다.

Initial scope:

```text
normalized domestic-equity factor snapshot
        ↓
explicit eligibility policy
        ↓
explicit score/rank policy
        ↓
deterministic selected identifiers
```

이 redesign은 **domestic-equity selection layer에만 한정**한다. Market timing, order execution, portfolio/accounting, performance analytics는 이 target에 자동 포함하지 않는다.

Compatibility impact:

- 새 rule은 `20221004추천종목.txt` 35개를 legacy-compatible하게 재현한다고 주장하지 않는다;
- 35-name set은 historical diagnostic evidence로만 유지한다;
- upstream domestic fundamental-factor calculation의 기존 integrated semantics는 변경하지 않는다;
- production code/tests/fixtures는 이번 decision step에서 변경하지 않는다.

Gate E implementation 전에 반드시 승인되어야 할 acceptance contract:

- universe와 point-in-time policy;
- factor inputs와 direction/weight 또는 ordering;
- eligibility/exclusion policy;
- selected count와 tie behavior;
- rebalance/selection timestamp;
- NaN/non-finite/duplicate handling;
- deterministic fixture와 expected selected identifiers.

**Gate D classification은 완료되었다. 다음 active gate는 Gate E — Small implementation slice이며, canonical redesign contract 승인 전에는 production implementation을 시작하지 않는다.**

### 23.10 Approved Gate E contract — redesigned domestic-equity selection

2026-10-01 사용자 요청으로 migration-map section 23.9의 REDESIGN 방향을 구체화하고 승인했다.

Canonical contract는 `docs/architecture.ko.md` section 47에 둔다. 이 section은 migration status와 acceptance boundary만 기록한다.

Approved decisions:

- joint KOSPI + KOSDAQ ranking universe;
- upstream as-of membership / no-survivorship-backfill / availability-time contract;
- factors: market cap, PER, PCR, PSR, GP/A;
- positive-value eligibility for all five ranking inputs;
- equal-weight competition-rank sum;
- lower composite score is better;
- exact tie break by stock code;
- `selected_count` is required explicit configuration with no default;
- legacy-mislabeled PBR/ROE outputs are excluded from the initial score;
- selection output is for downstream use after `selection_at`, not same-close execution;
- no sector filter, market quota, market timing, execution, portfolio/accounting, or analytics in this slice.

Deterministic acceptance fixture:

```text
tests/fixtures/domestic_equity_selection/
```

The fixture is synthetic redesigned-semantics evidence and must not be described as a legacy regression baseline.

Gate E implementation target is `src/stockexercise/domestic_equity_selection.py`. No generic ranking framework or pandas/runtime dependency is approved.

**Contract status: APPROVED. Gate E implementation may begin.**

### 23.11 Gate E implementation status — redesigned domestic-equity selection

Approved section 23.10 contract를 구현했다.

Added:

- `src/stockexercise/domestic_equity_selection.py`;
- `tests/test_domestic_equity_selection.py`;
- `tests/test_domestic_equity_selection_regression.py`.

The implementation consumes the frozen synthetic fixture from `tests/fixtures/domestic_equity_selection/` and implements the exact approved ranking, exclusion, tie, availability, and shortfall semantics.

Targeted validation:

```text
15 passed in 0.09s
Python compile: passed
>100-character lines in changed Python files: 0
Ruff: not run — module unavailable in current execution environment
```

No pandas/network dependency was introduced. Legacy compatibility claims remain unchanged: the selector is a REDESIGN and does not reproduce the historical 35-name list by contract.

**Gate E status: implemented. Next active gate: Gate F — Validation and regression.**

### 23.12 Gate F validation 및 PR readiness — 13번째 target

2026-10-02 USER-VERIFIED complete-repository validation:

```text
python -m pytest -q
150 passed in 3.84s

python -m ruff check .
All checks passed!
```

Post-validation Git state reported by the user:

```text
On branch renewal/domestic-factor-ranking-gate-b-v2
Your branch is up to date with 'origin/renewal/domestic-factor-ranking-gate-b-v2'.

nothing to commit, working tree clean
```

GitHub readback at documentation capture:

- branch HEAD: `beb4b4cf5e2c3315962abc8001aea4799a00bf6d`;
- main base: `02d7a1f1700397aec881539861b89f9a1a8c7234`;
- ahead: 9;
- behind: 0;
- open PR for this target: none before this documentation step.

Gate F interpretation:

- complete repository regression: PASS;
- Ruff: PASS;
- approved synthetic selection contract remains unchanged;
- no legacy compatibility claim is added;
- historical 35-name recommendation remains diagnostic evidence only.

**Gate F status: COMPLETE.**

The target now enters **Gate G — Documentation and handoff**. The branch is PR-ready after this
validation/documentation commit. PR creation and merge are separate externally visible actions and
are not performed by this preparation step.

### 23.13 Integration review / PR #10

13번째 target의 final branch diff review 후 PR #10을 생성했다.

PR:

```text
#10 feat: add redesigned domestic equity selection
head: renewal/domestic-factor-ranking-gate-b-v2
base: main
```

PR 생성 직전 review 결과:

- branch는 `main` 대비 10 commits ahead / 0 behind;
- changed file은 canonical docs, work log, domestic-equity selector, synthetic fixture, focused tests로 제한됨;
- production selector와 approved architecture contract의 factor direction / competition rank / equal-rank sum / tie break / availability / exclusion semantics가 일치함;
- fixture metadata와 regression expectation이 approved contract와 일치함;
- Gate F evidence는 USER-VERIFIED `150 passed in 3.84s` 및 Ruff `All checks passed!`로 기록됨;
- exact legacy selection semantics는 계속 DEFER이며 historical 35-name output은 compatibility oracle이 아님.

Section 23.13 기록 시점에는 PR #10이 **open / not merged** 상태였다. 이후 merge 상태는 section 23.14에 기록한다.

### 23.14 Main integration closure — PR #10

PR #10 `feat: add redesigned domestic equity selection`이 2026-10-02 17:26:17 KST에 `main`으로 merge되었다.

Integration identity:

```text
head: renewal/domestic-factor-ranking-gate-b-v2@7098619fd52b6dd1085d4f741817dbd15e529739
base: main
merge commit: 900e6a39119cfc1b247ec6449ba3b561d0db2e87
```

Merge에 그대로 승계된 executable acceptance:

```text
python -m pytest -q
150 passed in 3.84s

python -m ruff check .
All checks passed!
```

이 closure 기록 자체는 post-merge production code를 변경하지 않는다.

13번째 target 상태:

- redesigned domestic-equity selection이 `main`에 통합됨;
- Gate F PASS 유지;
- Gate G integration/handoff closure 완료;
- exact legacy final-selection semantics는 계속 DEFERRED;
- historical 35-name recommendation은 diagnostic evidence로만 유지하며 compatibility oracle이 아님.

## 24. 14번째 migration target — weighted-momentum/WMA quant/USD allocation

### 24.1 Target 선정

14번째 migration target은 다음으로 선정한다.

```text
weighted-momentum/WMA quant/USD allocation
```

Primary legacy source:

```text
stockexercise-legacy@7574aea6b09207b9704261338c3da10071d9cc95
실험용/달러+퀀트 백테스트_코드만.ipynb
Git blob: f827e2fdca8529faef499d22dad306a84e586b92
code-cell marker: #동적자분2
```

선정 근거:

- PR #10으로 기존 최우선 domestic-selection candidate가 closure됨;
- 남은 가장 강한 Gate A `MIGRATE` 후보는 WMA allocation policy와 별도 `SmallMT.csv` dollar-market-timing policy다;
- WMA source path에는 result/provenance evidence만이 아니라 명시적인 executable policy logic이 남아 있다;
- 이미 통합된 fixed-50:50, inverse-volatility, momentum-score quant/USD slice와 직접 인접한 policy variant다;
- family-specific monetary transition은 validated `usd_quant_accounting` boundary로 이미 표현되어 있어 다음 조사에서는 distinct allocation-policy semantics에 집중할 수 있다;
- WMA path는 dollar-market-timing 후보가 요구하는 추가 `SmallMT.csv` dependency를 필요로 하지 않는다.

이는 Gate A target-selection 결정일 뿐이며 compatibility semantics나 구현을 아직 승인하지 않는다.

### 24.2 확인된 source-policy 관찰

선정된 legacy cell은 quant sleeve의 월간 성과에서 quant allocation weight를 계산한다.

확인된 source sequence:

1. 월이 바뀔 때 quant sleeve의 월간 gross return 하나를 계산한다;
2. 월간 return이 12개 미만이면 `a = 0.5`를 유지한다;
3. 12개 이상이면 `h = 1..12` horizon별 cumulative gross return을 만든다;
4. horizon `h`의 cumulative gross return이 `1` 이상이면 `I_h = 1`, 아니면 `0`으로 둔다;
5. weighted score `WMA = sum(h * I_h for h in 1..12) / 78`를 계산한다;
6. `WMA == 0`이면 quant weight `a = 1/12`, 그 외에는 `a = WMA`로 둔다;
7. FX weight를 `b = 1 - a`로 두고 결과 target weight를 legacy-form monthly quant/USD rebalance/accounting block에 공급한다.

이 source cell에는 momentum-score cell의 명시적 `score == 1 -> 11/12` cap이 없다. 따라서 12개 weighted indicator가 모두 positive이면 source expression상 `a = 1`이 가능하다. 이 관찰은 compatibility claim 전에 baseline/regression으로 동결해야 한다.

### 24.3 Initial Gate B boundary

초기 as-is trace boundary:

```text
normalized FX rows + quant total-asset rows
        ↓
monthly quant-sleeve gross returns
        ↓
1..12 month cumulative-return indicators
        ↓
weighted horizon score / target quant weight
        ↓
legacy-form quant/USD accounting transition
        ↓
row-level portfolio state + summary metrics
```

Gate B에서 다음을 확정해야 한다.

- exact source input identity, date coverage, ordering, alignment;
- cumulative product와 weighted score의 exact binary64 operation order;
- 12개 monthly observation 이전 warm-up semantics;
- exact `WMA == 0`, `WMA == 1` boundary behavior;
- initialization 및 month-transition timing;
- stored historical output이 존재하여 deterministic oracle로 사용 가능한지;
- 그렇지 않다면 representative intermediate policy state와 full portfolio state를 포함한 reproducible source-execution baseline;
- frozen WMA target weight를 공급했을 때 현재 renewal `usd_quant_accounting` kernel이 selected cell을 변경 없이 재현하는지.

이번 Gate B target의 범위 밖:

- 별도 `SmallMT.csv` dollar-market-timing policy;
- corrected/canonical cash accounting;
- generic project-wide portfolio/execution abstraction;
- unrelated domestic-equity/crypto strategy.

### 24.4 현재 상태

```text
Gate A target selection: COMPLETE
Gate B as-is behavior/data-flow trace: COMPLETE
Gate C baseline: COMPLETE
Gate D classification: COMPLETE
Implementation: IMPLEMENTED
Gate F validation: PASS
Gate G: IN PROGRESS — PR preparation / handoff
```

Working branch:

```text
renewal/pr10-closure-target14-wma
```

다음 작업은 `#동적자분2` source path를 end-to-end로 추적하고, baseline capture나 implementation 전에 verified as-is flow를 `docs/data-flow.md` / `docs/data-flow.ko.md`에 기록하는 것이다.

### 24.5 Gate B closure — WMA source/data-flow trace

14번째 target의 Gate B를 완료했다.

검증된 evidence:

- exact selected source: notebook cell 7 / `#동적자분2`;
- exact raw FX/quant input identity와 완전한 date alignment;
- 3,897 quant-driven row, 189 month transition, 178 dynamic WMA update;
- current-first 1..12개월 cumulative-return flag;
- binary64-sensitive literal term-wise weighted accumulation;
- source mapping `WMA == 0 -> 1/12`, 그 외 `a = WMA`, `WMA == 1` cap 없음;
- first dynamic row 2008-01-02에서 `a = 1`;
- full source-derived accounting replay의 final Asset `3,859,067,234` KRW;
- notebook hard-coded `dynamic3 - WMA` CAGR `0.3175466814583976`, daily std `0.006582853765726935`와 exact replay 일치.

검사한 primary/counterpart artifact에는 row-level stored WMA output이 없다. Source-defined raw-WMA-zero branch는 historical path에서 실행되지 않는다.

Gate B에서는 아직 renewal `usd_quant_accounting`과 executable compatibility를 확립하지 않는다. Full-state oracle을 freeze한 뒤 Gate C/D evidence에서 비교한다.

**다음 gate: Gate C — Baseline capture.**

다음 작업은 3,897-row source-derived WMA state path를 target-specific oracle로 freeze하고 `docs/validation.md` / `docs/validation.ko.md`에 provenance/checksum을 기록하며 baseline generator에서 literal WMA accumulation order를 보존하는 것이다.

### 24.6 Gate C baseline frozen — WMA full-state oracle

Gate C를 완료했다.

Frozen target fixture:

```text
tests/fixtures/usd_quant_wma/expected_states.csv
rows:   3,897
blob:   a9e0eab0857f8ebbe8aee7d83fb5aba130072b91
sha256: 22c004177cf727c514d4467c56ed619ffbcc348ac7050b76ca529c799ac6f333

tests/fixtures/usd_quant_wma/metadata.json
blob:   18ebb244d99445764598cb8b60f061442071884f
```

Oracle은 notebook cell 7 / `#동적자분2`의 complete source-derived row state를 freeze한다.

- monthly-return observation count;
- cumulative-horizon positive count;
- exact mathematical weighted numerator;
- literal source-order RawWMA;
- quant/FX weight;
- event와 USD trade quantity;
- SMA / DMA / residual KRW / USD holdings / Asset;
- running peak와 worst MDD.

Frozen 핵심 boundary:

- month transition 189회;
- dynamic WMA update 178회;
- first dynamic update 2008-01-02, `RawWMA = 1`, `quant weight = 1`;
- raw-WMA-zero branch는 미실행;
- raw-WMA-one row 72개;
- final Asset `3,859,067,234` KRW;
- legacy CAGR `0.3175466814583976`;
- daily population std `0.006582853765726935`;
- notebook `dynamic3 - WMA` summary와 exact 일치.

Gate C는 behavior만 freeze한다. Renewal accounting-kernel equivalence와 migration semantics는 아직 classification하지 않는다.

**다음 gate: Gate D — Migration classification and compatibility contract.**

### 24.7 Gate D classification — WMA compatibility contract

Gate D를 완료했다.

- **KEEP / REIMPLEMENT:** literal WMA policy, endpoint behavior, legacy compatibility metric 및 monetary semantics.
- **REUSE:** 기존 `usd_quant_accounting`.
- **REDESIGN / DROP:** notebook-local I/O, month-string mechanics, unused/dead exploratory state, side effect.
- **DEFER / NOT APPROVED:** corrected accounting, canonical CAGR, generic allocation framework, project-wide execution, 별도 `SmallMT.csv` policy.

Kernel diagnostic: Event, USDTradeQty, SMA, DMA, ResidualKRW, USDHoldings, Asset에 대해 **3,897 rows / 189 rebalances / exact mismatch 0**.

Approved Gate E target은 `src/stockexercise/usd_quant_wma.py`이며 `USDQuantWMAConfig`, `USDQuantWMARowResult`, `USDQuantWMAResult`, `run_usd_quant_wma(...)`를 사용한다.

Gate E는 exact RawWMA/weight binary64 값을 보존하고 constructed raw-WMA-zero 및 uncapped raw-WMA-one boundary coverage를 추가해야 한다.

### 24.8 Gate D 이후 현재 상태

```text
Gate A: COMPLETE
Gate B: COMPLETE
Gate C: COMPLETE
Gate D: COMPLETE
Gate E: IMPLEMENTED
Gate F: PASS
Gate G: IN PROGRESS — PR preparation / handoff
```

### 24.9 Gate E implementation — WMA compatibility slice

Commit `27c490337cf2e5c585a1b494015ff25062d0e81f`에서 `src/stockexercise/usd_quant_wma.py` 구현을 완료했다.

구현은 `usd_quant_accounting`을 재사용하고 literal term-wise WMA floating-point order를 보존하며 weighted numerator/raw WMA/weight를 row state에 노출한다. Dedicated unit/full-oracle regression test도 추가했다.

Checkout-equivalent focused boundary validation 결과: **8 passed in 0.06s**.

Repository-backed full-oracle/full-suite pytest 및 Ruff는 아직 pending이며 Gate F 범위다.

다음 작업은 repository 환경에서 WMA focused test, WMA를 포함한 all-four shared-accounting regression, full repository test suite, Ruff를 실행하는 것이다.

### 24.10 Gate F acceptance — repository validation

USER-VERIFIED repository 실행 결과:

```text
WMA focused tests:
10 passed in 0.47s

shared-accounting regression:
4 passed in 0.58s

complete repository:
161 passed in 2.75s

Ruff:
All checks passed!
```

Gate F 결과: **PASS**.

사용자 repository 환경에서 3,897-row WMA oracle regression, four-policy shared-accounting regression, complete repository suite, Ruff가 모두 통과했다.

Gate F로 인한 추가 production change는 필요하지 않다.

14번째 migration target은 이제 Gate G documentation/handoff 단계다. 다음 작업은 `main` 대비 final branch diff를 검토하고 PR scope/title/body를 확정하는 것이다. PR 생성은 explicit authorization 후 수행한다.

### 24.11 Gate G final diff review 및 PR-ready handoff

`main` 대비 final branch review:

```text
branch: renewal/pr10-closure-target14-wma
ahead: 8 commits
behind: 0 commits
```

Changed-file set은 다음 범위로 제한된다.

- paired canonical architecture/data-flow/migration/validation documentation;
- operational worklog;
- WMA production module;
- WMA Gate C fixture/metadata;
- WMA unit/full-oracle regression test;
- four-consumer shared-accounting regression update.

Unrelated production module 또는 fixture는 포함되지 않는다.

과거 Gate E 기록 안의 “Gate F pending” 표현은 해당 시점의 history로 의도적으로 유지한다. 현재 status는 section 24.10–24.11 및 validation section 51이 authoritative하다.

Proposed pull request:

```text
title:
feat: add legacy-compatible WMA quant USD allocation
```

Suggested body:

```text
## Summary
- migrate the weighted-momentum/WMA quant/USD allocation as the fourteenth renewal target
- freeze a 3,897-row source-derived compatibility oracle with provenance/checksum
- implement target-local WMA policy semantics while reusing usd_quant_accounting
- preserve literal term-wise WMA binary64 behavior, zero endpoint 1/12, and uncapped weight 1
- extend shared-accounting regression coverage to four policy consumers
- synchronize architecture, data-flow, migration, validation, and worklog documentation

## Validation
- WMA focused tests: 10 passed in 0.47s
- shared-accounting regression: 4 passed in 0.58s
- full repository: 161 passed in 2.75s
- Ruff: All checks passed!
```

Gate G status: **PR READY**. Pull request 생성은 explicit external action이므로 이 documentation step에서는 수행하지 않는다.

### 24.12 Pull request 생성 — PR #11

PR #11을 2026-10-02 18:46:20 KST에 생성했다.

```text
PR: #11
title: feat: add legacy-compatible WMA quant USD allocation
head: renewal/pr10-closure-target14-wma@7cf81cfcd68df34625725052af77ae798362ea5f
base: main@900e6a39119cfc1b247ec6449ba3b561d0db2e87
state: open
draft: false
merged: false
changed files: 17
commits: 9
```

PR scope는 Gate G에서 review한 branch 범위와 일치한다. WMA source-derived oracle/provenance, target-local compatibility implementation, shared-accounting regression 확장, synchronized canonical/operational documentation을 포함한다.

현재 pull request는 **open / not merged** 상태다. Merge는 integration review 이후 별도 explicit authorization이 필요한 external action으로 유지한다.

다음 작업은 PR #11의 state/check/mergeability를 검토하고, integration review가 clean하면 merge 전에 explicit authorization을 받는 것이다.

### 24.13 PR #11 integration review

PR-creation documentation commit으로 head branch가 갱신된 뒤 현재 PR state를 다시 확인했다.

```text
PR: #11
state: open
draft: false
merged: false
mergeable: true
head: renewal/pr10-closure-target14-wma@db59306fe8e99b119fa1497cb827f40fb52eaf59
base: main@900e6a39119cfc1b247ec6449ba3b561d0db2e87
changed files: 17
commits: 10
```

현재 head에 대한 GitHub-hosted automated check evidence:

```text
combined commit statuses: 0
pull-request workflow runs: 0
```

해석:

- GitHub가 PR을 mergeable로 보고함;
- merge conflict 보고 없음;
- 현재 head에 GitHub-hosted CI/status gate가 존재하지 않음;
- executable acceptance는 validation section 51의 USER-VERIFIED Gate F evidence가 authoritative하다.

Integration review 결과: **CLEAN / READY FOR MERGE AUTHORIZATION**.

이번 review에서는 merge를 수행하지 않는다. Merge는 별도의 explicit authorization이 필요한 external action이다.

### 24.14 Main integration closure — PR #11

PR #11 `feat: add legacy-compatible WMA quant USD allocation`을 2026-10-02 18:51:27 KST에 `main`으로 merge했다.

Integration identity:

```text
head: renewal/pr10-closure-target14-wma@89cc8e07a1e8d2168ced4a1d323fc9387f614e37
merge 전 base: main@900e6a39119cfc1b247ec6449ba3b561d0db2e87
merge commit: d4627aa1ee2d4ec96330bb21aa051889d67d05de
```

Merge에 승계된 executable acceptance:

```text
WMA focused tests: 10 passed in 0.47s
shared-accounting regression: 4 passed in 0.58s
complete repository: 161 passed in 2.75s
Ruff: All checks passed!
```

14번째 target 최종 상태:

- Gate A: COMPLETE
- Gate B: COMPLETE
- Gate C: COMPLETE
- Gate D: COMPLETE
- Gate E: IMPLEMENTED
- Gate F: PASS
- Gate G: COMPLETE
- main integration: COMPLETE

이 closure record 자체는 post-merge production code를 변경하지 않는다. Merge된 head는 integration 전에 review하고 USER-VERIFIED한 exact branch head이므로 merge 이후 executable suite를 재실행하지 않았다.

Weighted-momentum/WMA quant/USD allocation은 이제 `main`에 통합 완료됐다. 별도 `SmallMT.csv` dollar-market-timing policy는 future migration candidate로 남는다.

다음 작업은 Gate A inventory로 돌아가 remaining evidence-backed candidate 중 15번째 migration target을 선정하는 것이다.



## 25. 15번째 migration target — SmallMT 달러 마켓타이밍

### 25.1 Gate A 선정

15번째 target은 legacy notebook cell 10 / `#달러 마켓타이밍`의 `SmallMT.csv` 기반 dollar-market-timing policy다.

Gate A 선정: **COMPLETE**.

### 25.2 Gate B source/data-flow trace

Full source-derived replay:

```text
rows                                 3,897
month transitions                       189
ordinary-branch zero-stock rows       1,085
intra-month USD buys                      83
stop-trigger rows                        321
nonzero-position stop rows               103
same-row buy -> liquidation               83
negative-USD-holding rows                  3
final Asset                     600,856,828 KRW
legacy MDD                          -13.85%
legacy CAGR               0.17088782893922638
daily population std      0.0037733967293719795
```

Entry-DMA -3% stop은 trigger되지 않고 observed stop trigger는 모두 running-DMA -3.5% condition에서 발생한다. 이는 observed as-is semantics일 뿐이며 Gate B에서는 keep/fix/redesign 결정을 하지 않는다.

### 25.3 Current boundary

기존 `usd_quant_accounting` monthly rebalance arithmetic은 관련되어 있지만 ordinary-row `mark_accounting_state(...)`의 direct reuse는 아직 확립되지 않았다. 이 helper는 target-local entry/stop logic보다 먼저 DMA를 mark하기 때문이다.

```text
Gate A: COMPLETE
Gate B: COMPLETE
Gate C: NEXT
Gate D: NOT STARTED
Gate E: NOT STARTED
Gate F: NOT STARTED
Gate G: NOT STARTED
```

다음 작업은 provenance/checksum을 갖는 deterministic 3,897-row source-derived full-state oracle을 freeze하여 divergence를 localize할 수 있게 하는 것이다.


### 25.4 Gate C baseline frozen

Gate C를 완료했다.

```text
fixture: tests/fixtures/usd_quant_smallmt/expected_states.csv
rows: 3,897
Git blob: 784a49c56e9f5d967238b677d2aeb1346099d354
SHA-256: 99dc63929c2e7629b509e21338dae7654856c87ebc128788d0dbb6a99fe6a5a6
metadata: tests/fixtures/usd_quant_smallmt/metadata.json
```

Frozen oracle에는 monetary row state뿐 아니라 entry/stop/liquidation intermediate state도 포함되어 future implementation이 final portfolio value만 비교하지 않고 first semantic divergence를 찾을 수 있다.

Frozen boundary에는 SmallMT entry 83회, stop-trigger row 321개, monetary liquidation 103회, same-row entry/liquidation 83회, negative-USD-holding row 3개, final Asset `600856828`, MDD `-13.85%`, CAGR `0.17088782893922638`, daily population std `0.0037733967293719795`가 포함된다.

Gate C는 observed behavior만 freeze한다.

**다음 gate: Gate D — 구현 전에 preserve/fix/redesign/defer semantics를 분류한다.**


### 25.5 Gate D classification — KEEP WITH FIX

사용자가 corrected semantics(option B)를 선택했다.

- **KEEP SEMANTICS / REIMPLEMENT:** input/alignment, initialization, fixed 50:50 role, SmallMT entry signal, fee, open/close timing, stop threshold, row 시작 시 보유 position의 previous-mark stop timing, legacy-style metric.
- **KEEP WITH FIX:** same-row entry/liquidation과 negative USD holdings.
- **REDESIGN:** notebook/pandas/path/print mechanics를 typed target-local implementation으로 교체.
- **DEFER:** generic execution/portfolio/stop abstraction, canonical performance metric, upstream SmallMT production semantics.

Shared compatibility accounting kernel은 변경하지 않는다. Gate D는 **COMPLETE**다. Gate E에서 target-specific corrected slice를 구현한다.


### 25.6 Gate E implementation

구현:

```text
src/stockexercise/usd_quant_smallmt.py
src/stockexercise/usd_quant_smallmt_csv.py
tests/test_usd_quant_smallmt.py
tests/test_usd_quant_smallmt_regression.py
```

Implementation은 Gate D corrected contract를 따르며 corrected accounting 전체를 target-local로 유지한다. Existing shared compatibility accounting code는 변경하지 않았다.

Current status:

```text
Gate A: COMPLETE
Gate B: COMPLETE
Gate C: COMPLETE
Gate D: COMPLETE
Gate E: IMPLEMENTED
Gate F: PENDING
Gate G: NOT STARTED
```

다음 작업은 SmallMT focused test, corrected full-oracle regression, complete repository pytest, Ruff 실행이다.


### 25.7 Gate F executable acceptance

USER-VERIFIED acceptance:

```text
focused SmallMT: 4 passed in 0.24s
complete repository: 165 passed in 2.59s
Ruff: All checks passed!
```

Current status:

```text
Gate A: COMPLETE
Gate B: COMPLETE
Gate C: COMPLETE
Gate D: COMPLETE
Gate E: IMPLEMENTED
Gate F: PASS
Gate G: NEXT
```

Corrected 3,897-row path가 executable acceptance를 통과했고 repository regression도 clean하다. 다음 작업은 Gate G documentation/handoff 및 final branch-vs-main integration review다.


### 25.8 Gate G final branch review

Final branch-vs-main tree review:

```text
base main: d50c84bef9987f984587b8b76cc8ee18d669ee1d
reviewed branch head: 467ef74b5093c7bd09ad3a2a55a6644d1068ceac
changed paths: 22
```

Scope review는 clean하다.

- production addition은 `usd_quant_smallmt.py`와 CSV adapter로 한정;
- 기존 production strategy module 수정 없음;
- `usd_quant_accounting` 변경 없음;
- 나머지 변경은 target fixture/test와 synchronized canonical/operational documentation;
- legacy oracle과 corrected oracle은 분리 유지;
- Gate F USER-VERIFIED acceptance: focused 4 passed, full 165 passed, Ruff clean.

Integration review 결과: **CLEAN / PR READY**.

Branch 기준 Gate G documentation/handoff를 완료했다. Pull-request 생성과 merge는 별도 external action으로 남는다.


### 25.9 Pull request 생성 및 integration review — PR #12

2026-10-06 PR #12를 생성했다.

```text
PR: #12
title: feat: add corrected SmallMT dollar market timing
head: renewal/target15-dollar-market-timing-gate-b@c815d8ef0c9100ae54e2e63a34b3bc9e9418240a
base: main@d50c84bef9987f984587b8b76cc8ee18d669ee1d
state: open
draft: false
changed files: 24
commits: 10
```

생성 직후 GitHub가 일시적인 non-mergeable snapshot을 반환했지만 PR을 직접 다시 읽은 결과:

```text
mergeable: true
mergeable_state: clean
rebaseable: true
comments: 0
review comments: 0
reviews: 0
review threads: 0
combined commit statuses: 0
pull-request workflow runs: 0
```

해석:
- merge conflict 보고 없음;
- PR scope는 예상한 target-local production code, fixture/test, synchronized documentation으로 구성됨;
- reviewed head에 GitHub-hosted CI/status gate가 없음;
- executable acceptance는 USER-VERIFIED Gate F evidence인 focused 4 passed, full 165 passed, Ruff clean이 authoritative함.

Integration review 결과: **CLEAN / READY FOR MERGE AUTHORIZATION**.

이번 review에서는 merge하지 않는다. Merge는 별도 explicit authorization이 필요한 external action이다.


### 25.10 Main integration closure — PR #12

PR #12를 2026-10-06 `main`에 merge했다.

```text
PR: #12
title: feat: add corrected SmallMT dollar market timing
merged head: 8398af6bb099bc5a5c2e634292b4b7f8a410c1ad
previous main: d50c84bef9987f984587b8b76cc8ee18d669ee1d
merge commit: 716f9100f58e0ac839cb6856f0d328fc36084af4
```

Merged head는 merge 직전 integration review에서 확인한 exact branch head다. Integration에 승계된 USER-VERIFIED executable acceptance:

```text
focused SmallMT: 4 passed in 0.24s
complete repository: 165 passed in 2.59s
Ruff: All checks passed!
```

15번째 target 최종 상태:

- Gate A: COMPLETE
- Gate B: COMPLETE
- Gate C: COMPLETE
- Gate D: COMPLETE — KEEP WITH FIX
- Gate E: IMPLEMENTED
- Gate F: PASS
- Gate G: COMPLETE
- main integration: COMPLETE

이 closure record는 production code를 변경하지 않는다. Merge된 head가 exact USER-VERIFIED head이므로 merge 이후 suite를 재실행하지 않았고, 이번 post-merge commit은 documentation만 변경한다.

이번 integration 이후 2026-09-28 backlog에서 explicit `MIGRATE` label을 유지하는 candidate는 없다. 다음 작업은 remaining `INSPECT` 6개 family에 대해 Gate A를 다시 열고, 16번째 migration target으로 승격할 항목이 있는지 판단하는 것이다.


## 26. 16번째 migration target — portfolio allocation / constrained random-search optimizer

### 26.1 Gate A 선정

Selected target:

```text
legacy family:
실험용/변동성돌파/포트폴리오 이론.ipynb

legacy revision:
7574aea6b09207b9704261338c3da10071d9cc95

notebook blob:
63e686139055ccc3ea72d785dd07a5648029800a

primary cell:
0 / id ed439de7
```

선정 근거:

- 기존 renewal module에 없는 독립 portfolio-construction semantics가 있다.
- archived subtree에 representative strategy-equity input workbook이 존재한다.
- acquisition/reporting helper가 아니라 explicit risk/return constrained search role을 가진다.
- 다른 remaining INSPECT family는 archival/helper 성격이 강하거나 safe target promotion에 필요한 execution/baseline evidence가 아직 부족하다.

Primary cell의 observed role:

```text
strategy-equity workbooks
  -> hyperspherical parameterization 기반 random non-negative weight 생성
  -> portfolio equity synthesis
  -> daily population std / CAGR / MDD
  -> hard-coded CAGR floor filter
  -> retained portfolio 중 minimum-risk 선택
```

Selection 시점에 이미 보이는 Gate B risk:

- random seed와 stored output이 없다.
- exact historical input combination이 고정되어 있지 않다.
- input workbook 간 positional row alignment를 가정한다.
- initial capital과 CAGR floor가 hard-coded다.
- notebook의 여러 variant/cell에서 trial count와 threshold가 다르다.
- 따라서 primary cell은 아직 reproducible compatibility oracle이 아니다.

Gate A: **COMPLETE**.

다음 작업은 portfolio-optimizer source variant와 representative input workbook을 Gate B에서 deep
trace하여, Gate C faithful baseline을 만들 수 있는지 또는 Gate D에서 target을 주로 REDESIGN으로
분류해야 하는지를 판단하는 것이다.


### 26.2 Gate B deep trace

Target #16 Gate B를 완료했다.

Primary source는 cell 0 / `ed439de7`로 유지한다. Inspected notebook variant는 서로 interchangeable하지 않다.

- cell 0: primary generic constrained random-search optimizer;
- cell 1: manual fixed-weight evaluator;
- cell 2: inconsistent test variant;
- cell 16: duplicated/unused input과 positional date mismatch가 있는 hard-coded experiment.

As-is role:

```text
ordered strategy-equity curves
  -> source-form random non-negative allocation 1,751개
  -> static portfolio-equity combination
  -> CAGR / unannualized daily std / MDD
  -> CAGR >= 0.543 filter
  -> minimum daily-std candidate
  -> replay/plot용 asymmetric 3-decimal weight truncation
```

아직 Gate D classification을 하지 않은 material source defect/ambiguity:

- seed 및 stored selected output 없음;
- input 간 date alignment 없음;
- positional `Asset` access;
- order-biased random sampler;
- exact historical ordered input set 부재;
- final rounded portfolio와 printed risk/MDD가 계산된 weight vector가 서로 다름;
- rounded portfolio에서 CAGR constraint 재검사 없음;
- qualifying candidate 0개일 때 uncaught failure.

Archived 4-ETF result workbook은 generated filename endpoint가 모두 2022-01-03~2023-05-16이므로 future characterization set 후보로 사용할 수 있다. 그러나 historical run의 exact input이었다는 증거는 아니다.

**Gate B: COMPLETE. Gate C: NEXT.**

Gate C에서 source invariant를 freeze하고 representative replay를 만든다면 chosen input order와 seed를 historical provenance가 아닌 characterization parameter로 명시해야 한다.


### 26.3 Gate C characterization baseline design

Historical selected portfolio를 복구할 수 없으므로 Gate C에서 임의의 결과를 과거 결과라고 만들지 않는다.

Committed replay procedure:

```text
tests/fixtures/portfolio_optimizer/build_fixture.py
```

Representative characterization은 archived 4-ETF family, explicit input order, seed `0`, source
trial count `1751`, source CAGR floor `0.543`, initial Asset `250000`을 사용한다.

Builder는 replay 전에 exact calendar를 검증하고 normalized input, 모든 trial metric, rounded
selected-equity state, SHA-256 metadata를 생성한다.

**Baseline-design commit 시점 Gate C: IN PROGRESS.** Generated fixture 생성과 readback closure는
section 26.4에 기록한다.


### 26.4 Gate C characterization baseline closure

Deterministic characterization replay를 생성하고 readback 검증까지 완료했다.

Frozen characterization evidence:

```text
calendar rows: 338
trial rows: 1751
eligible candidates: 1661
selected trial: 339

full-precision selected weights:
[0.4505739651762505,
 0.21484883886081071,
 0.2718084908936947,
 0.06276870506924413]

full-precision selected result:
Asset 468575
CAGR 0.5847926068661335
daily std 0.009319908230117203
MDD -8.31%

rounded replay result:
Asset 468790
CAGR 0.5853255350631232
daily std 0.009321705134135804
MDD -8.29%
```

Exact archived workbook 4개의 blob과 raw SHA-256을 fixed legacy revision에서 다시 검증했다.
Generated CSV byte count와 SHA-256은 `metadata.json`과 일치하며 normalized calendar는 strict
increasing, unique하다.

이 baseline은 characterization-only다. Historical selected-weight equivalence를 확립하지 않으며,
observed sampling distribution, positional alignment, rounding, hard-coded threshold, failure
behavior를 preserve할지도 아직 결정하지 않는다.

**Gate C: COMPLETE. Gate D: NEXT.**

Gate D에서 observed defect/ambiguity를 분류하고 renewal production module을 추가하기 전에 가장
작은 evidence-backed implementation contract를 정의한다.


### 26.5 Gate D migration decision — explicit redesigned constrained search

Gate D에서는 source evaluator semantics와 optimizer를 non-reproducible, order-biased 또는 내부적으로
불일치하게 만드는 부분을 분리해 분류한다.

#### KEEP SEMANTICS / REIMPLEMENT

다음 source semantics는 target-local portfolio-evaluation contract로 유지한다.

- input은 precomputed strategy-equity curve다.
- candidate weight는 non-negative이고 합이 1이다.
- candidate 하나는 전체 date range에 대한 static allocation 하나를 뜻한다.
- portfolio equity는 explicit `initial_asset`에서 시작한다.
- 이후 각 row의 composite equity는
  `int(sum(weight[i] * curve[i].asset[row]))`이며 source integer truncation을 유지한다.
- daily return은 adjacent simple return이다.
- risk objective는 daily return의 unannualized population standard deviation이다.
- eligibility는 `CAGR >= cagr_floor`이다.
- eligible candidate 중 daily population std가 최소인 candidate를 선택한다.
- CAGR는 calendar-day span / 365를 사용한다.
- MDD는 diagnostic metric이며 기존 shared running-peak / two-decimal convention을 사용한다.
- portfolio layer에서 새로운 fee, slippage, financing, turnover, leverage, rebalance model을 추가하지 않는다.

기존 shared `calendar_cagr`와 `running_peak_mdd`는 observed target formula와 일치하므로 재사용을
승인한다.

#### REDESIGN — random sampler

Legacy hyperspherical-angle sampler는 보존하지 않는다.

검증된 source evidence에서 four-input case의 expected candidate weight는 input position별
`0.5 / 0.25 / 0.125 / 0.125`다. File order는 interactive input으로 들어오며 position별로 서로
다른 prior를 의도했다는 evidence가 없다.

따라서 renewal target은 다음 explicit exchangeable simplex distribution을 사용한다.

```text
u_i = random.Random(seed).random()
e_i = -log1p(-u_i)
weight_i = e_i / sum(e)
```

각 candidate의 모든 coordinate에 같은 규칙을 적용한다. Python standard library만으로 구현하는
standard Dirichlet(1, ..., 1) construction이며 모든 coordinate가 같은 marginal distribution을
가지므로 systematic position preference가 없다.

이는 deliberate **REDESIGN**이다. Uniform-simplex sampler가 historical intent였다고 주장하지 않는다.
Finite seeded run은 exact input order를 run identity의 일부로 여전히 포함하지만 sampling
distribution 자체는 exchangeable하다.

#### REDESIGN — input/alignment contract

Legacy row-position alignment를 explicit curve contract로 대체한다.

Gate E는 다음을 요구한다.

- curve 최소 2개;
- 각 curve name은 non-empty이며 unique;
- curve마다 observation 최소 2개;
- 모든 curve의 date vector exact equality;
- date strict increasing / unique;
- 모든 asset value positive / finite;
- 모든 curve의 첫 asset은 `config.initial_asset`와 일치;
- calendar mismatch, length mismatch, duplicate/non-monotonic date, non-finite/non-positive value,
  initial-capital mismatch는 explicit failure.

첫 Gate E slice에서는 서로 다른 starting capital을 자동 rescale하지 않는다. 해당 policy를
정당화하는 inspected legacy behavior가 없으므로 automatic rescaling은 defer한다.

#### DROP from financial state — asymmetric post-selection rounding

Source는 selected weight 중 첫 `n-1`개를 3 decimal로 downward truncation하고 마지막 input에
residual을 몰아준 뒤 second portfolio를 replay한다. 그러나 printed risk/MDD는 original
full-precision candidate를 계속 가리켜 서로 다른 두 portfolio를 하나의 result처럼 노출한다.

Gate E에서는 이 post-selection mutation을 financial calculation에서 제거한다.

- selected weight는 full precision 유지;
- selected equity와 모든 reported metric은 동일한 weight vector에서 계산;
- display rounding 때문에 마지막 curve에 residual을 강제로 배정하지 않음;
- optional human-facing decimal formatting은 Gate E core 밖이며 result를 mutate할 수 없음.

Gate C rounded replay는 historical characterization evidence로만 유지한다.

#### REDESIGN — hard-coded parameters and randomness

Source literal은 explicit immutable target-local configuration으로 바꾼다.

```text
PortfolioSearchConfig
  seed: int                         # required; historical default 없음
  trials: int = 1751
  cagr_floor: float = 0.543
  initial_asset: int = 250000
```

Validation:

- `trials >= 1`;
- `cagr_floor` finite;
- `initial_asset > 0`;
- 모든 run에서 `seed` explicit 제공.

Seed `0`은 Gate C characterization seed일 뿐 recovered legacy parameter나 투자 recommendation이
아니다.

#### KEEP WITH FIX — zero eligible candidates

Financial meaning은 계속 “feasible portfolio를 찾지 못함”이지만 legacy의 uncaught empty-list
failure를 deterministic domain error로 바꾼다.

```text
NoEligiblePortfolioError
  trials
  cagr_floor
  max_sampled_cagr
```

Gate E는 sampled candidate가 floor를 하나도 통과하지 못하면 이 error를 raise해야 한다.
Unconstrained best candidate를 대신 선택하거나 floor를 낮춰서는 안 된다.

#### REDESIGN / DROP — notebook mechanics

Pandas/NumPy/Plotly dependency, `input(...)` prompt, Excel path coupling, plotting, console print,
exploratory scatter/list state를 calculation core로 옮기지 않는다. Production module은 기존
`stockexercise.metrics` 재사용을 제외하면 standard-library only로 유지한다.

#### DEFER / NOT APPROVED

16번째 Gate E slice 범위 밖:

- random search를 대체하는 deterministic/global optimization;
- covariance matrix, Sharpe ratio, turnover-aware, mean-variance objective;
- short weight, leverage, long-only simplex 밖의 weight;
- 서로 다른 initial capital curve의 automatic normalization;
- generic project-wide portfolio/optimizer framework;
- persistence/reporting UI와 display-rounding helper;
- redesigned sampler가 historical selected portfolio를 재현한다는 claim.

#### Approved Gate E target

Target-local module:

```text
src/stockexercise/constrained_portfolio_search.py

PortfolioSearchConfig
PortfolioEquityCurve
PortfolioSearchCandidate
PortfolioSearchPoint
PortfolioSearchResult
NoEligiblePortfolioError
run_constrained_portfolio_search(...)
```

Frozen matrix-shaped normalized input을 위한 optional CSV boundary:

```text
src/stockexercise/constrained_portfolio_search_csv.py
load_constrained_portfolio_search_csv(...)
```

이 naming은 canonical/project-wide “portfolio optimizer”라고 과장하지 않고 constrained
random-search slice임을 명시한다.

**Gate D: COMPLETE. Gate E: NEXT.**


### 26.6 Gate E 구현 — Gate F 검증 전

Target-local `src/stockexercise/constrained_portfolio_search.py` 구현과 focused/regression test,
독립된 renewal seed-0 acceptance reference를 준비했다.

구현은 Gate D에서 승인한 Dirichlet(1,...,1) 분포, calendar/초기 자본의 exact 검증,
source integer composite equity·daily-return population std·CAGR·MDD convention,
full-precision selected weight, 명시적인 `NoEligiblePortfolioError` 진단을 따른다.

현재 상태는 **IMPLEMENTED — GATE F PENDING**이며 `validated`가 아니다. 기존 Gate C의
`input.csv`, `expected_trials.csv`, `expected_selected_equity.csv`, `metadata.json`은 변경하지 않았다.
새 reference는 과거 실행의 복원이 아니라 별도의
`tests/fixtures/portfolio_optimizer/renewal_acceptance_seed0.json`이다.

다음 단계는 사용자 노트북에서 focused/full pytest와 Ruff, acceptance readback/reconciliation을
수행한 뒤 Gate G를 진행하는 것이다.

### 26.7 Gate F 검증 및 Gate G handoff 준비

Target #16 Gate E는 `stockexercise.constrained_portfolio_search`에 구현했다. 최초 equity path
불일치를 확인한 후 별도 redesigned acceptance reference를 정정했다. 승인된 Gate D 계약은
변경하지 않았으며 불변인 Gate C characterization fixture도 수정하지 않았다.

Gate F: **PASS, 사용자 검증** (2026-10-26): 전체 pytest `195 passed in 3.70s`,
Ruff `All checks passed!`, `git diff --check` 출력 없음.
정정 과정과 검증 근거는 `docs/validation.ko.md` 60.6–60.7절에 기록했다.

Gate G: **IN PROGRESS**. 영문·국문 canonical documentation과 work log handoff를
정리하고 있다. 현 단계에서는 target #16을 아직 commit/push하거나 `main`에 통합하지 않았다.
Dirichlet sampler 변경은 의도적 비호환성으로, 과거의 실제 selected portfolio 복원은 아니다.

다음 단계: 로컬 working tree diff 및 stage 대상 검토 후 reviewable branch commit 준비.

### 26.8 Gate G branch handoff — 구현 Push 완료, PR 대기

16번째 target 구현 및 영문·국문 handoff 문서는 2026-10-26
`renewal/target16-portfolio-optimizer-gate-b` 브랜치에 커밋·Push되었다.
구현 커밋은 `c4bf655133369ad2430288614fe4b1be8c396889`이다.
후속 문서 커밋 전 원격 readback 기준 `main`보다 22 commit 앞서고 0 commit 뒤처져 있으며,
Gate A–G 전체 변경 파일은 27개다. 당시 이 target의 open PR은 없었다.

Gate F 근거는 GitHub CI가 아닌 **사용자 로컬 실행**이다: `195 passed in 3.70s`,
Ruff `All checks passed!`, Git 공백 검사 통과. GitHub Actions 실행 및 보고된
commit check는 없었다. Gate C characterization fixture는 수정하지 않았고,
별도의 seed-0 renewal acceptance는 역사적 실행 복원이 아닌 승인된 redesign 결과다.

Gate G 영문·국문 문서 및 브랜치 handoff: **COMPLETE**.
PR 생성·검토, merge 승인, `main` 통합: **PENDING**.
다음 작업: `base=main`, `head=renewal/target16-portfolio-optimizer-gate-b`로
PR을 생성한 뒤 변경 범위·mergeability·available check를 검토하고 merge는 별도 승인한다.

### 26.9 PR #13 main 통합 종료 기록

PR #13 `feat: add validated constrained portfolio search`는 2026-10-26 13:59:39 KST에
`main`으로 병합되었다. GitHub에서 확인한 통합 근거:

```text
PR: #13
state: closed
merged: true
reviewed head: 107730095f71cb96a3a98678958301d14b980761
merge commit: 75b2875c07bfea5dd7eec1f095d9d3aafd68b004
previous main: 4a2cd2770c8dc683cd358f309024467f3ddc1327
changed files: 27
```

Gate D 승인 target-local Dirichlet 탐색, 별도 Gate C characterization, 정정된
seed-0 renewal acceptance가 `main`에 통합되었다. Gate F는 병합 **이전** 소스
브랜치에서 사용자 로컬 검증을 통해 **PASS** (`195 passed in 3.70s`, Ruff 통과,
Git 공백 검사 통과)였다. 병합 후 `main`에서의 별도 pytest/Ruff 또는 GitHub CI
통과 기록을 주장하지 않는다. Gate G 코드·브랜치 handoff: **COMPLETE**;
`main` 통합: **COMPLETE**. 이번 문서-only closure는 승인된 금융 semantics나
불변 Gate C fixture를 수정하지 않는다. 다음 작업: `main`에서 이번 closure 문서
변경을 검증·커밋한 다음 Gate A로 복귀하여 다음 evidence-backed target을 선정한다.
