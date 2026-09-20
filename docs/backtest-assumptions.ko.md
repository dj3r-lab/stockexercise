# 백테스트 가정

[English version](backtest-assumptions.md)

## 1. 범위와 상태

이 문서는 첫 KFAC renewal slice의 financially material assumption을 기록한다.

현재 상태:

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
