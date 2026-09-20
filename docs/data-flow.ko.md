# 데이터 흐름

[English version](data-flow.md)

## 1. 목적과 상태

이 문서는 `stockexercise` renewal 프로젝트의 migration target에 대해 실제로 관찰된 end-to-end data lineage와 state transition을 기록한다.

현재 상태:

- **Legacy / as-is:** 첫 migration target으로 `stockexercise-legacy/KFAC/백테스트.py`를 legacy revision `7574aea6b09207b9704261338c3da10071d9cc95` 기준으로 추적함.
- **Renewal / current:** 첫 legacy-compatible KFAC slice가 `src/stockexercise/kfac.py`와 `src/stockexercise/kfac_csv.py`에 구현되어 있다.
- **Migration decision:** Gate D classification은 `docs/migration/migration-map.ko.md`, financially meaningful assumption은 `docs/backtest-assumptions.ko.md`에 기록되어 있다.
- **Validation:** Gate F 완료. 전체 local pytest suite가 통과했으며 (`8 passed in 0.55s`), 2,087-row / 500-trade full regression도 포함된다.

관찰된 behavior와 추론된 intent는 의도적으로 구분한다. 불확실한 legacy semantics는 임의로 채우지 않고 그대로 표시한다.

## 2. Legacy as-is flow — KFAC BTC backtest

### 2.1 근거 범위

주요 executable evidence:

- `stockexercise-legacy/KFAC/백테스트.py`

같은 directory에서 확인된 관련 legacy artifact:

- `KFAC/KRW-BTC_20230613.xlsx`
- `KFAC/KRW-BTC_20230613_Asset_20170925-20171005.xlsx`
- `KFAC/KRW-BTC_20230613_Asset_20170925-20230612.xlsx`
- `KFAC/fig단.png`
- `KFAC/fig복.png`

아래 flow는 source code가 확립하는 executable behavior를 기준으로 한다. Gate C에서 exact input workbook을 독립적으로 검사하여 schema, ordering, missingness, date continuity를 검증했다. Stored workbook 밖의 provenance는 여전히 미확인이다.

### 2.2 텍스트 흐름

```text
hard-coded local KFAC working directory
    ↓
KRW-BTC_20230613.xlsx
    ↓ pandas.read_excel(..., engine="openpyxl")
Date를 20170925..20230612 범위로 inclusive filter
    ↓
DataFrame index reset
    ↓
Date / open / high / low / close column 참조
    ↓
close의 5-row rolling mean을 sma로 계산
    ↓
working DataFrame의 남은 NaN을 0으로 대체
    ↓
workbook의 기존 row order대로 각 Date 반복
    ↓
현재 row의 close와 현재 row의 sma 비교
    ├─ close >= sma and BTC position 없음 → 매수
    └─ close <  sma and BTC position 있음 → 매도
    ↓
same-row close를 사용해 cash와 BTC units 갱신
    ↓
equity = cash + BTC × same-row close로 mark-to-market
    ↓
running peak와 worst drawdown 갱신
    ↓
row-level equity를 Asset에 append
    ↓
최종 CAGR + MDD 계산
    ↓
console output + matplotlib equity plot 표시
    ↓
KRW-BTC_20230613_Asset_20170925-20230612.xlsx
```

### 2.3 Mermaid view

```mermaid
flowchart TD
    A[Legacy Excel input<br/>KRW-BTC_20230613.xlsx] --> B[Inclusive Date filter<br/>20170925..20230612]
    B --> C[Read Date/open/high/low/close]
    C --> D[5-row rolling mean of close]
    D --> E[Fill remaining NaN with 0]
    E --> F{For each Date<br/>existing row order}
    F --> G{close >= sma?}
    G -->|yes and BTC == 0| H[Buy fixed 100000 cash-notional<br/>at same-row close]
    G -->|no: close < sma and BTC > 0| I[Sell all BTC<br/>at same-row close]
    H --> J[Update cash / BTC]
    I --> J
    G -->|no position change| J
    J --> K[Equity = cash + BTC × close]
    K --> L[Running peak / worst MDD]
    L --> M[Append equity]
    M --> F
    F -->|after final row| N[Final CAGR and MDD]
    N --> O[Console + displayed plot]
    N --> P[Excel Asset output]
```

## 3. Input contract와 provenance

### 3.1 File boundary

Script는 process working directory를 `stockexercise/KFAC`로 끝나는 machine-specific absolute path로 바꾼 뒤 다음 파일을 읽는다.

```text
KRW-BTC_20230613.xlsx
```

읽기 방식은 `pandas.read_excel(..., thousands=',', engine='openpyxl')`이다.

### 3.2 Executable code에서 관찰된 column

Script가 직접 참조하는 column은 다음과 같다.

| Column | 관찰된 용도 |
|---|---|
| `Date` | inclusive date filtering, iteration key, output date |
| `close` | feature computation, signal generation, execution price, mark-to-market price |
| `open` | 변수에 로드되지만 현재 script의 이후 active path에서는 사용되지 않음 |
| `high` | 변수에 로드되지만 현재 script의 이후 active path에서는 사용되지 않음 |
| `low` | 변수에 로드되지만 현재 script의 이후 active path에서는 사용되지 않음 |

Gate C inspection에서 active backtest path가 사용하지 않는 stored column 두 개, `volume`과 `value`, 를 추가로 확인했다. 따라서 verified workbook schema는 `Date, open, high, low, close, volume, value`이다.

### 3.3 Timestamp, frequency, ordering, calendar semantics

관찰된 사실:

- `DateFrom = '20170925'`, `DateTo = '20230612'`는 filter 과정에서 integer로 변환됨.
- filtered `Date`의 첫 값과 마지막 값은 `%Y%m%d`로 parse되어 elapsed calendar day 계산에 사용됨.
- script에는 timezone 표현이 없음.
- exchange/trading calendar를 로드하지 않음.
- rolling 계산과 backtest loop 이전에 explicit sort가 없음.
- 따라서 rolling window와 iteration은 workbook의 existing row order에 의존함.
- duplicate-date에 대한 명시적 처리가 없고, per-date lookup은 `.iloc[0]`로 첫 matching row를 사용함.

Frozen input workbook에서 검증된 사항:

- `20170925`부터 `20230612`까지 모든 calendar day에 대해 한 row가 존재;
- date는 strictly increasing 및 unique;
- duplicate date: 0;
- missing calendar-day gap: 0;
- stored seven column 모두 missing value 0.

미확인 사항:

- 원래 market-data provider와 acquisition method;
- source data 생성 시 timezone;
- stored value만으로 확정할 수 없는 upstream stale-data/provider policy.

### 3.4 Adjustment 및 point-in-time policy

이 script에는 adjustment policy가 encode되어 있지 않다. 또한 inspected flow는 price-only이므로 fundamental point-in-time policy는 적용되지 않는다. Excel 생성 이전 upstream 단계에서 adjustment가 있었는지는 미확인이다.

## 4. Cleaning과 feature computation

관찰된 처리:

1. `20170925 <= Date <= 20230612`로 row filter.
2. filtered DataFrame index reset.
3. `close.rolling(window=5).mean()`으로 `sma` 계산.
4. working DataFrame의 남은 `NaN`을 integer `0`으로 대체.

Warm-up behavior:

- 완전한 5-row SMA가 없는 초기 row의 `sma`는 fill 이후 `0`이 됨;
- 두 signal function은 `sma == 0`일 때 명시적으로 `False`를 반환함;
- 따라서 incomplete-SMA warm-up row에서는 거래하지 않음.

명시적인 resampling, price adjustment, outlier treatment, stale-data check, 다른 dataset과의 alignment는 없음.

## 5. Signal 및 execution semantics

### 5.1 Signal

각 `Date`에 대해:

- buy condition: `close >= sma`;
- sell condition: `close < sma`.

Active code path의 `sma`는 현재 row의 `close`를 포함하는 5-row rolling mean이다.

### 5.2 Position formation

초기 state:

```text
cash       = 250000
BTC        = 0
input_cash = 100000
```

관찰된 position rule:

- position state는 BTC unit이 0이거나 양수인 경우만 표현됨;
- short position은 생성하지 않음;
- flat 상태에서 buy condition이 true이면 BTC unit을 `input_cash / close`로 설정함;
- trade notional은 `100000` cash unit으로 고정되며 portfolio equity에 따라 scale되지 않음;
- long 상태에서 sell condition이 true이면 BTC 전량을 매도함;
- explicit cash-sufficiency check 또는 exposure-limit check가 없음.

### 5.3 Execution price와 timing

관찰된 legacy semantics는 동일 row의 `close`를 다음에 모두 사용한다.

- signal 비교;
- buy execution;
- sell execution;
- mark-to-market equity.

Inspected script에는 execution delay, next-bar convention, bid/ask model, order-book model, volume constraint가 없다.

이 same-close signal/execution convention은 legacy behavior이며, Gate D에서 첫 compatibility slice에 보존하기로 결정했다. Future canonical execution timing은 별도 decision으로 deferred 상태다.

## 6. Fees, slippage, leverage, financing

관찰된 값:

```text
F = 0.0005
```

Fee 적용:

- buy: `cash -= input_cash * (1 + F)`;
- sell: `cash += BTC * close * (1 - F)`.

따라서 legacy code는 buy notional에 0.05%, sell proceeds에 0.05% fee를 적용한다.

Inspected flow에 존재하지 않는 요소:

- slippage;
- bid/ask spread;
- market impact;
- borrow cost;
- financing cost;
- shorting;
- explicit leverage.

`FS`는 assign되지만 active code path에서 사용되지 않는다.

## 7. Accounting 및 equity state

각 row에서 trade 처리 후:

```text
Budget = round(cash + BTC * close, 2)
```

관찰된 accounting semantics:

- equity는 `Asset` series에 저장되기 전에 소수 둘째 자리로 rounding됨;
- open BTC position은 현재 row close로 mark-to-market됨;
- 마지막 row에서 강제청산하지 않음;
- 종료 시 BTC position이 남아 있으면 hypothetical final sell fee를 차감하지 않고 mark-to-market equity를 사용함;
- realized/unrealized PnL series를 별도로 유지하지 않음;
- period-return series를 명시적으로 계산하지 않음.

## 8. Drawdown과 CAGR

### 8.1 Running drawdown

Script는 running equity maximum을 유지하고, 현재 drawdown이 기존 worst value보다 같거나 더 음수일 때만 새로운 MDD 값을 기록한다.

기록되는 MDD는 percentage이며 active convention상 non-positive다.

### 8.2 CAGR

Elapsed time은 다음과 같이 계산한다.

```text
(last Date - first Date).days / 365
```

최종 CAGR:

```text
(final Budget / 250000) ** (1 / Period) - 1
```

Benchmark와 risk-free rate는 이 계산에 들어가지 않는다.

## 9. Output 및 side effect

관찰된 output:

1. 최종 CAGR과 MDD를 포함한 console text.
2. string-form date와 observation 200개 간격 x-axis tick을 가진 matplotlib equity plot 표시.
3. 다음 column으로 구성되는 Excel DataFrame:
   - `Date`
   - `Asset`
   - `CAGR`
   - `MDD`
4. Output filename:

```text
KRW-BTC_20230613_Asset_20170925-20230612.xlsx
```

기존 KFAC directory에 정확히 같은 filename의 artifact가 존재한다. Gate C에서 inspected legacy semantics가 stored 2,087 row 전체를 정확히 재현함을 검증했으므로, 이 workbook은 이제 `docs/validation.ko.md`에 기록된 verified reference output이다.

Inspected script는 `plt.show()`를 호출하지만 `savefig`는 호출하지 않는다. 따라서 KFAC에 존재하는 PNG 파일은 아직 이 exact script execution의 산출물이라고 단정할 수 없다.

## 10. 이 flow의 주요 미확인 사항

다음은 해결되지 않았으며 임의로 채우면 안 된다.

- `KRW-BTC_20230613.xlsx`의 provenance 및 acquisition process;
- source data 생성 시 timezone;
- verified stored calendar-day sequence 밖의 source trading-calendar/provider semantics;
- stored result workbook을 생성한 historical Python/pandas/openpyxl/matplotlib version;
- same-row close signal/execution이 의도적 trading convention인지 implementation shortcut인지;
- final open-position liquidation과 exit fee 누락이 의도적이었는지.

Gate C에서 stored workbook schema, row continuity, duplicate/missing 특성, full-period output reproducibility는 해결했다. Gate D에서는 unresolved semantics 중 compatibility를 위해 보존할 항목과 future policy로 defer할 항목을 별도로 기록한다.

## 11. Renewal current flow

**현재 상태: Gate E implementation 및 Gate F full regression validation 완료.**

```text
tests/fixtures/kfac/input.csv
또는 동일 contract의 normalized Date,close CSV
    ↓
stockexercise.kfac_csv.load_kfac_csv
    ↓
list[KFACPrice]
    ↓
stockexercise.kfac.run_kfac_backtest
    ↓
KFACResult
    ├─ rows: date / close / sma / action / cash / BTC / equity
    ├─ trades: date / side / price / cash_after / btc_after
    └─ summary: final_cash / final_btc / CAGR / MDD
```

현재 구현은 filesystem working directory, pandas/openpyxl runtime dependency, plotting, mandatory Excel output, global DataFrame lookup에 의존하지 않는다.

Compatibility calculation은 `src/stockexercise/kfac.py`, normalized CSV parsing은 `src/stockexercise/kfac_csv.py`가 담당한다.

## 12. 첫 KFAC slice의 승인된 migration direction

현재 architecture 문서는 다음 dependency direction을 기록한다.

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

첫 KFAC slice에 대해 Gate D는 이 방향의 legacy-compatible reimplementation을 승인한다. Exact module/file name은 Gate E implementation detail로 남지만 compatibility rule은 `docs/migration/migration-map.ko.md`, financially material assumption은 `docs/backtest-assumptions.ko.md`에 고정한다.

특히 compatibility slice에서는 same-row close signal/execution, fixed trade notional, legacy fee handling, row-level equity rounding, accounting, CAGR, MDD semantics를 보존한다. 이는 verified baseline을 보존하기 위한 것이며 same-close execution을 프로젝트의 future canonical execution policy로 승인한다는 의미는 아니다.

## 13. Validation 상태 및 다음 boundary

첫 KFAC slice의 Gate E implementation과 Gate F regression validation은 완료되었다.

전체 local pytest suite가 `8 passed in 0.55s`로 통과했으며, frozen fixture와 full 2,087-row equity path 및 500개 trade event를 비교하는 test가 포함되어 있다.

KFAC compatibility 자체에 대해 추가로 필요한 작업은 documentation/handoff 전에는 없다. Future canonical execution-timing convention은 계속 deferred 상태다.
