# 백테스트 가정

[English version](backtest-assumptions.md)

## 1. 범위와 상태

전략별 백테스트 가정을 기록합니다. 1~13절은 KFAC에 관한 내용입니다. [실행 예제](../examples/review_backtests.py)의 SmallMT는 25절, 포트폴리오 표본추출은 26.7절에서 다룹니다.

KFAC 현황

- migration target: `stockexercise-legacy/KFAC/백테스트.py`
- legacy revision: `7574aea6b09207b9704261338c3da10071d9cc95`
- Gate C reference: `docs/validation.md`에서 검증 완료
- Gate D decision: 첫 slice는 **legacy-compatible reimplementation**
- implementation status: **implemented 및 frozen compatibility baseline 기준 Gate F 검증 완료**

이 가정들은 첫 KFAC slice의 compatibility를 정의한다. 프로젝트의 미래 canonical live-trading model로 자동 승인되는 것은 아니다.

## 2. Data 및 calendar 가정

검증된 baseline input은 `20170925`부터 `20230612`까지 모든 calendar day에 대해 한 row를 가진다.

Compatibility slice에서는:

- row order를 chronological로 명시한다;
- duplicate date는 first match로 조용히 처리하지 않고 invalid input으로 본다;
- verified fixture에는 missing calendar day가 없다;
- legacy worksheet에는 timezone이 encode되어 있지 않다;
- exchange trading calendar를 적용하지 않는다;
- upstream adjustment/provider policy는 알려져 있지 않다.

미확인 provider/timezone semantics는 limitation으로 유지하며 추정하지 않는다.

## 3. Price 및 signal convention

Strategy feature:

`SMA_t = mean(close_{t-4}, ..., close_t)`

이며 five-row window를 사용한다.

Signal convention:

- portfolio가 flat이고 `close_t >= SMA_t`이면 BUY;
- BTC position이 positive이고 `close_t < SMA_t`이면 SELL;
- long/flat state만 허용;
- SELL event에서는 BTC position 전체를 매도.

Warm-up convention:

- 첫 네 row는 signal-valid하지 않다;
- 첫 complete five-row SMA 전에는 거래하지 않는다.

Renewal implementation은 numeric zero sentinel 대신 warm-up validity를 명시적으로 표현하되 결과는 동일하게 유지해야 한다.

## 4. Execution timing 및 price

Legacy-compatible slice에서는 same-row `close`를 다음에 모두 사용한다.

- signal evaluation;
- BUY execution;
- SELL execution;
- mark-to-market valuation.

이 convention은 regression compatibility를 위해서만 보존한다.

실제 주문 시점을 가정하면 optimistic하거나 look-ahead-sensitive할 수 있다. 프로젝트는 same-close execution을 미래 canonical execution policy로 승인하지 않았다. 더 realistic한 execution rule은 별도 migration decision으로 defer한다.

## 5. Transaction cost 및 market friction

Compatibility fee:

`F = 0.0005`

적용 방식:

- BUY cash 감소: `trade_notional * (1 + F)`;
- SELL cash 증가: `BTC_units * close * (1 - F)`.

Compatibility slice에서는 다음 추가 비용을 0으로 둔다.

- bid/ask spread;
- slippage;
- market impact;
- financing cost;
- borrow cost.

Shorting과 leverage는 허용하지 않는다.

이러한 생략은 historical simplification이며 live execution quality에 대한 주장이 아니다.

## 6. Capital 및 position sizing

Baseline configuration:

- initial cash: `250000`;
- fixed BUY notional: `100000`.

BUY notional은 current portfolio equity에 따라 scale되지 않는다.

Compatibility slice에서는 이 값을 hidden constant가 아니라 explicit configuration으로 만들되 baseline value와 behavior는 유지한다.

## 7. Portfolio accounting

State는 cash와 BTC units로 구성한다.

BUY:

`cash <- cash - 100000 * (1 + F)`

`BTC <- 100000 / close`

SELL:

`cash <- cash + BTC * close * (1 - F)`

`BTC <- 0`

Row equity:

`equity = round(cash + BTC * close, 2)`

Open BTC가 존재하면 same-row close로 mark한다.

Legacy algorithm은 final row에서 forced liquidation하지 않으며 open ending position에 hypothetical final exit fee를 차감하지 않는다. 검증된 Gate C baseline은 실제로 flat으로 종료한다.

## 8. Numerical precision 및 rounding

Compatibility slice에서는 verified baseline에 필요한 legacy numerical behavior를 보존한다.

- cash와 BTC state는 floating-point value를 유지;
- 표시/저장하는 row equity는 소수점 둘째 자리로 round;
- running drawdown 계산에도 이 rounded equity를 사용.

Future project-wide precision/accounting policy가 이 규칙을 바꾸려면 explicit migration decision과 validation baseline이 필요하다.

## 9. Drawdown convention

Rounded equity series에 대해 running peak를 추적한다.

Per-row drawdown:

`100 * (equity - running_peak) / running_peak`

MDD는 관찰된 가장 negative한 drawdown percentage이며, 새로운 worst value를 기록할 때 소수점 둘째 자리로 round한다.

Verified baseline MDD:

`-14.48%`

## 10. CAGR convention

Elapsed time:

`period_years = (last_date - first_date).days / 365`

CAGR:

`(final_equity / initial_cash) ** (1 / period_years) - 1`

Verified baseline:

`0.2258095453047788`

Legacy CAGR 계산에는 benchmark 또는 risk-free rate가 들어가지 않는다.

## 11. Output compatibility

Core compatibility는 legacy presentation side effect가 아니라 financial value로 정의한다.

첫 renewal slice는 다음을 재현해야 한다.

- representative SMA value;
- BUY/SELL event date 및 price;
- representative transition의 cash/BTC state;
- full 2,087-row equity path;
- final equity `800356.55`;
- CAGR `0.2258095453047788`;
- MDD `-14.48%`.

Reusable core는 다음을 재현할 필요가 없다.

- machine-specific working directory;
- mandatory console formatting;
- mandatory interactive plotting;
- mandatory Excel persistence;
- implicit pandas index output.

## 12. Known limitation 및 deferred policy

다음은 아직 미확인이다.

- original data provider;
- source timezone convention;
- historical dependency version;
- same-close execution이 deliberate했는지 여부;
- future canonical execution timing;
- future project-wide monetary precision/rounding policy.

이 unknown은 inspected semantics와 reference output이 재현 가능하므로 legacy compatibility를 막지는 않는다. 다만 realism 및 live-trading applicability에 대한 주장은 제한한다.


## 13. 현재 renewal implementation

현재 compatibility slice는 다음 코드에 구현되어 있다.

- `src/stockexercise/kfac.py`
  - `KFACConfig`
  - `KFACPrice`
  - `run_kfac_backtest`
  - row/trade/result state object
- `src/stockexercise/kfac_csv.py`
  - normalized `Date,close` CSV input adapter

구현은 이 문서의 financial assumption을 변경하지 않았다. Same-row close execution, fee, fixed notional, floating-point cash/BTC state, two-decimal row equity, legacy CAGR/MDD convention은 그대로 유지한다.

Normalized input boundary에서는 duplicate 또는 non-monotonic date를 명시적으로 reject한다. 이는 verified baseline의 financial result에는 영향을 주지 않는 Gate D REDESIGN 항목이다.

전체 local pytest suite가 `8 passed in 0.55s`로 통과했으며 full 2,087-row / 500-trade regression이 포함된다. 따라서 이 문서의 compatibility assumption은 첫 KFAC slice에 대해 validated 상태다.


## 14. BTC 변동성 돌파 compatibility assumption

상태:

- Gate B as-is trace: 완료;
- Gate C baseline: `k=0.2` 기준 검증 완료;
- Gate D migration decision: 완료;
- Gate E implementation: implemented;
- Gate F validation: **완료 — pytest 17개 통과 및 Ruff 통과**.

이 target의 첫 renewal slice는 명시적인 **legacy-compatibility slice**다. 아래 가정이 future canonical execution 또는 venue rule로 자동 승인되는 것은 아니다.

### 14.1 Input

Compatibility slice는 strictly increasing unique date를 가진 normalized positive integer-KRW OHLC row를 사용한다.

Frozen regression configuration:

- initial cash = `250000`;
- fee = `0.0005`;
- `k = 0.2`;
- date 2017-09-25 ~ 2023-06-12.

### 14.2 Warm-up 및 signal

첫 두 row는 cash-only로 유지한다.

Row 2부터:

```text
target_raw = current_open + k * (previous_high - previous_low)
target = legacy Goal()의 downward grid truncation
entry iff current_high > target
```

Compatibility를 위해 strict inequality를 보존한다.

### 14.3 Legacy price 및 quantity rule

Compatibility slice는 다음을 보존한다.

- `AP()` legacy price-step table;
- `Goal()` downward truncation;
- `5000 / price` 기반 `MinimumOrder(current_open)` quantity-step rule.

이들은 historical rule이다. 별도 검증 없이 current exchange rule로 설명하면 안 된다.

### 14.4 Execution 및 holding period

Previous row에서 BTC를 carry했다면 current-day breakout을 평가하기 전에 current open에서 sell fee를 반영해 먼저 청산한다.

Same-day re-entry는 허용한다.

Breakout condition이 true이면 legacy target-cost 및 quantity-step convention으로 진입하고 current close로 mark한다.

Ordinary holding interval은 entry-day target crossing부터 next-row open liquidation까지다.

Final row는 forced liquidation하지 않는다. Verified baseline은 BTC `0.0285` open position으로 종료한다.

### 14.5 Numerical compatibility

다음 source semantics는 baseline-sensitive하므로 compatibility implementation에서 보존해야 한다.

- `LGoal = int((1 + Decimal(F)) * goal)`;
- legacy quantity step으로 BTC quantity floor;
- `Decimal(Lbudget) * Decimal(LGoal)` 이후 integer cash truncation;
- integer sell-proceeds truncation.

Gate C에서 ordinary floating-point multiplication으로 대체하면 장기 경로에서 integer-KRW divergence가 생길 수 있음을 확인했다.

Implementation은 이를 더 명확한 helper로 encapsulate할 수 있지만 verified baseline은 재현해야 한다.

### 14.6 Equity 및 metrics

Volatility-breakout equity는 metric 계산 전에 2-decimal round하지 않는다.

Shared CAGR/running-peak drawdown function을 사용하려면 기존 KFAC behavior와 volatility-breakout baseline을 모두 보존해야 한다.

Shared metric은 각 strategy가 이미 만든 equity path를 받아야 하며 shared equity-rounding policy를 강제하면 안 된다.

### 14.7 Deferred policy

다음은 명시적으로 deferred 상태다.

- future canonical intraday fill/execution model;
- future canonical exchange tick-size policy;
- future canonical minimum-order/quantity-precision policy;
- project-wide monetary precision/rounding policy;
- generic shared execution/accounting engine;
- optional benchmark/reporting layer.

이 deferred item은 compatibility implementation을 막지 않는다.

## 15. 인버스 ETF compatibility assumption

### 15.1 Input 및 chronology

Frozen inverse fixture는 99-row KOSPI lookback과 301 trading row를 합친 400 aligned row를 가진다. Stored fixture는 reverse chronological이지만 renewal CSV adapter는 core 실행 전에 strictly increasing unique date로 normalize한다.

Compatibility core가 사용하는 field:

- date;
- inverse ETF open;
- inverse ETF close;
- KOSPI open;
- KOSPI close.

KOSPI Small/KOSDAQ Small moving-average 값은 selected cell에서 dead calculation임이 Gate B에서 확인되었으므로 runtime strategy input으로 사용하지 않는다.

### 15.2 Signal compatibility

Legacy `PMA100`은 다음 exact arithmetic을 보존한다.

`sum(previous 99 KOSPI closes) + current KOSPI open / 100`

이는 conventional 100-observation moving average로 해석하지 않는다.

BUY condition은 current-day KOSPI close를 denominator로 사용하면서 execution은 current-day inverse open으로 모델링한다. 이는 look-ahead-dependent legacy behavior이며 historical compatibility를 위해서만 보존한다.

Corrected moving-average formula와 causal signal/execution timing은 별도 validated strategy로 defer한다.

### 15.3 Execution, sizing 및 cost

Compatibility assumption:

- initial cash: KRW 5,000,000;
- BUY price: inverse open < 5,000이면 + KRW 5, 그 외 + KRW 10;
- SELL price: inverse open < 5,000이면 - KRW 5, 그 외 - KRW 10;
- quantity: cash / adjusted BUY price의 integer floor를 사용하는 whole share;
- explicit transaction fee: 없음;
- partial fill, volume, financing, borrow, market impact model 없음.

+/-5/10 rule은 frozen legacy execution convention이며 검증된 current market tick/spread rule이 아니다.

### 15.4 Legacy counter state

Source `HOLDINGLENGTH`는 renewal에서 misleading하지 않도록 `legacy_counter`라는 이름으로 보존한다.

실제 days in position으로 해석하지 않는다.

- flat HOLD에서도 증가;
- BUY signal이 나왔지만 1주도 살 수 없을 때 증가;
- successful BUY에서는 reset하지 않음;
- SELL에서 0으로 reset.

True holding duration으로 재정의하는 것은 deferred 상태다.

### 15.5 Equity 및 final state

Daily equity:

`equity = cash + stock * inverse_close`

Final row에서는 forced liquidation하지 않는다. Validated compatibility baseline:

- cash: `1,650`;
- stock: `1,010`;
- equity / POCKET: `5,501,100`;
- OUTPUTRATE: `10.022%`.

### 15.6 Validation 및 deferred policy

Full inverse state regression은 301 row, BUY 88 / SELL 44 / HOLD 169를 검증한다. Current repository validation:

```text
26 passed in 0.24s
All checks passed!
```

Corrected PMA100, causal timing, true holding duration, canonical spread/slippage/tick policy는 계속 deferred이며 새 explicit baseline이 필요하다.

## 16. 양방향 breakout compatibility assumption

### 16.1 Input contract

Compatibility path는 strictly increasing unique-date order의 frozen normalized 4,717-row leverage/inverse OHLC fixture를 사용한다. Archived synthetic product value는 historical input이며 reconstruction한 market data로 취급하지 않는다.

Source의 skip date 2004-01-02, 2004-01-05도 compatibility contract에 포함한다.

### 16.2 Signal semantics

두 product 모두 `k=0.5`와 integer-truncated OHLC를 사용한다.

Inverse field는 correction하지 않는다. Frozen input의 populated 모든 row에서 inverse high < inverse low이므로 inverse previous-day range는 항상 음수다.

두 product breakout condition이 동시에 true이면 source `if ... elif` 때문에 LONG이 우선한다. Frozen row 48개에 영향을 준다.

### 16.3 Execution 및 bar-path semantics

Carried position은 next row에서 integer-truncated current-day low less `F=0.00153`로 liquidate하고, 같은 daily bar에서 새 breakout entry가 가능하다.

이는 unresolved intraday bar-path ambiguity를 가진 compatibility rule이다. Causal/live-executable model로 표현하면 안 된다.

### 16.4 Decimal/accounting semantics

Compatibility implementation은 Python default와 동등한 precision 28 / ROUND_HALF_EVEN explicit local Decimal context를 사용해야 한다.

Quantity는 `int(Decimal(budget) / Decimal(entry_price))`를 사용한다. 값이 충분히 커지면 precision-28 rounding이 exact integer floor와 달라진다. Frozen path에는 negative residual cash 431건이 있으므로 compatibility code는 이를 허용해야 한다.

Corrected non-negative-cash sizing policy는 deferred다.

### 16.5 Equity 및 metric

End-of-row equity는 selected position을 integer-truncated current close로 mark한다. Final position은 forced liquidation하지 않는다.

Legacy running-peak MDD target은 `-38.78%`다. Shared `running_peak_mdd`는 full regression에서 exact compatibility가 확인될 때에만 사용한다.

Source CAGR는 `2.01` years를 hard-code한다. Compatibility reporting에서는 explicit legacy 이름으로만 노출한다. Correct calendar-span CAGR는 별도 corrected/reporting path다.

### 16.6 Deferred correction

Deferred:
- corrected/reinterpreted inverse high-low semantics;
- causal liquidation/fill timing;
- intraday simultaneous-trigger ordering;
- exact-integer/non-negative-cash accounting;
- correct calendar CAGR;
- synthetic product series upstream reconstruction;
- generic execution/accounting 또는 multi-series alignment engine.

### 16.7 Validation 상태

위 bidirectional compatibility assumption은 current repository 전체 suite에서
검증되었다.

```text
37 passed in 0.43s
All checks passed!
```

4,717-row full regression에서 frozen state path, simultaneous LONG-priority
48건, negative residual cash 431건, Decimal precision-28 behavior, final state,
legacy MDD `-38.78%`, legacy CAGR reporting을 확인했다. 이는 deferred
corrected/live-oriented alternative를 승인한다는 의미가 아니다.


## 17. 다섯 번째 target 관찰 assumption — fixed 50:50 quant/USD path

이 절은 `실험용/달러+퀀트 백테스트_코드만.ipynb` code cell 0의 **Gate B
observed legacy behavior만** 기록한다. 아직 Gate D migration decision이 아니며,
의심스러운 accounting behavior를 보존해야 한다는 의미도 아니다.

### 17.1 Initial state 및 consumed input

- initial portfolio value: KRW 50,000,000;
- nominal initial split: quant sleeve KRW 25,000,000 / FX sleeve KRW 25,000,000;
- FX fee constant: `F = 0.00175`;
- quant sleeve driver: archived `총자산` series;
- archived `남은 현금`은 `TDC`에 할당하지만 selected cell에서 사용하지 않음;
- FX state: integer USD unit `D` + residual KRW `W`.

Loop는 quant-account date 3,897개를 기준으로 진행하며 모든 quant date에 FX row가
있으므로 interpolation이나 forward-fill은 하지 않는다.

### 17.2 FX 초기화 및 mark

2007-01-02에는 USD를 매수하지 않는다. 2007-01-03에는
`(1 + F) * current FX open`으로 integer USD를 매수하고 residual KRW를 남긴다.
FX sleeve는 current FX close로 mark하며 이후 monthly/intra-month path에서는
`DMA`를 integer truncation한다.

### 17.3 Monthly rebalance timing

Source는 `str(date)[4:-2]`로 month를 구한다.
`previous_month < current_month` 또는 `previous_month + current_month == 13`
이면 새 달의 첫 available quant-data row에 rebalance한다. Active span에서
189회이며 USD-buy branch 123회, USD-sell branch 66회다.

### 17.4 Quant-sleeve scaling

Selected cell은 underlying quant position을 재구성하지 않는다. Month transition에서는
이전 달 마지막 `총자산` 대비 current quant-account return을 50% target에
반영하고, intra-month에서는 month-start quant sleeve에 current
`총자산 / month-start 총자산`을 곱한다. 두 계산 모두 integer truncation이다.

### 17.5 Residual-KRW behavior

Sell-side rebalance formula는 residual KRW에서 FX fee를 차감한다. Literal source
path에서 `W`는 2008-12-01 처음 음수가 되고 2,188 row에서 음수다. Final
residual은 약 `-224,341.878429...` KRW다.

Gate B에서는 이를 correct, defect, compatibility requirement 중 어느 것으로도
분류하지 않는다. Gate C source-derived baseline을 동결한 뒤 Gate D에서 결정한다.

### 17.6 Source reporting

2022-10-07 final state:

```text
SMA = 436,851,266 KRW
DMA = 428,638,384 KRW
D = 302,974 USD
W = -224,341.878429... KRW
Asset = 865,489,650 KRW
MDD = -6.35%
```

Source CAGR는 hard-coded `15.76` year exponent를 사용한다. Active span은
5,757일이고 365.25 days/year 기준 약 15.76180698년이므로 `15.76`은 약
0.66일 차이로 active span과 수치상 일치한다. 작성자의 의도는 문서화되어 있지
않다.

이 절의 어떤 항목도 아직 compatibility assumption으로 승인된 것은 아니다.
다음 단계는 Gate C다.


## 18. 다섯 번째 target 승인 compatibility assumption

Gate D는 다음 assumption을 **named `usd_quant_50_50`
legacy-compatibility slice에만** 승인한다.

### 18.1 Input 및 alignment contract

- normalized FX input: date/open/close;
- normalized quant input: date/total asset;
- 각 input 내부 date는 strictly increasing + unique;
- 모든 quant date에 FX row가 존재해야 함;
- extra FX date는 허용하고 state loop에서는 무시;
- interpolation/forward-fill 없음;
- initial quant date는 frozen 2007-01-02 / 2007-01-03 compatibility boundary와
  일치해야 함.

Machine-specific source path, pandas loading, CP949 handling은 renewal core
contract에 포함하지 않는다.

### 18.2 Portfolio state semantics

Compatibility config가 보존하는 항목:

- initial asset KRW 50,000,000;
- nominal quant/FX 50:50 split;
- FX fee `0.00175`;
- integer USD holding;
- binary64 residual KRW;
- current-close FX mark;
- source integer truncation.

Quant sleeve는 archived `TotalAsset`이 drive하는 exogenous equity sleeve다.
Selected cell은 underlying quant holding/cash를 재구성하지 않는다.

### 18.3 Rebalance semantics

이전 quant row와 calendar `(year, month)`가 달라지는 첫 quant-data row에서
rebalance한다. 이는 source의 brittle string/month-list mechanism을 대체하는
승인된 reimplementation이며 frozen rebalance 189회를 모두 재현해야 한다.

Sell quantity의 `ceil`과 fee treatment를 포함한 USD buy/sell formula를
compatibility path에서 보존한다. Negative residual KRW도 frozen behavior이며
intended corrected rule이 입증되지 않았으므로 compatibility에서는 허용한다.

### 18.4 Numerical 및 metric semantics

Python binary64 `float`, `int`, `math.ceil` semantics가 compatibility
boundary에 포함된다. Decimal/exact-rational rewrite는 승인하지 않는다.

Full regression에서 frozen `-6.35%`를 입증할 때 final MDD에 shared
`running_peak_mdd`를 사용한다. Source CAGR는 explicit
`legacy_cagr(years=15.76)`로 유지하며 canonical calendar CAGR는 deferred다.

Regression에서 event/integer field는 exact 비교한다. Floating state field는
`pytest.approx(rel=0, abs=1e-8)`을 사용한다. Arithmetic/order 변화는 잡되
무의미한 binary64 representation noise만 허용하는 tight tolerance다.

### 18.5 Deferred corrected behavior

Compatibility slice 밖으로 deferred:

- non-negative/economically reconciled FX cash-transfer accounting;
- 이 portfolio의 canonical calendar-span CAGR;
- generic portfolio/rebalancing/execution/FX-accounting abstraction;
- frozen source semantics를 넘어서는 50:50 monthly process reinterpretation.

이들은 별도 evidence가 필요하며 결과가 바뀌면 별도 baseline도 필요하다.


## 19. 여섯 번째 target 관찰 assumption — ETF volatility breakout

이 절은 KODEX 반도체 ETF full-period `k=0.2`, notebook cell 2의 **Gate B
observed behavior만** 기록한다. Gate D compatibility decision은 아직 없다.

관찰된 source assumption:

- initial capital KRW 250,000;
- `ETF='네'`, fee `F=0.0000420870`, sell tax `FS=0`;
- representative input에 zero OHLC row 없음;
- ETF legacy price band 전체에서 tick size 5 KRW;
- previous-row high/low와 `k=0.2`로 breakout range 계산;
- strict `current_high > goal` trigger;
- purchase target은 rounded trigger goal보다 5-KRW tick 3개 위이며 이후
  fee/truncation 적용;
- Decimal-based division + integer truncation으로 whole-share sizing;
- carried long은 다음 row open에서 같은 row 재진입 판단 전에 청산;
- current open == current high이면 fee 전 liquidation basis로
  `open - 10 KRW` 사용;
- 새로 진입한 position은 current close로 end-of-row equity mark;
- final position forced liquidation 없음;
- period year는 elapsed days / 365;
- archived output은 final CAGR/MDD scalar를 모든 output row에 broadcast.

Full-path 관찰 결과:

- 4,181 rows;
- entry 2,559;
- 실제 held-position next-row exit 2,558;
- same-row exit/re-entry 1,579;
- held-position `open == high` penalty exit 493;
- final holdings 61,095 shares, cash 25,599 KRW;
- final Asset 1,808,437,599 KRW;
- source CAGR 0.6907810985258158;
- source MDD -19.53%;
- literal replay archived Asset mismatch 0.

이는 characterization fact이며 future semantics 승인 결과가 아니다.


## 20. 여섯 번째 target 승인 compatibility assumption

Gate D는 다음을 **named ETF volatility-breakout legacy-compatibility slice에만**
승인한다.

### 20.1 Input contract

Normalized input:

```text
Date,Open,High,Low,Close
```

승인 behavior:

- strictly increasing unique date;
- integer OHLC;
- source-compatible zero-open / previous-zero-open guard를 표현 가능하게 유지;
- Volume과 unnamed Excel index는 runtime input이 아님.

### 20.2 Signal 및 price-grid semantics

- first two row warm-up/INIT;
- breakout range = previous-row `High - Low`;
- current Open + `k * previous_range`에서 trigger goal 시작;
- default `k=0.2`;
- observed legacy ETF mode에서 5 KRW price step;
- goal을 legacy 5-KRW grid 아래쪽으로 정렬;
- entry basis는 fee/truncation 전 goal + 3 ticks(+15 KRW);
- strict `High > Goal` trigger;
- current-open / previous-open zero guard 보존.

### 20.3 Execution/accounting semantics

- initial cash 250,000 KRW;
- fee rate 0.000042087;
- sell tax 0;
- whole-share quantity;
- source Decimal/float/int operation ordering을 compatibility material로 보존;
- held long은 다음 row에서 entry evaluation 전에 liquidation;
- normal liquidation은 current Open less fee;
- current Open == current High이면 compatibility liquidation에서 fee 전
  `Open - 10 KRW` 사용;
- liquidation 후 same-row re-entry 허용;
- entry holdings는 end-of-row current Close로 mark;
- final open position 강제 liquidation 없음.

`Open == High` penalty를 canonical future execution으로 승인하는 것이 아니다.
이 named compatibility slice에서만 승인한다.

### 20.4 Metric 및 comparison semantics

- final CAGR는 shared `calendar_cagr` 재사용(elapsed days / 365);
- final MDD는 shared `running_peak_mdd` 재사용;
- buy-and-hold는 first/last Close + 동일 calendar CAGR convention의 summary;
- historical per-row CAGR/MDD scalar broadcast는 보존하지 않음.

### 20.5 Architecture boundary

승인된 reuse:

- `stockexercise.metrics.calendar_cagr`;
- `stockexercise.metrics.running_peak_mdd`.

Gate E에서 extraction/reuse하지 않음:

- BTC execution/accounting state machine;
- generic OHLC runtime model;
- generic volatility-breakout signal framework;
- generic benchmark engine;
- generic execution/accounting engine.

추가 concrete case에서 materially identical responsibility가 확인될 때까지
deferred다.

### 20.6 Regression contract

Gate C 4,181-row state fixture를 Gate E/F compatibility source of truth로 사용한다.

Exact row field:

- Date;
- Event;
- Goal;
- EntryPriceBasis;
- ExitPriceBasis;
- TradeQty;
- Cash;
- Holdings;
- Asset;
- RunningPeak;
- WorstMDDPercent.

Summary requirement:

- entry 2,559;
- actual held-position exit 2,558;
- same-row exit/re-entry 1,579;
- `open == high` penalty exit 493;
- final cash 25,599 KRW;
- final holdings 61,095;
- final Asset 1,808,437,599 KRW;
- MDD -19.53%;
- CAGR 0.6907810985258158.

Row-level integer state에 대한 tolerance 완화는 승인하지 않는다.

## 21. 일곱 번째 target 관찰 assumption — TradingView strategy-4 accounting/analytics

상태: **Gate B/C evidence only. Compatibility decision은 아직 승인되지 않았다.**

관찰된 legacy boundary:

- 이 artifact의 input은 이미 계산된 daily account state다:
  `Date / position event / cash / BTC units / BTC price`;
- upstream market-data acquisition, signal generation, exact execution-price
  sourcing, position-sizing logic은 selected workbook의 formula로 존재하지 않으며
  현재 baseline 밖이다;
- active accounting/analytics 기간은 2017-01-01~2023-02-15, 2,237 rows;
- workbook에는 2023-05-31까지 추가 date-only 105 rows가 존재한다.

관찰된 analytics semantics:

```text
Asset             = Cash + BTC * BTCPrice
RunningPeak       = running MAX(Asset)
DrawdownPercent   = 100 * (Asset - RunningPeak) / RunningPeak
RunningMDDPercent = running MIN(DrawdownPercent)
```

관찰된 position-state 특성:

- LONG 172 / CLOSE 171 / NONE 1,894;
- LONG/CLOSE event는 교대로 나타남;
- no-event row에서는 cash와 BTC가 변하지 않음;
- positive BTC holding은 0.05 BTC의 배수.

다음은 **inferred이며 executable contract로 검증되지 않음**:

- 대부분의 trade-state transition은 buy/sell 0.05% fee와 일치;
- 대부분의 entry는 available cash와 0.05-BTC quantity step을 사용한 것으로 보임;
- 예외가 존재하므로 exact execution-price 및 sizing semantics는 미확인.

관찰된 legacy reporting CAGR:

```text
(F2236 / F2)^(1 / 6.01) - 1 = 0.8417149507
```

이 formula는 마지막 active 2023-02-15 Asset이 아니라 2023-02-13 Asset을
참조하고 annualization 기간을 hard-code한다. Gate C는 reporting behavior를
evidence로 freeze할 뿐이며, Gate D에서 preserve/correct/redesign/drop 여부를
결정해야 한다.

## 22. 일곱 번째 target 승인 migration assumption

Gate D는 named `tradingview_strategy4_accounting_analytics` slice에 한하여
다음을 승인한다.

### 22.1 Normalized state input

Runtime input:

```text
Date, Event, Cash, BTC, BTCPrice
```

Compatibility boundary는 stored account state에서 시작한다. 이 slice에서는
market-data, signal, execution, fee, sizing을 복원하지 않는다.

Date는 strictly increasing, unique여야 한다. Event는
`LONG/CLOSE/NONE`이다. Numeric field는 finite, BTC는 non-negative,
BTCPrice는 positive여야 한다. Legacy의 trailing date-only 105 row와 깨진 CSV
action encoding은 runtime semantics가 아니다.

### 22.2 보존하는 accounting/analytics semantics

Row path:

```text
Asset                 = Cash + BTC * BTCPrice
RunningPeak           = running MAX(Asset)
DrawdownPercent       = 100 * (Asset - RunningPeak) / RunningPeak
RunningMDDPercent     = running MIN(DrawdownPercent)
```

Ordinary Python binary64 `float` operation을 위 dependency order로 사용하며
row rounding을 추가하지 않는다.

Existing shared `running_peak_mdd` API는 이 path의 runtime implementation으로
사용하지 않는다. 해당 API는 rounded final summary를 반환하지만 frozen baseline은
unrounded row sequence를 요구한다.

### 22.3 Corrected CAGR reporting

Legacy workbook CAGR는 verified stale reporting formula다.

```text
(F2236 / F2)^(1 / 6.01) - 1 = 0.8417149507
```

Active state가 2023-02-15까지 이어지지만 2023-02-13을 참조하고, active date
span 대신 period를 hard-code한다.

Renewal slice는 summary CAGR라는 역할은 유지하면서 이 reporting defect를
의도적으로 수정한다. Existing shared:

```text
calendar_cagr(first Asset, last Asset, first Date, last Date)
```

를 frozen active state에 적용한다.

```text
999.5 -> 39224.196
2017-01-01 -> 2023-02-15
CAGR = 0.8203877816202603
```

Legacy 값은 auditability를 위해 Gate C metadata에 남기되 canonical renewal
CAGR로 반환하지 않는다.

### 22.4 Deferred upstream semantics

명시적으로 deferred:

- stored state 생성에 사용된 market-data provenance;
- TradingView symbol/timeframe/provider configuration;
- signal-generation rule;
- execution-price source;
- fee rule;
- quantity-sizing rule;
- generic strategy/execution/accounting reconstruction.

관찰된 0.05% fee-like transition과 0.05-BTC quantity increment는 예외가
존재하므로 production assumption으로 승격하지 않는다.

### 22.5 Numerical regression contract

Gate E는 frozen analytics 2,237 row를 모두 재현해야 한다.

Per-row tolerance:

```text
pytest.approx(rel=0, abs=1e-9)
```

Asset, RunningPeak, DrawdownPercent, RunningMDDPercent에 적용한다. Gate C 최대
replay residual이 `5e-10` 미만이므로 source serialization noise는 허용하면서
materially different arithmetic은 차단한다.

Corrected canonical CAGR는 `abs=1e-12`를 사용한다.

Regression 통과를 위해 threshold를 완화하거나 fixture를 수정해서는 안 된다.


## 23. 열한 번째 target approved compatibility assumptions

Gate D는 다음 assumption을 **named `usd_quant_inverse_volatility`
legacy-compatibility slice에만** 승인한다.

### 23.1 Naming and scope

Legacy notebook은 code cell 8을 `리스크패리티`라고 부르지만 executable formula는
two-sleeve inverse-volatility allocation이다.

```text
quant_weight = std_fx / (std_quant + std_fx)
fx_weight    = 1 - quant_weight
```

Covariance matrix, correlation term, general equal-risk-contribution solver는 없다.
따라서 renewal은 explicit inverse-volatility terminology를 사용하고 general
risk-parity compatibility를 주장하지 않는다.

### 23.2 Input and alignment contract

Fifth-target normalized input을 재사용한다.

- FX: date/open/close;
- quant: date/total asset;
- 각 input date는 strictly increasing unique;
- 모든 quant date에 exact FX row 필요;
- extra FX-only date는 허용하되 state loop에서 무시;
- interpolation/forward-fill 없음;
- frozen 2007-01-02 / 2007-01-03 compatibility initialization boundary.

Machine-specific path, pandas notebook loading, raw-source encoding detail은 core 밖이다.

### 23.3 Previous-month volatility contract

새 calendar month의 첫 available quant row에서 previous calendar month의 adjacent
return pair를 사용한다.

Quant return:

```text
(TotalAsset[t] - TotalAsset[t-1]) / TotalAsset[t-1]
```

FX return:

```text
(FXClose[t] - FXClose[t-1]) / FXClose[t-1]
```

FX return도 동일한 quant-account date에서 sample한다. Source의
reverse/current-first binary64 accumulation order를 보존한다.

Volatility는 population standard deviation이다.

```text
sqrt(sum((r - mean_r)^2) / N)
```

Missing/empty previous-month window는 invalid renewal input이다. 두 sleeve volatility가
모두 zero이면 allocation이 undefined이므로 fail loudly한다. 한 sleeve만 zero이고 합이
양수인 경우는 허용하며 자연스럽게 boundary weight가 된다.

### 23.4 Dynamic allocation and monthly ordering

Approved compatibility weight:

```text
a = std_fx / (std_quant + std_fx)
b = 1 - a
```

`a`는 quant-sleeve weight, `b`는 FX-sleeve weight다.

Financially material source ordering을 보존한다.

1. previous-month volatility와 new weight 계산;
2. new weight와 pre-rebalance `SMA` / `DMA`로 USD trade 결정;
3. integer USD / fee / residual-KRW arithmetic 적용;
4. current archived quant-account return과 new quant weight로 quant sleeve rescale;
5. current FX close로 FX sleeve mark.

Rebalance는 이전 quant row와 calendar `(year, month)`가 달라진 첫 available
quant-data row다.

### 23.5 Portfolio/accounting compatibility

다음을 보존한다.

- initial asset KRW 50,000,000;
- nominal initial 50:50 state;
- FX fee `0.00175`;
- exogenous archived `TotalAsset` quant sleeve;
- integer USD holdings;
- Python binary64 residual KRW;
- Python `int` / `math.ceil` operation order;
- current-close FX marking;
- source month-start / intra-month quant rescaling;
- negative residual KRW.

Negative residual KRW는 의심스럽지만 intended corrected accounting rule이 확인되지 않아
compatibility slice에서는 수정하지 않는다. Gate C는 3,835 negative-residual row를 freeze한다.

Corrected/non-negative FX cash-transfer accounting은 별도 intentionally incompatible future
path로 남긴다.

### 23.6 Metrics and reporting

Full regression이 frozen `-6.04%`를 확인한 뒤 final running-peak MDD는 shared
`running_peak_mdd`를 재사용할 수 있다. Row-level running peak/worst-MDD는
target-specific regression evidence로 유지한다.

Source-form CAGR는 explicit legacy reporting으로만 보존한다.

```text
(final_asset / 50_000_000) ** (1 / 15.76) - 1
```

Frozen Gate C result:

```text
legacy_cagr = 0.18196112182709445
```

Canonical calendar CAGR는 deferred다.

Cell 8 daily return standard deviation은 produced Asset path의 target-local source-derived
population standard deviation으로 보존한다.

```text
0.004545056085639903
```

별도 hard-coded cell-5 `RiskParity` daily std `0.004544486213524228`는 executable
compatibility가 아니다. Secondary/unverifiable historical evidence로만 유지하며 이를 맞추기 위해
regression tolerance를 넓히지 않는다.

### 23.7 Dropped source-only behavior

Renewal runtime은 다음을 재현하지 않는다.

- unused `random` import;
- state calculation에 필요 없는 NumPy/Matplotlib import;
- dead `TDC = TD["남은 현금"]` state;
- reporting-only `MonthlyEarningRateList` 및 unused annual mean/std list;
- per-row print;
- plot side effect;
- notebook cell execution mechanics.

### 23.8 Shared-abstraction boundary

Gate D breadth survey에서 legacy cells 0/6/7/8은 strong common accounting structure를
보였지만 cell 10은 materially different FX market-timing state를 추가한다.

Initial eleventh Gate E에서 승인하는 reuse:

- existing normalized FX/quant input type/contract;
- exact-date alignment semantics;
- existing shared final running-peak MDD metric.

Initial Gate E에서 승인하지 않는 것:

- generic portfolio engine;
- generic execution engine;
- generic rebalancing engine;
- generic FX-accounting engine;
- 이미 validated된 fifth-slice core를 shared accounting kernel로 refactor하는 것.

Eleventh implementation이 full regression 및 Gate F를 통과한 뒤 별도
behavior-preserving abstraction review에서 fifth/eleventh renewal implementation 사이
policy-independent exact behavior만 추출할 수 있다.

### 23.9 Frozen acceptance reference

Gate C reference:

```text
tests/fixtures/usd_quant_inverse_volatility/expected_states.csv
rows    3897
sha256  553dd3bdb18a7ee18d651cf76f207186748b1722ac2b7a4dd3eb00981928a42f

final Asset          696,941,464 KRW
running peak         703,213,196 KRW
legacy MDD           -6.04%
legacy CAGR          0.18196112182709445
daily population std 0.004545056085639903
```

Gate E는 위에서 명시적으로 승인한 structural redesign을 제외하고 frozen financial path를
보존해야 한다.


## 24. 열두 번째 target approved compatibility assumptions — momentum-score quant/USD

Gate D는 다음 assumption을 **named `usd_quant_momentum_score` legacy-compatibility slice에만** 승인한다.

### 24.1 Input 및 alignment

Fifth/eleventh와 동일한 normalized FX/quant input contract를 재사용한다.

- FX: date/open/close;
- quant: date/total asset;
- strictly increasing unique date;
- 모든 quant date에 exact FX row 필요;
- extra FX-only row는 허용하되 state loop에서 무시;
- interpolation/forward-fill 없음;
- frozen 2007-01-02 / 2007-01-03 initialization boundary.

### 24.2 Monthly momentum-score policy

새 calendar month의 첫 available quant row에서 다음 monthly gross return을 append한다.

```text
1 + (SMA_end - SMA_begin) / SMA_begin
```

Monthly observation이 12개 미만이면 quant weight는 0.5를 유지한다.

12개 이상이면 current-first order로 trailing 1..12개월 cumulative gross return을 계산한다. 각 horizon의 cumulative value가 1 이상이면 flag 1, 아니면 0이다.

```text
MomentumScore = sum(12 horizon flags) / 12
```

Weight mapping:

```text
raw score 0 -> quant weight 1/12
raw score 1 -> quant weight 11/12
otherwise   -> quant weight = raw score
fx weight   -> 1 - quant weight
```

Historical frozen path에서 raw score 0은 발생하지 않지만 source branch 자체는 compatibility semantics로 보존하며 focused test로 검증한다.

### 24.3 Monthly accounting order

Financially material source ordering을 보존한다.

1. monthly score와 new quant/FX weight 계산;
2. pre-rebalance SMA/DMA와 new weight로 USD trade side/quantity 결정;
3. trade expression에서 stored quant weight 대신 source와 같이 `1 - fx_weight`를 다시 계산;
4. FX fee 0.00175, integer USD, Python `int` / `ceil`, residual KRW arithmetic 적용;
5. current archived quant TotalAsset return과 new quant weight로 quant sleeve rescale;
6. current FX close로 FX sleeve mark.

Negative residual KRW는 compatibility path에서 보존하며 silent clamp/correction하지 않는다.

### 24.4 Warm-up, calendar 및 source mechanics

- rebalance는 이전 quant row와 calendar `(year, month)`가 달라지는 첫 quant-data row;
- string slicing/MonthList mechanics는 date-aware transition으로 redesign하되 결과를 보존;
- machine-specific path, pandas notebook loading, print/plot side effect는 runtime에 재현하지 않음;
- dead TDC 및 사용되지 않는 annual mean/std bookkeeping은 drop.

### 24.5 Metrics

Final running-peak MDD는 shared `running_peak_mdd`를 재사용한다.

Source-form CAGR는 explicit legacy reporting으로만 보존한다.

```text
(final_asset / 50_000_000) ** (1 / 15.76) - 1
```

Frozen value:

```text
legacy CAGR = 0.3093112519046879
```

Daily return population std는 source의 initial Asset list value 50,000,000을 first row 앞에 포함한다. First output row도 50,000,000이므로 initial 0-return 하나가 population sample에 포함된다.

Frozen value:

```text
daily population std = 0.00625807662553407
```

Initial 0-return을 제외하면 약 `0.006258854443712557`가 되어 source-compatible summary와 달라진다.

Canonical calendar CAGR는 deferred다.

### 24.6 Frozen acceptance reference

```text
tests/fixtures/usd_quant_momentum_score/expected_states.csv
rows    3897
sha256  e4602e27ee68bb69aa29fe42b30acf75142abfd6ea5b6c06bf78c2080c34e2b8

final Asset          3,495,957,225 KRW
running peak         3,868,929,250 KRW
legacy MDD           -10.62%
legacy CAGR          0.3093112519046879
daily population std 0.00625807662553407
```

User-local acceptance:

```text
focused target: 15 passed in 0.72s
full repository: 127 passed in 3.23s
Ruff: All checks passed!
```

### 24.7 Shared-abstraction boundary

Gate F는 fifth/eleventh/twelfth의 policy-independent quant/USD accounting transition을 narrow future refactor candidate로 승인한다. 이번 slice에서는 extraction하지 않는다.

향후 refactor는 세 frozen oracle을 동시에 acceptance contract로 사용해야 하며 다음은 shared kernel 밖에 유지한다.

- fixed / inverse-volatility / momentum-score allocation policy;
- policy-specific history/statistics;
- corrected/non-negative cash accounting;
- canonical CAGR;
- generic project-wide execution/portfolio semantics.


## 25. 15번째 target corrected assumptions — SmallMT 달러 마켓타이밍

Gate D에서 15번째 target을 **KEEP WITH FIX**로 분류한다.

보존 semantics: 50:50 quant/USD role, fee 0.00175, 2007-01-02/03 initialization, exact date alignment, SmallMT `RemainingCount == 0` entry signal, -3% entry-DMA stop, -3.5% running-DMA stop, current-open execution/current-close marking, source-form legacy reporting metric.

승인 correction:

1. **New-entry stop deferral.** Current row에서 새로 연 position은 이후 row부터 stop 대상이다. Row 시작 시 이미 보유한 position은 source의 previous-mark DMA stop timing을 유지한다.
2. **Long-only monthly sell fallback.** Legacy monthly sell quantity가 USD holdings를 초과하면 USD short를 만들지 않는다. Non-negative residual KRW를 먼저 사용하고, 이후 실제 보유 USD 이하만 매도한다. Quant sleeve는 실제 transfer된 금액으로 rescale한다.

기존 shared `usd_quant_accounting` compatibility kernel은 변경하지 않는다. 그 legacy behavior는 이미 validated된 fifth/eleventh/twelfth/fourteenth compatibility slice의 일부이기 때문이다.

Corrected acceptance:

```text
smallmt input SHA-256:
948493c608753c426cc00ae79d3181c62a8f84fa4921374eeedfb6921897dfad

corrected expected states SHA-256:
dc01ae6f5e0c788a78e2814a8aae78595b3edca92c7f3c1d72c73270d2b7d40b

rows                              3,897
SmallMT entries                      44
stop liquidations                    56
long-only fallbacks                   3
same-row entry/liquidations           0
negative USD holdings                 0
final Asset                 650,691,361 KRW
MDD                              -6.33%
legacy-style CAGR       0.17682254409774245
daily population std    0.0037903947161058104
```


**수수료 반영 후 원화 잔액**은 달러 매도 수량을 제한해도 음수가 될 수 있습니다. [수정 후 기준 파일](../tests/fixtures/usd_quant_smallmt/expected_corrected_states.csv)과 현재 실행 결과 모두 2017-10-10과 2017-10-11에 각각 −4,244.12원, 2022-07-01에 −13,574.67원을 기록했습니다. 달러를 매도한 날이 이틀, 전일 잔액이 이어진 날이 하루입니다. 표시 금액은 소수점 둘째 자리까지 반올림했습니다. 차입 없이 운용하려면 현금 부족분을 처리할 별도의 규칙이 필요합니다.

## 26. 16번째 target observed assumptions — portfolio random-search optimizer

26.1~26.6절은 기존 구현에서 관찰한 동작을, 26.7절은 승인된 변경 사항을 설명합니다.

### 26.1 Portfolio 의미

- input은 raw security return이 아니라 precomputed strategy-equity curve다.
- 각 candidate는 해당 curve들 사이의 static capital allocation이다.
- portfolio layer는 추가 fee, slippage, financing, leverage, rebalance schedule을 적용하지 않는다.
- source strategy의 execution cost는 input equity curve 안에 이미 포함되어 있다.
- initial portfolio equity는 250,000 KRW로 hard-coded다.

### 26.2 Input/alignment assumption

- `Date`는 첫 workbook에서만 가져온다.
- portfolio value는 각 dataframe의 세 번째 positional column을 사용하며 `Asset`일 것을 가정한다.
- date key가 아니라 row index로 input을 정렬한다.
- duplicate date, missing date, equal length, equal calendar validation이 없다.
- 후속 workbook이 더 짧으면 positional access에서 실패한다.
- 더 길면 first workbook 길이 이후가 silently ignored된다.
- 길이가 같아도 날짜가 다르면 다른 날짜끼리 조용히 합산된다.
- input order 자체가 semantics다.

### 26.3 Random search assumption

- 1,751 samples;
- Python `random.uniform`;
- explicit seed 없음;
- saved RNG state 없음;
- squared hyperspherical coordinate로 non-negative, 합 약 1인 weight 생성;
- sampling distribution은 permutation-invariant하지 않다.

4-input 기준 source formula에서 analytically derived expected candidate weight는 input position별 0.5 / 0.25 / 0.125 / 0.125다. 이는 historical selected portfolio가 아니라 code formula의 수학적 결과다.

### 26.4 Objective 및 constraint

- eligibility: `CAGR >= 0.543`;
- risk objective: daily simple return의 unannualized population standard deviation;
- MDD는 diagnostic only;
- turnover, covariance matrix, Sharpe ratio, explicit mean-variance solver 없음;
- qualifying candidate가 없으면 uncaught empty-list/minimum failure.

### 26.5 Numerical/output assumption

- composite equity를 매 row `int` truncate;
- elapsed year = calendar days / 365;
- MDD는 new worst drawdown을 2 decimal round하여 기록;
- selected full-precision weight를 다시 3-decimal displayed/replayed vector로 변환;
- 첫 `n-1` weight는 downward truncate, final input에 residual 배정;
- rounding 이후 CAGR floor를 다시 강제하지 않음;
- optimizer result를 파일로 persist하지 않음.

### 26.6 Environment evidence

Archived notebook metadata는 Python 3.9.13 / `python3` ipykernel을 기록한다. Exact pandas, NumPy, Plotly version과 Python-random process state는 기록되어 있지 않다.


### 26.7 Gate D 승인 renewal assumptions

16번째 target은 legacy-compatible selected-portfolio reproduction이 아니다. Gate C는 source
characterization으로 유지하고 Gate D에서는 다음 renewal semantics를 승인한다.

- long-only static simplex weight;
- explicit seed를 갖는 stochastic search;
- standard-library exponential transform으로 구현하는 exchangeable Dirichlet(1, ..., 1) candidate
  sampling;
- 모든 input equity curve의 exact common-calendar validation;
- 모든 curve는 configured common initial asset에서 시작;
- initial row 이후 composite equity에 source integer truncation 유지;
- source daily-simple-return population std를 constrained risk objective로 유지;
- calendar-day / 365 CAGR와 shared running-peak MDD;
- full-precision selected weight만 financial weight vector로 사용;
- post-selection three-decimal truncation/replay 제거;
- CAGR floor를 통과하는 sampled candidate가 없으면 explicit failure.

Gate C source-form sampler와 rounded replay는 historical characterization evidence로만 유지하며 renewal
production semantics가 아니다.

Redesigned search도 sampled candidate set을 넘어서는 optimality를 주장하지 않는다. Convex/global
optimizer가 아니라 reproducible constrained random search다.

## 27. KFAC/돌파 자산곡선 분석적 결합 — 승인된 테스트 전용 경계 (2026-10-27)

신규 모듈 간 **테스트**는 기존 KFAC와 BTC 변동성 돌파의 일별 row 종료 자산을 *기존* target-local `PortfolioEquityCurve` 탐색기에 전달한다. 기존 전략 수식을 변경하거나 실제 통합 계좌의 리밸런싱을 구현하지 않는다. KFAC는 당일 종가로 신호를 계산하고 같은 종가에 체결하는 legacy compatibility 규칙을 사용한다. 돌파 전략은 전일 range·당일 시가와 당일 `high > target` 조건으로 진입한 뒤 다음 row의 시가에 청산한다. 수량·수수료·절삭 규칙은 전략마다 다르다.

`w_i ≥ 0`, `Σw_i=1`의 고정 비중에 대해 기존 evaluator는 완전히 동일한 **2,087개 날짜 벡터**에서 `A_0=250000`, `t≥1`일 때 `A_t=int(Σw_i·E_(i,t))`를 계산한다. 첫 row 초기화와 정수 절삭은 **기존 탐색기 semantics의 보존**이지 새 포트폴리오 회계 규칙의 승인이 아니다. 기간은 2017-09-25~2023-06-12다. 두 전략의 frozen 최종 자산은 800,356.55원과 971,838.5원이다. 따라서 long-only 혼합 최종 자산은 971,838.5원을 초과하지 못해 calendar CAGR 상한은 0.2681637426495731이며 기본 하한 `0.543`보다 낮다. 기본값에서 `NoEligiblePortfolioError`는 올바른 동작이다. 성공 경로 테스트에만 `seed=0`, `trials=32`, `cagr_floor=0.20`을 설정하고 프로덕션 기본값은 변경하지 않는다.

**금융적 한계:** 이미 각자 전체 자본에서 계산한 자산곡선의 가중합은 KFAC의 100,000원 고정 거래금액과 돌파 전략의 가격 격자별 수량 계산을 실제 분할 자본으로 재실행한 결과와 동등하다고 볼 수 없다. 통합 계좌의 현금 배분·리밸런싱 거래·추가 수수료·슬리피지·시장충격은 반영하지 않았다. 두 곡선의 기초자산은 **동일한 BTC**이며, 탐색된 비중과 보고된 성과는 같은 역사 기간을 사용해 in-sample 최적화 편향이 남는다. 원본 provider/timestamp 출처와 legacy 거래시점 가정도 해결되지 않았다. 이 작업은 소급적 분석 합성이며 **실제로 거래 가능한 다중 전략 포트폴리오 백테스트가 아니다.**
