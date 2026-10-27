# 데이터 흐름

[English version](data-flow.md)

## 1. 목적과 상태

이 문서는 `stockexercise` renewal 프로젝트의 migration target에 대해 실제로 관찰된 end-to-end data lineage와 state transition을 기록한다.

현재 상태:

- **Legacy / as-is:** 첫 migration target으로 `stockexercise-legacy/KFAC/백테스트.py`를 legacy revision `7574aea6b09207b9704261338c3da10071d9cc95` 기준으로 추적함.
- **Renewal / current:** 첫 legacy-compatible KFAC slice가 `src/stockexercise/kfac.py`와 `src/stockexercise/kfac_csv.py`에 구현되어 있다.
- **Migration decision:** Gate D classification은 `docs/migration/migration-map.ko.md`, financially meaningful assumption은 `docs/backtest-assumptions.ko.md`에 기록되어 있다.
- **Validation:** KFAC Gate F 완료. 전체 local pytest suite가 통과했으며 (`8 passed in 0.55s`), 2,087-row / 500-trade full regression도 포함된다.
- **Second target:** BTC volatility-breakout `BTC ver` compatibility path는 Gate G까지 완료되었다.
- **Third target:** inverse ETF cell 1은 validated 301-row compatibility regression과 함께 Gate G까지 완료되었다.
- **Fourth target:** bidirectional leverage/inverse breakout cell 0은 validated 4,717-row source-derived regression과 함께 Gate G까지 완료되었다.
- **Fifth target:** `실험용/달러+퀀트 백테스트_코드만.ipynb` code cell 0은 Gate G까지 완료되었으며 complete current-main validation은 `50 passed in 1.07s`, Ruff `All checks passed!`로 통과했다.
- **Sixth target:** `실험용/변동성돌파/변동성 돌파.ipynb` code cell 2의 KODEX 반도체 ETF full-period `k=0.2` path는 Gate G까지 완료되었으며 complete current-main validation은 `61 passed in 1.07s`, Ruff `All checks passed!`로 통과했다.
- **Seventh target:** `코인전략/트레이딩뷰 모의투자전략 4_170101-` account-state analytics는 Gate G까지 완료되었으며 complete validation은 `70 passed in 1.04s`, Ruff `All checks passed!`로 통과했다.
- **Eighth target:** `코인전략/트레이딩뷰 업비트 비트코인 전략.ipynb`의 fixed-return `Kriskmanagement` path는 Gate G까지 완료되었고 complete validation은 `79 passed in 1.14s`, Ruff `All checks passed!`였다.
- **Ninth target:** domestic-equity fundamental-factor primary-path calculation은 Gate G까지 완료되었고 PR #4를 통해 `main`에 통합되었다. Complete validation은 `90 passed in 0.98s`, Ruff `All checks passed!`였다.
- **Tenth target:** KOSPI/KOSDAQ Small composite market timing은 Gate G까지 완료되었고 PR #5를 통해 `main`에 통합되었다. Complete validation은 `99 passed in 1.01s`, Ruff `All checks passed!`였다.
- **Eleventh target:** dynamic quant/USD inverse-volatility compatibility는 Gate G까지 완료되었고 PR #6을 통해 `main`에 통합되었다 (merge commit `0a2b0b1a78f85c64425e33c2654b5aba12aec1a1`). Focused validation `13 passed in 0.35s`, complete repository validation `112 passed in 1.25s`, Ruff `All checks passed!`.
- **Twelfth target:** `실험용/달러+퀀트 백테스트_코드만.ipynb` code cell 6 (`#동적자분`)은 Gate D까지 완료했다. Gate C oracle SHA-256 `e4602e27ee68bb69aa29fe42b30acf75142abfd6ea5b6c06bf78c2080c34e2b8`는 그대로 유지한다. Literal momentum-score policy/accounting path는 named compatibility migration 대상으로 승인했고, narrow quant/USD accounting kernel은 initial Gate E가 아니라 post-Gate-F refactor candidate로 승인했다.
- **Current complete repository validation:** `112 passed in 1.25s`; Ruff `All checks passed!`.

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


## 14. Legacy as-is flow — BTC 변동성 돌파

### 14.1 Gate B 근거 범위

선정한 source:

- repository: `stockexercise-legacy`;
- revision: `7574aea6b09207b9704261338c3da10071d9cc95`;
- notebook: `실험용/변동성돌파/변동성 돌파.ipynb`;
- notebook Git blob: `d900c1016b9b62ab6590aacf6b336b20d77db36c`;
- executable target: `BTC ver`로 표시된 code cell index 11.

Representative inspection configuration:

- `filename1 = KRW-BTC_20230613`;
- `DateFrom = 20170925`;
- `DateTo = 20230612`;
- `k = 0.2`;
- `logscale`은 plotting에만 영향을 줌.

관련 artifact:

- input candidate: `실험용/변동성돌파/KRW-BTC_20230613.xlsx`;
- input Git blob: `db2c9ff361f5e972e7d8b016deed028652c2a600`;
- candidate `k=0.2` output:
  `KRW-BTC_20230613_Asset_20170925-20230612_k=0.2.xlsx`;
- candidate output blob: `142dd587019eea8adf40818a94a70ff7d3b554bd`.

Input blob은 KFAC Gate C에서 이미 검사한 input과 동일하다. 따라서 stored schema와 date integrity는 이미 확인되어 있다. 2017-09-25부터 2023-06-12까지 2,087개 unique, strictly increasing calendar-day row가 있고 `Date/open/high/low/close/volume/value`에 missing value가 없다. 다만 candidate volatility-breakout output이 이 exact cell/configuration에서 생성되었는지는 아직 검증되지 않았으며 이는 Gate C 범위다.

### 14.2 End-to-end textual flow

```text
interactive parameter
filename1 / DateFrom / DateTo / k / logscale
    ↓
filename1 + ".xlsx"
    ↓ pandas.read_excel
inclusive Date filter
    ↓ reset index
Date / open / high / low / close
    ↓
첫 두 row:
strategy는 cash-only, benchmark도 cash-only
    ↓
세 번째 row부터:
    전일 strategy BTC position
        ↓ 현재 open에서 sell fee 반영 후 전량 청산
    당일 사용 가능 cash
        ↓
    전일 high-low
        ↓ k를 곱함
    current open + k * previous range
        ↓ AP() price-band 선택
        ↓ Goal() tick-grid 아래 방향 절삭
    current high > target?
        ├─ 아니오 → cash 유지
        └─ 예
            ↓ MinimumOrder(current open)
            ↓ fee-adjusted integer LGoal
            ↓ BTC quantity를 quantity step으로 floor
            ↓ residual cash + BTC position
            ↓ current close로 mark
    ↓
strategy Asset append
    ↓
running MDD update
    ↓
benchmark:
세 번째 row에서 한 번만 current open으로 fee 반영 BTC 매수
이후 각 close로 mark
    ↓
final CAGR / MDD
strategy vs benchmark plot
strategy Asset/CAGR/MDD Excel 저장
```

### 14.3 Input handling

Cell은 다음과 같이 읽는다.

```python
KD1 = pd.read_excel(filename, thousands=",")
KD = KD1[(DateTo >= KD1["Date"]) & (KD1["Date"] >= DateFrom)].copy()
KD.reset_index(drop=True, inplace=True)
```

관찰된 semantics:

- date filtering은 inclusive;
- explicit sorting 없음;
- duplicate-date policy 없음;
- timezone/calendar/resampling logic 없음;
- active column은 lowercase `open/high/low/close`;
- trading calculation 전에 OHLC value를 반복적으로 `int(...)` 변환함.

Verified BTC input은 이미 strictly increasing 및 unique하다.

### 14.4 Initial state와 첫 두 row skip

Initial strategy state:

```text
Cbudget     = 250000
totalbudget = 250000
Lbudget     = 0
F           = 0.0005
FS          = 0
```

Benchmark는 `totalbudgetB = 250000`에서 시작한다.

Main trading block:

```python
if data != DD[0] and data != DD[1]:
```

Verified unique-date input에서는:

- row 0: strategy trade 없음, Asset = 250000, benchmark = 250000;
- row 1: strategy trade 없음, Asset = 250000, benchmark = 250000;
- row 2: strategy trading logic 및 benchmark initialization이 처음 실행 가능.

매 row 끝에서, 첫 두 row도 포함하여 `data1 = data`가 실행된다. 따라서 row 2에서 `data1`은 row 1이며 첫 volatility range는 바로 이전 row의 `high-low`를 사용한다.

Source는 왜 한 row가 아니라 두 row를 skip하는지 설명하지 않는다. 이는 observed behavior이며 design requirement라고 추정하지 않는다.

### 14.5 Price tick function — `AP(price)`

`AP()`는 두 값을 반환한다.

- `A`: `Goal()`이 사용하는 price increment;
- `a`: 해당 price band의 lower anchor.

Source table:

| Price range | `A` | `a` |
|---|---:|---:|
| `price < 0.1` | 0.0001 | 0 |
| `0.1 <= price < 1` | 0.001 | 0.1 |
| `1 <= price < 10` | 0.01 | 1 |
| `10 <= price < 100` | 0.1 | 10 |
| `100 <= price < 1000` | 1 | 100 |
| `1000 <= price < 10000` | 5 | 1000 |
| `10000 <= price < 100000` | 10 | 10000 |
| `100000 <= price < 500000` | 50 | 100000 |
| `500000 <= price < 1000000` | 100 | 500000 |
| `1000000 <= price < 2000000` | 500 | 1000000 |
| `price >= 2000000` | 1000 | 2000000 |

Verified BTC input의 모든 observed OHLC price는 KRW 2,000,000보다 크다. Breakout target도 current open에 non-negative range term을 더하므로 active baseline path에서는 `A = 1000`, `a = 2000000`이 사용된다.

함수 이름과 형태는 price-unit/tick 역할을 강하게 시사하지만, 외부 exchange rule 또는 historical rule version은 이 source만으로 확립되지 않는다.

### 14.6 Range 및 target-price calculation

Previous-row range contribution:

```text
Delta(previous_high, previous_low)
= k * (previous_high - previous_low)
```

Raw target:

```text
goal1 = current_open + k * (previous_high - previous_low)
```

`Goal()`:

```text
goal = a + A * (n + int((goal1 - a) / A))
```

Positive price에서는 `int(...)`가 아래 방향으로 절삭된다. 따라서 `n=0`이면 active `A` grid로 target을 아래 방향 절삭한다.

BTC cell에서는:

```python
goal  = Goal(..., n default 0)
goaln = Goal(..., n=0)
```

이므로 `goal`과 `goaln`은 behaviorally identical하다.

Entry condition:

```text
current high > goal
AND current open != 0
AND previous open != 0
```

비교는 `>=`가 아니라 strict `>`다.

Complete daily high를 사용해 사전에 계산된 target을 넘었는지만 판단한다. Intraday path, volume, queue position, partial-fill model, explicit order object는 없다.

### 14.7 Quantity-step function — `MinimumOrder(price)`

먼저:

```text
x = 5000 / price
```

를 계산하고 power-of-ten quantity step `y`를 반환한다.

| `x` range | returned `y` |
|---|---:|
| `x < 0.00001` | 0.000001 |
| `0.00001 <= x < 0.0001` | 0.00001 |
| `0.0001 <= x < 0.001` | 0.0001 |
| `0.001 <= x < 0.01` | 0.001 |
| `0.01 <= x < 0.1` | 0.01 |
| `0.1 <= x < 1` | 0.1 |
| `x >= 1` | 1 |

Verified BTC open-price range에서는 current open에 따라 `0.001`, `0.0001`, `0.00001` quantity step이 baseline에서 사용될 수 있다.

함수명과 `5000` constant는 source evidence지만, 이것이 exchange minimum-order value인지, decimal precision model인지, 다른 규칙인지 source만으로 확정할 수 없다. Gate B에서는 formula만 기록한다.

### 14.8 Start-of-day liquidation

Row 2부터 strategy는 먼저 전 row에서 carry한 BTC를 처리한다.

Normal nonzero-open path:

```text
budget =
    Cbudget
    + int(Lbudget * current_open * (1 - F - FS))

Lbudget = 0
```

`F=0.0005`, `FS=0`이므로 이전 BTC position을 current open에서 0.05% sell fee를 반영해 청산하고 proceeds를 integer cash로 절삭한다.

`current_open == current_high`일 때 special branch가 있으나 BTC cell은:

```python
current_open - 0 * AP(current_open)[0]
```

를 사용하므로 실제 liquidation price는 ordinary branch와 동일하다. Source 구조로는 존재하지만 별도의 economic rule은 아니다.

`current_open == 0`이면:

- `budget = totalbudget`;
- `Lbudget`을 유지;
- current-day entry는 불가능.

Entry가 `previous open != 0`도 요구하므로 zero-open row는 다음 row의 entry eligibility에도 영향을 줄 수 있다.

Ordinary nonzero data에서는 day `t`에 진입한 position을 day `t+1` open에서 먼저 청산하고, 그 뒤 day `t+1`에 새로운 entry를 다시 할 수 있다.

### 14.9 Entry sizing 및 buy-cost accounting

Breakout condition이 true이면:

```python
LGoal = int((1 + Decimal(F)) * goaln)
```

즉 exact buy fee를 notional에서 별도 차감하지 않고 integer fee-adjusted per-unit cost `LGoal`을 만든다.

Quantity step:

```text
y = MinimumOrder(current_open)
```

BTC quantity:

```text
Lbudget =
    y * int((budget / LGoal) / y)
```

따라서 purchasable BTC amount를 `y` multiple로 floor한다.

Residual cash:

```text
Cbudget =
    budget - int(Lbudget * LGoal)
```

Source에서는 multiplication에 `Decimal`을 사용한 뒤 integer cash로 절삭한다.

Entry day의 end-of-day strategy equity:

```text
totalbudget =
    Cbudget + Lbudget * current_close
```

관찰된 핵심 사항:

- quantity-step 및 integer truncation이 허용하는 범위에서 available `budget` 대부분을 사용;
- quantity step은 `goal` 또는 `LGoal`이 아니라 `current_open`으로 선택;
- BTC path에서 `goal`과 `goaln`은 동일;
- short position 없음;
- leverage, borrow, financing, spread, market-impact, partial-fill model 없음.

Breakout condition이 false이면 해당 row는 전액 cash 상태다.

### 14.10 Strategy holding-period semantics

Ordinary nonzero open에서 state transition:

```text
day t-1 close:
    optional BTC position을 close로 mark
        ↓
day t open:
    carry BTC 전량을 open에서 sell fee 반영해 청산
        ↓
day t:
    day t open + day t-1 range로 target 계산
        ↓
day t high > target이면:
    legacy target-cost convention으로 BTC 매수
        ↓
day t close:
    BTC를 close로 mark
```

따라서 ordinary maximum holding interval은 entry day의 target trigger부터 다음 row open까지의 overnight다. KFAC처럼 persistent multi-day long state를 유지하지 않는다.

### 14.11 Buy-and-Hold benchmark state

Benchmark는 별도 `totalbudgetB` state를 사용한다.

첫 두 row에서는 정확히 KRW 250,000 cash 상태다.

Row 2에서 한 번만:

```text
y = MinimumOrder(current_open)

BnHLbudget =
    y * int(
        totalbudgetB
        / ((1 + F) * current_open)
        / y
    )

BnHCbudget =
    totalbudgetB
    - int(BnHLbudget * (1 + F) * current_open)
```

그 이후:

```text
totalbudgetB =
    BnHCbudget + BnHLbudget * current_close
```

Benchmark는 rebalance하지 않고 final row에서도 forced liquidation하지 않는다.

따라서 같은 cell 안에 서로 다른 benchmark 개념 두 개가 존재한다.

1. plot에 쓰는 `BnHAsset`: 첫 두 row는 cash, row 2 open에서 fee/quantity step을 반영해 BTC 매수;
2. console에 출력하는 `Buy and Hold` CAGR:
   ```text
   (last_close / first_close) ** (1 / Period) - 1
   ```
   로서 row-2 entry timing, fee, quantity step, residual cash를 무시한다.

두 output은 동일 계산이 아니므로 renewal 과정에서 조용히 하나로 합치면 안 된다.

### 14.12 Strategy equity, MDD, CAGR

각 row에서:

```text
A = totalbudget
Asset.append(A)
```

KFAC와 달리 strategy equity는 저장 전에 소수 둘째 자리로 round하지 않는다.

Running maximum:

```python
if A >= MAX[-1]:
    MAX.append(A)
```

새 MDD는:

```text
100 * (A - running_peak) / running_peak <= previous_worst
```

일 때 append되며 MDD value는 소수 둘째 자리로 round된다.

Elapsed period:

```text
(last Date - first Date).days / 365
```

Final strategy CAGR:

```text
(final A / 250000) ** (1 / Period) - 1
```

CAGR formula 자체는 KFAC와 같지만 underlying equity precision/accounting path는 다르다.

### 14.13 Output 및 presentation side effect

Cell은:

```text
AssetDF:
Date / Asset / CAGR / MDD

BnHAssetDF:
Date / Asset
```

를 만든다.

Excel에는 `AssetDF`만 저장한다.

Output filename:

```text
filename1
+ "_Asset_"
+ first Date
+ "-"
+ last Date
+ "_k="
+ str(k)
+ ".xlsx"
```

Representative configuration에서는:

```text
KRW-BTC_20230613_Asset_20170925-20230612_k=0.2.xlsx
```

가 되며 이후 Gate C에서 검증되어 frozen regression reference로 승격되었다.

또한:

- strategy CAGR/MDD console 출력;
- 별도 close-to-close Buy-and-Hold CAGR 출력;
- `Asset`과 `BnHAsset` plot;
- optional log scale;
- Malgun Gothic font 설정;
- `plt.show()`;

을 수행한다.

`logscale`은 presentation에만 영향을 주며 backtest state에는 영향이 없다.

### 14.14 Dead 또는 non-material local state

BTC cell에 존재하지만 active financial result에 사용되지 않는 것으로 관찰된 항목:

- `MonthList = [1]`;
- `date = []`;
- `Ibudget = 0`;
- `math` 등 일부 import;
- `current_open == current_high` liquidation branch의 zero-tick adjustment는 ordinary branch와 numerically identical.

여기서는 migration classification을 하지 않는다. Gate B observation일 뿐이다.

### 14.15 Material unknown 및 Gate C boundary

미해결 사항:

- stored `k=0.2` workbook이 이 exact notebook cell/parameter set으로 생성되었는지;
- historical package version;
- `AP()` price band의 intended external meaning/version;
- `MinimumOrder()` 및 `5000` constant의 intended external meaning;
- strict `high > goal`이 intentional인지;
- `LGoal`, sell proceeds, cash deduction의 integer truncation이 intentional인지;
- 첫 두 row를 trading에서 제외한 이유;
- row 2 benchmark initialization과 별도의 printed close-to-close benchmark가 의도적으로 다른 것인지;
- zero-open handling이 실제 예상 data case를 위한 것인지 다른 asset path에서 상속된 것인지.

**선정한 BTC volatility-breakout path의 Gate B는 완료되었다.**

역사적 Gate-B 기록: 당시 다음 단계는 Gate C였다. 현재는 이 target의 Gate C/D/E/F/G가 모두 완료되었으며 resolved baseline과 implementation 상태는 이후 validation/migration section에 기록되어 있다.

## 15. Renewal current flow — BTC volatility breakout

현재 implementation:

```text
tests/fixtures/volatility_breakout/input.csv
또는 동일 contract의 normalized Date/open/high/low/close CSV
    ↓
stockexercise.volatility_breakout_csv.load_volatility_breakout_csv
    ↓
list[VolatilityBreakoutBar]
    ↓
stockexercise.volatility_breakout.run_volatility_breakout
    ↓
VolatilityBreakoutResult
```

Implementation은 positive integer-KRW OHLC row를 사용하고 duplicate/non-monotonic date를 reject한다. Legacy two-row warm-up, previous-range target, AP/Goal price grid, strict `high > target`, MinimumOrder quantity step, next-open liquidation, same-day re-entry, fee, Decimal(float)-compatible integer truncation, unrounded strategy equity, final open BTC position을 보존한다.

Shared `calendar_cagr`, `running_peak_mdd`는 `stockexercise.metrics`에 존재한다. KFAC도 strategy-specific equity 생성은 유지한 채 이 shared metric function을 사용하도록 최소 refactor했다.

Gate F는 완료되었다. 최종 local check에서 pytest 17개 전부 통과했고 Ruff도 `All checks passed!`를 출력하여 KFAC와 volatility-breakout regression을 모두 검증했다.

## 16. Legacy as-is flow — 인버스 ETF backtest cell 1

Source: legacy revision `7574aea6b09207b9704261338c3da10071d9cc95`; notebook `실험용/인버스 백테스트.ipynb`, blob `ede8eb5254d1026054d64c94becb3d3cd715b1b1`; 선택한 cell index 1, stored execution count `13`.

### 16.1 Input 및 alignment behavior

Cell은 reverse-chronological CSV 4개를 읽으며 date join을 수행하지 않고 동일 row index가 같은 거래일이라고 가정한다. 선택한 run의 최대 dependency window인 row 0~399를 비교한 결과 네 series의 normalized date가 **400/400 일치**했다.

Source가 참조하는 root-level `코스피지수 내역.csv`는 archived root에 없다. Archived `코인전략/코스피지수 내역.csv` (blob `26a0e70d9711d93e17ccfc0d3229cf34a9b5fa21`)는 notebook stored daily state 301개와 final result를 정확히 재현한다. 따라서 이 파일의 **content는 Gate C 재현용 KOSPI input으로 인정**하지만 original root-path/file identity는 검증되지 않았다.

### 16.2 Time direction 및 active window

`len(KOSDAQSmall)=2107`에서 loop는 `I=300, 299, ..., 0`으로 매핑되므로 실행은 2021-07-13부터 2022-09-30까지 301 row의 정방향 시간 순서다.

### 16.3 Signal calculation

KOSDAQ Small/KOSPI Small 3/5/10-row close average를 계산하지만 선택한 cell의 active condition에서는 사용하지 않는다.

`PMA100`은 일반적 100일 평균이 아니라 `sum(KOSPI close[I+1] ... close[I+99]) + KOSPI open[I] / 100`을 계산한다. 이는 Gate B 당시 observation이며, 이후 Gate D에서 explicit legacy-compatibility path에만 보존하기로 classification했다.

BUY gap 식에는 current-day `KOSPI close[I]`가 들어가지만 execution은 current-day inverse open으로 모델링되어 same-day close look-ahead가 존재한다.

### 16.4 Position 및 execution state

초기값은 `CASH=5,000,000`, `STOCK=0`, `BUYPRICE=0`, `HOLDINGLENGTH=0`. BUY는 inverse open이 5,000 미만이면 + KRW 5, 이상이면 + KRW 10을 적용하고 `int(CASH / price)` 정수 수량을 사용한다. SELL은 open - KRW 5/10에서 전량 청산한다. Transaction fee는 없다.

`HOLDINGLENGTH`는 순수 holding-period counter가 아니다. Flat HOLD 및 failed BUY에서도 증가하며 successful BUY에서도 reset되지 않는다. Stop-loss block은 comment 처리되어 있다.

### 16.5 Equity 및 stored result

Daily equity는 `POCKET = CASH + STOCK * inverse_close`. 2022-09-30 final state는 open position을 유지하며 `CASH=1,650`, `STOCK=1,010`, `POCKET=5,501,100`, `OUTPUTRATE=10.022%`다.

### 16.6 Gate B 결론

**인버스 ETF backtest cell 1의 Gate B는 완료되었다.** Historical note: 여기서 확인한 suspicious semantics는 이후 Gate D classification, Gate E implementation, Gate F validation까지 완료되었다.

## 17. Renewal current flow — 인버스 ETF compatibility

현재 implementation:

```text
tests/fixtures/inverse_etf/input.csv
    ↓
stockexercise.inverse_etf_csv.load_inverse_etf_csv
    ↓ reverse chronology를 strictly increasing unique date로 normalize
list[InverseETFBar]
    ↓
stockexercise.inverse_etf.run_inverse_etf_backtest
    ↓
InverseETFResult
    ├─ 301 row state
    ├─ final cash / stock / equity
    └─ output_rate_percent
```

Normalized input boundary는 active financial logic에서 실제 사용하는 date, inverse open/close, KOSPI open/close만 유지한다. Dead KOSPI/KOSDAQ Small moving-average calculation, inactive stop-loss, notebook presentation은 core에 옮기지 않았다.

Compatibility core는 selected cell의 비정상적인 `PMA100` arithmetic, current-day-close-dependent BUY formula, whole-share sizing, +/- KRW 5/10 inverse-open execution adjustment, exact legacy counter transition, explicit fee 없음, final open-position mark-to-market을 명시적으로 보존한다.

Adapter는 reverse-chronological fixture input을 받을 수 있지만 core에는 strictly increasing unique-date sequence를 전달한다. 따라서 implicit same-row coupling을 제거하면서 frozen Gate C baseline은 변경하지 않는다.

Gate E implementation과 Gate F validation은 완료되었다. 사용자가 current main에서 전체 suite를 실행하여 pytest 26개가 모두 통과했고, 새 301-row inverse regression과 기존 KFAC/volatility-breakout regression이 함께 검증되었으며 Ruff도 `All checks passed!`를 출력했다.

## 18. Legacy as-is flow — 양방향 leverage/inverse breakout cell 0

Source:
- legacy revision `7574aea6b09207b9704261338c3da10071d9cc95`;
- notebook `실험용/양방향백테스트_코드만.ipynb`, blob `31774e802c08c2796470c210c789a31382d8a723`;
- selected cell index 0, execution count `null`, stored output 없음;
- exact input `실험용/코스피지수 내역20040102-20230125실험용.csv`, blob `35cb1c161aa63908c57bd2bf26bb1012c649f686`.

### 18.1 Input identity 및 integrity

Exact archived CSV는 **4,717 row**, **28 column**이며 2004-01-02부터 2023-01-25까지 strictly increasing unique valid date를 가진다.

Selected cell은 date 및 leverage/inverse OHLC를 사용한다. 첫 row의 product open/high/low는 비어 있지만 source가 2004-01-02와 2004-01-05를 명시적으로 skip하므로 첫 active row 2004-01-06은 fully populated 2004-01-05를 previous-day reference로 사용한다.

Populated product row 4,716개에서:
- leverage `high >= low`: 4,716/4,716;
- inverse `high < low`: **4,716/4,716**.

따라서 inverse previous-day range `int(high)-int(low)`는 모든 active day에서 음수이며 -14,511~-5 범위다. 이것이 labeling 문제인지 intentional transform인지는 아직 확정하지 않는다.

### 18.2 State transition

초기 상태는 `Cbudget=250000`, `Lbudget=0`, `Ibudget=0`, `F=0.00153`이다.

각 active row 시작 시 carried leverage/inverse position을 current-day **low** × `(1-F)`로 먼저 liquidate한 뒤 두 position을 0으로 reset한다. 이어 current open + previous-day integer range의 0.5배로 leverage/inverse breakout target을 계산한다.

Branch order:

```text
if leverage high >= leverage target:
    LONG
elif inverse high >= inverse target:
    INVERSE
else:
    FLAT
```

Inverse range가 항상 음수이므로 inverse target은 모든 active day에서 floored current inverse open보다 낮다.

### 18.3 Branch 및 accounting behavior

Exact input 전체:
- LONG: **1,782** day;
- INVERSE: **2,903** day;
- FLAT: **30** day;
- skip: **2** row;
- 두 breakout condition 동시 true: **48** day.

48개 simultaneous-trigger row는 전부 `if ... elif` priority 때문에 LONG을 선택한다.

Entry price는 `int((1 + Decimal(F)) * target)`, share는 `int(Decimal(budget)/Decimal(entry_price))` all-in integer quantity이며 residual cash를 보존한다. End-of-row equity는 선택 product의 integer-truncated current close로 mark한다. Final forced liquidation은 없다.

Next-row liquidation에는 exact current-day low를 사용한 뒤 같은 날 breakout re-entry가 가능하다. Daily OHLC에는 low와 breakout trigger의 intraday order가 없으므로 explicit bar-path ambiguity가 존재한다.

### 18.4 Exact source-derived reproduction

4,717 row literal source-semantic reproduction:
- first active 2004-01-06: INVERSE, 2 shares, equity 255,576;
- first LONG 2004-01-08: 2 shares, equity 252,255;
- final 2023-01-25: INVERSE;
- final cash: **219**;
- final inverse shares: **1,727,975,937,060,071,383,046,018,140,714,253**;
- final equity: **1,909,413,410,451,378,878,265,850,045,489,249,784**.

Selected cell에는 stored notebook output이 없으므로 이것은 historical stored output match가 아니라 source-derived reproduction이다.

### 18.5 CAGR inconsistency

Active input은 365-day 기준 약 **19.0767 years**인데 source는 `(A/250000)**(1/2.01)-1`을 출력한다. Notebook에는 2021-2023 input path가 comment 상태로 남아 있고 2004-2023 기간이 약 19.125년이라는 comment도 있다. 따라서 `2.01`은 stale constant일 가능성이 매우 높지만 author intent는 직접 검증되지 않았다.

### 18.6 Gate B 결론

**양방향 leverage/inverse breakout cell 0의 Gate B는 완료되었다.**

Gate C는 exact archived input과 literal source semantics에서 deterministic **source-derived** baseline을 동결해야 한다. Always-negative inverse range, current-day-low liquidation, intraday bar-path ambiguity, simultaneous-trigger LONG priority, stale CAGR exponent는 Gate D에서 classification하며 조용히 수정하지 않는다.

## 19. Renewal current flow — 양방향 breakout compatibility

Gate E implementation:

```text
tests/fixtures/bidirectional_breakout/input.csv
    ↓
stockexercise.bidirectional_breakout_csv.load_bidirectional_breakout_csv
    ↓
list[BidirectionalBar]
    ↓
stockexercise.bidirectional_breakout.run_bidirectional_breakout
    ↓
BidirectionalResult
```

Adapter는 normalized UTF-8 fixture를 읽고 첫 row의 missing open/high/low를
보존하면서 strictly increasing unique date를 요구한다.

Core는 precision 28 / ROUND_HALF_EVEN local Decimal context를 명시적으로
소유한다. Integer OHLC truncation, negative inverse range, current-day-low
liquidation, same-day re-entry, LONG-first tie priority, fee `0.00153`,
precision-induced quantity rounding, negative residual cash, close mark, final
open position을 보존한다.

Generic execution/accounting, multi-series alignment, monetary-precision
abstraction은 도입하지 않았다.

Gate E와 Gate F validation은 완료되었다. Final current-main run은 `37 passed in 0.43s`, Ruff는 `All checks passed!`였으며 네 번째 slice는 Gate G까지 완료되었다.


## 20. Legacy as-is flow — fixed 50:50 quant/USD monthly rebalancing

### 20.1 Gate B 근거 범위

선정 source:

- legacy revision: `7574aea6b09207b9704261338c3da10071d9cc95`;
- notebook: `실험용/달러+퀀트 백테스트_코드만.ipynb`, code cell 0;
- notebook blob: `f827e2fdca8529faef499d22dad306a84e586b92`;
- FX input: `실험용/원달러환율.csv`, blob
  `6c036dc264b5cb1f65f0885c9fffc861a2afed73`;
- quant-account input: `실험용/2500거래내역.csv`, blob
  `8688993278a5ad071c5ee1ab203653202b7ee11a`.

Selected cell에는 stored output이 없다. 이 절은 Gate B를 위해 literal source
flow와 독립적으로 replay한 state transition을 기록한다. Gate C frozen
baseline이 아니며 suspicious behavior에 대한 migration classification도 하지
않는다.

### 20.2 Input contract 및 alignment

FX CSV는 2007-01-01~2022-10-10의 4,117 row다. Date는 strictly increasing이고
unique하다. Selected cell은 `날짜`, `오픈`, `종가`만 소비한다.
`거래량`에는 missing value 3,329개가 있지만 이 path에서는 사용하지 않는다.
Unnamed trailing column도 이 path에서는 사용하지 않는다.

Quant-account CSV는 2007-01-02~2022-10-07의 3,897 row다. Date는 strictly
increasing이고 unique하며 named column 8개 모두 missing value가 0개다.
Selected cell은 state transition에 `날짜`와 `총자산`을 사용한다.
`남은 현금`은 `TDC`에 할당하지만 이후 계산에서 사용하지 않는다.

Quant date 3,897개 모두 FX input에 존재한다. Loop는 quant date를 기준으로
진행하므로 FX에만 존재하는 220 date는 portfolio state를 만들지 않는다.

### 20.3 초기화

Source는 다음 상태를 설정한다.

```text
InitialAsset = 50,000,000 KRW
F = 0.00175
SMA = 25,000,000
DMA = 25,000,000
W = 25,000,000
D = 0 USD
```

2007-01-02에는 nominal 50:50 allocation 상태를 유지하고 USD를 매수하지 않는다.

2007-01-03에는 current FX open에 fee를 포함해 최초 USD를 매수한다.

```text
BUYwdo = (1 + F) * open
D = int(DMA / BUYwdo)
W = DMA - BUYwdo * D
DMA = W + D * close
```

관찰된 상태는 다음과 같다.

```text
SMA = 25,000,000
D = 26,975 USD
W = 405.8878125... KRW
DMA = 24,983,302.1378125... KRW
Asset = 49,983,302.1378125... KRW
```

### 20.4 Month transition 감지

각 quant date에서 source는

```text
Month = int(str(date)[4:-2])
```

를 계산하고 다음 중 하나가 true이면 새 달의 첫 row로 처리한다.

```text
previous_month < current_month
or
previous_month + current_month == 13
```

두 번째 조건은 December-to-January transition을 처리한다. 따라서 rebalance는
calendar month의 1일이 아니라 새 달에 존재하는 첫 **quant-data date**에서
발생한다.

Active span 전체의 month-transition rebalance는 189회다.

- USD-buy branch: 123회;
- USD-sell branch: 66회.

### 20.5 Monthly rebalance state transition

Rebalance 직전 sleeve value를 `SMA`, `DMA`라고 하자. Source는 직전 두
sleeve의 합계 절반을 target으로 사용하되, 새 quant sleeve를 기록할 때 current
quant-account return을 즉시 반영한다.

`SMA >= DMA`이면 USD를 매수한다.

```text
Twdo = (1 + F) * open
BD = int((SMA - DMA) / (2 * Twdo))
D = D + BD
W = W + (SMA - DMA) / 2 - BD * Twdo
```

`SMA < DMA`이면 USD를 매도한다.

```text
q = ceil((DMA - SMA) / (2 * open))
D = D - q
W = W
    + open * (q - int((DMA - SMA) / (2 * open)))
    - F * open * q
```

이후 두 sleeve를 다음과 같이 갱신한다.

```text
SMA = int(
    (quant_asset_today / quant_asset_previous_month_end)
    * (SMA_pre + DMA_pre) / 2
)
DMA = int(W + D * close)
OofSMA = quant_asset_today
SMAofBeginningoftheMonth = SMA
```

따라서 quant sleeve는 underlying position이나 `남은 현금`을 재구성하지 않고
archived `총자산` series를 이용해 rescale된다.

### 20.6 Intra-month state transition

Non-rebalance row에서는 다음을 계산한다.

```text
SMA = int(
    (quant_asset_today / quant_asset_month_start)
    * SMA_month_start
)
DMA = int(W + D * close)
SMAofEndoftheMonth = quant_asset_today
```

Month 안에서는 USD quantity `D`와 residual KRW `W`가 바뀌지 않는다.

Sell-side residual formula 때문에 `W`는 음수가 될 수 있다. 최초 음수 residual은
2008-12-01이다.

```text
W = -1,842.18069999... KRW
```

Negative `W` 상태는 2,188 row이고 final residual은
`-224,341.878429... KRW`다. Gate B에서는 이를 compatibility requirement나
defect로 결정하지 않고 관찰 behavior로만 기록한다.

### 20.7 Asset, MDD, source CAGR

각 row의 total asset은 다음과 같다.

```text
Asset = SMA + DMA
```

Source는 running peak를 유지하고 current drawdown이 이전 worst drawdown보다
작거나 같을 때만 MDD list에 새 값을 기록한다.

Literal source path를 독립적으로 전체 replay한 2022-10-07 final state는:

```text
SMA = 436,851,266 KRW
DMA = 428,638,384 KRW
D = 302,974 USD
W = -224,341.878429... KRW
Asset = 865,489,650 KRW
MDD = -6.35%
```

Running-peak `-6.35%` drawdown은 2008-10-08 peak를 기준으로
2008-10-14에 처음 도달한다.

Source CAGR는 다음 식을 사용한다.

```text
(Asset / 50,000,000) ** (1 / 15.76) - 1
```

결과는 약 `0.19831727297872437`이다. Active 2007-01-02~2022-10-07 span은
5,757일이며 365.25 days/year 기준 약 15.76180698년이다. 따라서 hard-coded
`15.76`은 active span과 약 0.66일 차이로 수치상 일치하지만 source는 작성자의
의도를 설명하지 않는다.

### 20.8 Gate B 결론

**Fixed 50:50 quant/USD monthly-rebalancing cell 0의 Gate B는 완료되었다.**

Gate C로 진행하기에 필요한 관찰 evidence를 확보했다.

- exact archived source/input identity 확인;
- consumed input contract와 date alignment 확인;
- initialization, month detection, rebalance, intra-month scaling, FX fee,
  integer-USD holding, residual-KRW behavior, MDD, source CAGR을 end-to-end trace;
- stored notebook output이 없으므로 Gate C는 historical output reproduction을
  주장하지 않고 explicit source-derived reference를 생성해야 한다.

이는 처음으로 deep inspection한 allocation/rebalancing portfolio 사례다.
이 사례 하나만으로 project-wide portfolio, execution, FX-accounting,
rebalancing abstraction을 정당화하지 않는다.


## 21. Renewal 다섯 번째 slice flow — USD/quant 50:50 compatibility

Gate D에서 승인한 boundary를 Gate E에서 구현했다.

```text
fx_input.csv
    ↓ load_fx_rates_csv
list[FXRateRow] ─────────────────┐
                                ├─ run_usd_quant_50_50
quant_input.csv                  │
    ↓ load_quant_equity_csv      │
list[QuantEquityRow] ────────────┘
                                ↓
                    USDQuant5050Result
                        ├─ 3,897 row states
                        ├─ legacy_cagr
                        └─ shared running_peak_mdd
```

Core는 input order/unique, exact compatibility initialization date, positive
finite numeric input, 모든 quant date의 FX coverage를 검증한다. Extra FX date는
허용하며 quant-driven state loop에서는 사용하지 않는다.

Source string/month-list 방식 대신 parsed `date`의 year/month transition을
사용하면서 first-quant-row-of-new-month frozen semantics를 유지한다.
Binary64 arithmetic, integer USD, source `int`/`ceil` operation order,
negative residual KRW, legacy `15.76`-year CAGR reporting은 의도적으로 보존한다.
Dead `TDC`와 notebook print side effect는 제거했다.

Gate E local evidence:

- focused core/CSV test: `12 passed in 0.04s`;
- Python syntax compile: 통과;
- new-file line-length scan: 100 초과 없음;
- committed fixture 독립 replay: 3,897/3,897 state mismatch 0.

Complete repository pytest/Ruff를 통과했다고 주장하지 않는다. Gate F는 pending이다.


### 21.1 Gate F/G validation 종료

사용자 local complete current `main` validation:

```text
50 passed in 1.07s
All checks passed!
```

Complete suite에는 fifth-slice focused test, CSV adapter test, 3,897-row
regression test가 포함된다. Gate F를 validated로 종료하고 다섯 번째 slice를
Gate G까지 완료 처리한다. Validation으로 추가 compatibility/architecture
변경은 발생하지 않았다.


## 22. Legacy as-is flow — KODEX 반도체 ETF volatility breakout

### 22.1 수정된 evidence boundary

Gate B에서 초기 target selection을 수정했다. Archived full-period output을
정확히 재현하는 executable evidence는 `변동성 돌파.ipynb`의 **code cell 2**이며
cell 1이 아니다.

Stable evidence:

- legacy revision: `7574aea6b09207b9704261338c3da10071d9cc95`;
- notebook blob: `d900c1016b9b62ab6590aacf6b336b20d77db36c`;
- selected cell: **2** ("test ver");
- input: `KODEX 반도체_20230525.xlsx`, blob
  `2ecd0b60ab282bf0f26f03d39154af32a516ec3d`;
- archived output: `KODEX 반도체_Asset_20060627-20230525_k=0.2.xlsx`,
  blob `e05d0fe7c39ba17cd1e27dcc176ac51db3d9b9e7`;
- representative parameter: `ETF='네'`, `k=0.2`, full input date range.

Cell 1은 ETF run을 시작했지만 stored execution이 `KeyboardInterrupt`로 끝난다.
Cell 2는 2022+ shorter range의 successful ETF execution을 저장하고 있으며,
더 중요하게 literal full-period semantics가 archived full-period workbook을
정확히 재현한다.

### 22.2 Input contract

Input workbook은 2006-06-27~2023-05-25의 4,181 data row다.

Columns:

```text
Unnamed index / Date / Open / High / Low / Close / Volume
```

검증:

- date strictly increasing;
- duplicate date 0;
- Date/Open/High/Low/Close/Volume missing 0;
- Open/High/Low/Close zero 0.

Selected path는 Date/Open/High/Low/Close를 소비하고 Volume은 사용하지 않는다.

### 22.3 Configuration 및 price-step rule

Representative run:

```text
initial capital = 250,000 KRW
ETF = '네'
k = 0.2
F = 0.0000420870
FS = 0
```

ETF mode에서 `AP(price)`는 모든 price band에서 **5 KRW tick**을 반환한다.
Anchor는 legacy price band마다 달라지지만 tick size는 5 KRW다.

첫 두 row 이후 각 row에서:

```text
delta = k * (previous_high - previous_low)
goal  = current_open + delta를 legacy 5-KRW grid 아래쪽으로 정렬
goaln = goal + 3 ticks = goal + 15 KRW
```

Entry trigger:

```text
current_high > goal
and current_open != 0
and previous_open != 0
```

Legacy entry:

```text
LGoal = int((1 + Decimal(F)) * goaln)
quantity = int(Decimal(budget) / Decimal(LGoal))
cash = budget - int(Decimal(quantity) * Decimal(LGoal))
equity = cash + quantity * current_close
```

### 22.4 Next-row liquidation

Carried long position은 다음 eligible row에서 새 entry 판단 전에 청산된다.

일반 branch:

```text
budget = cash + int(quantity * current_open * (1 - F - FS))
```

`current_open == current_high`이면 source는 two-tick penalty를 사용한다.

```text
exit_price_basis = current_open - 10 KRW
budget = cash + int(quantity * exit_price_basis * (1 - F - FS))
```

이후 position을 0으로 만들고 같은 row에서 다시 진입할 수 있다.

Full representative path:

- entry **2,559회**;
- 실제 held-position next-row exit **2,558회**;
- exit 후 same-row re-entry **1,579회**;
- held-position exit 중 `open == high` two-tick penalty **493회**;
- final row open position **61,095 shares**.

First entry:

```text
date = 2006-07-04
goal = 8,430
legacy entry price = 8,445
quantity = 29
cash = 5,095
close = 8,366
equity = 247,709
```

첫 next-row exit는 2006-07-05다.

### 22.5 Metric, comparison series, persistence

End-of-row equity를 `Asset`에 append하고 running peak/worst drawdown을
계산한다.

Buy-and-hold comparison도 별도로 생성한다. 이 input의 close-only calendar-span
buy-and-hold CAGR는 약 `0.07987347937894729`이다.

Source period:

```text
Period = elapsed days / 365
       = 16.92054794520548
```

Strategy report:

```text
final Asset = 1,808,437,599 KRW
CAGR = 0.6907810985258158
MDD = -19.53%
```

Final source state는 final close 29,600 KRW 기준 ETF 61,095 shares와
cash 25,599 KRW다.

Persistence:

- `AssetDF`: Date / Asset + 모든 row에 broadcast된 scalar CAGR/MDD;
- archived full-period output은 exact 4,181 row;
- `BnHAssetDF`를 생성하고 strategy/BnH를 plot;
- shown cell은 `AssetDF`만 Excel로 저장하며 `BnHAssetDF`는 저장하지 않음.

### 22.6 Archived-output replay

Exact archived input에 literal cell-2 ETF semantics를 replay했다.

```text
input rows              4,181
archived output rows    4,181
Asset mismatches            0
final Asset       1,808,437,599
CAGR              0.6907810985258158
MDD              -19.53%
```

Inspected cell/input/output 사이에 강한 executable relation을 확인했다.
Stored artifact를 넘어선 historical provenance까지 별도로 주장하지 않는다.

### 22.7 Gate B 결론

**KODEX 반도체 ETF full-period `k=0.2` cell 2 path의 Gate B를 완료했다.**

Gate C에서는 normalized OHLC input과 row-level source state를 동결하고 archived
4,181-row output도 historical reference로 보존해야 한다. Migration
classification이나 shared volatility-breakout abstraction 결정은 아직 하지 않는다.


### 22.8 Gate C frozen baseline

Gate C에서 여섯 번째 target evidence를 다음에 고정했다.

```text
tests/fixtures/etf_volatility_breakout/
├── input.csv
├── expected_states.csv
└── metadata.json
```

`input.csv`는 4,181 row의 실제 consumed normalized field
`Date/Open/High/Low/Close`를 담는다.

`expected_states.csv`는 각 row마다 다음을 고정한다.

- event;
- rounded trigger goal;
- entry price basis;
- exit price basis;
- trade quantity;
- cash;
- holdings;
- Asset;
- running peak;
- row 시점 worst MDD.

Stable fixture identity:

```text
input.csv
Git blob: d4a6a56c19a94a22a38f7832feccb3b0c3864ef2
SHA-256: 414f70752fa8e3d52ff440998ee12ccb0f61c7552961cfdd92fcdcbdf92da16c

expected_states.csv
Git blob: 9fd5d36b56eb4771174a990077bd5e8149bb44f6
SHA-256: 1d6e500c7e792fafe5c44c8d7e9ef2cbd776cd00daaeb915caf7abf88ccef664
```

Current `main`에서 committed fixture를 다시 읽어 checksum, 4,181-row count,
event count, final state가 captured metadata와 모두 일치함을 확인했다.

이는 evidence capture일 뿐이다. 어떤 semantics를 preserve/redesign/share/defer할지
Gate D decision은 아직 하지 않았다.


### 22.9 Gate D migration decision

Gate D에서는 여섯 번째 target을 **별도 ETF compatibility slice**로 분류했다.

재사용을 승인한 범위는 의도적으로 좁다.

- shared `calendar_cagr`;
- shared `running_peak_mdd`.

ETF execution/accounting은 slice-specific으로 유지한다. Frozen ETF path는
price grid, whole-share sizing, fee/precision arithmetic, next-open liquidation,
`open == high` penalty, zero-open guard가 BTC와 materially 다르므로 기존 BTC
volatility-breakout state machine을 generic화하거나 execution에 재사용하지 않는다.

`open == high` two-tick liquidation penalty는 compatibility에서만 보존한다.
Intended corrected rule이 입증되지 않았으므로 조용히 고치지 않고 corrected
execution을 deferred로 둔다.

Gate E acceptance는 exact 4,181-row Gate C state path와 frozen summary
count/result다. Row-level integer tolerance 완화는 승인하지 않는다.


### 22.10 Gate E implementation flow

Gate D에서 승인한 별도 ETF compatibility boundary를 Gate E에서 구현했다.

```text
tests/fixtures/etf_volatility_breakout/input.csv
    ↓ load_etf_volatility_breakout_csv
list[ETFVolatilityBreakoutBar]
    ↓
run_etf_volatility_breakout
    ↓
ETFVolatilityBreakoutResult
    ├─ 4,181 row states
    ├─ shared calendar_cagr
    ├─ shared running_peak_mdd
    └─ buy-and-hold CAGR summary
```

Core는 ETF-specific target-grid rounding, whole-share sizing, source
Decimal/float/int operation order, next-open liquidation, same-row re-entry,
`open == high` two-tick penalty, close marking, final open position behavior를
보존한다.

Adapter는 normalized I/O를 strategy calculation과 분리하며 duplicate/non-monotonic
date를 reject한다. 동시에 source-compatible zero-Open guard path를 위해 zero
Open은 허용한다.

Gate E에는 focused core test, CSV adapter test, full 4,181-row regression test를
추가했다.

현재 sandbox check:

- focused core/CSV test: `10 passed in 0.10s`;
- Python syntax compile: PASS;
- 새 파일 line length <= 100: PASS;
- committed source/test blob SHA가 local validated file과 정확히 일치.

Complete repository pytest/Ruff는 아직 통과했다고 주장하지 않는다. Gate F는
pending이다.


### 22.11 Gate F/G validation 종료

사용자 local complete current `main` validation:

```text
.............................................................                                                    [100%]
61 passed in 1.07s
All checks passed!
```

Committed 4,181-row ETF full regression이 이 suite에 포함된다. Gate F를
validated로 종료하고 여섯 번째 slice를 Gate G까지 완료 처리한다. Tolerance
완화, fixture 수정, financial-semantic 변경은 필요하지 않았다.

## 23. Legacy as-is flow — TradingView strategy-4 accounting/analytics workbook

### 23.1 근거 boundary

선정한 일곱 번째 target:

- legacy revision: `7574aea6b09207b9704261338c3da10071d9cc95`;
- workbook: `코인전략/트레이딩뷰 모의투자전략 4_170101-.cell`;
- workbook Git blob: `be5bf1eb8adee98c7631a3699bf185817196ec94`;
- CSV export: `코인전략/트레이딩뷰 모의투자전략 4_170101-.csv`;
- CSV Git blob: `e15650689d0226167b08debc5b2fd92cdc282ee4`.

Workbook은 OLE/BIFF spreadsheet다. Primary sheet에는 2017-01-01부터
2023-05-31까지 2,342개 날짜 row가 있다. State/analytics 값은
2023-02-15까지 2,237개 row에 채워져 있고, 마지막 105개 row는 날짜만 있다.

이 workbook은 upstream signal generator가 아니다. A-E column은 Date,
position event, cash, BTC 수량, BTC price의 저장 값이다. F-J는 Asset,
legacy CAGR 한 셀, running peak, current drawdown, running MDD를 계산하는
downstream analytics다.

### 23.2 State 및 analytics flow

```text
upstream market/signal/execution logic
    ↓ unknown / 현재 baseline 밖
stored daily account state
Date / position / cash / BTC / BTC price
    ↓
Asset = cash + BTC * BTC price
    ↓
RunningPeak = running MAX(Asset)
    ↓
DrawdownPercent = 100 * (Asset - RunningPeak) / RunningPeak
    ↓
RunningMDDPercent = running MIN(DrawdownPercent)
    ↓
legacy reporting CAGR cell
(F2236 / F2)^(1 / 6.01) - 1
```

2,237 active row에서 관찰된 event/state behavior:

- LONG event: 172;
- CLOSE event: 171;
- no-event row: 1,894;
- action event는 LONG/CLOSE가 교대로 나타나며 마지막 row는 long 상태;
- no-event row에서는 cash와 BTC state가 유지됨;
- positive BTC holding은 0.05 BTC의 배수.

정확한 upstream signal condition, execution-price source, sizing rule은 아직
미확인이다. 대부분의 transition은 buy/sell 0.05% fee와 0.05-BTC quantity
increment에 부합하지만 예외가 있으므로 이를 verified executable contract로
취급하지 않는다.

### 23.3 Workbook/CSV 관계

Workbook cached value와 CSV export를 2,342개 날짜 전체에서 대조했다.

- date mismatch: 0;
- action 위치 mismatch: 0;
- serialization 수준의 floating representation을 제외한 numeric C-J mismatch: 0.

CSV text encoding 때문에 Korean action label이 깨져 있다. Workbook `롱`은
CSV의 `氛`, workbook `청산`은 `没魂`에 대응한다. 따라서 Gate C fixture는
event를 `LONG`, `CLOSE`, `NONE`으로 normalize한다.

### 23.4 Gate C frozen baseline

Frozen fixture:

```text
tests/fixtures/tradingview_strategy4_accounting_analytics/
├── state_input.csv
├── expected_analytics.csv
└── metadata.json
```

Fixture boundary는 upstream signal/execution logic을 복원했다고 가장하지 않고
precomputed account state에서 시작한다.

`state_input.csv` — 2,237 rows:

```text
Date, Event, Cash, BTC, BTCPrice
```

`expected_analytics.csv` — 2,237 rows:

```text
Date, Asset, RunningPeak, DrawdownPercent, RunningMDDPercent
```

Stable SHA-256:

- `state_input.csv`: `a8ff17bda77a0a404c0095762c2be8cd7e27ecc3021d216ae2144b7e40001bd6`;
- `expected_analytics.csv`: `ba589e950a4eb316c2ea9a6f57a11a2386403048fb0ea8f8ffb4c2071742236c`.

저장된 legacy 값에 대한 formula replay 최대 residual:

- Asset: `7.28e-12`;
- RunningPeak: `0`;
- DrawdownPercent: `4.98e-10`;
- RunningMDDPercent: `4.72e-10`.

Legacy CAGR `0.8417149507`은 reporting evidence로만 freeze한다. Formula는
마지막 active 2023-02-15 Asset이 아니라 2023-02-13 Asset을 사용하고 기간도
`6.01`년으로 hard-code한다. Gate C는 이 convention을 승인하지 않는다.

**Gate C baseline capture 및 verification 완료. Gate D migration classification은 pending이다.**

### 23.5 Gate D boundary

승인된 일곱 번째 slice runtime flow:

```text
normalized stored account state
Date / Event / Cash / BTC / BTCPrice
    ↓
row Asset / RunningPeak / DrawdownPercent / RunningMDDPercent
    ↓
corrected shared calendar_cagr summary
```

Legacy workbook과의 intentional difference:

- 깨진 CSV action label은 runtime에서 허용하지 않음;
- trailing date-only 105 row는 runtime input에서 제외;
- stale legacy CAGR formula/value를 canonical renewal CAGR로 반환하지 않음;
- upstream signal/execution logic을 복원하지 않음.

Row analytics path는 Gate C baseline과 compatibility 대상이며 summary CAGR는
Gate D에서 승인한 intentional correction이다.

### 23.6 Gate E implementation flow

구현된 runtime path:

```text
normalized state_input.csv
Date / Event / Cash / BTC / BTCPrice
    ↓
load_tradingview_strategy4_analytics_csv
    ↓
list[TradingViewStrategy4State]
    ↓
run_tradingview_strategy4_analytics
    ↓
row Asset / RunningPeak / DrawdownPercent / RunningMDDPercent
    ↓
TradingViewStrategy4AnalyticsResult
    └─ corrected shared calendar_cagr summary
```

Adapter는 다음을 reject한다.

- required field 누락;
- 깨진 legacy action token;
- non-finite numeric value;
- negative BTC;
- non-positive BTCPrice;
- duplicate 또는 non-monotonic date.

Core도 계산 전에 typed sequence boundary를 다시 검증하며 non-positive/non-finite
Asset을 만드는 row를 reject한다.

Source spreadsheet reader, pandas dependency, TradingView network call, signal
generator, execution engine, 추정 fee/sizing rule은 runtime path에 포함하지 않는다.

 
## 24. 여덟 번째 target Gate B — Upbit 거래수익률 risk-management experiment

### 24.1 선택한 source boundary

여덟 번째 migration target은 다음 notebook 내부의 좁고 deterministic한 path다.

- legacy source: `코인전략/트레이딩뷰 업비트 비트코인 전략.ipynb`;
- legacy revision: `7574aea6b09207b9704261338c3da10071d9cc95`;
- source blob: `f4512a46d810cf476b3e4f6f84a95cbecbb17926`;
- selected cells: 6, 7, 9, 13, 14, 15.

남은 Gate A 후보를 비교한 뒤 이 path를 선택했다. 대표 국내주식 notebook은
live KRX/Selenium/web scraping 의존성이 크고, 확인한 Pine Script는 TradingView
lower-timeframe 실행 환경에 의존하며 archived output과의 provenance가 아직
검증되지 않았다. 반면 선택한 notebook path에는 고정된 65개 return sequence와
stored deterministic output을 가진 pure state transition이 존재한다.

Target은 notebook 전체가 아니다. Random simulation, plotting, stale interactive
state, 관련 없는 exploratory cell은 초기 migration boundary에서 제외한다.

### 24.2 Input 및 normalization

Cell 6은 순서가 있는 65개 percentage return을 정의한다.

```text
a = [r_1, r_2, ..., r_65]
```

그리고 다음 gross return multiplier로 변환한다.

```text
g_t = 1 + r_t / 100
```

선택한 path에는 date, symbol, OHLCV, order, fee, market-calendar input이 없다.
따라서 sequence order가 유일하게 명시된 time-like ordering이다.

Notebook에는 65개 percentage return의 provenance가 기록되어 있지 않다.
이 값들은 experiment의 embedded source data임은 확인되지만 추가 근거 없이
verified historical trade record라고 설명해서는 안 된다.

### 24.3 `Kriskmanagement` state transition

Cell 9은 세 state series를 정의한다.

- `C`: cash-like state;
- `I`: invested/risk-bearing state;
- `B = C + I`: total account state.

초기 state:

```text
C_0 = 0.5
I_0 = 0.5
B_0 = 1.0
```

Gross return `g_t >= 1`이면:

```text
I_{t+1} = I_t * (g_t + 1) / 2
C_{t+1} = C_t + I_t * (g_t - 1) / 2
```

Gross return `g_t < 1`이면:

```text
C_{t+1} = C_t / 2
I_{t+1} = C_{t+1} + g_t * I_t
```

두 branch 모두 reallocation 전 total-account identity가 다음과 같다.

```text
B_{t+1} = C_t + g_t * I_t
```

`g_t = 1 + r_t / 100`이므로 branch condition은 percentage return의
non-negative / negative 구분과 동일하다. `Kriskmanagement`라는 이름은 legacy
evidence로 유지하되, notebook 근거만으로 이 policy에 더 강한 경제적 의미를
부여하지 않는다.

선택한 state transition에는 transaction fee, slippage, financing, borrowing,
leverage limit, price rounding, execution-price convention이 존재하지 않는다.

### 24.4 Downstream managed-return path와 reproducibility evidence

Cell 13은 다음을 호출한다.

```text
rK0 = Kriskmanagement(a2)[0]
```

그리고 인접 total account state에서 input observation당 하나의 managed gross
return을 만든다.

```text
rK_t = B_t / B_{t-1}
```

확인된 dimension:

- input percentage return: 65;
- normalized gross return: 65;
- initial state를 포함한 `B`, `C`, `I` path: 각각 66 values;
- managed gross-return path `rK`: 65 values.

Cell 6 input을 cell 9에 독립 replay한 결과 stored cell 14가 출력한 66개 값과
maximum absolute difference `0`으로 모두 일치했다. 마지막 total account
state는 다음과 같다.

```text
B_65 = 28.150701063417365
```

Cell 15는 notebook의 `var` helper를 사용해 65개 managed gross return의
population standard deviation을 계산하며 저장 값은 다음과 같다.

```text
0.14927252104811034
```

독립 replay도 stored float representation까지 동일한 값을 재현한다.

### 24.5 Notebook-state hazard

이 notebook에는 materially inconsistent한 interactive state가 존재하므로
명시적 dependency boundary 없이 top-to-bottom executable baseline으로 취급하면
안 된다.

특히:

- cell 5는 첫 `-1.51%` observation이 빠진 별도 64-element `a` sequence를
  정의하고 `C`, `I`, `B`, `r`이라는 같은 이름의 변수를 독립적으로 생성한다;
- cell 6은 다시 65-element sequence를 정의하고 `a2`를 생성한다;
- cell 9은 선택 대상인 conditional `Kriskmanagement` function을 정의한다;
- cell 13은 `Kriskmanagement(a2)`에서 선택한 managed path를 만든다;
- cell 14는 그 managed total path를 출력한다;
- cell 24의 `MDD(B)`에서 `B`는 cell-13 `rK0`가 아니라 이전 cell-5 object를
  가리킨다.

Stored execution count도 notebook이 선형 순서로 실행되지 않았음을 확인시킨다.
따라서 cell-24 MDD output, cell-5 account path, 기타 stale-variable output은
여덟 번째 target의 compatibility boundary에 포함하지 않는다.

### 24.6 Gate B 결론과 Gate C boundary

선택한 `Kriskmanagement` transformation boundary에 대한 Gate B는 완료되었다.

다음 Gate C baseline은 다음을 freeze해야 한다.

1. cell 6의 exact 65 percentage returns;
2. normalized gross returns 또는 deterministic normalization rule;
3. cell 9의 66개 `C`, `I`, `B` state 전체;
4. 인접 state에서 계산한 65개 managed gross returns;
5. source revision/blob identity와 notebook cell identity.

Gate C는 transformation 자체만 검증한다. Return provenance와 해당 sequence가
특정 historical TradingView/Upbit strategy를 나타낸다는 주장은 미확정이며
compatibility claim 밖에 둔다.


### 24.7 Gate C frozen baseline

Gate C에서 선택한 transformation을 다음 세 fixture로 동결했다.

```text
tests/fixtures/upbit_risk_management/input_returns.csv
tests/fixtures/upbit_risk_management/expected_states.csv
tests/fixtures/upbit_risk_management/metadata.json
```

Fixture identity:

- `input_returns.csv`: 65 rows, SHA-256
  `ac74414ec1089a0c9439f54aba2c97cbf5d86068e74fc100d0f5c6bcba1b54c9`;
- `expected_states.csv`: initial state 포함 66 rows, SHA-256
  `54b3f9716415dd7c694a80b6a64605993fd4870306a1019cce1ea93e5d53e6f6`.

정확한 Gate C dependency chain은 다음과 같다.

```text
cell 6 embedded returns / normalization
    ↓
cell 9 Kriskmanagement state transition
    ├─ cell 13 adjacent managed-return calculation
    ├─ cell 14 stored total-account path
    └─ cell 15 summary statistic
         ↑
       cell 7 avg/var helper
```

이는 cell 15가 `var`를 호출함에도 cell 7을 생략했던 기존 Gate B의 축약
dependency chain을 정정한다.

Independent source replay 결과:

- stored cell-14 `TotalAccount` 66개 전부 exact match;
- stored cell-13 managed gross return 65개 전부 exact match;
- final state:
  `Cash=5.772139005015864`,
  `Invested=22.378562058401503`,
  `TotalAccount=28.150701063417365`;
- non-negative-return branch 38회, negative-return branch 27회.

Stored cell-15 population standard deviation은
`0.14927252104811034`이다. Binary64 replay에서는 exact하게 재현했다.
별도 Python 3.13.5 / NumPy 2.3.5 check에서는
`0.14927252104811037`로 계산되어 absolute difference
`2.7755575615628914e-17`가 발생했다. 이는 state-path divergence가 아니라
environment/math-library 수준의 last-bit 차이로 기록한다.

Historical Python/NumPy version과 65개 embedded return의 provenance는 여전히
미확인이다. 이 sequence가 verified historical Upbit/TradingView trade
record라는 claim은 하지 않는다.

**Gate C baseline capture 및 verification 완료. 다음 단계는 Gate D migration
classification이다.**

### 24.8 Gate E implementation flow

Gate D에서 승인한 fixed-return transformation을 named target-specific
compatibility module로 Gate E에서 구현했다.

```text
tests/fixtures/upbit_risk_management/input_returns.csv
    ↓ load_upbit_risk_management_csv
list[UpbitRiskManagementInput]
    ↓
run_upbit_risk_management
    ↓
UpbitRiskManagementResult
    ├─ structured state 66 rows
    ├─ managed gross return 65개
    ├─ branch count 38 / 27
    └─ population standard deviation summary
```

Production file:

- `src/stockexercise/upbit_risk_management.py`;
- `src/stockexercise/upbit_risk_management_csv.py`.

CSV boundary는 `Index,ReturnPercent`를 요구하며 exact fixture order를 보존하고
index가 1부터 contiguous하게 증가하도록 검증하며 non-finite return을 reject한다.
Date, symbol, market, execution, provenance field는 새로 만들지 않는다.

Core는 Gate D에서 승인한 initial state와 branch equation을 보존하고 notebook
display output 대신 structured row를 반환한다. Population-standard-deviation
calculation은 named compatibility slice 내부에 유지한다. Generic portfolio,
risk-management, statistics, execution, TradingView abstraction은 도입하지 않았다.

Committed Gate C fixture에 대한 independent replay 결과:

```text
input rows                 65
state rows                 66
state mismatches            0
managed-return mismatches   0
non-negative branches      38
negative branches          27
final TotalAccount          28.150701063417365
```

Committed Gate E test는 branch equation, `GrossReturn == 1` boundary,
input validation, CSV ordering, full fixture regression을 포함한다.
Complete repository pytest와 Ruff는 Gate F 작업으로 남긴다.

### 24.9 Gate F/G validation closure

Complete Gate E checkout에서 사용자가 수행한 local validation:

```text
79 passed in 1.14s
All checks passed!
```

Complete repository suite에는 여덟 번째 slice의 focused test, CSV-adapter test,
fixture regression test가 포함된다. Gate F를 validated 처리하고 여덟 번째
slice를 Gate G까지 완료한다. Tolerance 완화, fixture 수정, state-transition
semantic 변경, 새 shared abstraction 도입은 필요하지 않았다.

## 25. Ninth target Gate B — 국내주식 fundamental factor calculation

### 25.1 Source boundary와 provenance

아홉 번째 migration target은 국내주식 fundamental/factor 계산 slice로 선정했다. 전체 Selenium 수집기를 한 번에 migration하지 않고, legacy가 수집한 재무/시장 값을 받아 deterministic factor를 계산하는 boundary를 우선 추적한다.

Primary inspected legacy evidence:

```text
legacy revision: 7574aea6b09207b9704261338c3da10071d9cc95
실험용/Values.py
  blob d698d0352b13e13715ad230f1ea41cfcee2f283a
실험용/stock program_ver_naver007KOSPI.ipynb
  blob 3e7daaac24717725e0fa6f87ce2e6bbd9be5dc1b
```

Notebook family는 KRX KIND에서 종목 목록을 받고, WiseReport의 연간/분기 손익계산서·재무상태표·현금흐름표를 positional numeric-cell index로 읽으며, Naver Finance에서 현재 가격/주식 수를 읽어 시가총액을 만든 뒤 factor와 raw financial columns를 Excel로 저장한다.

`Values.py`와 selected notebook이 공유하는 12개 helper 중 11개는 동일하다. 차이는 `EPSGrowthYOY()`이다. Notebook helper에는 `return A`가 있지만 현재 `Values.py` helper에는 return statement가 없다. 따라서 현재 `Values.py`를 직접 호출하면 해당 helper 결과는 항상 `None`이다. 이 차이는 Gate D 전에는 수정하지 않는다.

### 25.2 Observed calculation mapping

Selected notebook에서 확인한 주요 계산은 다음과 같다.

- 매출 QoQ: `100 * (N1[4] - N1[3]) / N1[3]`;
- 매출 YoY: 분기 `N1[4]` 대 `N1[0]`, 실패 시 연간 `N01[4]` 대 `N01[3]` fallback;
- trailing net income: `N1[169] + N1[170] + N1[171] + N1[172]`;
- 순이익 QoQ/YoY: `N1[172]` 대 `N1[171]` / `N1[168]`;
- trailing operating cash flow: `N3[1] + N3[2] + N3[3] + N3[4]`;
- PER: 시가총액 / 최근 4개 분기 순이익 합, 실패 시 연간 순이익 fallback;
- PBR label: 시가총액 / `N2[4]`;
- PCR: 시가총액 / 최근 4개 분기 영업현금흐름 합, 실패 시 연간 값 fallback;
- PSR: 시가총액 / 최근 4개 분기 매출 합, 실패 시 연간 값 fallback;
- ROE label: `100 * 최근 4개 분기 순이익 합 / N2[4]`;
- GP/A: 최근 4개 분기 매출총이익 합 / `N2[4]`.

Notebook 자체가 `N2[0:4]` 구간을 자산총계로 출력하므로, legacy의 `PBR`과 `ROE` label은 source formula상 자산총계를 denominator로 사용한다. 이는 conventional label semantics와 충돌하지만 Gate B에서는 observed behavior로만 기록하며 correction 여부는 Gate D로 넘긴다.

주식 수 출력/EPS 계산은 `N2[160:164]`를 사용하지만, 두 `주식 수 변화량` helper 호출은 `N2[154:156]`을 사용한다. 따라서 그 두 output label과 실제 positional index의 의미는 아직 unresolved이다.

### 25.3 Historical workbook provenance 비교

세 historical workbook을 binary XLSX structure까지 직접 검사했다.

**`kospi20220823.xlsx`**

- blob: `a76d6e011aabecfa5adab229214ed2df0d7a789d`;
- sheets: `저장`, `재무정보_없음`, `보류`;
- 저장 sheet dimension: `A1:BE769`;
- output schema는 `회사명`, `종목코드`, `업종`, `현재가(원)`, 두 주식 수 변화량, `시가총액(천)`, PER/PBR/PCR/PSR/ROE/GP/A, EPS/매출/순이익 성장률, cash-flow/sales/gross-profit/operating-profit/net-income/asset/liability columns까지 selected `stock program_ver_naver*` family와 일치한다;
- filename도 해당 family의 `'kospi' + YYYYMMDD + '.xlsx'` persistence rule과 일치한다.

Exact generator version은 확정할 수 없다. `stock program_ver_naver004/005/006/007KOSPI.ipynb`가 동일한 날짜형 filename rule과 매우 유사한 output schema를 공유하며, sanitized legacy repository는 original history가 아니라 단일 snapshot commit으로 보존되었기 때문이다. 따라서 provenance claim은 **naver KOSPI source family 수준에서는 verified**, exact notebook version 수준에서는 unresolved로 제한한다.

Workbook의 `EPS성장률(YOY)`에는 실제 값이 존재하므로, return statement가 없는 현재 standalone `Values.py::EPSGrowthYOY` behavior가 이 workbook을 직접 생성한 결과는 아니다.

**`kospi211005.xlsx`**

- blob: `44a8549f0e696f23e9cba9f4ba22bfe8a8c616ee`;
- sheets는 동일한 3-sheet pattern;
- 저장 sheet dimension: `A1:CE712`;
- `업종`, EPS/매출/순이익 성장률이 없고, EBITDA·영업활동자산부채변동·차입금·현금성자산 등 더 넓은 legacy quarterly schema를 가진다;
- 이는 root `stock program_ver003/004/006KOSPI.ipynb` 계열과 강하게 대응하지만 selected naver factor family의 schema와는 다르다.

**`kospi_finance7.xlsx`**

- blob: `3ecbe85c3fe85e3d9f288cd448bc969aec97e989`;
- 저장 sheet dimension: `A1:BR1424`;
- financial columns가 `-5yr ... -1yr` annual convention을 사용하고 selected naver quarterly-factor schema 및 current helper boundary와 맞지 않는다.

따라서 두 파일은 이번 ninth target의 Gate C baseline candidate에서 제외한다.

### 25.4 Gate C candidate validation

`kospi20220823.xlsx`의 exported raw columns만으로 다시 계산 가능한 primary-path formula를 전체 저장 sheet에 대해 독립 replay했다. 비교는 binary64 arithmetic에서 relative/absolute scale `1e-9` 이하 차이를 match로 처리했다.

```text
PER                 756 / 756 match
PBR                 767 / 767 match
PCR                 754 / 754 match
PSR                 755 / 755 match
ROE                 756 / 756 match
GP/A                755 / 755 match
sales QoQ           760 / 760 match
sales YoY           752 / 752 match
net-income QoQ      760 / 760 match
net-income YoY      753 / 753 match
trailing OCF        754 / 754 match
trailing net income 756 / 756 match
```

즉 reconstructable primary-path observations에서는 확인한 12개 formula가 모두 workbook output과 일치했다.

12개 항목을 동시에 재현할 수 있는 representative rows도 확인했다. 예:

- row 6 — LG에너지솔루션 (`373220`);
- row 13 — 현대중공업 (`329180`);
- row 15 — 일진하이솔루스 (`271940`);
- row 18 — 롯데렌탈 (`089860`);
- row 20 — 크래프톤 (`259960`).

반면 EPS growth와 두 주식 수 변화량은 필요한 historical share-count positional inputs가 workbook에 완전하게 export되지 않아 workbook만으로 deterministic replay할 수 없다. 연간 fallback branch도 해당 annual raw inputs가 output workbook에 모두 보존되지 않으므로 별도 provenance 없이 primary Gate C fixture에 포함하지 않는다.

### 25.5 Gate C baseline candidate decision

Ninth target의 Gate C baseline candidate는 **`kospi20220823.xlsx`**로 선정한다.

초기 deterministic fixture boundary는 workbook 전체를 그대로 compatibility oracle로 삼지 않고, exported raw columns만으로 독립 재계산 가능한 primary-path factor subset으로 제한한다:

- sales QoQ/YoY;
- net-income QoQ/YoY;
- trailing operating cash flow;
- trailing net income;
- legacy-labeled PER/PBR/PCR/PSR/ROE/GP/A.

EPS growth, share-count changes, annual fallback semantics, live KRX/WiseReport/Naver acquisition, point-in-time filing availability는 이번 frozen baseline에서 제외하고 명시적으로 deferred한다.

**Gate B as-is tracing 및 Gate C candidate selection은 완료되었다. 다음 작업은 `kospi20220823.xlsx`에서 작은 deterministic fixture를 추출하고 exact input/output contract와 source identifiers를 동결하는 것이다.**

### 25.6 Gate C frozen baseline

Gate C에서 `kospi20220823.xlsx`의 five representative rows를 deterministic fixture로 동결했다.

Committed fixture:

```text
tests/fixtures/domestic_fundamental_factors/input_fundamentals.csv
tests/fixtures/domestic_fundamental_factors/expected_factors.csv
tests/fixtures/domestic_fundamental_factors/metadata.json
```

Selected workbook rows:

- row 6 — LG에너지솔루션 (`373220`);
- row 13 — 현대중공업 (`329180`);
- row 15 — 일진하이솔루스 (`271940`);
- row 18 — 롯데렌탈 (`089860`);
- row 20 — 크래프톤 (`259960`).

Input fixture는 calculation에 필요한 market capitalization과 quarterly raw financial values만 보존한다. Expected fixture는 다음 12개 legacy output을 frozen oracle로 보존한다.

- legacy PER/PBR/PCR/PSR;
- legacy ROE percent / GP/A ratio;
- sales QoQ/YoY;
- net-income QoQ/YoY;
- trailing operating cash flow;
- trailing net income.

Fixture identity:

```text
input_fundamentals.csv
  git blob 007eba747feb56724e736b03ea8468439249d10d
  sha256   2899935bc726c71aa1064c129baeb1d0e7cdb6c0f97b6bdc38490d1dd0703fad

expected_factors.csv
  git blob 6360e8040445de4c85b41bfd352b36b3f090224e
  sha256   d443f163fcad72931b6abee0b28bdaf40fb752cfe745c7beccad874c01532a45
```

Legacy evidence identity:

```text
revision 7574aea6b09207b9704261338c3da10071d9cc95
workbook kospi20220823.xlsx
blob     a76d6e011aabecfa5adab229214ed2df0d7a789d
sheet    저장
range    A1:BE769
```

Five-row fixture replay에서 frozen expected value와 source-formula 재계산의 최대 absolute difference는
`2.2737367544323206e-13`, 최대 scale-adjusted relative difference는
`4.4368519110436454e-16`였다. Gate C metadata는 binary64 replay acceptance를
`rel_tol=1e-12`, `abs_tol=1e-12`로 고정한다.

이 tolerance는 business-semantic drift를 허용하기 위한 것이 아니라 decimal workbook
serialization과 binary64 operation-order 수준의 차이를 수용하기 위한 것이다.

Gate C baseline에서 계속 제외한다:

- EPS growth;
- labeled share-count changes;
- annual fallback branches;
- live KRX/WiseReport/Naver acquisition;
- filing publication/availability/restatement timing;
- legacy PBR/ROE label-formula correction.

따라서 **ninth target Gate C는 완료**되었다. 다음 active gate는 Gate D이며, 특히
legacy-labeled PBR/ROE와 source-family discrepancy를 어떤 migration classification으로
처리할지 결정해야 한다.

### 25.7 Gate D migration decision

Gate D는 frozen 12-output primary path를 숫자 의미, public naming, input boundary, unresolved legacy behavior로 분리해 classification한다.

#### KEEP SEMANTICS / REIMPLEMENT

다음 numerical semantics는 Gate C에서 historical workbook과 재현되었으므로 그대로 reimplement한다.

- sales QoQ / YoY;
- net-income QoQ / YoY;
- trailing operating cash flow;
- trailing net income;
- PER;
- PCR;
- PSR;
- GP/A;
- legacy workbook에서 `PBR`로 저장된 `MarketCap / TotalAssets` numerical formula;
- legacy workbook에서 `ROE`로 저장된 `100 * TrailingNetIncome / TotalAssets` numerical formula.

마지막 두 항목은 **숫자 formula만** 보존한다. Renewal public API가 이를 conventional PBR/ROE라고 부르지는 않는다.

#### REDESIGN

Legacy notebook의 positional/global-state boundary는 explicit target-specific input contract로 바꾼다.

```text
legacy
fin_elementN1 / N2 / N3 positional arrays
+ global stock_tvalue
+ mixed float / "NA" outputs

renewal Gate E boundary
named numeric fields with explicit units
    ↓
pure target-specific calculation
    ↓
structured numeric result
```

또한 misleading legacy labels를 다음처럼 분리한다.

- legacy `PBR` numerical behavior -> **`LegacyMarketCapToAssetsRatio`**;
- legacy `ROE` numerical behavior -> **`LegacyTrailingNetIncomeToAssetsPercent`**.

Gate C fixture의 `LegacyPBR` / `LegacyROEPercent` column 이름은 historical oracle identity로 유지한다. Gate E regression test는 이 historical column을 renewal의 explicit compatibility field에 mapping한다. Fixture 자체는 수정하지 않는다.

이번 Gate E slice의 supported domain은 Gate C가 증명한 **finite numeric primary-path inputs with non-zero required denominators**로 제한한다. Legacy의 mixed string sentinel `"NA"`를 새 production API에 그대로 전파하지 않는다. Undefined denominator 또는 missing field 처리의 broader semantics는 baseline이 없으므로 compatibility claim 밖에 두고 명시적으로 reject한다.

#### DEFER

다음은 evidence가 부족하거나 별도 migration target이 필요한 것으로 분류한다.

- conventional PBR calculation: 필요한 book/equity denominator 및 timing semantics가 frozen baseline에 없음;
- conventional ROE calculation: 필요한 equity denominator와 denominator convention이 frozen baseline에 없음;
- EPS QoQ / YoY growth;
- 두 labeled share-count-change output;
- annual fallback branch;
- standalone `Values.py::EPSGrowthYOY` missing-return defect의 isolated fix;
- live KRX KIND / WiseReport / Naver acquisition;
- filing publication date, availability lag, revision/restatement policy;
- exact generating naver notebook version recovery;
- generic/project-wide factor or fundamental-data abstraction.

`Values.py::EPSGrowthYOY`의 missing `return A`는 verified defect처럼 보이지만, 해당 path의 exact raw-input baseline이 이번 Gate C에 없으므로 **KEEP WITH FIX**로 즉시 구현하지 않고 DEFER한다. 향후 EPS migration에서 baseline을 먼저 확보해야 한다.

#### DROP

이번 Gate D에서는 component를 project-wide DROP으로 판정하지 않는다. Machine-specific Selenium orchestration과 notebook scheduling은 현재 factor slice의 boundary 밖에 있을 뿐이며, 별도 acquisition migration 전에 obsolete라고 단정할 evidence가 부족하다.

### 25.8 Gate E acceptance direction

Gate E는 새로운 shared framework가 아니라 ninth-target 전용 pure calculation slice로 제한한다.

Expected implementation shape:

```text
DomesticFundamentalFactorInput
    ↓
calculate_domestic_fundamental_factors
    ↓
DomesticFundamentalFactorResult
```

Required acceptance evidence:

1. committed five-row Gate C fixture를 읽어 12 frozen outputs를 모두 재현한다;
2. comparison policy는 Gate C의 `rel_tol=1e-12`, `abs_tol=1e-12`를 변경하지 않는다;
3. explicit compatibility names인
   `LegacyMarketCapToAssetsRatio`,
   `LegacyTrailingNetIncomeToAssetsPercent`를 사용하고 conventional PBR/ROE라는 public name으로 노출하지 않는다;
4. positional HTML indices, Selenium, Naver/WiseReport requests, global state, machine-specific paths를 core calculation module에 넣지 않는다;
5. non-finite input과 required zero denominator를 explicit validation error로 reject하고, 이 behavior를 historical compatibility라고 주장하지 않는다;
6. fixture-derived regression 외에 formula-level focused tests를 둔다;
7. project-wide/shared factor abstraction은 도입하지 않는다;
8. Gate E 이후 Gate F에서 complete repository pytest와 Ruff를 수행한다.

Allowed intentional differences are therefore explicit named inputs/results, removal of hidden/global state, explicit validation, and corrected **naming** of the two misleading legacy labels. Frozen numerical semantics themselves는 변경하지 않는다.

**Gate D는 완료되었다. 다음 active gate는 Gate E — Small implementation slice다.**

### 25.9 Gate E implementation status

Gate D에서 승인한 target-specific pure calculation slice를 구현했다.

Production module:

- `src/stockexercise/domestic_fundamental_factors.py`.

Main API:

```text
DomesticFundamentalFactorInput
    ↓ calculate_domestic_fundamental_factors
DomesticFundamentalFactorResult
```

Implementation characteristics:

- input은 market cap, 5-quarter sales/net-income series, 4-quarter OCF/gross-profit series, current total assets를 explicit field와 unit-bearing name으로 받는다;
- legacy positional `fin_elementN*`, global `stock_tvalue`, Selenium/network request, machine-specific path는 core에 없다;
- frozen numerical semantics는 sales/net-income growth, trailing OCF/net income, PER/PCR/PSR/GP-A와 two legacy asset-based ratios를 재현한다;
- historical `PBR` behavior는 `legacy_market_cap_to_assets_ratio`로, historical `ROE` behavior는 `legacy_trailing_net_income_to_assets_percent`로 노출한다;
- result에 conventional `pbr` / `roe` field는 만들지 않았다;
- finite numeric input만 허용하며, required denominator가 0인 경우 explicit `ValueError`로 reject한다;
- legacy mixed `"NA"` sentinel은 production result에 도입하지 않았다;
- historical helper들의 floating-point addition order가 다른 부분은 fixture compatibility를 위해 필요한 범위에서 그대로 반영했다.

Added tests:

- `tests/test_domestic_fundamental_factors.py`;
- `tests/test_domestic_fundamental_factors_regression.py`.

Focused test는 formula-level behavior, explicit legacy naming, non-finite/non-numeric input rejection,
required zero-denominator rejection을 검증한다. Regression test는 Gate C five-row fixture의
12 outputs를 `rel=1e-12`, `abs=1e-12`로 검증하며 frozen fixture/tolerance를 변경하지 않는다.

Isolated targeted validation에서 branch와 동일한 production module/test contents 및 frozen fixture를
사용해 다음을 확인했다.

```text
11 passed in 0.06s
```

Python compile check도 통과했다. 현재 실행 환경에는 Ruff module/command가 없어 focused Ruff는
실행하지 못했다. Complete repository pytest와 Ruff는 Gate F에서 사용자 local checkout 또는
동등한 complete checkout으로 수행해야 한다.

따라서 Gate E 상태는 **implemented**이며 다음 active gate는 Gate F — Validation and regression이다.

### 25.10 Gate F/G validation closure

사용자 complete local checkout에서 branch 전체 validation을 수행했다.

```text
python -m pytest -q
90 passed in 0.98s

python -m ruff check .
All checks passed!
```

이 결과는 Gate E에서 추가한 11개 targeted/regression tests를 포함한 complete repository suite가
기존 79-test baseline에서 90 tests로 증가했고, 모두 통과했음을 의미한다.

Gate F acceptance:

- complete repository pytest: PASS;
- Ruff: PASS;
- Gate C five-row / twelve-output regression: passing suite에 포함;
- frozen fixture/tolerance 변경 없음;
- Gate D에서 승인하지 않은 conventional PBR/ROE 또는 deferred semantics 추가 없음;
- no network/Selenium/global-state dependency introduced in the calculation core.

Gate G reconciliation 결과:

- implementation과 Gate D classification 일치 확인;
- canonical EN/KO data-flow 및 migration-map sync 완료;
- work log handoff를 validation-complete 상태로 갱신;
- ninth slice의 deferred 범위는 그대로 유지한다.

따라서 **domestic-equity fundamental factor calculation ninth migration slice를 Gate G까지 완료**한다.

최종 migration classification:

- **KEEP SEMANTICS / REIMPLEMENT**
  - sales QoQ / YoY;
  - net-income QoQ / YoY;
  - trailing operating cash flow;
  - trailing net income;
  - PER / PCR / PSR / GP/A;
  - two historical asset-based ratio formulas.
- **REDESIGN**
  - positional/global inputs -> explicit named/unit-bearing inputs;
  - historical PBR label -> `legacy_market_cap_to_assets_ratio`;
  - historical ROE label -> `legacy_trailing_net_income_to_assets_percent`;
  - mixed `"NA"` output -> explicit validation for the supported numeric domain.
- **DEFER**
  - conventional PBR/ROE;
  - EPS growth;
  - share-count changes;
  - annual fallback;
  - standalone `EPSGrowthYOY` missing-return correction;
  - live acquisition;
  - point-in-time filing semantics;
  - exact notebook-version provenance;
  - generic/shared factor abstraction.
- **DROP**
  - none at project-wide scope.

Ninth target status: **complete through Gate G**.

## 26. Tenth target Gate B — KOSPI/KOSDAQ Small composite market-timing signal

### 26.1 Selected boundary and source identity

열 번째 migration target은 KOSPI Small과 KOSDAQ Small의 종가를 합성하여 3/5/10일 이동평균과 BUY/SELL market-timing signal을 계산하는 deterministic signal slice다.

Primary legacy evidence:

```text
legacy revision
7574aea6b09207b9704261338c3da10071d9cc95

실험용/마켓타이머ver2.ipynb
blob 44880f0b168f117833f91811144231cdba8230ba

실험용/마켓타이머.ipynb
blob 1c866c4470c2bf20b9363252f2677fa350dd57a3
```

두 notebook 모두 저장된 metadata상 Python 3.7.11 kernel을 사용한다. Legacy repository history에서는 notebook과 candidate CSV가 모두 sanitized snapshot commit에서 처음 나타나므로 original creation/generation history는 복구되지 않는다.

Initial migration boundary:

```text
KOSPI Small close series
+ KOSDAQ Small close series
        ↓
same-date observations
        ↓
combined close = KOSPI Small + KOSDAQ Small
        ↓
MA3 / MA5 / MA10 including current observation
        ↓
BUY / SELL labels
```

Selenium/browser acquisition, provider-specific HTML parsing, current-clock output, downstream stock selection, portfolio accounting, and trade execution are outside this Gate B calculation boundary.

### 26.2 Source-version comparison

**`마켓타이머.ipynb`**

- provider: SamsungPOP domestic-index page;
- KOSPI Small selection: Selenium option `소형주`;
- KOSDAQ Small selection: Selenium option `KOSDAQ Small`;
- parsed nodes: `#grid_data div`;
- ten closes are stored at positional offsets `0, 3, ..., 27`;
- current observation: `PS[0]` / `DS[0]`.

Stored execution output records:

```text
2010.4
2090.54
...
2477.55
2549.16
...
2022-10-11 19:08:07.626203
DON'T BUY and SELL
```

This output verifies that the notebook was executed against live page state and that the first selected value was treated as the current observation. It does not establish historical CSV provenance because the archived CSV pair ends before this execution date.

**`마켓타이머ver2.ipynb`**

- provider: Investing.com KOSPI Small / KOSDAQ Small historical-data pages;
- parsed rows: `tr.datatable_row__qHMpQ`;
- ten closes are read from positional offsets `2 ... 11`;
- numeric parsing uses brittle string slicing after `get_text().replace(',', '')`;
- current observation: `PS[2]` / `DS[2]`.

Stored execution output records ten KOSPI values and ten KOSDAQ values followed by:

```text
2023-02-08 19:14:07.281603
BUY and DON'T SELL
```

Provider and parsing differ, but the downstream calculation and signal conditions are equivalent between the two notebooks.

### 26.3 Exact calculation mapping

Let the ten observations be ordered current-first:

```text
P[i] = KOSPI Small close at offset i
D[i] = KOSDAQ Small close at offset i
C[i] = P[i] + D[i]
i = 0 ... 9
```

The notebooks calculate:

```text
Current = C[0]

MA3  = (C[0] + C[1] + C[2]) / 3
MA5  = (C[0] + ... + C[4]) / 5
MA10 = (C[0] + ... + C[9]) / 10
```

The current observation is therefore included in every moving average.

Legacy BUY label:

```text
BUY
if Current >= MA3
or Current >= MA5
or Current >= MA10

otherwise
DON'T BUY
```

Legacy SELL label:

```text
SELL
if Current < MA3
and Current < MA5
and Current < MA10

otherwise
DON'T SELL
```

For finite ordinary numeric values these two labels are complementary. The legacy code contains no explicit NaN/non-finite validation; with non-comparable values this complementarity is not guaranteed. Gate B records this only as a source-property and makes no migration decision.

### 26.4 Side effects and hidden assumptions

Observed side effects/assumptions:

- opens a live browser and waits fixed wall-clock durations;
- relies on provider-specific DOM ordering and positional parsing;
- uses a hard-coded ChromeDriver path in the older notebook and a local `chromedriver.exe` in related experiments;
- prints current wall-clock `datetime.now()`;
- does not persist the calculated signal itself;
- assumes both index series provide corresponding current-first observations;
- does not check dates before combining corresponding positions;
- has no missing-value, duplicate-date, stale-page, or non-finite-value validation;
- does not define trade execution timing after the BUY/SELL label is produced.

The signal calculation can therefore be separated from acquisition without assuming that provider/browser behavior is part of the desired renewal semantics.

### 26.5 Archived historical input candidates

The legacy snapshot contains two historical CSV files with the same index labels and Investing.com-style OHLCV schema:

```text
KOSPI Small Sized 내역.csv
blob 6da3c27db2a871725691c1ae7eafa5f485379787

KOSDAQ Small 내역.csv
blob 7c78ac287b8cc8dec6719483d5397dd47a3cab53
```

Both schemas are:

```text
날짜, 종가, 오픈, 고가, 저가, 거래량, 변동 %
```

Structural inspection:

```text
KOSPI Small rows     2691
date range           2011-11-03 .. 2022-09-30
strict file ordering newest -> oldest
duplicate dates      0

KOSDAQ Small rows    2107
date range           2014-03-10 .. 2022-09-30
strict file ordering newest -> oldest
duplicate dates      0

common dates         2107
KOSDAQ dates missing from KOSPI overlap: 0
10-observation signal windows after warm-up: 2098
```

Thus every KOSDAQ observation in this archive has a same-date KOSPI observation.

The CSV files and notebooks all enter Git history only through the sanitized snapshot commit. Their exact generating command and original download timestamp are therefore unresolved. The pair is a **Gate C candidate historical input**, not yet a provenance-proven output of either notebook.

### 26.6 Exploratory source-rule replay

As a Gate B consistency check, the source rule was replayed against the archived pair after same-date alignment.

Full overlap exploratory signal counts:

```text
signal observations  2098
BUY                  1500
SELL                  598
```

Because finite-value legacy BUY and SELL rules are complementary, `DON'T BUY = 598` and `DON'T SELL = 1500`.

Exact current-first replay of the latest archived 10 observations produces:

```text
date     2022-09-30
Current  4484.24
MA3      4482.073333333333
MA5      4543.022
MA10     4785.206
BUY      BUY
SELL     DON'T SELL
```

This verifies that the archived pair can execute the inspected deterministic rule. It does **not** yet make the 2,098-row replay a frozen compatibility baseline; stable fixture identity, parsing contract, and expected-output capture belong to Gate C.

### 26.7 Gate B conclusion

Gate B as-is tracing is complete for the selected deterministic boundary.

VERIFIED:

- the two notebook versions share the same downstream market-timing calculation;
- their acquisition providers/parsing implementations differ;
- current close is included in MA3/MA5/MA10;
- archived KOSPI/KOSDAQ Small CSVs provide 2,107 aligned dates and can produce 2,098 complete ten-observation signal windows;
- an exploratory full-overlap replay produces 1,500 BUY and 598 SELL observations.

UNRESOLVED:

- exact original provenance/download time of the archived CSV pair;
- whether either CSV pair was the exact input used for any historical decision or portfolio run;
- timezone/session-close interpretation of provider data;
- desired missing/non-finite behavior;
- execution timing after a market-timing signal;
- whether BUY/SELL should remain two labels or become one regime state.

**Next gate: Gate C — freeze the exact archived input identities/parsing contract and a reproducible full 2,098-row source-rule signal baseline before any migration classification or implementation.**

### 26.8 Gate C frozen baseline

Gate C에서 archived KOSPI/KOSDAQ Small pair의 exact identity, parsing contract, normalized aligned input,
그리고 full source-rule expected signal oracle을 동결했다.

Committed fixtures:

```text
tests/fixtures/small_cap_market_timing/aligned_closes.csv
tests/fixtures/small_cap_market_timing/expected_signals.csv
tests/fixtures/small_cap_market_timing/metadata.json
```

#### Source byte identity

```text
KOSPI Small Sized 내역.csv
  git blob 6da3c27db2a871725691c1ae7eafa5f485379787
  sha256   a23178d39e2dd8993e49a7b2d657ace75d13fde248ca4b503c6cf048fb1b0153
  bytes    208293
  encoding UTF-8 with BOM
  LF       2691

KOSDAQ Small 내역.csv
  git blob 7c78ac287b8cc8dec6719483d5397dd47a3cab53
  sha256   246e9c57c055c628528465a904c0cc6a835dfdb133b202c8ae67bce92310b8bb
  bytes    162557
  encoding UTF-8 with BOM
  LF       2107
```

Original download/generation provenance는 sanitized one-commit legacy history에서 복구되지 않는다.
따라서 baseline은 **archived-input identity verified / original acquisition provenance unresolved**로
기록한다.

#### Frozen parsing contract

Raw header:

```text
"날짜","종가","오픈","고가","저가","거래량","변동 %"
```

Parsing:

- row는 exact seven double-quoted fields로 읽는다;
- `날짜`: ASCII space를 제거하고 `YYYY-MM-DD` 형식 요구;
- `종가`: thousands comma를 제거하고 IEEE-754 binary64 float로 parse;
- raw file ordering은 strict newest -> oldest;
- duplicate date는 허용하지 않는다;
- KOSDAQ 날짜마다 same-date KOSPI observation이 존재해야 한다;
- normalized fixture는 oldest -> newest order로 저장한다;
- open/high/low/volume/change columns는 이번 calculation baseline에서 사용하지 않는다.

#### Frozen input fixture

`aligned_closes.csv`:

```text
columns:
Date,KOSPISmallClose,KOSDAQSmallClose

rows:       2107
first date: 2014-03-10
last date:  2022-09-30
git blob:   bba6bdeed5b4f8665736c9d245b329b3e414ccdb
sha256:     dc86dbf81f2bd2bc87aa4728979e8a5cab772a8981749a1fe033c772dca144b0
```

첫 row:

```text
2014-03-10,1549.74,1349.87
```

마지막 row:

```text
2022-09-30,2018.19,2466.05
```

#### Frozen source-rule oracle

`expected_signals.csv`:

```text
columns:
Date,CombinedClose,MA3,MA5,MA10,LegacyBuyLabel,LegacySellLabel

rows:       2098
first date: 2014-03-21
last date:  2022-09-30
git blob:   fa9c37785350e0943b63fe2e23cf6048f5cd8ff0
sha256:     0f67ea6c226c4982003898712e0eb3a76bb8634cdbb8ee6419d21494b0e02030
```

Signal arithmetic는 legacy current-first order를 고정한다.

```text
CombinedClose[t] = KOSPI[t] + KOSDAQ[t]

MA3[t]  = (C[t] + C[t-1] + C[t-2]) / 3
MA5[t]  = (C[t] + ... + C[t-4]) / 5
MA10[t] = (C[t] + ... + C[t-9]) / 10
```

따라서 normalized fixture가 chronological ascending order라도 moving-average summation은 legacy처럼
**current first, then prior observations newest-to-oldest**로 수행한다.

Frozen label counts:

```text
BUY          1500
DON'T BUY     598
SELL          598
DON'T SELL   1500
```

첫 expected row:

```text
2014-03-21,2966.48,2954.8066666666673,2942.6020000000003,2931.621,BUY,DON'T SELL
```

마지막 expected row:

```text
2022-09-30,4484.24,4482.073333333333,4543.022,4785.206,BUY,DON'T SELL
```

#### Gate C exclusions

이번 baseline은 다음을 compatibility oracle로 동결하지 않는다.

- Selenium/browser acquisition;
- SamsungPOP/Investing.com live DOM parsing;
- wall-clock datetime output;
- archived data에 존재하지 않는 missing/non-finite behavior;
- signal 이후 trade execution timing;
- downstream stock selection / portfolio accounting;
- two-label API를 one-regime-state API로 바꿀지 여부.

`metadata.json`이 source identities, parsing contract, signal contract, counts, exclusions를 canonical
fixture metadata로 보존한다.

**Tenth-target Gate C is complete. Next active gate: Gate D — migration classification.**

### 26.9 Gate D migration decision

Gate D는 frozen signal arithmetic, representation, input boundary, archived parsing, live acquisition,
그리고 unresolved edge behavior를 분리해서 classification한다.

#### KEEP SEMANTICS / REIMPLEMENT

다음 numerical/decision semantics는 Gate C full 2,098-row oracle로 동결되었으므로 그대로
reimplement한다.

- same-date KOSPI Small close + KOSDAQ Small close -> `CombinedClose`;
- current observation을 포함하는 MA3 / MA5 / MA10;
- legacy current-first binary64 summation order;
- warm-up 9 observations 이후 첫 signal 생성;
- BUY condition:
  `Current >= MA3 or Current >= MA5 or Current >= MA10`;
- SELL condition:
  `Current < MA3 and Current < MA5 and Current < MA10`;
- equality는 BUY side에 포함된다.

Gate C의 finite historical domain에서는 BUY/SELL condition이 정확히 상보적이다.

#### REDESIGN

Legacy positional arrays와 duplicated string-label pair는 explicit normalized boundary로 변경한다.

Proposed Gate E shape:

```text
SmallCapMarketTimingObservation
(date, kospi_small_close, kosdaq_small_close)
        ↓
calculate_small_cap_market_timing
        ↓
SmallCapMarketTimingResult
(date, combined_close, ma3, ma5, ma10, state)
```

Production state는 두 legacy string columns를 중복 노출하지 않고 하나의 explicit compatibility
state로 표현한다.

```text
Legacy pair                       Renewal state
BUY / DON'T SELL        ->        BUY_CONDITION
DON'T BUY / SELL        ->        SELL_CONDITION
```

이 state 이름은 legacy condition을 나타낼 뿐이며 실제 주문 instruction 또는 execution timing을
뜻하지 않는다.

Input boundary도 redesign한다.

- calculator는 이미 same-date로 정규화된 한 row 안에서 KOSPI/KOSDAQ close를 받는다;
- date는 strict chronological ascending, unique해야 한다;
- close는 finite real number여야 한다;
- 최소 10 observations가 필요하며 부족하면 explicit validation error;
- negative close의 의미를 새로 제한하지 않는다. Legacy source가 positivity validation을 하지 않았고
  Gate C는 finite historical values만 증명했기 때문이다.

Missing/non-finite 값을 legacy의 implicit comparison behavior로 흉내내지 않고 explicit reject한다.
이 validation behavior는 historical compatibility claim이 아니라 supported renewal-domain definition이다.

#### DEFER

다음은 이번 Gate E production slice에서 구현하지 않는다.

- raw archived seven-field CSV parser의 production adapter화;
- independent KOSPI/KOSDAQ series를 production code에서 join/alignment하는 adapter;
- SamsungPOP / Investing.com live acquisition;
- Selenium/browser lifecycle 및 provider DOM parsing;
- timezone/session-close interpretation;
- stale-page/download freshness semantics;
- original archived CSV download/generation provenance recovery;
- signal 발생 후 주문 시점/체결/execution semantics;
- downstream stock selection, portfolio sizing, portfolio accounting;
- generic/shared market-regime or time-series abstraction.

Gate C raw parsing contract는 baseline provenance를 재현하기 위한 canonical fixture contract로 유지하지만,
Gate E core production API의 책임으로 승격하지 않는다. Gate E regression은 normalized
`aligned_closes.csv`에서 시작한다.

#### DROP

다음 legacy side effect는 계산 semantics와 무관함이 source에서 직접 확인되므로 renewal core에서
보존하지 않는다.

- `datetime.now()` diagnostic print;
- BUY/SELL 결과를 위한 ad-hoc stdout formatting/debug print.

Live acquisition 자체는 DROP이 아니라 DEFER다.

### 26.10 Gate E acceptance direction

Gate E는 target-specific pure module만 구현한다. Shared market-regime framework는 만들지 않는다.

Required acceptance:

1. `aligned_closes.csv` 2,107 rows를 입력하여 exactly 2,098 results를 생성한다;
2. result date, combined close, MA3/MA5/MA10을 `expected_signals.csv`와 regression한다;
3. historical label pair를
   `BUY_CONDITION` / `SELL_CONDITION`에 deterministic mapping한다;
4. full oracle distribution은 1,500 BUY_CONDITION / 598 SELL_CONDITION이어야 한다;
5. current-inclusive MA windows 및 current-first addition order를 유지한다;
6. strictly increasing unique dates, finite numeric closes, minimum 10 observations를 validate한다;
7. raw legacy CSV/provider parsing, Selenium/network, wall-clock state를 core module에 넣지 않는다;
8. frozen Gate C fixtures를 수정하지 않는다;
9. fixture regression과 focused formula/boundary tests를 둔다;
10. Gate F에서 complete repository pytest와 Ruff를 수행한다.

Frozen numeric values는 우선 parsed-float exact regression을 요구한다. Gate E에서 exact comparison이
runtime/platform 차이로 실패할 경우 tolerance를 임의로 넓히지 않고 Gate C evidence를 다시 검토한다.

**Gate D is complete. Next active gate: Gate E — Small implementation slice.**

### 26.11 Gate E implementation status

Gate D에서 승인한 target-specific pure market-timing slice를 구현했다.

Production module:

- `src/stockexercise/small_cap_market_timing.py`.

Public calculation boundary:

```text
Sequence[SmallCapMarketTimingObservation]
        ↓
calculate_small_cap_market_timing
        ↓
tuple[SmallCapMarketTimingResult, ...]
```

Implemented types:

- `SmallCapMarketTimingObservation(date, kospi_small_close, kosdaq_small_close)`;
- `SmallCapMarketTimingResult(date, combined_close, ma3, ma5, ma10, state)`;
- `SmallCapMarketTimingState = "BUY_CONDITION" | "SELL_CONDITION"`.

Implementation preserves:

- same-row KOSPI/KOSDAQ close addition;
- current-inclusive MA3/MA5/MA10;
- primary legacy `마켓타이머ver2.ipynb`의 current-first accumulation order;
- nine-observation warm-up;
- equality on the BUY side;
- finite historical-domain mapping of legacy label pair to one compatibility state.

Validation behavior implemented by redesign:

- fewer than 10 observations -> `ValueError`;
- dates must be strictly increasing and unique;
- date field must be a `date`;
- close fields must be real, finite numeric values;
- negative finite closes are not newly prohibited.

Not implemented in the core:

- legacy raw CSV parser;
- independent-series join/alignment adapter;
- provider/browser acquisition;
- wall-clock output;
- execution/portfolio behavior;
- shared market-regime framework.

Added tests:

- `tests/test_small_cap_market_timing.py`;
- `tests/test_small_cap_market_timing_regression.py`.

Focused tests cover current-inclusive windows, equality boundary, SELL condition, warm-up length, chronological
ordering/duplicates, non-finite/non-numeric closes, and the deliberate absence of a positivity constraint.

The full regression reads the unchanged Gate C normalized input/oracle and requires:

- 2,107 input rows;
- 2,098 result rows;
- exact parsed-float equality for `CombinedClose`, `MA3`, `MA5`, `MA10`;
- exact date matching;
- exact legacy-pair -> renewal-state mapping;
- 1,500 `BUY_CONDITION` and 598 `SELL_CONDITION`.

Implementation validation performed in the available environment:

```text
focused pytest:
8 passed in 0.09s

Python compile check:
PASS

full 2,098-row Gate C oracle replay:
mismatches = 0
BUY_CONDITION = 1500
SELL_CONDITION = 598
```

The full-oracle replay used the committed branch fixtures directly and exact numeric comparison.

Ruff is not installed in the isolated execution environment, and a complete private-repository checkout is
not available here. Complete repository pytest/Ruff therefore remain Gate F work on the user's complete
checkout.

Gate C fixtures were not modified.

**Gate E status: implemented. Next active gate: Gate F — Validation and regression.**

### 26.12 Gate F/G validation closure

사용자 complete local checkout에서 branch 전체 validation을 수행했다.

```text
python -m pytest -q
99 passed in 1.01s

python -m ruff check .
All checks passed!
```

이 결과는 ninth-slice integration 이후의 90-test baseline에 이번 tenth slice의 9 tests가 추가되어
총 99 tests가 모두 통과했음을 의미한다.

Gate F acceptance:

- complete repository pytest: PASS;
- Ruff: PASS;
- focused boundary tests와 full 2,098-row Gate C regression이 passing suite에 포함;
- Gate C fixtures 변경 없음;
- Gate D에서 deferred/drop한 live acquisition, raw provider parsing, execution/portfolio semantics,
  shared abstraction이 production core에 유입되지 않음;
- one-state compatibility representation과 validation boundary가 Gate D decision과 일치함.

Gate G reconciliation:

- Gate B source trace, Gate C frozen baseline, Gate D classification, Gate E implementation, Gate F validation
  사이 semantic drift 없음;
- EN/KO data-flow, migration-map, inventory, work log sync 완료;
- deferred acquisition/timezone/execution/provenance items는 그대로 유지;
- feature branch는 PR/review/integration 준비 상태.

따라서 **KOSPI/KOSDAQ Small composite market-timing tenth migration slice를 Gate G까지 완료**한다.

Final classification remains:

- **KEEP SEMANTICS / REIMPLEMENT** — same-date combined close, current-inclusive MA3/5/10, current-first
  accumulation, nine-observation warm-up, BUY/SELL threshold semantics, equality on BUY side;
- **REDESIGN** — chronological named observations, one `BUY_CONDITION` / `SELL_CONDITION` state,
  explicit minimum-length/date-order/finite-value validation;
- **DEFER** — raw legacy CSV production adapter, independent-series alignment adapter, live acquisition,
  provider DOM parsing, timezone/session-close/freshness semantics, original download provenance, execution
  timing, downstream portfolio logic, generic/shared abstraction;
- **DROP** — wall-clock diagnostic print and ad-hoc stdout/debug formatting.

Tenth target status: **complete through Gate G and integrated into `main` via PR #5**.



## 27. 열한 번째 target Gate B — risk-parity-labeled dynamic quant/USD allocation

### 27.1 Selected evidence boundary

열한 번째 target은 다음 notebook의 code cell 8이다.

- legacy revision: `7574aea6b09207b9704261338c3da10071d9cc95`;
- notebook: `실험용/달러+퀀트 백테스트_코드만.ipynb`;
- notebook blob: `f827e2fdca8529faef499d22dad306a84e586b92`;
- selected cell: index 8, source comment `#리스크패리티`;
- notebook metadata: Python `3.7.11`;
- selected cell execution count/output: none / none.

Cell은 다섯 번째 slice와 동일한 archived input을 사용한다.

- FX: `실험용/원달러환율.csv`, blob `6c036dc264b5cb1f65f0885c9fffc861a2afed73`;
- quant account: `실험용/2500거래내역.csv`, blob `8688993278a5ad071c5ee1ab203653202b7ee11a`.

Gate B 분석에서는 cell 8이 소비하는 field를 exact 보존하는 기존 fifth-slice normalized input
`tests/fixtures/usd_quant_50_50/fx_input.csv`, `quant_input.csv`를 재사용했다. 아직
열한 번째 target Gate C fixture는 생성하지 않았다.

### 27.2 Initialization and unchanged accounting skeleton

Cell은 cell 0과 동일한 nominal accounting skeleton으로 시작한다.

```text
InitialAsset = 50,000,000 KRW
F = 0.00175
a = 0.5             # quant-sleeve weight
b = 1 - a            # FX-sleeve weight
SMA = 25,000,000
DMA = 25,000,000
W = 25,000,000 residual KRW
D = 0 USD
```

2007-01-03 integer USD initial buy, intra-month quant scaling, FX close marking, sell-side residual
arithmetic, running-peak MDD, hard-coded `15.76`-year CAGR는 fifth target과 같은 기본 source
convention을 사용한다.

### 27.3 Previous-month volatility window

각 새 달의 첫 quant-data row에서 source는 **직전 calendar month의 인접 quant date pair**를
뒤로 순회한다. FX return도 모든 FX-only date가 아니라 동일한 quant date에서 sample한다.

```text
r_quant = (TotalAsset[t] - TotalAsset[t-1]) / TotalAsset[t-1]
r_fx    = (FXClose[t] - FXClose[t-1]) / FXClose[t-1]
```

분산은 `N-1`이 아니라 `N`으로 나누는 population standard deviation을 사용한다.
첫 dynamic allocation update인 2007-02-01은 January의 adjacent-return observation 21개를
사용한다. 전체 189 month transition에서 zero-length volatility window는 관찰되지 않았다.

### 27.4 Observed allocation formula

Notebook comment는 이 path를 `리스크패리티`라고 부르지만 Gate B는 그 label 자체를 검증된
경제적 정의로 취급하지 않는다. Literal source는 다음을 계산한다.

```text
a = std_fx / (std_quant + std_fx)
b = 1 - a
```

두 volatility가 양수이면 이는 standalone volatility의 inverse weight와 동치다.

```text
quant weight a ∝ 1 / std_quant
FX weight    b ∝ 1 / std_fx
```

Selected cell에는 covariance/correlation term이나 general risk-contribution solver가 없다.
따라서 durable Gate B 설명은 **risk-parity-labeled 2-sleeve inverse-volatility allocation**이다.
Independent source-rule replay에서 quant weight는 약 `0.16874832179475482`부터
`0.7338360280702688`까지 관찰되었다.

### 27.5 Monthly rebalance ordering

`a`, `b` 계산 후 source는 먼저 pre-rebalance sleeve value로 USD trade를 결정한다.

```text
if b * SMA >= a * DMA:
    buy USD quantity = int((b * SMA - a * DMA) / ((1 + F) * open))
else:
    sell USD quantity = ceil((a * DMA - b * SMA) / open)
```

그 후 current quant-account value와 새 weight로 quant sleeve를 갱신한다.

```text
SMA = int(
    (quant_asset_today / quant_asset_previous_month_end)
    * (SMA_pre + DMA_pre)
    * a
)
DMA = int(W + D * current_fx_close)
```

따라서 단순히 pre-rebalance combined value에 weight를 곱해 끝나는 path가 아니다. Current-day
quant return, integer/truncation, FX trade/fee, residual KRW, close mark가 month-start state에 함께
반영된다.

### 27.6 Source-derived replay observations

기존 normalized source-derived input을 사용한 Gate B independent binary64 replay:

```text
quant-driven rows       3897
month transitions        189
USD-buy transitions      103
USD-sell transitions      86
zero-length vol windows    0

first dynamic rebalance  2007-02-01
first quant weight       0.2561385412065178
last dynamic rebalance   2022-10-04
last quant weight        0.46629285219245653

final date               2022-10-07
final SMA                328,350,228
final DMA                368,591,236
final residual KRW       -4,305,056.2768207975
final USD holdings       263,436
final Asset              696,941,464
observed running MDD     -6.04%
source-form CAGR         0.18196112182709445
```

Negative residual KRW row는 3,835개였고 minimum residual KRW는 약
`-4,305,056.2768207975`였다. 이는 observed source behavior이며 아직 approved compatibility
semantics가 아니다.

### 27.7 Notebook cross-check and unresolved summary discrepancy

Cell 5에는 `RiskParity` label의 hard-coded plotting point가 있다.

```text
Daily std = 0.004544486213524228
CAGR      = 0.18196112182709445
```

Gate B source-rule replay는 hard-coded CAGR를 exact 재현했지만 daily standard deviation은 약
`0.004545056085639903`였다. Cell 8 자체에는 stored execution output이 없으므로 cell-5 point는
secondary historical evidence로만 취급한다. Gate C에서 selected source path를 Python으로 재현하고
이 summary discrepancy를 해소하거나 명시적으로 bound한 뒤 compatibility oracle을 freeze해야 한다.

### 27.8 Dead/reporting-only state

- imported `random`: cell 8 state path에서 미사용;
- `TDC = TD["남은 현금"]`: assign 후 미사용;
- `MonthlyEarningRateList`: allocation에 미사용;
- annual `earningratelist`, `meanlist`, `stdlist`: reporting-only summary;
- matplotlib/numpy import: state transition에 불필요.

따라서 selected state path에는 random seed가 필요하지 않다.

### 27.9 Gate B conclusion

**Code cell 8, risk-parity-labeled dynamic quant/USD allocation path의 Gate B를 완료했다.**

Gate C로 진행 가능한 verified evidence:

- exact source revision/notebook/cell/input identity 확인;
- unused `random` import와 달리 selected path는 deterministic;
- previous-month return window와 population volatility formula 추적 완료;
- dynamic 2-sleeve inverse-volatility weight formula 확인;
- monthly trade/accounting ordering과 numerical convention 추적 완료;
- 기존 normalized input으로 full 3,897-row source-derived path 독립 replay 가능;
- stored cell-8 output은 없고 별도 hard-coded summary point만으로 baseline을 주장할 수 없음.

**Next active gate: Gate C — Python source-derived eleventh-target baseline을 freeze하고 daily-standard-deviation discrepancy를 해결한 뒤 migration classification으로 진행한다.**


### 27.10 Gate C frozen baseline

Gate C에서는 fifth-slice에서 이미 lock된 normalized input을 중복 복사하지 않고 재사용하면서 selected cell-8 semantics의 source-derived full-path oracle을 freeze한다.

Reused locked inputs:

```text
tests/fixtures/usd_quant_50_50/fx_input.csv
rows      4117
git blob  69a6850eb89723eceac20e3656b1a2a26a4be87d
sha256    eb369d27d8024be771ebf1a4835bbb96bfddaa5ea4bb956fe5a6ab0e76c694e4

tests/fixtures/usd_quant_50_50/quant_input.csv
rows      3897
git blob  89784b81f71556fa75976b5b75c0326b300d5903
sha256    9ea858ddd9cbc22cc9655244522b2b6dd398a26935d8b8c70d6a86b81b406da5
```

새 eleventh-target fixture:

```text
tests/fixtures/usd_quant_inverse_volatility/expected_states.csv
rows      3897
git blob  f053a610d6b8085897023827906dc33f4a4d966c
sha256    553dd3bdb18a7ee18d651cf76f207186748b1722ac2b7a4dd3eb00981928a42f

tests/fixtures/usd_quant_inverse_volatility/metadata.json
git blob  7c7b0889e9fac3cf8819a15bce9339e38a2af6d4
```

Oracle은 각 quant-driven row에 대해 date/event, previous-month volatility-window count, quant/FX weight, rebalance row의 quant/FX population standard deviation, USD trade quantity, SMA, DMA, residual KRW, USD holdings, total asset, running peak, worst MDD를 freeze한다.

Frozen summary:

```text
rows                         3897
month transitions             189
REBAL_BUY_USD                  103
REBAL_SELL_USD                  86
HOLD                          3706
zero-length vol windows          0
negative residual rows        3835

first dynamic rebalance  2007-02-01
first quant weight       0.2561385412065178
last dynamic rebalance   2022-10-04
last quant weight        0.46629285219245653
min quant weight         0.16874832179475482
max quant weight         0.7338360280702688

final Asset              696,941,464
running peak             703,213,196 on 2022-09-30
legacy MDD               -6.04%
legacy CAGR              0.18196112182709445
daily population std     0.004545056085639903
```

첫 negative residual-KRW state는 2007-04-02 약 `-9,237.686835625045` KRW이며 minimum/final residual은 약 `-4,305,056.2768207975` KRW다.

별도 cell-5 hard-coded `RiskParity` point는 secondary evidence로 남긴다.

```text
hard-coded daily std   0.004544486213524228
Gate C replay std      0.004545056085639903
absolute difference    5.698721156745593e-7
relative difference    0.00012539857948708045
hard-coded CAGR        0.18196112182709445
Gate C replay CAGR     0.18196112182709445
```

Gate C에서 sample standard deviation, first/last daily-return drop, coarse asset rounding 등 일반적인 alternative summary convention을 점검했지만 literal population-standard-deviation replay보다 hard-coded daily std에 더 근접하지 않았다. Repository evidence에는 discrepancy를 설명할 stored cell-8 output이나 package-version/environment state가 없다.

따라서 cell 5에 맞추기 위해 tolerance를 넓히지 않는다. Canonical baseline은 literal selected-cell path이고 hard-coded scatter point는 exact CAGR agreement를 제외하면 stale/unverifiable secondary evidence로 기록한다.

**Gate C 완료. 다음 gate: Gate D migration classification.**


### 27.11 Gate D approved renewal boundary

Gate D는 열한 번째 target을 named **two-sleeve inverse-volatility quant/USD compatibility slice**로 유지한다.

Approved compatibility semantics:

- quant date 기반 previous-calendar-month adjacent return;
- same-date FX-close return;
- reverse/current-first binary64 accumulation;
- population standard deviation;
- `quant_weight = std_fx / (std_quant + std_fx)`;
- first-quant-row monthly rebalance timing;
- USD trade 이전 weight 계산;
- pre-rebalance sleeve value 기반 trade sizing;
- current quant return + new weight 기반 month-start quant rescaling;
- integer USD, fee `0.00175`, `int`/`ceil` ordering, close marking;
- negative residual KRW;
- explicit legacy `15.76`-year CAGR;
- source-derived daily population standard deviation.

Approved structural redesign:

- `DateList`/string slicing 대신 parsed date/month/window helper;
- invalid/empty/zero-total-volatility explicit validation;
- generic risk-parity API 대신 inverse-volatility naming;
- notebook/pandas/print/plot/dead-state runtime behavior 제거.

Deferred:

- corrected non-negative FX accounting;
- canonical calendar CAGR;
- generic portfolio/execution/rebalancing/FX-accounting engine;
- eleventh implementation Gate F 통과 전 fifth/eleventh shared accounting kernel extraction.

Existing fifth-slice normalized input/alignment contract와 shared final running-peak MDD metric 재사용은 승인한다. Fifth-slice production core 자체는 initial eleventh Gate E에서 refactor하지 않는다.

**Gate D 완료. 다음 active gate: Gate E — smallest target-specific inverse-volatility compatibility slice 구현.**


### 27.12 Gate E implementation boundary

Target-specific renewal implementation은 현재 다음 boundary를 가진다.

```text
locked normalized FX/quant inputs
    ↓
usd_quant_inverse_volatility
    ├─ config/input/alignment validation
    ├─ legacy reverse order previous-month adjacent return 수집
    ├─ quant/FX sleeve population std
    ├─ inverse-volatility weights
    ├─ legacy monthly USD rebalance/accounting
    ├─ row-level state / running peak / worst MDD
    └─ legacy CAGR + daily population std + shared final MDD
```

Initial Gate E slice에서는 fifth-slice core를 new shared accounting kernel로 routing하지 않는다. Existing row type/input alignment contract와 final shared MDD metric만 재사용한다.

Regression surface:

- focused behavioral test: `tests/test_usd_quant_inverse_volatility.py`;
- full 3,897-row regression: `tests/test_usd_quant_inverse_volatility_regression.py`;
- frozen oracle: `tests/fixtures/usd_quant_inverse_volatility/expected_states.csv`.

Gate E 직전 user-local baseline:

```text
99 passed in 1.50s
All checks passed!
```

Post-implementation validation 결과:

```text
focused target suite: 13 passed in 0.35s
complete repository:  112 passed in 1.25s
Ruff:                 All checks passed!
```

Gate E validation 완료, Gate F 완료. Post-validation abstraction review 결과 fifth/eleventh accounting loop는 local 유지하고 existing normalized input contract와 shared final MDD만 공통으로 유지한다.


## 28. 열두 번째 target Gate B — momentum-score dynamic quant/USD allocation

### 28.1 선정 evidence boundary

열두 번째 target은 fifth/eleventh slice에서 이미 사용한 USD/quant notebook family의 code cell 6이다.

- legacy revision: `7574aea6b09207b9704261338c3da10071d9cc95`;
- notebook: `실험용/달러+퀀트 백테스트_코드만.ipynb`;
- notebook blob: `f827e2fdca8529faef499d22dad306a84e586b92`;
- selected cell: index 6, source comment `#동적자분`;
- source FX input: `실험용/원달러환율.csv`, blob `6c036dc264b5cb1f65f0885c9fffc861a2afed73`;
- source quant-account input: `실험용/2500거래내역.csv`, blob `8688993278a5ad071c5ee1ab203653202b7ee11a`.

Cell이 소비하는 source field는 fifth slice와 동일하다. FX의 date/open/close와 quant의 date/total asset을 사용하며, archived quant `남은 현금`은 `TDC`에 할당하지만 selected path에서는 사용하지 않는다.

Gate B replay에는 변경 없이 이미 lock된 fifth-slice normalized input을 재사용했다.

- `tests/fixtures/usd_quant_50_50/fx_input.csv`, blob `69a6850eb89723eceac20e3656b1a2a26a4be87d`, 4,117 rows;
- `tests/fixtures/usd_quant_50_50/quant_input.csv`, blob `89784b81f71556fa75976b5b75c0326b300d5903`, 3,897 rows.

이번 작업에서는 열두 번째 target Gate C oracle을 아직 freeze하지 않는다.

### 28.2 초기화와 accounting skeleton

Selected cell은 fifth/eleventh target과 같은 two-sleeve legacy accounting skeleton에서 시작한다.

```text
InitialAsset = 50,000,000 KRW
F = 0.00175
a = 0.5
b = 1 - a
SMA = 25,000,000
DMA = 25,000,000
W = 25,000,000 residual KRW
D = 0 USD
```

2007-01-02 / 2007-01-03 특수 초기화, integer USD holding, fee가 적용된 FX buy, quant-account rescaling, close marking, month-transition detection, running-peak drawdown, hard-coded `15.76`-year CAGR convention은 같은 source family를 따른다.

### 28.3 관찰된 momentum-score allocation rule

각 새 달의 첫 quant row에서 먼저 quant sleeve의 monthly gross return 하나를 append한다.

```text
MonthlyEarningRate
  = 1 + (SMAofEndoftheMonth - SMAofBeginningoftheMonth)
        / SMAofBeginningoftheMonth
```

첫 11번의 month transition에서는 observation이 12개 미만이므로 다음 allocation은 `a = 0.5`를 유지한다.

12개의 monthly gross return이 쌓인 뒤 source는 current-first order로 12개의 trailing cumulative horizon을 평가한다.

```text
one = 1
for i = 1..12:
    one *= MonthlyEarningRate[-i]
    score_i = 1 if one >= 1 else 0

MomentumScore = sum(score_i) / 12
```

따라서 이 점수는 개별 월수익이 양수인 달의 비율이 아니다. 12개 flag는 각각 최근 1개월, 2개월, ..., 12개월의 누적 gross return이 1 이상인지 나타낸다.

그 다음 raw score를 quant weight로 다음처럼 변환한다.

```text
MomentumScore == 0  -> a = 1/12
MomentumScore == 1  -> a = 11/12
otherwise           -> a = MomentumScore
b = 1 - a
```

첫 dynamic update는 12번째 monthly return을 append한 2008-01-02이다. 이 row에서는 12개 cumulative horizon이 모두 1 이상이므로 raw `MomentumScore = 1`, 실제 적용 quant weight는 `11/12`이다.

### 28.4 Monthly rebalance와 source operation order

Weight update 뒤 FX sleeve는 cell 0과 8에서 관찰한 것과 같은 legacy arithmetic family로 rebalance한다.

```text
if b * SMA >= (1 - b) * DMA:
    buy USD
else:
    sell USD
```

Source는 trade condition과 transfer expression에서 stored `a`를 대입하지 않고 `1 - b`를 다시 계산한다. 경제적으로는 대수적으로 동치지만 binary64에서는 operation order가 결과에 영향을 줄 수 있으며, 이는 eleventh-slice regression failure에서 이미 실제로 확인되었다. 따라서 Gate B에서는 literal operation order를 기록하되, 이를 어떻게 보존할지는 아직 Gate D classification 대상이다.

FX trade 뒤 quant sleeve는 archived `TotalAsset`에서 rescale하고, FX sleeve는 same-row close로 mark하며, row Asset은 `SMA + DMA`이다.

### 28.5 Source-derived Gate B replay

Lock된 fifth-slice normalized input 전체에 대해 source-derived replay한 결과:

```text
quant-driven rows       3,897
month transitions         189
dynamic weight updates    178
INIT                         1
FX_INIT_BUY                  1
REBAL_BUY_USD              126
REBAL_SELL_USD              63
HOLD                      3,706
```

178개의 dynamic update에서 관찰된 raw momentum-score 빈도:

```text
0.25                     1
5/12                     2
0.50                     2
7/12                     3
2/3                      8
0.75                     6
5/6                      9
11/12                   10
1.00                   137
```

관찰된 path에는 raw score 0이 없으므로 source의 `a = 1/12` boundary는 존재하지만 이 dataset에서는 실행되지 않는다. Raw score 1은 137번 발생하며 `a = 11/12`로 cap된다. 따라서 실제 적용 quant-weight 범위는 0.25부터 `11/12`이다.

Legacy residual-KRW path는 첫 dynamic allocation row인 2008-01-02에 음수가 되며 총 3,651 row에서 음수다.

2022-10-07 final source-derived state:

```text
SMA              3,209,794,250 KRW
DMA                286,162,975 KRW
ResidualKRW          -1,206,787.3002100151
USDHoldings             203,015
Asset              3,495,957,225 KRW
legacy MDD                 -10.62%
legacy CAGR          0.3093112519046879
daily population std 0.00625807662553407
```

Cell 5에는 `dynamic` label의 hard-coded plot point가 있고 daily std `0.00625807662553407`, CAGR `0.3093112519046879`이다. 두 값 모두 Gate B replay와 exact 일치한다. 이는 cell 6과 historical `dynamic` summary를 연결하는 강한 secondary evidence지만 row-level baseline은 아니다. Cell 6 자체에는 stored execution output이 없다.

### 28.6 Gate B boundary와 다음 gate

**Gate B 완료.**

검증됨: exact source/input identity; input -> weight -> rebalance -> accounting 전체 flow; momentum-score의 exact horizon semantics; full 3,897-row source-derived replay; cell-5 hard-coded `dynamic` CAGR와 daily standard deviation exact match.

아직 확립되지 않음: frozen twelfth-target Gate C state oracle/checksum; Gate D classification; executable renewal implementation; regression compatibility; shared fifth/eleventh/twelfth accounting kernel 추출 승인.

세 번째 allocation-policy candidate가 추가되어 향후 accounting/rebalancing abstraction review의 evidence는 늘었지만 Gate B evidence만으로 shared abstraction을 승격하기에는 부족하다. 다음 단계는 Gate C baseline capture다.


### 28.7 Gate C baseline 동결

Gate C는 cell-6 전체 state path를 `tests/fixtures/usd_quant_momentum_score/expected_states.csv`에 freeze하고 provenance/configuration을 `metadata.json`에 기록한다.

```text
expected_states.csv
rows    3897
blob    545515ad2ed99d1296e830bd678fe799a4655061
sha256  e4602e27ee68bb69aa29fe42b30acf75142abfd6ea5b6c06bf78c2080c34e2b8

metadata.json
blob    b1f7b68ead997769f5bd1073e51205266ac2e374
```

Oracle에는 month-return count, positive cumulative-horizon count, raw MomentumScore, 적용 quant/FX weight, trade event/quantity, SMA/DMA, residual KRW, USD holdings, total Asset, running peak, worst MDD를 기록한다. Fifth-slice normalized FX/quant input은 복제하지 않고 locked identity로 재사용한다.

Frozen summary: rebalance 189회, dynamic update 178회, first dynamic row 2008-01-02, 적용 quant-weight 범위 0.25..11/12, final Asset 3,495,957,225 KRW, running peak 3,868,929,250 KRW (2022-01-05), legacy MDD -10.62%, CAGR 0.3093112519046879, daily population std 0.00625807662553407. Cell-5 hard-coded `dynamic` CAGR/std가 exact 일치한다. Raw MomentumScore 0은 historical path에서 실행되지 않아 이후 boundary test/classification 항목으로 남긴다. Gate C는 implementation semantics나 shared-accounting extraction을 승인하지 않으며 다음 단계는 Gate D다.


### 28.8 Gate D classification 및 accounting-boundary decision

Gate D를 완료했다.

열두 번째 compatibility slice에서는 literal monthly momentum-score policy, warm-up, endpoint mapping, source binary64 order, quant/USD rebalance/accounting semantics, negative residual KRW, legacy CAGR, daily population-standard-deviation reporting을 보존한다. Machine-specific I/O, string month mechanics, dead import/state, final result contract에 쓰이지 않는 annual statistics, print/plot side effect는 redesign/drop한다. Corrected non-negative accounting과 canonical calendar CAGR는 계속 defer한다.

Raw-score-zero branch (`a = 1/12`)는 source-defined이나 Gate C에서 미실행이므로 Gate E에서 constructed focused boundary test로 보존 여부를 검증해야 한다.

별도 three-oracle diagnostic replay에서 monthly target quant weight만 common dynamic-form accounting transition에 공급했다. Fifth/eleventh/twelfth 각각 3,897 frozen row 전체에서 Event, USD trade quantity, SMA, DMA, residual KRW, USD holdings, Asset가 **0 mismatch**였다. 따라서 **narrow quant/USD-family accounting-kernel candidate**의 architectural evidence는 충분하다.

다만 initial Gate E에서 추출하지 않는다. 먼저 twelfth 자체 regression을 통과시키고, 이후 별도 refactor에서 세 frozen oracle을 동시에 무변경 acceptance contract로 사용한다.


### 28.9 Gate E implementation

Target-specific runtime을 `stockexercise.usd_quant_momentum_score`로 추가했다.

Flow:

```text
locked FX / quant rows
        ↓
monthly quant gross-return history
        ↓
<12 months -> 0.5
>=12 months -> 1..12 current-first cumulative horizon flags
        ↓
raw MomentumScore -> endpoint mapping -> target quant weight
        ↓
legacy quant/USD monthly accounting
        ↓
row state + legacy CAGR + source daily population std + shared final MDD
```

Daily-return std는 source의 initial Asset list entry 50,000,000을 first output row 앞에 포함한다. First row도 50,000,000이므로 source의 initial zero return이 들어가며, 이를 제외하면 std가 달라진다.

이번 implementation에서는 shared accounting-kernel extraction을 하지 않았다. Fifth/eleventh production module은 unchanged이며 USER-VERIFIED focused/full pytest와 Ruff가 모두 통과해 Gate F까지 완료했다.


### 28.10 Gate E/F validation closure

USER-VERIFIED validation:

```text
focused target: 15 passed in 0.72s
full repository: 127 passed in 3.23s
Ruff: All checks passed!
```

Gate C fixture와 사전 선언 tolerance는 unchanged다. 따라서 target-specific implementation은 frozen score/weight/accounting path와 source-form summary metric을 approved compatibility contract 안에서 재현한다. Shared accounting-kernel extraction은 이후 별도 refactor로 유지한다.

## 29. 열세 번째 target Gate B — domestic cross-sectional factor ranking / stock selection

### 29.1 Evidence boundary

선정 target은 `domestic-equity cross-sectional factor ranking / stock selection`이다.

Legacy revision은 `7574aea6b09207b9704261338c3da10071d9cc95`이다.

Primary binary candidate:

- `정보 정리/엑셀/10시총+per+pbr+pcr+psr+gpa.cell` — blob `a6bba918d03c895eaf94b6503e6457828d2c723f`
- `정보 정리/엑셀/단순 트레일링PER_종가.cell` — blob `26aa01ba2f32b9e30ace89eab3b1dd141a563eb2`
- `정보 정리/엑셀/젠포트 전용 ver1 - 10시총+자산회전율성장율+자본성장율+매출액성장률+T영업이익대비시총+pbr+gpa.cell` — blob `c4b41bb0c8faf08a86abfaa8d9de0f4b236ff47c`

Supporting textual evidence는 `정보 정리/정보 정리.tex`, `정보 정리/캡쳐파일전략.txt`, `임시 낙서장.txt`이다.

### 29.2 이미 존재하는 upstream factor contract

9번째 integrated slice는 stock-level legacy PER, legacy-PBR-label, PCR, PSR, legacy-ROE-label, GP/A 및 supporting growth/trailing field를 이미 계산한다. Frozen 5-row fixture는 factor-calculation oracle일 뿐 cross-sectional rank나 selected-stock identifier를 freeze하지 않는다.

따라서 13번째 target은 factor calculation downstream에서 시작하며 live KRX/WiseReport/Naver acquisition은 initial boundary 밖이다.

### 29.3 텍스트로 검증된 ranking variant

Text evidence는 하나가 아니라 서로 관련된 여러 전략을 보여준다.

**Variant A — composite GP/A ordering.** `정보 정리/정보 정리.tex`에는 시가총액 오름차순, GP/A 내림차순, `0.2 <= PER` PER 오름차순, `0.1 <= PSR` PSR 오름차순, `0 <= PCR` PCR 오름차순, `0.1 <= PBR` PBR 오름차순과 annual-January equal-weight variant가 기록되어 있다. `캡쳐파일전략.txt`도 실질적으로 같은 ordering을 기록하며 한 variant에서는 `0.1 < PBR < 1` bound가 보인다.

이는 direction/filter에 대한 강한 evidence지만 workbook이 sequential sorting, rank sum, 다른 formula 중 무엇을 쓰는지는 증명하지 않는다.

**Variant B — GP/A 없는 explicit weighted rank.** `임시 낙서장.txt`에는 다음 식이 있다.

```text
(트레일링 PSR 오름차순) * 5
+ (PCR 오름차순) * 4
+ (트레일링 PER_종가 오름차순) * 3
+ (트레일링 PBR_종가 오름차순) * 2
+ (트레일링 ROE 내림차순)
```

Weighted cross-sectional rank formula가 실제 존재했음을 입증하지만 Variant A와 materially 다르므로 primary GPA workbook의 formula라고 임의 동일시하지 않는다.

**Variant C — simple PER top-20.** Research note에는 시가총액 오름차순, `0.2 <= PER <= 약 15`, PER 오름차순, annual-January refresh, PER 상위 20 유지, top 20에서 빠진 종목 매도, market-timed form에서 거래정지 종목을 이후 순위로 대체하는 rule이 기록되어 있다.

### 29.4 Market-timing 관계

Selection-only와 market-timed variant가 모두 존재한다. 5개월 이동평균 regime filter, KOSPI/KOSDAQ moving-average gate, simple PER의 timing-dependent capital deployment가 확인된다. 따라서 market timing을 cross-sectional ranking function 자체에 자동 포함하지 않는다.

### 29.5 현재까지 확립된 partial as-is flow

```text
historical stock snapshot
(company/code/market cap/raw financial fields)
        ↓
legacy factor calculation
(PER/PBR-label/PCR/PSR/ROE-label/GP-A)
        ↓
strategy-specific eligibility predicates
        ↓
strategy-specific ascending/descending cross-sectional ranks
        ↓
[미해결]
sequential ordering / weighted rank combination / 다른 workbook rule
        ↓
[미해결]
selected count / tie handling / exact identifier output
        ↓
optional rebalance / market-timing / portfolio layer
(initial target boundary 밖)
```

### 29.6 Point-in-time / survivorship boundary

9번째 slice baseline은 live filing availability, restatement timing, delisting handling, historical universe reconstruction, survivorship policy를 확정하지 않았다. 13번째 target은 upstream에서 입증되지 않은 가정을 자동 상속해서는 안 된다.

### 29.7 Gate B 상태

**Gate B는 진행 중이며 완료되지 않았다.**

해결됨: target boundary, variant 분리, composite direction/filter evidence, 별도 weighted-rank formula 존재, simple-PER top-20 semantics, market timing을 자동 포함하지 않는 boundary.

미해결: primary `.cell` exact formula/named expression, primary-composite rank-combination 방식, selected count/tie, exact output range, deterministic historical selected-stock oracle, point-in-time/universe/survivorship semantics.

다음 action은 binary workbook formula/schema의 직접 inspection이다. 이 trace 전에는 Gate C freeze나 Gate D classification을 진행하지 않는다.

### 29.8 업로드 원본 binary/schema inspection

Legacy spreadsheet 원본을 직접 제공받아 raw byte 수준에서 검사했다. 업로드 파일로 계산한 Git blob identity는 primary evidence set의 archived legacy repository identity와 정확히 일치했다.

- `10시총+per+pbr+pcr+psr+gpa.cell` — `a6bba918d03c895eaf94b6503e6457828d2c723f`
- `단순 트레일링PER_종가.cell` — `26aa01ba2f32b9e30ace89eab3b1dd141a563eb2`
- GenPort v1 — `c4b41bb0c8faf08a86abfaa8d9de0f4b236ff47c`
- simple PER/PBR/PSR XLSX와 두 15종목 result workbook도 기존 legacy blob identity와 일치했다.

`.cell` 파일은 OLE Compound File container이며 BIFF 계열 `Workbook` stream과 `SummaryInformation`을 가진다. Primary composite workbook의 sheet는 다음 6개 performance-analysis sheet다.

```text
CAGR
월표준편차
손익비
평균손익비
CPC INDEX
Sharpe Ratio
```

BIFF record를 직접 검사한 결과 다음 파일에는 **FORMULA record가 0개**다.

- primary `10시총+per+pbr+pcr+psr+gpa.cell`
- `단순 트레일링PER_종가.cell`
- GenPort v1
- 1년마다 성과 기록 GenPort v1 variant
- GenPort v2
- 캡쳐파일 GenPort 백테스트

다른 "좋은지표" result workbook 두 개에서 소수의 FORMULA record가 발견됐지만 performance sheet의 literal numeric formula이며 ranking/selection formula가 아니다.

Primary composite workbook의 shared string과 sheet value는 date-range/backtest label, score bin, CAGR/표준편차/손익비/CPC/Sharpe 및 ranking/PBR/market-timing을 설명하는 title 등 **성과 분석 output**이다. Stock universe, selected stock code/name, cross-sectional rank table, executable selection formula는 포함하지 않는다.

GenPort v1 family에는 `1시총2단순PER.xlsx`를 가리키는 historical external path reference가 보존되어 있다. 그러나 해당 XLSX 자체도 result workbook이다. Visible sheet는 `요약`, `자산변동`, `MDD`, `연도별 수익률`이며 formula가 0개이고 selected-stock identifier가 없다. Simple PBR/PSR와 두 15종목 backtest/direct-investment XLSX도 같은 result-oriented structure이며 selected-stock list를 제공하지 않는다.

따라서 primary `.cell`의 formula stream에서 authoritative ranking formula를 복구할 수 있을 것이라는 이전 Gate B working hypothesis는 **직접 binary evidence로 기각**한다.

갱신된 as-is evidence boundary:

```text
text note / strategy label
    -> factor direction, filter, 일부 top-N semantics
performance-export .cell / XLSX
    -> strategy/result identity와 historical performance
dated stock-universe snapshot + dated recommendation/selection output
    -> deterministic selection reconstruction에 필요한 다음 evidence
```

Gate B는 계속 진행 중이다. 다음 evidence source는 local-only domestic-equity archive `코스피 코스닥 정보/`이며, 특히 같은 날짜의 KOSPI/KOSDAQ stock snapshot과 대응 recommendation/selected-stock output pair가 필요하다. 이 pair를 이용해야 candidate ranking rule을 실제 historical selected identifier와 대조할 수 있다.

### 29.9 2022-01-06 local archive 날짜 세트 inspection

2022-01-06 기준 local-only archive 세트를 제공받았다.

- `kosdaq20220106.xlsx`
  - uploaded-byte Git blob identity: `127d2c6ad953b7714671acc882f843ea1072e2f8`
  - SHA-256: `8ec467dec4a083bed4c38a64ac9d3dbf2c6c111f4f19cff40a6641e298855eb1`
  - `저장` data row: 1,455
- `kospi20220106.xlsx`
  - Git blob identity: `c79888f95473c46129bec33adcb547ed6d30d7fc`
  - SHA-256: `a5a018f81a2381f649203b7aea1be04be86f7fd232f97e06f797a7a02778c532`
  - `저장` data row: 770
- `20220106추천종목.xlsx`
  - Git blob identity: `94cbebf97266fb098ce737c5ce3dba27e08d9687`
  - SHA-256: `f20499ad59f9c9cf12a34470d32a5e7be13cd37493e78b23f59a8ba488ebf420`
  - `저장` data row: 2,225

Row-by-row 직접 비교 결과 `20220106추천종목.xlsx`는 **selected-stock result list가 아니다**.

회사명/종목코드 순서는 정확히 다음과 같다.

```text
KOSDAQ 전체 1,455 row
+
KOSPI 전체 770 row
```

KOSPI 시작 지점에서 market-local index도 다시 0으로 reset된다. Non-numeric field는 두 source snapshot과 전부 exact match한다. Numeric field는 binary64 serialization 수준의 차이만 있으며 22,447개의 textual numeric difference 중 최대 scale-adjusted relative difference는 `1.5104044869390428e-16`이다.

또한 해당 workbook에는:

- hidden data row 0개
- auto-filter 없음
- conditional formatting 없음
- formula 0개
- explicit selection flag column 없음

이 확인되었다.

따라서 파일명에 `추천종목`이 포함되어 있다는 사실만으로 selected-stock semantics를 부여할 수 없다. Gate B에서는 이 파일을 **combined universe snapshot / candidate-data export**로 분류하며 deterministic recommendation oracle로 사용하지 않는다.

### 29.10 Candidate rule diagnostic replay

2022-01-06 세트에는 전체 factor snapshot은 있지만 selected-stock ground truth가 없으므로 candidate rule replay는 진단 목적으로만 수행했다.

다음 세 해석은 서로 다른 top-20 set을 만든다.

1. explicit weighted PSR/PCR/PER/PBR/ROE rank expression
2. documented market-cap/GP-A/PER/PSR/PCR/PBR composite에 visible filter를 적용한 equal-rank aggregation
3. documented composite ordering을 lexicographic하게 적용

Top-20 교집합 수:

```text
weighted vs equal-rank      0
weighted vs lexicographic   0
equal-rank vs lexicographic 1
```

따라서 surviving strategy note만으로 authoritative ranking rule 하나를 추론할 수 없다는 점이 실제 snapshot replay에서도 확인된다.

Historical artifact filename에 직접 나타나는 다음 filter:

```text
0.1 <= PSR <= 0.5
0 <= PCR <= 2
0 <= PER <= 4
ROE >= 14
PBR <= 1
```

를 2022-01-06 combined universe에 적용하면 1종목만 남는다. 그러므로 historical `15종목` result-workbook filename을 2022-01-06 selection contract로 직접 재사용할 수도 없다.

### 29.11 Gate B 결론

2022-01-06 snapshot은 point-in-time factor universe candidate로는 가치가 있지만 missing selected identifier를 제공하지 않는다.

Gate B는 계속 **진행 중**이다.

다음 validation path는 실제 selected-only output이 존재하는 날짜에 대해 다음 pair를 확보하는 것이다.

```text
KOSPI snapshot + KOSDAQ snapshot
        +
실제 selected-only recommendation output
        ↓
candidate-rule replay
        ↓
selected identifier exact 비교
```

Archived legacy repository에는 이미 `20221004추천종목.txt`가 존재한다. Local archive에 `kospi20221004.xlsx`, `kosdaq20221004.xlsx`가 있다면 selected-output side가 Git history에 이미 보존되어 있으므로 이 날짜가 다음 evidence로 가장 적합하다.

### 29.12 2022-10-04 / 2022-10-14 업로드 날짜 불일치와 partial exact replay

추가로 다음 local-archive snapshot 두 개를 제공받았다.

- `kospi20221004.xlsx`
  - workbook core created/modified: `2022-10-04T09:31:16Z`
  - active `저장` row: 768
  - uploaded-byte Git blob: `6d8865d77a3c0abf47f302bea5529e084e5f0d8f`
  - SHA-256: `a23280812be8c9e2dfb651af61cff497a7dcd8f4f118bb85001c6d5653aafc20`
- `kosdaq20221014.xlsx`
  - workbook core created/modified: `2022-10-14T11:59:56Z`
  - active `저장` row: 1,498
  - uploaded-byte Git blob: `fdbf0d71b7897e14ea87c6670e5be63a952784a0`
  - SHA-256: `e2812b5ea8d74b613711fc9b158b043077bafe8805c60a9f471a4513fe515879`

따라서 KOSDAQ 파일은 단순 filename typo가 아니라 실제 2022-10-14 snapshot이다. 2022-10-04 KOSPI와 결합하여 exact point-in-time universe로 사용할 수 없다.

Archived `20221004추천종목.txt`에는 35개 selected name이 있다. Exact-name matching과 historical `한솔pns` -> `한솔피엔에스` naming normalization을 적용하면 이 중 11개가 exact 2022-10-04 KOSPI snapshot에 존재한다.

```text
한솔피엔에스
진도
동원금속
동원수산
형지엘리트
우신시스템
코아스
성문전자
한국전자홀딩스
비케이탑스
한성기업
```

이 exact KOSPI-side ground truth만으로도, 해당 추천 파일이 같은 factor snapshot에서 생성됐다고 가정할 때 일부 기존 filter interpretation은 배제할 수 있다.

- 11개 중 4개는 PER < 0
- 2개는 PCR < 0
- 11개 전부 ROE < 14
- 11개 전부 PBR <= 1
- 11개 전부 PSR <= 0.6

따라서 positive-PER / positive-PCR / ROE>=14 조건은 2022-10-04 전체 recommendation list를 설명하는 rule일 수 없다.

가장 강한 공통 특징은 작은 시가총액이다. 11개 KOSPI selected name의 KOSPI 내 시가총액 오름차순 rank는 다음과 같다.

```text
1, 4, 9, 10, 15, 16, 24, 29, 40, 43, 65
```

이는 market-cap preference가 실제로 중요하다는 evidence지만 final cross-sectional formula 또는 joint/separate-market ranking을 확정하기에는 부족하다.

KOSPI 2022-10-04 + KOSDAQ 2022-10-14 mixed-date universe에서는 name normalization 후 35개 추천종목을 모두 찾을 수 있지만 market half 사이가 10 calendar days 차이나므로 Gate C oracle로는 사용할 수 없다.

### 29.13 Gate B 결론

Gate B는 계속 **진행 중**이다.

새로 해결된 사항:

- supplied KOSDAQ file이 실제 2022-10-14임을 확정
- exact 2022-10-04 KOSPI recommendation subset 식별
- strict positive-PER / positive-PCR / high-ROE interpretation 배제
- KOSPI selected subset에서 low market-cap preference를 강하게 관찰

Exact closure에 아직 필요한 것:

```text
kosdaq20221004.xlsx
        +
kospi20221004.xlsx
        +
archived 20221004추천종목.txt
        ↓
same-date joint/separate candidate replay
        ↓
35-name exact comparison
```

Mixed-date pair로 Gate C를 freeze하지 않는다.

### 29.14 2022-10-04 same-date replay closure와 redesign 결정

추가로 exact `kosdaq20221004.xlsx`와 `kospi20221004.xlsx`를 같은 날짜 evidence pair로 검증했다.

- `kospi20221004.xlsx`
  - active `저장` row: 768
  - workbook core created/modified: `2022-10-04T09:31:16Z`
  - Git blob: `6d8865d77a3c0abf47f302bea5529e084e5f0d8f`
  - SHA-256: `a23280812be8c9e2dfb651af61cff497a7dcd8f4f118bb85001c6d5653aafc20`
- `kosdaq20221004.xlsx`
  - active `저장` row: 1,494
  - workbook core created/modified: `2022-10-04T11:50:45Z`
  - Git blob: `bb18e1684c7c4c7132329203d42653f506151239`
  - SHA-256: `c0e216f1f68661a8e5809b6166427894dd13da89a56c7ae25a6b6086e3fa1232`

따라서 동일 날짜의 domestic-equity factor universe는 KOSPI 768 + KOSDAQ 1,494 = **2,262 종목**으로 구성된다.

Archived `20221004추천종목.txt`의 35개 이름은 `한솔pns` -> `한솔피엔에스` historical name normalization 하나를 적용하면 이 same-date universe에서 **35/35 모두 식별**된다.

```text
KOSPI  selected: 11
KOSDAQ selected: 24
total:           35
```

그러나 selected-output side가 완성되어도 authoritative transformation은 재현되지 않는다.

Surviving GPA-composite note의 visible eligibility를 그대로 해석한

```text
GP/A > 0
PER > 0.2
PSR > 0.1
PCR > 0
0.1 < PBR < 1
```

조건은 35개 historical selection 중 **13개를 제외**한다. 따라서 이 filter set을 2022-10-04 recommendation contract로 사용할 수 없다.

별도로 보존된 weighted-rank expression

```text
PSR rank ascending * 5
+ PCR rank ascending * 4
+ PER rank ascending * 3
+ PBR rank ascending * 2
+ ROE rank descending
```

을 same-date combined universe에 직접 적용한 top-35는 historical selected set과 **1/35만 일치**한다. 이는 해당 expression이 존재했다는 evidence와 `20221004추천종목.txt`의 생성 규칙이 동일하다는 주장을 분리해야 함을 보여준다.

Legacy `stock program_ver*`, `stock program_ver_naver*`, `Values.*` source family는 factor acquisition/calculation/export path를 제공하지만, repository에 보존된 source에서 final cross-sectional `sort_values` / rank aggregation / top-N recommendation-output generation logic은 확인되지 않았다. 앞서 직접 검사한 `.cell` / result XLSX도 executable selection formula나 selected identifier table을 제공하지 않는다.

따라서 Gate B에서 확정 가능한 as-is boundary는 다음과 같다.

```text
dated KOSPI/KOSDAQ factor snapshot
        ↓
[final selection transform not preserved]
        ↓
dated selected-name output
```

Input과 historical selected output은 verified지만 중간 transformation을 deterministic하게 재생할 source가 없다. 그러므로 이 pair를 **legacy-compatible Gate C baseline**으로 승격하지 않는다.

USER DECISION (2026-10-01):

- exact legacy final-selection semantics는 **DEFER**한다;
- renewal의 canonical domestic-equity stock-selection semantics는 **REDESIGN**한다;
- `20221004추천종목.txt` 35-name set은 historical evidence로 보존하지만, 향후 redesigned rule의 compatibility oracle로 사용하지 않는다.

이 결정으로 thirteenth target의 Gate B evidence trace는 available evidence 범위에서 종료한다. Gate C legacy-compatibility baseline은 생성하지 않으며, Gate D classification은 migration map section 23.9에 기록한다.

## 30. 열네 번째 target Gate B — weighted-momentum/WMA quant/USD allocation

### 30.1 선정 evidence boundary

14번째 target은 fifth/eleventh/twelfth migration slice에서 이미 사용한 USD/quant notebook family의 code cell 7이다.

- legacy revision: `7574aea6b09207b9704261338c3da10071d9cc95`;
- notebook: `실험용/달러+퀀트 백테스트_코드만.ipynb`;
- notebook blob: `f827e2fdca8529faef499d22dad306a84e586b92`;
- selected cell: index 7, source comment `#동적자분2`;
- source FX input: `실험용/원달러환율.csv`, blob `6c036dc264b5cb1f65f0885c9fffc861a2afed73`;
- source quant-account input: `실험용/2500거래내역.csv`, blob `8688993278a5ad071c5ee1ab203653202b7ee11a`.

Selected cell은 FX date/open/close와 quant date/total asset을 사용한다. Archived quant `남은 현금` field는 `TDC`에 할당하지만 selected path에서는 사용하지 않는다.

Raw input 검사 결과:

```text
quant rows: 3,897
quant date range: 2007-01-02 .. 2022-10-07
quant dates: strictly increasing, unique
quant TotalAsset: missing/non-positive 없음

FX rows: 4,117
FX date range: 2007-01-01 .. 2022-10-10
FX dates: strictly increasing, unique

quant date 중 FX row가 없는 날짜: 0
aligned FX open/close: missing/non-positive 없음
```

기존 fifth-slice locked normalized input은 같은 source file을 나타내며 Gate C에서 재사용 가능하다.

- `tests/fixtures/usd_quant_50_50/fx_input.csv`, blob `69a6850eb89723eceac20e3656b1a2a26a4be87d`;
- `tests/fixtures/usd_quant_50_50/quant_input.csv`, blob `89784b81f71556fa75976b5b75c0326b300d5903`.

이번 Gate B에서는 14번째 target Gate C oracle을 아직 freeze하지 않는다.

### 30.2 초기화와 row-driving semantics

Source는 같은 two-sleeve compatibility skeleton에서 시작한다.

```text
InitialAsset = 50,000,000 KRW
F = 0.00175
a = 0.5
b = 1 - a
SMA = 25,000,000
DMA = 25,000,000
W = 25,000,000 residual KRW
D = 0 USD
```

특수 row:

- 2007-01-02에서 quant/FX sleeve 초기화;
- 2007-01-03에서 `(1 + F) * FX open`으로 integer USD를 매수하고 residual KRW를 남긴 뒤 same-row close로 FX sleeve를 mark한다.

Quant input row가 전체 loop를 구동한다. Month transition은 source의 numeric month comparison과 year-wrap 조건으로 판정한다. 3,897 quant row에서 month transition은 189회이며 2007-02-01부터 2022-10-04까지다.

일반 intra-month row:

```text
SMA = int((QuantTotalAsset_today / OofSMA) * SMAofBeginningoftheMonth)
DMA = int(W + D * FXClose_today)
SMAofEndoftheMonth = QuantTotalAsset_today
```

따라서 source는 표시된 위치에서 두 sleeve에 integer truncation을 적용하고 FX sleeve를 current close로 mark한다.

### 30.3 관찰된 weighted-momentum policy

각 month transition에서 먼저 다음 값을 append한다.

```text
MonthlyEarningRate
  = 1 + (SMAofEndoftheMonth - SMAofBeginningoftheMonth)
        / SMAofBeginningoftheMonth
```

Monthly observation이 12개 미만이면 `a = 0.5`다.

12개 이상이면 current-first cumulative-return flag를 만든다.

```text
one = 1
for i = 1..12:
    one *= MonthlyEarningRateList[-i]
    MomentumScoreList.append(1 if one >= 1 else 0)
```

따라서 `I_h`는 최근 `h`개월 cumulative gross return이 1 이상인지 나타내며, 개별 `h`번째 월수익의 부호 indicator가 아니다.

Literal weighted-score operation은 다음과 같다.

```text
WMAzero = 0
for i = 1..12:
    WMAzero += (13 - i) * MomentumScoreList[-i] / 78
MomentumScore = WMAzero
```

수학적으로는 `sum(h * I_h for h=1..12) / 78`과 같다. 그러나 compatibility 관점에서는 term별 division과 addition 순서가 중요하다. Gate B replay에서는 동일한 수학적 weighted numerator라도 서로 다른 binary64 표현이 관찰된다. 예를 들어 수학적으로 같은 `48/78` 값이 active indicator 조합에 따라 약 `0.6153846153846153` 또는 `0.6153846153846155`로 나타난다. 따라서 source loop를 integer numerator 합산 후 마지막에 한 번만 `/78` 하는 식으로 바꾸는 것은 아직 정당화되지 않는다.

Applied quant weight:

```text
WMA == 0  -> a = 1/12
otherwise -> a = WMA
b = 1 - a
```

12번째 momentum-score cell과 달리 이 source에는 `WMA == 1 -> 11/12` cap이 없다.

첫 dynamic update는 2008-01-02다. 이 row에서 12개 cumulative horizon이 모두 positive이고 raw WMA는 source replay에서 정확히 1이므로 실제 quant weight는 `a = 1`이다.

### 30.4 Monthly rebalance와 accounting 순서

Target weight 결정 후 source는 같은 legacy-form quant/USD trade arithmetic family를 사용한다.

```text
if b * SMA >= (1 - b) * DMA:
    (1 + F) * FX open으로 integer USD 매수
else:
    필요한 USD 수량을 ceil하여 FX open으로 매도하고 fee 적용
```

Source는 condition과 transfer expression 안에서 stored `a`를 대입하지 않고 `1 - b`를 다시 계산한다.

Month transition에서 trade 뒤 operation order:

```text
SMA = int(
    (QuantTotalAsset_today / SMAofEndoftheMonth)
    * (pre-mark SMA + pre-mark DMA)
    * a
)
DMA = int(W + D * FXClose_today)
OofSMA = QuantTotalAsset_today
SMAofBeginningoftheMonth = SMA
```

즉 quant-sleeve rescale은 current close로 mark하기 전의 `DMA`를 사용하고, 그 다음 FX sleeve를 same-row close로 mark한다. Compatibility classification 전에 이 source order를 freeze해야 한다.

Source는 row Asset = `SMA + DMA`, running-peak drawdown, hard-coded 15.76-year CAGR, daily population standard deviation도 계산한다. Daily-return sequence는 initial `Asset = [50_000_000]`에서 시작하므로 first output row 앞의 source initial zero return이 포함된다.

### 30.5 Full source-derived Gate B replay

Archived input 전체에 source-derived replay를 수행한 결과:

```text
quant-driven rows       3,897
month transitions         189
dynamic WMA updates       178
INIT                         1
FX_INIT_BUY                  1
REBAL_BUY_USD              122
REBAL_SELL_USD              67
HOLD                      3,706
```

관찰된 policy boundary:

- first dynamic WMA update: 2008-01-02;
- raw WMA zero occurrence: 0;
- raw WMA one occurrence: 72;
- 실제 적용 quant-weight 범위: `35/78` (약 0.44871794871794873)부터 `1`;
- source-defined `WMA == 0 -> 1/12` branch는 존재하지만 historical path에서 실행되지 않음;
- uncapped `a = 1` boundary는 실제 실행되며 first dynamic row부터 나타남.

Legacy residual-KRW path는 2008-01-02에 처음 음수가 되며 총 3,651 row에서 음수다.

2022-10-07 final source-derived state:

```text
SMA              3,810,401,618 KRW
DMA                 48,665,616 KRW
ResidualKRW          -4,583,039.06461142
USDHoldings                  37,618
Asset              3,859,067,234 KRW
legacy MDD                    -13.09%
legacy CAGR             0.3175466814583976
daily population std    0.006582853765726935
```

Notebook cell 5에는 다음 hard-coded plot point가 있다.

```text
label: dynamic3 - WMA
daily std: 0.006582853765726935
CAGR:      0.3175466814583976
```

두 값은 Gate B replay와 exact 일치한다. 따라서 cell 7과 historical WMA summary를 연결하는 강한 secondary evidence다.

### 30.6 Stored-output 상태와 Gate B 결론

Selected code-only cell은 `execution_count = null`이고 stored output이 없다. 확인한 `원본달러+퀀트 백테스트.ipynb` counterpart에는 earlier fixed-allocation path만 있고 selected WMA cell은 없다. Legacy recursive path survey에서도 별도 이름을 가진 WMA/dynamic output artifact는 확인되지 않았다.

따라서 현재 검사 범위에는 직접 채택할 row-level stored WMA baseline이 없다. Gate C에서는 verified source/input contract로부터 reproducible source-derived full-state oracle을 freeze해야 한다.

**Gate B 완료.**

검증됨:

- exact source 및 raw input identity;
- raw input shape/date ordering과 quant-to-FX date 완전 정합;
- initialization, intra-month marking, month-transition 및 trade/accounting 순서;
- exact weighted-horizon policy semantics와 literal binary64-sensitive accumulation order;
- full 3,897-row source-derived replay;
- notebook hard-coded `dynamic3 - WMA` CAGR/std summary와 exact 일치.

아직 확립되지 않음:

- frozen 14번째 target Gate C full-state oracle/checksum;
- 현재 renewal `usd_quant_accounting` kernel과 executable row-by-row equivalence;
- Gate D keep/redesign/defer classification;
- renewal implementation.

다음 gate는 **Gate C — Baseline capture**다.



## 31. 15번째 target — SmallMT 달러 마켓타이밍 as-is data flow

### 31.1 Gate A 선정 및 exact source

14번째 WMA target 통합 후 명시적으로 남아 있던 Gate A `MIGRATE` 후보는 `SmallMT.csv` 기반 dollar-market-timing path다.

```text
legacy revision: 7574aea6b09207b9704261338c3da10071d9cc95
notebook: 실험용/달러+퀀트 백테스트_코드만.ipynb
notebook blob: f827e2fdca8529faef499d22dad306a84e586b92
cell: 10 / id f961d1e7 / #달러 마켓타이밍
execution_count: null
stored outputs: none
```

Gate A 선정은 완료했다. 이는 Gate D compatibility decision이 아니다.

### 31.2 Input identity 및 alignment

```text
2500거래내역.csv
blob: 8688993278a5ad071c5ee1ab203653202b7ee11a
rows: 3,897
date range: 2007-01-02 .. 2022-10-07

원달러환율.csv
blob: 6c036dc264b5cb1f65f0885c9fffc861a2afed73
rows: 4,117
date range: 2007-01-01 .. 2022-10-10

SmallMT.csv
blob: 342d0875998312f1e6412ae1516612486d20d177
rows: 3,919
date range: 2007-01-02 .. 2022-11-09
columns: 날짜, 매수 종목수, 매도 종목수, 남은 종목수, 일일수익률, 누적수익률, 총자산, 남은 현금
```

세 date column은 strict increasing / unique다. Quant-driven 3,897개 날짜는 모두 FX와 SmallMT에 존재한다. SmallMT에는 selected loop 밖의 뒤쪽 날짜 22개가 더 있고 8개 column에는 missing value가 없다.

### 31.3 Source operation order

Source는 fixed 50:50 monthly quant/USD rebalance를 유지한다. Month transition은 189회다. Monthly sell branch는 holdings를 0으로 clamp하지 않고 `ceil(required USD)`를 차감하므로 full replay에서 `D < 0`인 row가 3개 발생하며 첫 row는 2017-12-01, `D = -165`다.

Ordinary intra-month row에서는:

```text
SMA rescale
if SmallMT_remaining_count_today == 0 and D == 0:
    current FX open에서 fee 포함 integer USD 매수
    OofDMA = int(D * current FX close)

entry_stop =
    (current-close 이전 DMA - OofDMA) / OofDMA <= -0.03
running_dma_stop =
    (current-close 이전 DMA - MAXDMAList[-1]) / MAXDMAList[-1] <= -0.035

if either stop:
    current FX open에서 fee 포함 청산
    D = 0

DMA = int(W + D * current FX close)
```

따라서 SmallMT entry가 같은 row에서 방금 발생한 경우에도 stop decision은 current-close DMA mark 이전 상태를 사용한다.

### 31.4 Full source-derived Gate B replay

```text
quant-driven rows                         3,897
month transitions                           189
SmallMT zero-stock rows on quant dates    1,138
zero-stock rows in ordinary branch        1,085
intra-month USD buys                         83
stop-trigger rows                            321
entry-DMA -3% trigger                          0
running-DMA -3.5% trigger                    321
nonzero-position stop rows                   103
same-row SmallMT buy -> liquidation            83
stop-trigger rows with D == 0                 218
negative-USD-holding rows                       3
final SMA                              300,608,864 KRW
final DMA                              300,247,964 KRW
final Asset                            600,856,828 KRW
legacy MDD                                  -13.85%
legacy CAGR                      0.17088782893922638
daily population std             0.0037733967293719795
```

Nonzero-position 첫 실제 stop liquidation은 2008-02-29이다. 첫 SmallMT-triggered intra-month buy는 2010-06-30이며 같은 row에서 liquidation된다.

이 replay는 Gate B evidence이며 아직 frozen Gate C oracle이 아니다.

### 31.5 Shared-accounting boundary 및 Gate B 결론

기존 `usd_quant_accounting` monthly rebalance path는 관련되어 있지만 ordinary-row `mark_accounting_state(...)`의 direct reuse는 아직 확립되지 않았다. 해당 helper는 SMA와 DMA를 함께 mark하지만 selected legacy source는 두 update 사이에 entry/stop logic을 수행하기 때문이다.

Gate B에서는 production interface 변경을 승인하지 않는다. Selected cell에는 stored output이 없고 확인한 `원본달러+퀀트 백테스트.ipynb` counterpart에도 selected SmallMT path가 없다.

**Gate B 완료. 다음 gate: Gate C — baseline capture.**


## 32. 16번째 target Gate B — portfolio allocation / constrained random-search optimizer

### 32.1 Source 및 variant boundary

Primary legacy source:

```text
revision: 7574aea6b09207b9704261338c3da10071d9cc95
notebook: 실험용/변동성돌파/포트폴리오 이론.ipynb
blob: 63e686139055ccc3ea72d785dd07a5648029800a
primary optimizer: cell 0 / id ed439de7
kernel metadata: Python 3.9.13
```

Notebook에는 서로 동등하지 않은 여러 experiment가 함께 존재한다.

| Cell | Observed role | Gate B 처리 |
| --- | --- | --- |
| 0 | generic `n`-asset constrained random-search optimizer | **primary as-is source** |
| 1 | 사용자가 직접 지정한 fixed-weight portfolio evaluator/plotter | supporting evaluator, optimizer 아님 |
| 2 | 751-sample test variant | experimental; equity sum에서 한 input을 제외하고 실제 계산에 쓴 squared weight가 아니라 raw signed coordinate를 저장/출력 |
| 16 | hard-coded four-term experiment | experimental; 한 source를 중복 사용하고 다른 loaded source를 사용하지 않으며 start date가 다른 source를 positional하게 결합 |

Cell 0, 1, 2, 16은 모두 `execution_count = null`이고 archived notebook에 stored output이 없다. 따라서 notebook output에서 historical selected weight vector를 복구할 수 없다.

### 32.2 Upstream workbook contract

Optimizer는 volatility-breakout notebook family가 생성한 strategy-equity workbook을 입력으로 사용한다.

Writer source:

```python
AssetDF = pd.DataFrame({
    "Date": ...,
    "Asset": Asset,
    "CAGR": ...,
    "MDD": ...
})
AssetDF.to_excel(...)
```

`to_excel`에 `index=False`가 없으므로 저장 workbook에는 pandas index가 포함된다. Optimizer는 readback 후:

```python
files[c].iloc[b][2]
```

를 사용하므로 세 번째 positional column이 실질적으로 `Asset`이어야 한다. Named-column contract가 아니라 positional schema dependency다.

Date는 첫 workbook에서만 `DD = files[0]["Date"]`로 가져온다. 다른 workbook에 대해 date join, sort, 동일 날짜/길이 검증을 하지 않는다.

`실험용/변동성돌파/포폴/`에는 같은 family의 archived 4-ETF 결과가 존재한다.

```text
KBSTAR 200에너지화학_Asset_20220103-20230516_k=0.2.xlsx
  blob be48ef5176e0ec712aa73c70a7508fee8ae49e37
KBSTAR 비메모리반도체액티브_Asset_20220103-20230516_k=0.2.xlsx
  blob 2fb87774472611d67e30c5c1b313067434559800
TIGER 200 중공업_Asset_20220103-20230516_k=0.2.xlsx
  blob 8ac2cc3df3e65d883c910631127e6b069fa16dc5
TIGER 2차전지테마_Asset_20220103-20230516_k=0.2.xlsx
  blob 08a1de07a52056df8bebd6e946a321f22b2b1bbe
```

Output naming code는 `DD.iloc[0]`과 `DD.iloc[-1]`을 파일명에 사용한다. 따라서 이 네 파일명은 각 output의 시작/종료가 2022-01-03 / 2023-05-16이었다는 evidence다. 그러나 optimizer에는 row-by-row alignment check가 없으므로 같은 endpoint만으로 내부 calendar가 완전히 같다고 증명할 수는 없다.

별도 `포트폴리오 구성.txt`에는 5-stock "테스트 포트폴리오"가 적혀 있지만, 해당 이름의 result workbook은 archived Git snapshot에 없다. 따라서 이 note만으로 cell 0의 historical input set을 확정하지 않는다.

### 32.3 Primary cell-0 data flow

Observed flow:

```text
ordered workbook list를 interactive input
  -> 각 workbook을 pandas read_excel
  -> 첫 workbook에서만 date/elapsed period 결정
  -> hyperspherical-coordinate random sample 1,751개 생성
  -> coordinate 제곱으로 non-negative weight 구성
  -> strategy Asset level을 static weighted sum
  -> 매 row portfolio equity를 int truncate
  -> daily return series
  -> population daily standard deviation
  -> calendar-day CAGR
  -> running MDD
  -> CAGR >= 0.543 candidate만 retain
  -> retained candidate 중 minimum daily std 선택
  -> 첫 n-1 weight를 소수 셋째 자리 아래로 truncate
  -> 마지막 asset에 rounding residual 전부 배정
  -> rounded portfolio를 다시 계산해 plot marker 생성
```

Portfolio layer 자체에서는 transaction fee, slippage, leverage, execution을 추가하지 않는다. 그런 효과가 있다면 input strategy equity curve에 이미 반영되어 있다.

Weight는 strategy-equity curve에 대한 static coefficient이며 portfolio-level periodic rebalance는 없다.

### 32.4 Random sampler semantics

Cell 0:

- `Aa = np.arange(0, 1751)`로 정확히 1,751 trial;
- NumPy RNG가 아니라 Python `random.uniform` 사용;
- `random.seed` 없음;
- 저장된 notebook에 prior RNG state나 selected output 없음.

Source는 n-sphere라고 부르지만 angle을 uniform하게 뽑으므로 uniform spherical surface measure가 아니다. Coordinate를 제곱한 뒤에도 **input order가 경제적으로 중요**하다.

4-input run에서 source sampler의 analytically derived expected weight는:

```text
input 1: 0.500
input 2: 0.250
input 3: 0.125
input 4: 0.125
```

이는 stored historical result가 아니라 source formula에서 수학적으로 도출한 결과다. 같은 equity curve 집합도 순서를 바꾸면 candidate-weight distribution이 바뀐다. 최종 three-decimal truncation도 마지막 input에 residual을 전부 배정하므로 추가적인 order asymmetry가 있다.

### 32.5 Metric flow

Cell 0의 metric semantics:

- initial portfolio equity: `250000`;
- row 0은 강제로 initial value만 사용하고 weighted source equity 계산은 index 1부터;
- portfolio equity: `int(sum(weight_i * source_asset_i))`;
- daily return: integer-truncated portfolio equity의 simple percentage change;
- risk objective: divisor `N`을 쓰는 population standard deviation, annualization 없음;
- CAGR period: `(last_date - first_date).days / 365`;
- CAGR: `(final_equity / 250000) ** (1 / Period) - 1`;
- MDD: running-peak percentage drawdown, new worst만 2 decimal round;
- eligibility: literal `CAGR >= 0.543`;
- eligible candidate 중 objective: minimum unannualized daily std.

MDD는 report되지만 optimization constraint/objective에는 사용되지 않는다.

CAGR floor를 만족하는 sampled candidate가 하나도 없으면 fallback 없이 `min(Dstdlist2)`에서 실패한다.

### 32.6 Selected-weight representation mismatch

Source 한 경로에서 서로 다른 두 weight vector가 사용된다.

1. `abcdList[minriskIndex]`: minimum-risk eligible sample 선정에 사용한 full-precision squared-coordinate weight;
2. `ABCDList`: 첫 `n-1` weight를 3 decimal에서 downward truncate하고 마지막 weight에 residual을 배정한 vector.

Source는 rounded `ABCDList`를 다시 계산해 plot에는 표시하지만, 최종 diagnostic print는 original full-precision weight, original MDD, original daily std를 출력한다. Rounding 이후 `0.543` CAGR constraint도 다시 검사하지 않는다.

Gate B에서는 이를 observed inconsistency로만 기록하며 Gate D compatibility/fix 판단은 아직 하지 않는다.

### 32.7 Non-primary variant

Cell 2는 reliable compatibility source로 보지 않는다.

- generic `n`과 fixed 3-coordinate generation이 혼재;
- portfolio equity는 `range(n-1)`만 합산;
- 실제 equity 계산에는 squared coordinate를 쓰지만 저장/출력 vector는 raw signed coordinate;
- threshold `CAGR >= 0.29`, trial count 751.

Cell 16 역시 reliable compatibility source가 아니다.

- 601 trials;
- hard-coded file;
- KODEX 2차전지 source를 두 variable에 중복 load;
- `HD`는 load하지만 사용하지 않음;
- KODEX 반도체를 weighted sum에서 두 번 사용;
- source filename상 2022-01-03 start와 2018-09-12 start가 섞이지만 positional row로 결합;
- 참조하는 2023-05-10 workbook들은 archived Git revision에 존재하지 않음.

따라서 두 cell은 experiment evidence이며 target primary semantics가 아니다.

### 32.8 Gate B 결론

Target #16의 역할은 명확해졌다. **Precomputed strategy-equity curve 사이의 static allocation을 minimum CAGR constraint 아래 random search하고, unannualized daily-return volatility가 가장 낮은 candidate를 고르는 것**이다.

Faithful historical final-weight oracle은 현재 만들 수 없다.

- historical ordered input list가 저장되어 있지 않음;
- RNG seed/state가 저장되어 있지 않음;
- primary cell stored output 없음;
- source 자체가 first workbook 외 날짜 정합성을 검증하지 않음.

**Gate B: COMPLETE.**

Gate C에서 historical selected weight를 만들어내어 과거 결과라고 주장해서는 안 된다. 다음 baseline은 다음 둘을 분리해야 한다.

- immutable source characterization/invariant;
- 명시적으로 기록한 representative input set/order와 seed를 사용하는 deterministic replay. 이는 recovered historical run이 아니라 source-derived characterization임을 표시해야 한다.


## 33. Target #16 renewal Gate E 데이터 흐름 — Gate F 검증 전

32절의 as-is source flow와 구분되는 새 target-local renewal 경로는 다음과 같다.

```text
frozen normalized strategy equity 입력 행렬
 -> ordered strategy별 typed PortfolioEquityCurve
 -> date vector 일치 / positive finite asset / 공통 initial capital 검증
 -> seeded exchangeable Dirichlet(1,...,1) long-only candidate
 -> 초기화 이후 매 row composite equity integer truncation
 -> 인접 daily simple returns / population std / shared calendar CAGR 및 MDD
 -> CAGR >= configured floor -> 최저 daily std 선택 (동률이면 최초 candidate)
 -> 하나의 full-precision selected candidate와 seed-0 fixture의 338 row state
```

Core에는 새 I/O/runtime side effect가 없고 CSV fixture load는 test에서 수행한다.
Source-form sampler와 rounded replay는 Gate C에 별도 보존하며 runtime mode로 제공하지 않는다.
현재 상태는 **implemented, executable Gate F regression pending**이다.

## 34. Target #16 Gate F 데이터 흐름 검증 상태

33절의 target-local 계산 흐름은 2026-10-26 사용자 환경에서 전체 pytest
(`195 passed in 3.70s`)와 Ruff 통과로 **검증**되었다.
33절의 pending 표시는 검증 이전 Gate E 상태를 기록하며, 본 절이 후속 상태를 기록한다.
32절 source characterization flow는 계속 분리되어 있으며 변경하지 않았다.
검증 상세는 `docs/validation.ko.md` 60.7절을 참조한다.

## 35. Gate B–E 모듈 간 테스트 전용 흐름 — KFAC·BTC 돌파 → 포트폴리오 탐색 (2026-10-27)

**근거·범위.** `main@6035ed0b742cbb247e42ea4c4d77cefc0db8a7cb`에서 읽기 전용 Gate B 조사를 수행했다. `tests/fixtures/kfac/`와 `tests/fixtures/volatility_breakout/`의 입력/기대 자산 CSV 전체에서 2017-09-25~2023-06-12 날짜 2,087행 전수 일치, BTC 종가 2,087행 전수 일치, 초기자본 250,000원, 중복 날짜 및 비정상(비양수·비유한) frozen 자산값 부재를 확인했다. 최종 frozen 자산은 KFAC 800,356.55원, 돌파 971,838.5원이다.

**Gate C 기준.** 기준은 실제 과거 다중 전략 거래 기록이 아니라 두 전략의 독립 frozen 자산곡선이다. 기존 정수 절삭 규칙을 적용해 별도로 계산한 고정 50:50 분석 합성 자산의 처음 다섯 값은 `[250000, 250000, 258887, 254779, 255203]`, 마지막 자산은 `886097`, CAGR 약 `0.2478332333234472`, MDD `-50.21`이다. 이는 결합 산술 기준이며 **seeded 탐색에서 선정될 비중의 별도 oracle은 아니다.**

**Gate D 범위.** 이미 검증한 전략별 legacy compatibility runner와 승인된 target-local seeded portfolio-search evaluator를 **변경 없이 재사용**한다. 프로덕션 orchestrator, 실제 투자금을 절반씩 배분한 거래 시뮬레이션, 범용 다중 전략 엔진, 탐색기 기본값 변경은 승인 범위 밖이다. **과거 자산곡선의 분석적 결합**만 검사한다.

**Gate E 테스트 내부에만 구현된 흐름** (프로덕션 모듈 사이 신규 호출은 없음):

```text
tests/fixtures/kfac/input.csv -> load_kfac_csv -> run_kfac_backtest
  -> KFACResult.rows[date,equity] --------------------------\
                                                            |-> PortfolioEquityCurve×2
tests/fixtures/volatility_breakout/input.csv                |   -> run_constrained_portfolio_search
  -> load_volatility_breakout_csv -> run_volatility_breakout/
  -> VolatilityBreakoutResult.rows[date,equity]
```

신규 `tests/test_kfac_volatility_portfolio_integration.py`는 두 runner의 전체 결과를 pytest fixture에서 연결하고, 두 frozen 자산곡선 전수·날짜 벡터·초기자본, 별도 50:50 산술 기준을 검증한다. 이어 기본 `cagr_floor=0.543`와 기본 1,751회 후보 탐색에서는 `NoEligiblePortfolioError`를 예상하며, 성공 경로는 오직 테스트용 `seed=0`, `trials=32`, `cagr_floor=0.20`을 명시한다. 선정된 자산곡선은 frozen 행과 선정 비중을 직접 이용하여 최종 자산·calendar CAGR·일일 population std·MDD를 별도로 재계산해 비교한다. 20% 조건은 투자 추천이 아니라 테스트 조건이다.

**현재 상태:** Gate C 기준 확정, Gate D 재사용/범위 결정 기록, Gate E 테스트 파일 구현 및 Python 구문 검사·Git blob 내용 일치 확인. 전체 저장소와 연결된 focused pytest, 전체 pytest, Ruff 및 사용자 로컬 Gate F 판정은 **아직 검증 전**이다. 세부 근거는 `docs/validation.ko.md` 62절과 `docs/backtest-assumptions.ko.md` 27절에 둔다. 실제 통합 계좌의 거래 가능 손익, out-of-sample 성과, KFAC same-close 및 돌파 OHLC-path 편향 제거를 주장하지 않는다.
