# Data Flow

[한국어 버전](data-flow.ko.md)

## 1. Purpose and status

This document records observed end-to-end data lineage and state transitions for migration targets in the `stockexercise` renewal project.

Current status:

- **Legacy / as-is:** first migration target traced: `stockexercise-legacy/KFAC/백테스트.py` at legacy revision `7574aea6b09207b9704261338c3da10071d9cc95`.
- **Renewal / current:** the first legacy-compatible KFAC slice is implemented in `src/stockexercise/kfac.py` and `src/stockexercise/kfac_csv.py`.
- **Migration decision:** Gate D classification is recorded in `docs/migration/migration-map.md`; financially meaningful assumptions are recorded in `docs/backtest-assumptions.md`.
- **Validation:** KFAC Gate F complete. The complete local pytest suite passed (`8 passed in 0.55s`), including the 2,087-row / 500-trade full regression.
- **Second target:** BTC volatility-breakout `BTC ver` compatibility path is complete through Gate G.
- **Third target:** inverse ETF cell 1 is complete through Gate G with a validated 301-row compatibility regression.
- **Fourth target:** bidirectional leverage/inverse breakout cell 0 is complete through Gate G with a validated 4,717-row source-derived regression.
- **Fifth target:** `실험용/달러+퀀트 백테스트_코드만.ipynb` code cell 0 is complete through Gate G; complete current-main validation passed `50 passed in 1.07s` and Ruff `All checks passed!`.
- **Sixth target:** `실험용/변동성돌파/변동성 돌파.ipynb` code cell 2, KODEX 반도체 ETF full-period `k=0.2`, is complete through Gate G; complete current-main validation passed `61 passed in 1.07s` and Ruff `All checks passed!`.
- **Seventh target:** `코인전략/트레이딩뷰 모의투자전략 4_170101-` account-state analytics is complete through Gate G; complete validation passed `70 passed in 1.04s` and Ruff `All checks passed!`.
- **Eighth target:** the fixed-return `Kriskmanagement` path in `코인전략/트레이딩뷰 업비트 비트코인 전략.ipynb` is complete through Gate G; complete validation passed `79 passed in 1.14s` and Ruff `All checks passed!`.
- **Ninth target:** domestic-equity fundamental-factor primary-path calculation is complete through Gate G and integrated into `main` via PR #4; complete validation passed `90 passed in 0.98s` and Ruff `All checks passed!`.
- **Tenth target:** KOSPI/KOSDAQ Small composite market timing is complete through Gate G and integrated into `main` via PR #5; complete validation passed `99 passed in 1.01s` and Ruff `All checks passed!`.
- **Eleventh target:** dynamic quant/USD inverse-volatility compatibility is complete through Gate G and integrated into `main` via PR #6 (merge commit `0a2b0b1a78f85c64425e33c2654b5aba12aec1a1`); focused validation `13 passed in 0.35s`, complete repository validation `112 passed in 1.25s`, Ruff `All checks passed!`.
- **Twelfth target:** `실험용/달러+퀀트 백테스트_코드만.ipynb` code cell 6 (`#동적자분`) is complete through Gate G and integrated into `main` via PR #7 (merge commit `63efd6257fc385aa57a454f1ddbdbbf0864c9d83`). Gate C remains frozen at SHA-256 `e4602e27ee68bb69aa29fe42b30acf75142abfd6ea5b6c06bf78c2080c34e2b8`. The literal momentum-score policy/accounting path is approved for named compatibility migration; the narrow quant/USD accounting kernel is an approved post-Gate-F refactor candidate, not part of initial Gate E.
- **Current complete repository validation:** `127 passed in 3.23s`; Ruff `All checks passed!`.

Observed behavior and inferred intent are intentionally separated. Unknown legacy semantics are labeled rather than filled in.

## 2. Legacy as-is flow — KFAC BTC backtest

### 2.1 Evidence boundary

Primary executable evidence:

- `stockexercise-legacy/KFAC/백테스트.py`

Related legacy artifacts present in the same directory:

- `KFAC/KRW-BTC_20230613.xlsx`
- `KFAC/KRW-BTC_20230613_Asset_20170925-20171005.xlsx`
- `KFAC/KRW-BTC_20230613_Asset_20170925-20230612.xlsx`
- `KFAC/fig단.png`
- `KFAC/fig복.png`

The source code establishes the executable flow described below. Gate C independently inspected the exact input workbook and verified its schema, ordering, missingness, and date continuity; provenance outside the stored workbook remains unknown.

### 2.2 Textual flow

```text
hard-coded local KFAC working directory
    ↓
KRW-BTC_20230613.xlsx
    ↓ pandas.read_excel(..., engine="openpyxl")
filter Date inclusively to 20170925..20230612
    ↓
reset DataFrame index
    ↓
read Date / open / high / low / close columns
    ↓
compute 5-row rolling mean of close as sma
    ↓
replace remaining NaN values in the working DataFrame with 0
    ↓
for each Date in existing workbook row order
    ↓
current-row close versus current-row sma
    ├─ close >= sma and no BTC position → buy
    └─ close <  sma and BTC position    → sell
    ↓
update cash and BTC units using same-row close
    ↓
mark equity = cash + BTC × same-row close
    ↓
update running peak and worst drawdown
    ↓
append daily/row-level equity to Asset
    ↓
final CAGR + MDD
    ↓
console output + displayed matplotlib equity plot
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

## 3. Input contract and provenance

### 3.1 File boundary

The script changes the process working directory to a machine-specific absolute path ending in `stockexercise/KFAC`, then reads:

```text
KRW-BTC_20230613.xlsx
```

with `pandas.read_excel(..., thousands=',', engine='openpyxl')`.

### 3.2 Columns observed from executable code

The script directly references these columns:

| Column | Observed use |
|---|---|
| `Date` | inclusive date filtering, iteration key, output date |
| `close` | feature computation, signal generation, execution price, mark-to-market price |
| `open` | loaded into a variable but not used later in the current script |
| `high` | loaded into a variable but not used later in the current script |
| `low` | loaded into a variable but not used later in the current script |

Gate C inspection established two additional stored columns not used by the active backtest path: `volume` and `value`. The verified workbook schema is therefore `Date, open, high, low, close, volume, value`.

### 3.3 Timestamp, frequency, ordering, and calendar semantics

Observed:

- `DateFrom = '20170925'` and `DateTo = '20230612'` are converted to integers for filtering.
- The first and last filtered `Date` values are parsed with `%Y%m%d` to measure elapsed calendar days.
- No timezone is represented in the script.
- No exchange/trading calendar is loaded.
- No explicit sort is performed before the rolling calculation or the backtest loop.
- The rolling window and iteration therefore depend on the workbook's existing row order.
- No explicit duplicate-date handling exists; per-date lookups use the first matching row through `.iloc[0]`.

Verified from the frozen input workbook:

- one row exists for every calendar day from `20170925` through `20230612`;
- dates are strictly increasing and unique;
- duplicate dates: 0;
- missing calendar-day gaps: 0;
- all seven stored columns have zero missing values.

Unknown:

- original market-data provider and acquisition method;
- timezone used when the source data was created;
- upstream stale-data/provider policy beyond what can be inferred from the stored values.

### 3.4 Adjustment and point-in-time policy

No adjustment policy is encoded in this script. No point-in-time fundamental-data policy applies to the inspected price-only flow. Any upstream adjustment performed before the Excel file was created is unknown.

## 4. Cleaning and feature computation

Observed processing:

1. Filter rows to `20170925 <= Date <= 20230612`.
2. Reset the filtered DataFrame index.
3. Compute `sma` as `close.rolling(window=5).mean()`.
4. Replace remaining `NaN` values in the working DataFrame with integer `0`.

Warm-up behavior:

- the first rows without a complete 5-row SMA become `sma = 0` after fill;
- both signal functions explicitly return `False` when `sma == 0`;
- therefore the strategy does not trade during the incomplete-SMA warm-up rows.

No explicit resampling, price adjustment, outlier treatment, stale-data check, or alignment against another dataset is present.

## 5. Signal and execution semantics

### 5.1 Signal

For each iterated `Date`:

- buy condition: `close >= sma`;
- sell condition: `close < sma`.

The `sma` is the 5-row rolling mean that includes the current row's `close` under the executed code path.

### 5.2 Position formation

State variables start as:

```text
cash       = 250000
BTC        = 0
input_cash = 100000
```

Observed position rules:

- only one BTC position state is represented: zero units or positive units;
- no short position is created;
- when flat and the buy condition is true, BTC units are set to `input_cash / close`;
- the trade notional is fixed at `100000` cash units and does not scale with portfolio equity;
- when long and the sell condition is true, the entire BTC position is sold;
- no explicit cash-sufficiency or exposure-limit check is present.

### 5.3 Execution price and timing

Observed legacy semantics use the same row's `close` for:

- signal comparison;
- buy execution;
- sell execution;
- mark-to-market equity.

There is no execution delay, next-bar convention, bid/ask model, order-book model, or volume constraint in the inspected script.

This same-close signal/execution convention is legacy behavior. Gate D preserved it for the first compatibility slice; future canonical execution timing remains a separate deferred decision.

## 6. Fees, slippage, leverage, and financing

Observed:

```text
F = 0.0005
```

Fee application:

- buy: `cash -= input_cash * (1 + F)`;
- sell: `cash += BTC * close * (1 - F)`.

Therefore the legacy code applies a 0.05% fee to buy notional and a 0.05% fee to sell proceeds.

Not present in the inspected flow:

- slippage;
- bid/ask spread;
- market impact;
- borrow cost;
- financing cost;
- shorting;
- explicit leverage.

`FS` is assigned but not used by the active code path.

## 7. Accounting and equity state

After any trade on each row:

```text
Budget = round(cash + BTC * close, 2)
```

Observed accounting semantics:

- equity is rounded to two decimal places before being stored in the `Asset` series;
- an open BTC position is marked to the current row's close;
- the strategy does not force liquidation at the final row;
- if BTC remains open at the end, final equity uses mark-to-market value without deducting a hypothetical final sell fee;
- no separate realized/unrealized PnL series is maintained;
- no period-return series is explicitly calculated.

## 8. Drawdown and CAGR

### 8.1 Running drawdown

The script keeps a running equity maximum and records a new MDD value only when the current drawdown is at least as negative as the previous worst value.

The recorded MDD is a percentage and is non-positive under the active convention.

### 8.2 CAGR

Elapsed time is computed as:

```text
(last Date - first Date).days / 365
```

Final CAGR is:

```text
(final Budget / 250000) ** (1 / Period) - 1
```

No benchmark or risk-free rate enters this calculation.

## 9. Outputs and side effects

Observed outputs:

1. Console text containing final CAGR and MDD.
2. A displayed matplotlib equity plot with string-form dates and x-axis ticks every 200 observations.
3. An Excel DataFrame with columns constructed as:
   - `Date`
   - `Asset`
   - `CAGR`
   - `MDD`
4. Output filename:

```text
KRW-BTC_20230613_Asset_20170925-20230612.xlsx
```

The existing KFAC directory contains an artifact with that exact filename. Gate C subsequently verified that the inspected legacy semantics reproduce all 2,087 stored rows exactly, so this workbook is now the verified reference output documented in `docs/validation.md`.

The inspected script calls `plt.show()` but does not call `savefig`; therefore the PNG files already present in `KFAC/` cannot yet be attributed to this exact script execution.

## 10. Material unknowns for this flow

The following remain unresolved and must not be invented:

- provenance and acquisition process for `KRW-BTC_20230613.xlsx`;
- timezone used when the source data was created;
- source trading-calendar/provider semantics outside the verified stored calendar-day sequence;
- historical Python/pandas/openpyxl/matplotlib versions used to generate the stored result workbook;
- whether same-row close signal/execution was an intentional trading convention or an implementation shortcut;
- whether final open-position liquidation and exit fees were intentionally omitted.

Gate C resolved the stored workbook schema, row continuity, duplicate/missing characteristics, and full-period output reproducibility. Gate D separately records which unresolved semantics are preserved for compatibility and which future policy decisions remain deferred.

## 11. Renewal current flow

**Current status: Gate E implementation and Gate F full regression validation complete.**

```text
tests/fixtures/kfac/input.csv
or another normalized Date,close CSV with the same contract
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

The current implementation has no working-directory assumption, pandas/openpyxl runtime dependency, plotting side effect, mandatory Excel output, or global DataFrame lookup.

Compatibility calculation lives in `src/stockexercise/kfac.py`; normalized CSV parsing lives in `src/stockexercise/kfac_csv.py`.

## 12. Approved migration direction for the first KFAC slice

The current architecture document records this dependency direction:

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

For the first KFAC slice, Gate D now approves a legacy-compatible reimplementation along this direction. Exact module/file names remain a Gate E implementation detail, but the compatibility rules are fixed by `docs/migration/migration-map.md` and the financially material assumptions by `docs/backtest-assumptions.md`.

In particular, same-row close signal/execution, fixed trade notional, legacy fee handling, row-level equity rounding, accounting, CAGR, and MDD semantics are preserved for the compatibility slice. This preserves the verified baseline without endorsing same-close execution as the project's future canonical execution policy.

## 13. Validation status and next boundary

Gate E implementation and Gate F regression validation are complete for the first KFAC slice.

The complete local pytest suite passed with `8 passed in 0.55s`, including the test that validates the full 2,087-row equity path and all 500 trade events against the frozen fixtures.

No further KFAC compatibility work is required before documentation/handoff. The future canonical execution-timing convention remains deferred.


## 14. Legacy as-is flow — BTC volatility breakout

### 14.1 Gate B evidence boundary

Selected source:

- repository: `stockexercise-legacy`;
- revision: `7574aea6b09207b9704261338c3da10071d9cc95`;
- notebook: `실험용/변동성돌파/변동성 돌파.ipynb`;
- notebook Git blob: `d900c1016b9b62ab6590aacf6b336b20d77db36c`;
- executable target: code cell index 11, labeled `BTC ver`.

Representative inspection configuration:

- `filename1 = KRW-BTC_20230613`;
- `DateFrom = 20170925`;
- `DateTo = 20230612`;
- `k = 0.2`;
- `logscale` changes plotting only.

Related artifacts:

- input candidate: `실험용/변동성돌파/KRW-BTC_20230613.xlsx`;
- input Git blob: `db2c9ff361f5e972e7d8b016deed028652c2a600`;
- candidate `k=0.2` output:
  `KRW-BTC_20230613_Asset_20170925-20230612_k=0.2.xlsx`;
- candidate output blob: `142dd587019eea8adf40818a94a70ff7d3b554bd`.

The input blob is identical to the KFAC input already inspected in Gate C. Therefore its stored schema and date integrity are known: 2,087 unique, strictly increasing calendar-day rows from 2017-09-25 through 2023-06-12 with `Date/open/high/low/close/volume/value` and no missing values. This does **not** verify that the candidate volatility-breakout output was generated by this exact cell/configuration; that is a Gate C question.

### 14.2 End-to-end textual flow

```text
interactive parameters
filename1 / DateFrom / DateTo / k / logscale
    ↓
filename1 + ".xlsx"
    ↓ pandas.read_excel
inclusive Date filter
    ↓ reset index
Date / open / high / low / close
    ↓
first two rows:
cash-only strategy equity and cash-only benchmark equity
    ↓
from third row onward:
    previous strategy BTC position
        ↓ liquidate at current open with sell fee
    cash available for current day
        ↓
    previous row high-low
        ↓ multiply by k
    current open + k * previous range
        ↓ AP() tick-band selection
        ↓ Goal() downward tick-grid truncation
    current high > target?
        ├─ no → remain cash
        └─ yes
            ↓ MinimumOrder(current open)
            ↓ fee-adjusted integer LGoal
            ↓ floor BTC quantity to quantity step
            ↓ residual cash + BTC position
            ↓ mark BTC at current close
    ↓
append strategy Asset
    ↓
update running MDD
    ↓
benchmark:
third row only → buy BTC at current open with fee and quantity step
then mark at each close
    ↓
final CAGR / MDD
plot strategy vs benchmark
write strategy Asset/CAGR/MDD Excel
```

### 14.3 Input handling

The cell reads:

```python
KD1 = pd.read_excel(filename, thousands=",")
KD = KD1[(DateTo >= KD1["Date"]) & (KD1["Date"] >= DateFrom)].copy()
KD.reset_index(drop=True, inplace=True)
```

Observed semantics:

- date filtering is inclusive;
- no explicit sorting is performed;
- no duplicate-date policy is implemented;
- no timezone/calendar/resampling logic is present;
- active columns use lowercase `open/high/low/close`;
- OHLC values are repeatedly converted with `int(...)` before trading calculations.

For the verified BTC input, row order is already strictly increasing and dates are unique.

### 14.4 Initial state and the two-row skip

Initial strategy state:

```text
Cbudget    = 250000   # cash carried between days
totalbudget= 250000   # current strategy equity
Lbudget    = 0        # BTC units
F          = 0.0005
FS         = 0
```

Benchmark state starts with `totalbudgetB = 250000`.

The main trading block is guarded by:

```python
if data != DD[0] and data != DD[1]:
```

With the verified unique-date input this means:

- row 0: no strategy trade; strategy Asset = 250000; benchmark Asset = 250000;
- row 1: no strategy trade; strategy Asset = 250000; benchmark Asset = 250000;
- row 2: first row on which strategy trading logic and benchmark initialization can execute.

At the end of every row, including the first two, `data1 = data`. Therefore on row 2, `data1` refers to row 1 and the first usable volatility range is the previous row's `high-low`.

The source does not state why two rows rather than one are skipped. This is observed behavior, not an inferred design requirement.

### 14.5 Price tick function — `AP(price)`

`AP()` returns two values:

- `A`: a price increment used by `Goal()`;
- `a`: the lower anchor of the selected price band.

The source table is:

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

For the verified BTC input, all observed OHLC prices are above KRW 2,000,000. Since the breakout target is current open plus a non-negative range term, the active baseline path therefore uses `A = 1000`, `a = 2000000`.

The source naming strongly suggests a price-unit/tick role, but the external exchange rule or historical rule version is not established by this source alone.

### 14.6 Range and target-price calculation

Previous-row range contribution:

```python
Delta(previous_high, previous_low)
= k * (previous_high - previous_low)
```

Raw target:

```text
goal1 = current_open + k * (previous_high - previous_low)
```

`Goal()` then computes:

```text
goal = a + A * (n + int((goal1 - a) / A))
```

For positive prices, `int(...)` truncates downward. With `n=0`, the target is therefore moved down to the active `A` grid.

In the BTC cell:

```python
goal  = Goal(..., n default 0)
goaln = Goal(..., n=0)
```

so `goal` and `goaln` are behaviorally identical.

Entry condition:

```text
current high > goal
AND current open != 0
AND previous open != 0
```

The comparison is strict `>`, not `>=`.

The code uses the complete daily high only to determine whether the precomputed target was crossed. No intraday path, volume, queue position, partial-fill model, or explicit order object is represented.

### 14.7 Quantity-step function — `MinimumOrder(price)`

The function first computes:

```text
x = 5000 / price
```

and then returns a power-of-ten quantity step `y`:

| `x` range | returned `y` |
|---|---:|
| `x < 0.00001` | 0.000001 |
| `0.00001 <= x < 0.0001` | 0.00001 |
| `0.0001 <= x < 0.001` | 0.0001 |
| `0.001 <= x < 0.01` | 0.001 |
| `0.01 <= x < 0.1` | 0.01 |
| `0.1 <= x < 1` | 0.1 |
| `x >= 1` | 1 |

For the verified BTC open-price range, the baseline can use quantity steps `0.001`, `0.0001`, or `0.00001` depending on the current open.

The function name and the constant `5000` are evidence, but the source does not prove whether this was intended to model an exchange minimum-order value, decimal precision, or another rule. Gate B records the formula without assigning an unsupported external interpretation.

### 14.8 Start-of-day liquidation

From row 2 onward, the strategy first processes any BTC carried from the preceding row.

Normal nonzero-open path:

```text
budget =
    Cbudget
    + int(Lbudget * current_open * (1 - F - FS))

Lbudget = 0
```

With `F=0.0005` and `FS=0`, the previous BTC position is therefore liquidated at the current open with a 0.05% sell fee, and the proceeds are truncated to integer cash.

There is a special branch when `current_open == current_high`:

```python
current_open - 0 * AP(current_open)[0]
```

Because the multiplier is literally `0`, this branch is behaviorally identical to the ordinary BTC liquidation price. It is preserved here as source structure, not as a distinct economic rule.

If `current_open == 0`:

- `budget = totalbudget`;
- `Lbudget` is retained;
- no current-day entry can occur.

Because entry also requires `previous open != 0`, a zero-open row can affect the following day's eligibility as well.

For ordinary nonzero data, a position entered on day `t` is therefore liquidated at day `t+1` open before evaluating a new day-`t+1` entry. Same-day re-entry after that liquidation is allowed.

### 14.9 Entry sizing and buy-cost accounting

When the breakout condition is true:

```python
LGoal = int((1 + Decimal(F)) * goaln)
```

Thus the code does not separately subtract an exact buy fee from notional. Instead, it constructs an integer fee-adjusted per-unit cost `LGoal`.

Quantity step:

```text
y = MinimumOrder(current_open)
```

BTC quantity:

```text
Lbudget =
    y * int((budget / LGoal) / y)
```

This floors the purchasable BTC amount to a multiple of `y`.

Residual cash:

```text
Cbudget =
    budget - int(Lbudget * LGoal)
```

The multiplication is performed through `Decimal` in the source and then truncated to integer cash.

End-of-day strategy equity on an entry day:

```text
totalbudget =
    Cbudget + Lbudget * current_close
```

Important observed details:

- almost all available `budget` is deployed subject to the quantity step and integer truncation;
- quantity step is selected from `current_open`, not from `goal` or `LGoal`;
- `goal` and `goaln` are identical in this BTC path;
- no short position is used;
- no leverage, borrow, financing, spread, market-impact, or partial-fill model is present.

If the breakout condition is false, the strategy remains entirely in cash for that row.

### 14.10 Strategy holding-period semantics

Under ordinary nonzero opens, the state transition is:

```text
day t-1 close:
    optional BTC position marked at close
        ↓
day t open:
    sell all carried BTC at open, less sell fee
        ↓
day t:
    compute target from day t open and day t-1 range
        ↓
if day t high > target:
    buy BTC at legacy target-cost convention
        ↓
day t close:
    mark BTC at close
```

Thus the ordinary maximum holding interval is overnight from an entry day's target trigger to the next row's open liquidation. It is not a persistent multi-day long state like the KFAC slice.

### 14.11 Buy-and-Hold benchmark state

The benchmark has separate state `totalbudgetB`.

It remains exactly KRW 250,000 for the first two rows.

On row 2 only:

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

Thereafter:

```text
totalbudgetB =
    BnHCbudget + BnHLbudget * current_close
```

The benchmark is not rebalanced and is not forced to liquidate at the final row.

There are therefore two different benchmark concepts in the same cell:

1. the plotted `BnHAsset` series, which starts with two cash rows and then buys on row 2 open with fee/quantity-step effects;
2. the printed `Buy and Hold` CAGR:
   ```text
   (last_close / first_close) ** (1 / Period) - 1
   ```
   which ignores the benchmark's row-2 entry timing, fee, quantity step, and residual cash.

These two outputs are not the same calculation and must not be silently conflated in renewal work.

### 14.12 Strategy equity, MDD, and CAGR

At each row:

```text
A = totalbudget
Asset.append(A)
```

Unlike KFAC, the strategy equity is **not rounded to two decimals before storage**.

Running maximum:

```python
if A >= MAX[-1]:
    MAX.append(A)
```

A new MDD value is appended when:

```text
100 * (A - running_peak) / running_peak <= previous_worst
```

and the stored MDD value is rounded to two decimal places.

Elapsed period:

```text
(last Date - first Date).days / 365
```

Final strategy CAGR:

```text
(final A / 250000) ** (1 / Period) - 1
```

This CAGR convention matches KFAC at formula level, but the underlying equity precision/accounting path differs.

### 14.13 Output and presentation side effects

The cell creates:

```text
AssetDF:
Date / Asset / CAGR / MDD

BnHAssetDF:
Date / Asset
```

Only `AssetDF` is written to Excel.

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

For the representative configuration this implies:

```text
KRW-BTC_20230613_Asset_20170925-20230612_k=0.2.xlsx
```

which was later verified in Gate C and is now the frozen regression reference.

The cell also:

- prints strategy CAGR/MDD;
- prints the separate close-to-close Buy-and-Hold CAGR;
- plots `Asset` and `BnHAsset`;
- optionally applies log scale;
- sets the matplotlib font to Malgun Gothic;
- calls `plt.show()`.

`logscale` affects only presentation and not the backtest state.

### 14.14 Dead or non-material local state

Observed in this BTC cell but not used in the active financial result:

- `MonthList = [1]`;
- `date = []`;
- `Ibudget = 0`;
- imports `math` and some imported names are not used by the active path;
- the `current_open == current_high` BTC liquidation branch contains a zero-tick adjustment and is therefore numerically identical to the normal nonzero-open branch.

No migration classification is made here; these are Gate B observations only.

### 14.15 Material unknowns and Gate C boundary

The following remain unresolved:

- whether the stored `k=0.2` workbook was generated by this exact notebook cell and parameter set;
- historical package versions;
- intended external meaning/version of `AP()` price bands;
- intended external meaning of `MinimumOrder()` and the `5000` constant;
- whether strict `high > goal` rather than `>=` was deliberate;
- whether integer truncation in `LGoal`, sell proceeds, and cash deduction was deliberate;
- why the first two rows are excluded from trading;
- whether benchmark initialization on row 2 and the separate printed close-to-close benchmark were intentionally different;
- whether zero-open handling was designed for a real expected data case or inherited from another asset path.

**Gate B is complete for the selected BTC volatility-breakout path.**

Historical Gate-B note: at that point the next stage was Gate C. Gate C/D/E/F/G are now complete for this target; see the later validation/migration sections for the resolved baseline and implementation status.

## 15. Renewal current flow — BTC volatility breakout

Current implementation:

```text
tests/fixtures/volatility_breakout/input.csv
or equivalent normalized Date/open/high/low/close CSV
    ↓
stockexercise.volatility_breakout_csv.load_volatility_breakout_csv
    ↓
list[VolatilityBreakoutBar]
    ↓
stockexercise.volatility_breakout.run_volatility_breakout
    ↓
VolatilityBreakoutResult
```

The implementation uses positive integer-KRW OHLC rows and rejects duplicate/non-monotonic dates. It preserves the legacy two-row warm-up, previous-range target, AP/Goal price grid, strict `high > target`, MinimumOrder quantity step, next-open liquidation, same-day re-entry, fee, Decimal(float)-compatible integer truncation, unrounded strategy equity, and final open BTC position.

Shared `calendar_cagr` and `running_peak_mdd` live in `stockexercise.metrics`. KFAC was minimally refactored to use those same functions while keeping its strategy-specific equity construction.

Gate F is complete. The final local checks passed with all 17 pytest tests green and Ruff reporting `All checks passed!`, covering both KFAC and volatility-breakout regression fixtures.

## 16. Legacy as-is flow — inverse ETF backtest cell 1

Source: legacy revision `7574aea6b09207b9704261338c3da10071d9cc95`; notebook `실험용/인버스 백테스트.ipynb`, blob `ede8eb5254d1026054d64c94becb3d3cd715b1b1`; selected cell index 1, stored execution count `13`.

### 16.1 Input and alignment behavior

The cell reads four reverse-chronological CSV series and does not join them by date. Equal row indices are assumed to represent the same trading day. For the exact dependency window required by the selected run, rows 0 through 399 were compared across all four archived series: **400/400 normalized dates match**.

The source references root-level `코스피지수 내역.csv`, absent from the archived root. Archived `코인전략/코스피지수 내역.csv` (blob `26a0e70d9711d93e17ccfc0d3229cf34a9b5fa21`) reproduces all 301 stored daily notebook states and the final result exactly. Its **content is accepted as the Gate C reproducing KOSPI input**; original root-path/file identity remains unverified.

### 16.2 Time direction and active window

With `len(KOSDAQSmall)=2107`, the loop maps to `I=300, 299, ..., 0`, so execution proceeds forward in time from 2021-07-13 through 2022-09-30 for 301 rows.

### 16.3 Signal calculations

The cell computes 3/5/10-row close averages for KOSDAQ Small and KOSPI Small, but those values are not consumed by the selected cell's active conditions.

`PMA100` is observed to use `sum(KOSPI close[I+1] ... close[I+99]) + KOSPI open[I] / 100`, not a conventional 100-observation average. This was the Gate B observation; Gate D later preserved it only in the explicit legacy-compatibility path.

The BUY gap expression divides by current-day `KOSPI close[I]` while execution is modeled at current-day inverse open, creating same-day close look-ahead.

### 16.4 Position and execution state

Initial state is `CASH=5,000,000`, `STOCK=0`, `BUYPRICE=0`, `HOLDINGLENGTH=0`. BUY uses inverse open + KRW 5 below 5,000 or + KRW 10 otherwise, with whole-share quantity `int(CASH / price)`. SELL uses inverse open - KRW 5/-10 and fully liquidates. No transaction fee is modeled.

`HOLDINGLENGTH` is not a pure position holding-period counter: it increments while flat and on failed BUY branches, and successful BUY does not reset it. The stop-loss block is commented out.

### 16.5 Equity and stored result

Daily equity is `POCKET = CASH + STOCK * inverse_close`. Final 2022-09-30 state retains an open position: `CASH=1,650`, `STOCK=1,010`, `POCKET=5,501,100`, `OUTPUTRATE=10.022%`.

### 16.6 Gate B conclusion

**Gate B is complete for inverse ETF backtest cell 1.** Historical note: the suspicious semantics identified here were subsequently classified in Gate D, implemented in Gate E, and validated in Gate F.

## 17. Renewal current flow — inverse ETF compatibility

Current implementation:

```text
tests/fixtures/inverse_etf/input.csv
    ↓
stockexercise.inverse_etf_csv.load_inverse_etf_csv
    ↓ normalize reverse chronology to strictly increasing unique dates
list[InverseETFBar]
    ↓
stockexercise.inverse_etf.run_inverse_etf_backtest
    ↓
InverseETFResult
    ├─ 301 row states
    ├─ final cash / stock / equity
    └─ output_rate_percent
```

The normalized input boundary retains only the fields used by active financial logic: date, inverse open/close, and KOSPI open/close. Dead KOSPI/KOSDAQ Small moving-average calculations, inactive stop-loss code, and notebook presentation are not carried into the core.

The compatibility core explicitly preserves the selected cell's anomalous `PMA100` arithmetic, current-day-close-dependent BUY formula, whole-share sizing, +/- KRW 5/10 inverse-open execution adjustments, exact legacy counter transitions, no explicit transaction fee, and final open-position mark-to-market.

The adapter accepts reverse-chronological fixture input but returns a strictly increasing unique-date sequence. This removes implicit same-row coupling without changing the frozen Gate C baseline.

Gate E implementation and Gate F validation are complete. The user-local current-main run passed all 26 pytest tests, including the new 301-row inverse regression and the existing KFAC/volatility-breakout regressions, and Ruff reported `All checks passed!`.

## 18. Legacy as-is flow — bidirectional leverage/inverse breakout cell 0

Source:
- legacy revision `7574aea6b09207b9704261338c3da10071d9cc95`;
- notebook `실험용/양방향백테스트_코드만.ipynb`, blob `31774e802c08c2796470c210c789a31382d8a723`;
- selected cell index 0, execution count `null`, stored outputs: none;
- exact input `실험용/코스피지수 내역20040102-20230125실험용.csv`, blob `35cb1c161aa63908c57bd2bf26bb1012c649f686`.

### 18.1 Input identity and integrity

The exact archived CSV has **4,717 rows** and **28 columns**, covering 2004-01-02 through 2023-01-25 with strictly increasing, unique, valid dates.

The selected cell uses date plus leverage/inverse OHLC fields. The first row has missing product open/high/low values, but the source explicitly skips 2004-01-02 and 2004-01-05, so the first active row (2004-01-06) uses the fully populated 2004-01-05 row as its previous-day reference.

For the 4,716 populated product rows:
- leverage `high >= low`: 4,716/4,716;
- inverse `high < low`: **4,716/4,716**.

Therefore the source's inverse previous-day range `int(high)-int(low)` is negative on every active day, ranging from -14,511 to -5. Whether this is a labeling problem or an intentional transform is not established.

### 18.2 State transition

Initial state is `Cbudget=250000`, `Lbudget=0`, `Ibudget=0`, `F=0.00153`.

On each active row, any carried leverage/inverse position is first liquidated using current-day **low** multiplied by `(1-F)`, then both positions are reset to zero. The cell then computes leverage and inverse breakout targets from current open plus half of the previous-day integer-truncated range.

Branch order is:

```text
if leverage high >= leverage target:
    LONG
elif inverse high >= inverse target:
    INVERSE
else:
    FLAT
```

Because the inverse range is always negative, the inverse target is below the floored current inverse open on every active day.

### 18.3 Branch and accounting behavior

Across the exact input:
- LONG: **1,782** days;
- INVERSE: **2,903** days;
- FLAT: **30** days;
- skipped rows: **2**;
- both breakout conditions true: **48** days.

All 48 simultaneous-trigger rows select LONG because of the `if ... elif` priority.

Entry price is `int((1 + Decimal(F)) * target)`; shares are all-in integer quantity `int(Decimal(budget)/Decimal(entry_price))`; residual cash is retained. End-of-row equity marks the selected product at integer-truncated current close. No final forced liquidation occurs.

The next-row liquidation uses exact current-day low before possible same-day re-entry. Daily OHLC data do not reveal whether that low occurred before or after the breakout trigger, so the legacy path has an explicit intraday bar-path ambiguity.

### 18.4 Exact source-derived reproduction

Literal source-semantic reproduction over all 4,717 rows gives:
- first active row 2004-01-06: INVERSE, 2 shares, equity 255,576;
- first LONG row 2004-01-08: 2 shares, equity 252,255;
- final row 2023-01-25: INVERSE;
- final cash: **219**;
- final inverse shares: **1,727,975,937,060,071,383,046,018,140,714,253**;
- final equity: **1,909,413,410,451,378,878,265,850,045,489,249,784**.

The selected cell has no stored notebook output, so this is a source-derived reproduction, not a match against historical stored output.

### 18.5 CAGR inconsistency

The active input spans about **19.0767 years** on a 365-day basis, but the source prints `(A/250000)**(1/2.01)-1`. The notebook also retains a commented 2021-2023 input path and a comment saying the 2004-2023 period is about 19.125 years. This strongly suggests `2.01` is stale, but author intent is not directly verified.

### 18.6 Gate B conclusion

**Gate B is complete for bidirectional leverage/inverse breakout cell 0.**

Gate C must freeze a deterministic **source-derived** baseline from the exact archived input and literal source semantics. Gate D must later classify the always-negative inverse range, current-day-low liquidation, intraday bar-path ambiguity, simultaneous-trigger LONG priority, and stale CAGR exponent without silently correcting them.

## 19. Renewal current flow — bidirectional breakout compatibility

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
    ├─ 4,717 row states
    ├─ branch/tie/negative-cash counters
    ├─ final cash / long shares / inverse shares / equity
    ├─ legacy CAGR (hard-coded 2.01-year reporting only)
    └─ shared running_peak_mdd
```

The adapter reads the normalized UTF-8 fixture, preserves the first row's missing
open/high/low values, and requires strictly increasing unique dates.

The core owns a local Decimal context with precision 28 and ROUND_HALF_EVEN. It
preserves integer OHLC truncation, negative inverse ranges, current-day-low
liquidation, same-day re-entry, LONG-first tie priority, fee `0.00153`,
precision-induced quantity rounding, negative residual cash, close mark, and
the final open position.

No generic execution/accounting, multi-series alignment, or monetary-precision
abstraction was introduced.

Gate E and Gate F validation are complete. The final current-main run passed `37 passed in 0.43s` and Ruff reported `All checks passed!`. The fourth slice is complete through Gate G.


## 20. Legacy as-is flow — fixed 50:50 quant/USD monthly rebalancing

### 20.1 Gate B evidence boundary

Selected source:

- legacy revision: `7574aea6b09207b9704261338c3da10071d9cc95`;
- notebook: `실험용/달러+퀀트 백테스트_코드만.ipynb`, code cell 0;
- notebook blob: `f827e2fdca8529faef499d22dad306a84e586b92`;
- FX input: `실험용/원달러환율.csv`, blob
  `6c036dc264b5cb1f65f0885c9fffc861a2afed73`;
- quant-account input: `실험용/2500거래내역.csv`, blob
  `8688993278a5ad071c5ee1ab203653202b7ee11a`.

The selected cell has no stored output. This section records the literal source
flow and independently replayed state transitions for Gate B only. It is not a
Gate C frozen baseline and does not classify any suspicious behavior for
migration.

### 20.2 Input contracts and alignment

The FX CSV contains 4,117 rows from 2007-01-01 through 2022-10-10. Dates are
strictly increasing and unique. The selected cell consumes only `날짜`, `오픈`,
and `종가`. The `거래량` column has 3,329 missing values, but it is not consumed
by this path. The file also has an unnamed trailing column that is not consumed.

The quant-account CSV contains 3,897 rows from 2007-01-02 through 2022-10-07.
Dates are strictly increasing and unique, and all eight named columns have zero
missing values. The selected cell uses `날짜` and `총자산` for its state
transition. `남은 현금` is assigned to `TDC` but is never subsequently used.

Every one of the 3,897 quant dates exists in the FX input. The loop is driven by
the quant dates, so the 220 FX-only dates do not create portfolio states.

### 20.3 Initialization

The source sets:

```text
InitialAsset = 50,000,000 KRW
F = 0.00175
SMA = 25,000,000
DMA = 25,000,000
W = 25,000,000
D = 0 USD
```

On 2007-01-02 the portfolio remains the nominal 50:50 allocation and no USD is
purchased.

On 2007-01-03 the first USD purchase is executed at the current FX open including
the fee:

```text
BUYwdo = (1 + F) * open
D = int(DMA / BUYwdo)
W = DMA - BUYwdo * D
DMA = W + D * close
```

The resulting observed state is:

```text
SMA = 25,000,000
D = 26,975 USD
W = 405.8878125... KRW
DMA = 24,983,302.1378125... KRW
Asset = 49,983,302.1378125... KRW
```

### 20.4 Month-transition detection

For each quant date the source derives:

```text
Month = int(str(date)[4:-2])
```

and treats a row as the first row of a new month when either:

```text
previous_month < current_month
or
previous_month + current_month == 13
```

The second condition handles the December-to-January transition. Rebalancing
therefore occurs on the first available **quant-data date** of the new month, not
necessarily the first calendar day.

Across the active span there are 189 month-transition rebalances:

- USD-buy branch: 123;
- USD-sell branch: 66.

### 20.5 Monthly rebalance state transition

Let the pre-rebalance sleeve values be `SMA` and `DMA`. The source targets
half of the combined pre-rebalance value, but applies the current quant-account
return before recording the new quant sleeve.

If `SMA >= DMA`, USD is bought:

```text
Twdo = (1 + F) * open
BD = int((SMA - DMA) / (2 * Twdo))
D = D + BD
W = W + (SMA - DMA) / 2 - BD * Twdo
```

If `SMA < DMA`, USD is sold:

```text
q = ceil((DMA - SMA) / (2 * open))
D = D - q
W = W
    + open * (q - int((DMA - SMA) / (2 * open)))
    - F * open * q
```

The source then updates both sleeves:

```text
SMA = int(
    (quant_asset_today / quant_asset_previous_month_end)
    * (SMA_pre + DMA_pre) / 2
)
DMA = int(W + D * close)
OofSMA = quant_asset_today
SMAofBeginningoftheMonth = SMA
```

The quant sleeve is therefore rescaled from the archived `총자산` series rather
than reconstructed from its underlying positions or `남은 현금`.

### 20.6 Intra-month state transition

On non-rebalance rows:

```text
SMA = int(
    (quant_asset_today / quant_asset_month_start)
    * SMA_month_start
)
DMA = int(W + D * close)
SMAofEndoftheMonth = quant_asset_today
```

USD quantity `D` and residual KRW `W` remain unchanged intra-month.

The sell-side residual formula can make `W` negative. The first observed
negative residual is on 2008-12-01:

```text
W = -1,842.18069999... KRW
```

There are 2,188 portfolio rows with negative `W`; the final residual is
`-224,341.878429... KRW`. Gate B records this behavior without deciding
whether it is a compatibility requirement or a defect.

### 20.7 Asset, MDD, and source CAGR

Each row reports:

```text
Asset = SMA + DMA
```

and maintains a running peak. The source records a new MDD value only when the
current drawdown is no greater than the previously recorded worst drawdown.

The independently replayed full source path ends on 2022-10-07 with:

```text
SMA = 436,851,266 KRW
DMA = 428,638,384 KRW
D = 302,974 USD
W = -224,341.878429... KRW
Asset = 865,489,650 KRW
MDD = -6.35%
```

The `-6.35%` running-peak drawdown is first reached on 2008-10-14 from the
2008-10-08 peak.

The source reports CAGR as:

```text
(Asset / 50,000,000) ** (1 / 15.76) - 1
```

which gives approximately `0.19831727297872437`. The active 2007-01-02 through
2022-10-07 span is 5,757 days, or approximately 15.76180698 years using 365.25
days/year. The hard-coded `15.76` is therefore numerically consistent with the
active span to about 0.66 day, but the source does not document the author's
intent.

### 20.8 Gate B conclusion

**Gate B is complete for the fixed 50:50 quant/USD monthly-rebalancing cell 0.**

Verified observations are sufficient to proceed to Gate C:

- exact archived source/input identities are known;
- both consumed input contracts and date alignment are known;
- initialization, month detection, rebalance, intra-month scaling, FX fee,
  integer-USD holding, residual-KRW behavior, MDD, and source CAGR have been
  traced end to end;
- no stored notebook output exists, so Gate C must create an explicitly
  source-derived reference rather than claim historical output reproduction.

This is the first deeply inspected allocation/rebalancing portfolio case.
It does not by itself justify a project-wide portfolio, execution, FX-accounting,
or rebalancing abstraction.


## 21. Renewal fifth-slice flow — USD/quant 50:50 compatibility

Gate E implements the Gate-D-approved boundary:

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

The core validates input ordering/uniqueness, exact compatibility initialization
dates, positive finite numeric inputs, and complete quant-date-to-FX coverage.
Extra FX dates remain permitted and unused by the quant-driven state loop.

Parsed `date` year/month transitions replace the source string/month-list
mechanism while retaining the frozen first-quant-row-of-new-month semantics.
The implementation intentionally preserves binary64 arithmetic, integer USD,
source `int`/`ceil` operation order, negative residual KRW, and legacy
`15.76`-year CAGR reporting. Dead `TDC` state and notebook print side effects
are absent.

Gate E local evidence:

- focused core/CSV tests: `12 passed in 0.04s`;
- Python syntax compile: passed;
- new-file line-length scan: no lines above 100;
- independent committed-fixture replay: 3,897/3,897 state mismatch 0.

Complete repository pytest/Ruff is not claimed here; Gate F remains pending.


### 21.1 Gate F/G validation closure

User local validation on complete current `main`:

```text
50 passed in 1.07s
All checks passed!
```

This complete suite includes the fifth-slice focused, CSV-adapter, and 3,897-row
regression tests. Gate F is validated and the fifth slice is complete through
Gate G. No additional compatibility or architecture change was introduced by
validation.


## 22. Legacy as-is flow — KODEX semiconductor ETF volatility breakout

### 22.1 Corrected evidence boundary

Gate B corrected the initial target-selection record: the executable evidence
that exactly reproduces the archived full-period output is **code cell 2**, not
cell 1, of `실험용/변동성돌파/변동성 돌파.ipynb`.

Stable evidence:

- legacy revision: `7574aea6b09207b9704261338c3da10071d9cc95`;
- notebook blob: `d900c1016b9b62ab6590aacf6b336b20d77db36c`;
- selected cell: **2** ("test ver");
- input workbook: `KODEX 반도체_20230525.xlsx`, blob
  `2ecd0b60ab282bf0f26f03d39154af32a516ec3d`;
- archived output: `KODEX 반도체_Asset_20060627-20230525_k=0.2.xlsx`,
  blob `e05d0fe7c39ba17cd1e27dcc176ac51db3d9b9e7`;
- representative parameters: `ETF='네'`, `k=0.2`, full input date range.

Cell 1 was observed to start an ETF run but ended in `KeyboardInterrupt`.
Cell 2 has a successful stored ETF execution for a shorter 2022+ range and,
more importantly, its literal full-period semantics reproduce the archived
full-period workbook exactly.

### 22.2 Input contract

The input workbook contains one sheet with 4,181 data rows from 2006-06-27
through 2023-05-25.

Columns:

```text
Unnamed index / Date / Open / High / Low / Close / Volume
```

Verified integrity:

- dates strictly increasing: yes;
- duplicate dates: 0;
- missing values in Date/Open/High/Low/Close/Volume: 0;
- zero Open/High/Low/Close values: 0.

The selected path consumes Date/Open/High/Low/Close. Volume is present but not
used by the strategy state transition.

### 22.3 Configuration and price-step rule

The representative run uses:

```text
initial capital = 250,000 KRW
ETF = '네'
k = 0.2
F = 0.0000420870
FS = 0
```

For ETF mode, `AP(price)` always returns a **5 KRW price step**. The anchor
changes at the legacy price bands, but the tick size remains 5 KRW.

For each row after the first two:

```text
delta = k * (previous_high - previous_low)
goal  = floor current_open + delta to the legacy 5-KRW grid
goaln = goal + 3 ticks = goal + 15 KRW
```

The entry trigger is strict:

```text
current_high > goal
and current_open != 0
and previous_open != 0
```

The executed legacy entry price is:

```text
LGoal = int((1 + Decimal(F)) * goaln)
quantity = int(Decimal(budget) / Decimal(LGoal))
cash = budget - int(Decimal(quantity) * Decimal(LGoal))
equity = cash + quantity * current_close
```

### 22.4 Next-row liquidation

Any carried long position is liquidated at the next eligible row before a new
entry decision.

Normal branch:

```text
budget = cash + int(quantity * current_open * (1 - F - FS))
```

If `current_open == current_high`, source applies a special two-tick penalty:

```text
exit_price_basis = current_open - 2 * AP(current_open)
                 = current_open - 10 KRW
budget = cash + int(quantity * exit_price_basis * (1 - F - FS))
```

The source then sets position quantity to zero and may re-enter on the same row.

For the full representative path:

- entries: **2,559**;
- actual next-row exits of a held position: **2,558**;
- same-row exit then re-entry: **1,579**;
- held-position exits using the `open == high` two-tick penalty: **493**;
- final row retains an open position of **61,095 shares**.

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

First next-row exit occurs on 2006-07-05.

### 22.5 Metrics, comparison series, and persistence

End-of-row strategy equity is appended to `Asset`. Running peak and worst
drawdown use the same legacy running-peak rule used elsewhere in the project.

The source also constructs a buy-and-hold comparison series. For this input,
the close-only calendar-span buy-and-hold CAGR is approximately
`0.07987347937894729`.

The strategy source reports period length as elapsed days divided by 365:

```text
Period = 16.92054794520548
```

and reports:

```text
final Asset = 1,808,437,599 KRW
CAGR = 0.6907810985258158
MDD = -19.53%
```

The final strategy state implied by the source replay is 61,095 ETF shares plus
25,599 KRW cash at the 29,600 KRW final close.

Persistence:

- `AssetDF` contains Date / Asset plus scalar CAGR and MDD broadcast to every row;
- the archived full-period output contains exactly those 4,181 rows;
- `BnHAssetDF` is constructed for comparison, and both series are plotted;
- the shown cell saves `AssetDF` to Excel, but does not persist `BnHAssetDF`.

### 22.6 Archived-output replay

Literal cell-2 ETF semantics were replayed against the exact archived input.

Result:

```text
input rows              4,181
archived output rows    4,181
Asset mismatches            0
final Asset       1,808,437,599
CAGR              0.6907810985258158
MDD              -19.53%
```

This establishes a strong executable relationship between the inspected cell,
input, and archived output. Historical provenance beyond the stored artifacts
is not independently asserted.

### 22.7 Gate B conclusion

**Gate B is complete for the KODEX semiconductor ETF full-period `k=0.2`
path using notebook cell 2.**

Gate C should freeze normalized OHLC input and row-level source state, with the
archived 4,181-row output as an additional historical reference. No migration
classification or shared volatility-breakout abstraction decision is made yet.


### 22.8 Gate C frozen baseline

Gate C freezes the sixth-target evidence under:

```text
tests/fixtures/etf_volatility_breakout/
├── input.csv
├── expected_states.csv
└── metadata.json
```

`input.csv` contains the exact consumed normalized fields
`Date/Open/High/Low/Close` for all 4,181 rows.

`expected_states.csv` freezes, per row:

- event;
- rounded trigger goal;
- entry price basis;
- exit price basis;
- trade quantity;
- cash;
- holdings;
- Asset;
- running peak;
- worst MDD to that row.

Stable fixture identities:

```text
input.csv
Git blob: d4a6a56c19a94a22a38f7832feccb3b0c3864ef2
SHA-256: 414f70752fa8e3d52ff440998ee12ccb0f61c7552961cfdd92fcdcbdf92da16c

expected_states.csv
Git blob: 9fd5d36b56eb4771174a990077bd5e8149bb44f6
SHA-256: 1d6e500c7e792fafe5c44c8d7e9ef2cbd776cd00daaeb915caf7abf88ccef664
```

The committed fixtures were reread from current `main`; checksums, 4,181-row
counts, event counts, and final state all matched the captured metadata.

This baseline is evidence capture only. Gate D has not yet decided which
semantics to preserve, redesign, share, or defer.


### 22.9 Gate D migration decision

Gate D classifies the sixth target as a **separate ETF compatibility slice**.

Approved reuse is intentionally narrow:

- shared `calendar_cagr`;
- shared `running_peak_mdd`.

ETF execution/accounting remains slice-specific. The existing BTC volatility-
breakout state machine is not generalized or reused for ETF execution because
the frozen ETF path materially differs in price grid, whole-share sizing,
fee/precision arithmetic, next-open liquidation, `open == high` penalty, and
zero-open guards.

The unusual `open == high` two-tick liquidation penalty is preserved for
compatibility only. No intended corrected rule is proven, so corrected execution
is deferred rather than silently substituted.

Gate E acceptance is the exact 4,181-row Gate C state path plus frozen summary
counts/results. No row-level integer tolerance weakening is approved.


### 22.10 Gate E implementation flow

Gate E implements the Gate-D-approved separate ETF compatibility boundary:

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

The core preserves ETF-specific target-grid rounding, whole-share sizing,
source Decimal/float/int operation order, next-open liquidation, same-row
re-entry, `open == high` two-tick penalty, close marking, and final open
position behavior.

The adapter keeps normalized I/O separate from strategy calculation and rejects
duplicate/non-monotonic dates while still allowing zero Open values required by
the source-compatible guard path.

Gate E includes focused core tests, CSV adapter tests, and a full 4,181-row
regression test against `expected_states.csv`.

Available-sandbox checks:

- focused core/CSV tests: `10 passed in 0.10s`;
- Python syntax compilation: PASS;
- new-file line length <= 100: PASS;
- committed source/test blob SHAs exactly match the locally validated files.

Complete repository pytest/Ruff is not yet claimed; Gate F remains pending.


### 22.11 Gate F/G validation closure

User local validation on complete current `main`:

```text
.............................................................                                                    [100%]
61 passed in 1.07s
All checks passed!
```

This suite includes the committed 4,181-row ETF full regression. Gate F is
validated and the sixth slice is complete through Gate G. No tolerance
relaxation, fixture modification, or financial-semantic change was required.

## 23. Legacy as-is flow — TradingView strategy-4 accounting/analytics workbook

### 23.1 Evidence boundary

Selected seventh target:

- legacy revision: `7574aea6b09207b9704261338c3da10071d9cc95`;
- workbook: `코인전략/트레이딩뷰 모의투자전략 4_170101-.cell`;
- workbook Git blob: `be5bf1eb8adee98c7631a3699bf185817196ec94`;
- CSV export: `코인전략/트레이딩뷰 모의투자전략 4_170101-.csv`;
- CSV Git blob: `e15650689d0226167b08debc5b2fd92cdc282ee4`.

The workbook is an OLE/BIFF spreadsheet. Its primary sheet has 2,342 date rows from
2017-01-01 through 2023-05-31. State/analytics values are populated through
2023-02-15 (2,237 rows); the final 105 rows contain dates only.

The workbook is not the upstream signal generator. Columns A-E are stored values:
Date, position event, cash, BTC units, and BTC price. Columns F-J are downstream
analytics, with formulas for Asset, one legacy CAGR cell, running peak, current
drawdown, and running MDD.

### 23.2 State and analytics flow

```text
upstream market/signal/execution logic
    ↓ unknown / outside current baseline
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

Observed event/state behavior over the 2,237 active rows:

- LONG events: 172;
- CLOSE events: 171;
- no-event rows: 1,894;
- action events alternate LONG/CLOSE and the final row remains long;
- no-event rows preserve cash and BTC state;
- positive BTC holdings are multiples of 0.05 BTC.

The exact upstream signal condition, execution-price source, and sizing rule remain
unknown. Most transitions are consistent with 0.05% buy/sell fees and 0.05-BTC
quantity increments, but exceptions prevent treating those inferred rules as a
verified executable contract.

### 23.3 Workbook/CSV relation

All 2,342 dates were cross-checked between the workbook cached values and CSV
export:

- date mismatch: 0;
- action-location mismatch: 0;
- numeric C-J mismatch beyond serialization-level floating representation: 0.

The CSV text encoding corrupts the Korean action labels. Workbook `롱` maps to the
CSV token `氛`, and workbook `청산` maps to `没魂`. Gate C therefore normalizes
events to `LONG`, `CLOSE`, and `NONE`.

### 23.4 Gate C frozen baseline

Frozen fixtures:

```text
tests/fixtures/tradingview_strategy4_accounting_analytics/
├── state_input.csv
├── expected_analytics.csv
└── metadata.json
```

The fixture boundary intentionally begins at precomputed account state rather than
pretending that the upstream signal/execution logic has been recovered.

`state_input.csv` contains 2,237 rows:

```text
Date, Event, Cash, BTC, BTCPrice
```

`expected_analytics.csv` contains 2,237 rows:

```text
Date, Asset, RunningPeak, DrawdownPercent, RunningMDDPercent
```

Stable SHA-256 values:

- `state_input.csv`: `a8ff17bda77a0a404c0095762c2be8cd7e27ecc3021d216ae2144b7e40001bd6`;
- `expected_analytics.csv`: `ba589e950a4eb316c2ea9a6f57a11a2386403048fb0ea8f8ffb4c2071742236c`.

Maximum formula-replay residuals against the stored legacy values are:

- Asset: `7.28e-12`;
- RunningPeak: `0`;
- DrawdownPercent: `4.98e-10`;
- RunningMDDPercent: `4.72e-10`.

The legacy CAGR value `0.8417149507` is frozen as reporting evidence only. Its
formula uses the 2023-02-13 Asset rather than the final active 2023-02-15 Asset and
hard-codes `6.01` years; Gate C does not approve that convention.

**Gate C is captured and verified. Gate D migration classification is pending.**

### 23.5 Gate D boundary

Approved seventh-slice runtime flow:

```text
normalized stored account state
Date / Event / Cash / BTC / BTCPrice
    ↓
row Asset / RunningPeak / DrawdownPercent / RunningMDDPercent
    ↓
corrected shared calendar_cagr summary
```

Intentional differences from the legacy workbook:

- corrupted CSV action labels are not accepted at runtime;
- the 105 trailing date-only rows are excluded from runtime input;
- the legacy stale CAGR formula/value is not returned as canonical renewal CAGR;
- upstream signal/execution logic is not reconstructed.

The row analytics path remains compatible with the Gate C baseline. The summary
CAGR is an intentional Gate-D-approved correction.

### 23.6 Gate E implementation flow

Implemented runtime path:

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

The adapter rejects:

- missing required fields;
- corrupted legacy action tokens;
- non-finite numeric values;
- negative BTC;
- non-positive BTCPrice;
- duplicate or non-monotonic dates.

The core also validates the typed sequence boundary before calculation and rejects
rows producing non-positive/non-finite Asset.

No source spreadsheet reader, pandas dependency, TradingView network call, signal
generator, execution engine, or inferred fee/sizing rule is part of this runtime
path.

 
## 24. Eighth target Gate B — Upbit trade-return risk-management experiment

### 24.1 Selected source boundary

The eighth migration target is a narrow deterministic path inside:

- legacy source: `코인전략/트레이딩뷰 업비트 비트코인 전략.ipynb`;
- legacy revision: `7574aea6b09207b9704261338c3da10071d9cc95`;
- source blob: `f4512a46d810cf476b3e4f6f84a95cbecbb17926`;
- selected cells: 6, 7, 9, 13, 14, and 15.

This path was selected after comparing remaining Gate A candidates. Representative
domestic-equity notebooks are dominated by live KRX/Selenium/web scraping, while
the inspected Pine Script depends on TradingView lower-timeframe execution and
has no verified archived-output provenance. The selected notebook path instead
contains a fixed 65-element return sequence and a pure state transition with
stored deterministic output.

The target is **not** the whole notebook. Random simulations, plotting, stale
interactive state, and unrelated exploratory cells remain outside the initial
migration boundary.

### 24.2 Input and normalization

Cell 6 defines 65 ordered percentage returns:

```text
a = [r_1, r_2, ..., r_65]
```

and converts them to gross return multipliers:

```text
g_t = 1 + r_t / 100
```

The selected path has no date, symbol, OHLCV, order, fee, or market-calendar
input. Sequence order is therefore the only explicit time-like ordering.

The notebook does not document the provenance of the 65 percentage returns.
They are verified as embedded source data for this experiment, but they MUST NOT
be described as a verified historical trade record without additional evidence.

### 24.3 `Kriskmanagement` state transition

Cell 9 defines three state series:

- `C`: cash-like state;
- `I`: invested/risk-bearing state;
- `B = C + I`: total account state.

Initial state:

```text
C_0 = 0.5
I_0 = 0.5
B_0 = 1.0
```

For gross return `g_t >= 1`:

```text
I_{t+1} = I_t * (g_t + 1) / 2
C_{t+1} = C_t + I_t * (g_t - 1) / 2
```

For gross return `g_t < 1`:

```text
C_{t+1} = C_t / 2
I_{t+1} = C_{t+1} + g_t * I_t
```

Both branches satisfy the same pre-reallocation total-account identity:

```text
B_{t+1} = C_t + g_t * I_t
```

Because `g_t = 1 + r_t / 100`, the branch condition is equivalent to
non-negative versus negative percentage return. The name
`Kriskmanagement` is preserved as legacy evidence; the notebook does not provide
enough evidence to assign a stronger economic interpretation to the policy.

No transaction fee, slippage, financing, borrowing, leverage limit, price
rounding, or execution-price convention appears in this selected state
transition.

### 24.4 Downstream managed-return path and reproducibility evidence

Cell 13 calls:

```text
rK0 = Kriskmanagement(a2)[0]
```

and derives one managed gross return per input observation from adjacent total
account states:

```text
rK_t = B_t / B_{t-1}
```

Observed dimensions:

- input percentage returns: 65;
- normalized gross returns: 65;
- `B`, `C`, and `I` state paths: 66 values each, including the initial state;
- managed gross-return path `rK`: 65 values.

Independent replay of cell 6 input through cell 9 matched all 66 values printed
by stored cell 14 with maximum absolute difference `0`. The final total account
state is:

```text
B_65 = 28.150701063417365
```

Cell 15 computes the population standard deviation of the 65 managed gross
returns using the notebook's `var` helper and stores:

```text
0.14927252104811034
```

The independent replay reproduces that value exactly at the stored float
representation.

### 24.5 Notebook-state hazard

The notebook contains materially inconsistent interactive state and MUST NOT be
treated as a top-to-bottom executable baseline without an explicit dependency
boundary.

In particular:

- cell 5 defines a different 64-element `a` sequence that omits the initial
  `-1.51%` observation and independently creates variables named `C`, `I`, `B`,
  and `r`;
- cell 6 later restores the 65-element sequence and creates `a2`;
- cell 9 defines the selected conditional `Kriskmanagement` function;
- cell 13 derives the selected managed path from `Kriskmanagement(a2)`;
- cell 14 prints that selected managed total path;
- cell 24 evaluates `MDD(B)`, but `B` refers to the earlier cell-5 object rather
  than the cell-13 `rK0` path.

Stored execution counts confirm non-linear notebook execution. Therefore the
cell-24 MDD output, the cell-5 account path, and other stale-variable outputs are
not part of the eighth target's compatibility boundary.

### 24.6 Gate B conclusion and Gate C boundary

Gate B is complete for the selected `Kriskmanagement` transformation boundary.

The next Gate C baseline should freeze:

1. the exact 65 percentage returns from cell 6;
2. normalized gross returns or a deterministic normalization rule;
3. all 66 `C`, `I`, and `B` states from cell 9;
4. the 65 adjacent managed gross returns;
5. source revision/blob identity and notebook cell identity.

Gate C should validate the transformation only. Return provenance and any claim
that the sequence represents a particular historical TradingView/Upbit strategy
remain unresolved and outside the compatibility claim.


### 24.7 Gate C frozen baseline

Gate C freezes the selected transformation as three fixture files:

```text
tests/fixtures/upbit_risk_management/input_returns.csv
tests/fixtures/upbit_risk_management/expected_states.csv
tests/fixtures/upbit_risk_management/metadata.json
```

Fixture identities:

- `input_returns.csv`: 65 rows, SHA-256
  `ac74414ec1089a0c9439f54aba2c97cbf5d86068e74fc100d0f5c6bcba1b54c9`;
- `expected_states.csv`: 66 rows including the initial state, SHA-256
  `54b3f9716415dd7c694a80b6a64605993fd4870306a1019cce1ea93e5d53e6f6`.

The exact Gate C dependency chain is:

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

This corrects the earlier abbreviated Gate B chain, which omitted cell 7 even
though cell 15 calls `var`.

Independent source replay matched:

- all 66 stored cell-14 `TotalAccount` values exactly;
- all 65 stored cell-13 managed gross returns exactly;
- final state:
  `Cash=5.772139005015864`,
  `Invested=22.378562058401503`,
  `TotalAccount=28.150701063417365`;
- 38 non-negative-return branches and 27 negative-return branches.

Stored cell-15 population standard deviation is
`0.14927252104811034`. A binary64 replay reproduced that value exactly.
A separate Python 3.13.5 / NumPy 2.3.5 check produced
`0.14927252104811037`, an absolute difference of
`2.7755575615628914e-17`; this is recorded as an environment/math-library
last-bit effect rather than a state-path divergence.

Historical Python/NumPy versions and the provenance of the 65 embedded returns
remain unknown. No claim is made that the sequence is a verified historical
Upbit/TradingView trade record.

**Gate C baseline capture is complete and verified. Gate D migration
classification is next.**

### 24.8 Gate E implementation flow

Gate E implements the Gate-D-approved fixed-return transformation as a named,
target-specific compatibility module:

```text
tests/fixtures/upbit_risk_management/input_returns.csv
    ↓ load_upbit_risk_management_csv
list[UpbitRiskManagementInput]
    ↓
run_upbit_risk_management
    ↓
UpbitRiskManagementResult
    ├─ 66 structured state rows
    ├─ 65 managed gross returns
    ├─ 38 / 27 branch counts
    └─ population standard deviation summary
```

Production files:

- `src/stockexercise/upbit_risk_management.py`;
- `src/stockexercise/upbit_risk_management_csv.py`.

The CSV boundary requires `Index,ReturnPercent`, preserves the exact fixture
order, requires contiguous indices beginning at 1, and rejects non-finite
returns. It does not add date, symbol, market, execution, or provenance fields.

The core preserves the Gate-D-approved initial state and branch equations,
returns structured rows rather than notebook display output, and keeps the
population-standard-deviation calculation local to the named compatibility
slice. No generic portfolio, risk-management, statistics, execution, or
TradingView abstraction is introduced.

Independent replay against the committed Gate C fixtures produced:

```text
input rows                 65
state rows                 66
state mismatches            0
managed-return mismatches   0
non-negative branches      38
negative branches          27
final TotalAccount          28.150701063417365
```

The committed Gate E tests cover branch equations, the `GrossReturn == 1`
boundary, input validation, CSV ordering, and the full fixture regression.
Complete repository pytest and Ruff remain Gate F work.

### 24.9 Gate F/G validation closure

User-local validation on the complete Gate E checkout:

```text
79 passed in 1.14s
All checks passed!
```

The full repository suite includes the eighth-slice focused, CSV-adapter, and
fixture-regression tests. Gate F is validated and the eighth slice is complete
through Gate G. No tolerance relaxation, fixture modification, state-transition
semantic change, or new shared abstraction was required.

## 25. Ninth target Gate B — domestic-equity fundamental factor calculation

### 25.1 Source boundary and provenance

The ninth migration target is the domestic-equity fundamental/factor calculation slice. The migration boundary intentionally excludes the full Selenium acquisition workflow and first traces the deterministic calculations applied to collected financial and market values.

Primary inspected legacy evidence:

```text
legacy revision: 7574aea6b09207b9704261338c3da10071d9cc95
실험용/Values.py
  blob d698d0352b13e13715ad230f1ea41cfcee2f283a
실험용/stock program_ver_naver007KOSPI.ipynb
  blob 3e7daaac24717725e0fa6f87ce2e6bbd9be5dc1b
```

The notebook family downloads the KOSPI universe from KRX KIND, reads annual/quarterly income-statement, balance-sheet, and cash-flow numeric cells from WiseReport by positional index, reads current price/share-count information from Naver Finance, derives market capitalization, and persists raw financial columns plus factor outputs to Excel.

Eleven of the twelve helper functions shared by `Values.py` and the selected notebook are materially identical. The exception is `EPSGrowthYOY()`: the notebook returns `A`, while the current `Values.py` helper has no return statement and therefore returns `None` when called. This discrepancy is recorded but not corrected before Gate D.

### 25.2 Observed calculation mapping

Observed formulas include:

- sales QoQ: `100 * (N1[4] - N1[3]) / N1[3]`;
- sales YoY: quarterly `N1[4]` versus `N1[0]`, with annual `N01[4]` versus `N01[3]` fallback;
- trailing net income: `N1[169] + N1[170] + N1[171] + N1[172]`;
- net-income QoQ/YoY using `N1[172]` versus `N1[171]` / `N1[168]`;
- trailing operating cash flow: `N3[1] + N3[2] + N3[3] + N3[4]`;
- PER: market capitalization divided by trailing four-quarter net income, with annual fallback;
- legacy PBR label: market capitalization divided by `N2[4]`;
- PCR: market capitalization divided by trailing four-quarter operating cash flow, with annual fallback;
- PSR: market capitalization divided by trailing four-quarter sales, with annual fallback;
- legacy ROE label: `100 * trailing four-quarter net income / N2[4]`;
- GP/A: trailing four-quarter gross profit divided by `N2[4]`.

The notebook explicitly emits `N2[0:4]` as total-assets observations, so the legacy PBR and ROE labels use total assets as their denominator in the observed source formula. This conflicts with conventional label semantics; Gate B records the behavior without correcting it, and Gate D must decide the migration treatment.

Share-count display/EPS calculations use `N2[160:164]`, while the two share-count-change helper calls use `N2[154:156]`. The semantic meaning of those two labeled outputs therefore remains unresolved.

### 25.3 Historical workbook provenance comparison

Three historical workbooks were inspected at the binary XLSX-structure level.

**`kospi20220823.xlsx`**

- blob: `a76d6e011aabecfa5adab229214ed2df0d7a789d`;
- sheets: `저장`, `재무정보_없음`, `보류`;
- saved-data sheet dimension: `A1:BE769`;
- its schema matches the selected `stock program_ver_naver*` family, including company/code/industry, price, two share-count changes, market capitalization, PER/PBR/PCR/PSR/ROE/GP/A, EPS/sales/net-income growth, and quarterly cash-flow/sales/gross-profit/operating-profit/net-income/asset/liability fields;
- its filename also matches the family persistence rule `'kospi' + YYYYMMDD + '.xlsx'`.

The exact generating notebook version cannot be established. `stock program_ver_naver004/005/006/007KOSPI.ipynb` share the date-based filename convention and materially similar output schemas, and the sanitized legacy repository preserves them as a single snapshot rather than original history. Provenance is therefore **verified at the naver KOSPI source-family level** and unresolved at the exact-version level.

The workbook contains populated `EPS성장률(YOY)` values, which rules out the current standalone `Values.py::EPSGrowthYOY` no-return behavior as the direct producing path.

**`kospi211005.xlsx`**

- blob: `44a8549f0e696f23e9cba9f4ba22bfe8a8c616ee`;
- same three-sheet persistence pattern;
- saved-data sheet dimension: `A1:CE712`;
- it lacks industry and EPS/sales/net-income growth fields and instead contains the broader quarterly EBITDA, working-capital-change, debt, and cash schema associated with the root `stock program_ver003/004/006KOSPI.ipynb` family.

**`kospi_finance7.xlsx`**

- blob: `3ecbe85c3fe85e3d9f288cd448bc969aec97e989`;
- saved-data sheet dimension: `A1:BR1424`;
- financial fields use a `-5yr ... -1yr` annual convention and do not match the selected naver quarterly-factor boundary.

The latter two workbooks are therefore excluded as Gate C baseline candidates for this target.

### 25.4 Gate C candidate validation

For `kospi20220823.xlsx`, every primary-path formula that can be reconstructed solely from exported raw columns was independently replayed across the saved-data sheet. A scale-aware tolerance of `1e-9` was used for this exploratory comparison.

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

Representative rows where all twelve reconstructable calculations matched include row 6 LG Energy Solution (`373220`), row 13 Hyundai Heavy Industries (`329180`), row 15 Iljin Hysolus (`271940`), row 18 Lotte Rental (`089860`), and row 20 Krafton (`259960`).

EPS growth and the two share-count-change outputs cannot be deterministically replayed from this workbook alone because the required historical share-count positional inputs are not fully exported. Annual fallback paths likewise require annual raw inputs not fully persisted in the output workbook. They are excluded from the initial frozen fixture absent additional provenance.

### 25.5 Gate C baseline candidate decision

The Gate C baseline candidate for the ninth target is **`kospi20220823.xlsx`**.

The initial deterministic fixture boundary will not treat the entire workbook as an undifferentiated compatibility oracle. It will freeze only the factor subset independently reproducible from exported raw fields:

- sales QoQ/YoY;
- net-income QoQ/YoY;
- trailing operating cash flow;
- trailing net income;
- legacy-labeled PER/PBR/PCR/PSR/ROE/GP/A.

EPS growth, share-count changes, annual fallback semantics, live KRX/WiseReport/Naver acquisition, and point-in-time filing availability remain explicitly deferred.

**Gate B as-is tracing and Gate C candidate selection are complete. The next action is to extract a small deterministic fixture from `kospi20220823.xlsx` and freeze the exact input/output contract and source identifiers.**

### 25.6 Gate C frozen baseline

Gate C freezes five representative rows from `kospi20220823.xlsx` as a deterministic fixture.

Committed fixture:

```text
tests/fixtures/domestic_fundamental_factors/input_fundamentals.csv
tests/fixtures/domestic_fundamental_factors/expected_factors.csv
tests/fixtures/domestic_fundamental_factors/metadata.json
```

Selected workbook rows are LG Energy Solution (`373220`, row 6), Hyundai Heavy Industries
(`329180`, row 13), Iljin Hysolus (`271940`, row 15), Lotte Rental (`089860`, row 18), and
Krafton (`259960`, row 20).

The input fixture preserves only market capitalization and quarterly raw financial values needed by
the selected calculations. The expected fixture freezes twelve legacy outputs: legacy
PER/PBR/PCR/PSR, legacy ROE percent, GP/A ratio, sales QoQ/YoY, net-income QoQ/YoY, trailing
operating cash flow, and trailing net income.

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

Across the five-row replay, the maximum absolute difference between the frozen historical values and
source-formula recomputation is `2.2737367544323206e-13`; the maximum scale-adjusted relative
difference is `4.4368519110436454e-16`. Gate C metadata therefore freezes binary64 replay
acceptance at `rel_tol=1e-12`, `abs_tol=1e-12`.

This tolerance exists only for decimal-workbook serialization and binary64 operation-order effects;
it is not permission for business-semantic drift.

The baseline continues to exclude EPS growth, labeled share-count changes, annual fallback branches,
live KRX/WiseReport/Naver acquisition, filing availability/restatement timing, and any correction of
the legacy PBR/ROE label-formula mismatch.

**Gate C for the ninth target is complete.** Gate D is next and must classify the preserved legacy
PBR/ROE behavior and the observed source-family discrepancies before implementation.

### 25.7 Gate D migration decision

Gate D classifies the frozen twelve-output primary path separately by numerical semantics, public naming,
input boundary, and unresolved legacy behavior.

#### KEEP SEMANTICS / REIMPLEMENT

The following numerical semantics are independently reproduced by the Gate C historical workbook and
will be reimplemented without changing their formulas:

- sales QoQ / YoY;
- net-income QoQ / YoY;
- trailing operating cash flow;
- trailing net income;
- PER;
- PCR;
- PSR;
- GP/A;
- the numerical formula stored under legacy `PBR`: `MarketCap / TotalAssets`;
- the numerical formula stored under legacy `ROE`: `100 * TrailingNetIncome / TotalAssets`.

For the last two items, only the numerical behavior is preserved. The renewal public API will not call
those values conventional PBR or ROE.

#### REDESIGN

The legacy positional/global-state boundary is replaced with an explicit target-specific input contract.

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

The misleading legacy labels are separated as follows:

- legacy `PBR` numerical behavior -> **`LegacyMarketCapToAssetsRatio`**;
- legacy `ROE` numerical behavior -> **`LegacyTrailingNetIncomeToAssetsPercent`**.

The Gate C fixture retains the historical oracle column names `LegacyPBR` and `LegacyROEPercent`.
Gate E regression maps those columns to the explicit renewal compatibility fields; the frozen fixture
is not rewritten.

The supported Gate E domain is limited to the **finite numeric primary-path inputs with non-zero required
denominators** demonstrated by Gate C. The renewal production API will not propagate the legacy mixed
string sentinel `"NA"`. Missing inputs or undefined denominators are outside the proven compatibility
domain and will be explicitly rejected rather than silently assigned invented semantics.

#### DEFER

The following items lack sufficient evidence or require a separate migration target:

- conventional PBR, because the required book/equity denominator and timing semantics are not frozen;
- conventional ROE, because the required equity denominator and denominator convention are not frozen;
- EPS QoQ / YoY growth;
- the two labeled share-count-change outputs;
- annual fallback paths;
- an isolated fix for the missing return in `Values.py::EPSGrowthYOY`;
- live KRX KIND / WiseReport / Naver acquisition;
- filing publication date, availability lag, and revision/restatement policy;
- recovery of the exact generating naver notebook version;
- a generic or project-wide factor/fundamental-data abstraction.

The missing `return A` in standalone `Values.py::EPSGrowthYOY` is a verified code discrepancy, but
the exact raw-input path is not covered by this Gate C baseline. It is therefore **DEFER**, not an
immediate KEEP WITH FIX; a future EPS slice must establish its own baseline first.

#### DROP

No component is classified as project-wide DROP in this Gate D. Machine-specific Selenium orchestration
and notebook scheduling are outside the current calculation slice, but there is insufficient evidence to
declare them obsolete before a separate acquisition migration.

### 25.8 Gate E acceptance direction

Gate E will implement a ninth-target-specific pure calculation slice rather than a new shared framework.

Expected shape:

```text
DomesticFundamentalFactorInput
    ↓
calculate_domestic_fundamental_factors
    ↓
DomesticFundamentalFactorResult
```

Acceptance evidence must show:

1. all twelve frozen outputs are reproduced for the committed five-row Gate C fixture;
2. Gate C comparison policy remains `rel_tol=1e-12`, `abs_tol=1e-12`;
3. the compatibility outputs use explicit names
   `LegacyMarketCapToAssetsRatio` and
   `LegacyTrailingNetIncomeToAssetsPercent`, not conventional PBR/ROE public names;
4. positional HTML indices, Selenium, Naver/WiseReport requests, global state, and machine-specific paths
   do not enter the core calculation module;
5. non-finite inputs and required zero denominators are rejected by explicit validation, without claiming
   historical compatibility for that unproven domain;
6. focused formula-level tests accompany fixture regression;
7. no project-wide/shared factor abstraction is introduced;
8. Gate F runs the complete repository pytest suite and Ruff after implementation.

Allowed intentional differences are explicit named inputs/results, removal of hidden/global state,
explicit validation, and corrected **naming** of the two misleading legacy labels. Frozen numerical
semantics themselves are not changed.

**Gate D is complete. The next active gate is Gate E — Small implementation slice.**

### 25.9 Gate E implementation status

The Gate-D-approved target-specific pure calculation slice has been implemented.

Production module:

- `src/stockexercise/domestic_fundamental_factors.py`.

Main API:

```text
DomesticFundamentalFactorInput
    ↓ calculate_domestic_fundamental_factors
DomesticFundamentalFactorResult
```

Implementation characteristics:

- input fields explicitly name market capitalization, five-quarter sales/net-income data, four-quarter
  operating-cash-flow/gross-profit data, and current total assets with unit-bearing names;
- the core contains no positional `fin_elementN*` arrays, global `stock_tvalue`, Selenium/network
  access, or machine-specific paths;
- frozen numerical semantics cover sales/net-income growth, trailing operating cash flow/net income,
  PER/PCR/PSR/GP-A, and the two historical asset-based ratios;
- historical `PBR` behavior is exposed as `legacy_market_cap_to_assets_ratio`;
- historical `ROE` behavior is exposed as `legacy_trailing_net_income_to_assets_percent`;
- no conventional `pbr` or `roe` result fields are introduced;
- inputs must be finite numeric values and required zero denominators are rejected with explicit
  `ValueError`;
- the legacy mixed `"NA"` sentinel is not introduced into production results;
- where legacy helpers used different floating-point addition order, the implementation preserves the
  relevant order required for fixture compatibility.

Added tests:

- `tests/test_domestic_fundamental_factors.py`;
- `tests/test_domestic_fundamental_factors_regression.py`.

Focused tests cover formulas, explicit legacy naming, non-finite/non-numeric rejection, and required
zero-denominator rejection. Regression tests cover all twelve outputs for the five Gate C fixture rows
with unchanged `rel=1e-12`, `abs=1e-12`.

An isolated targeted validation using the branch-identical production/test contents and frozen fixture
reported:

```text
11 passed in 0.06s
```

Python compilation also passed. Ruff is not installed in the current execution environment, so focused
Ruff could not be run here. The complete repository pytest suite and Ruff remain Gate F work on a full
checkout.

Gate E status is therefore **implemented**. The next active gate is Gate F — Validation and regression.

### 25.10 Gate F/G validation closure

The user ran complete validation on a local checkout of the branch:

```text
python -m pytest -q
90 passed in 0.98s

python -m ruff check .
All checks passed!
```

The complete repository suite increased from the prior 79-test baseline to 90 tests, including the
eleven targeted/regression tests added by this slice, and all tests passed.

Gate F acceptance:

- complete repository pytest: PASS;
- Ruff: PASS;
- the Gate C five-row / twelve-output regression is included in the passing suite;
- frozen fixture and tolerance remain unchanged;
- no conventional PBR/ROE or other deferred semantics were added;
- no network/Selenium/global-state dependency entered the calculation core.

Gate G reconciliation confirms that implementation matches the Gate D classification, canonical EN/KO
data-flow and migration-map documentation are synchronized, and the deferred boundary remains intact.

The **ninth domestic-equity fundamental factor calculation migration slice is therefore complete through
Gate G**.

Final migration classification remains:

- **KEEP SEMANTICS / REIMPLEMENT** — sales/net-income growth, trailing operating cash flow/net income,
  PER/PCR/PSR/GP-A, and the two historical asset-based numerical formulas;
- **REDESIGN** — explicit named/unit-bearing inputs, explicit compatibility names for the historical
  PBR/ROE behaviors, and explicit validation instead of mixed `"NA"` output;
- **DEFER** — conventional PBR/ROE, EPS growth, share-count changes, annual fallback, isolated
  `EPSGrowthYOY` missing-return fix, live acquisition, point-in-time filing semantics, exact notebook
  provenance, and generic/shared factor abstraction;
- **DROP** — none at project-wide scope.

Ninth target status: **complete through Gate G and integrated into `main` via PR #4**.

## 26. Tenth target Gate B — KOSPI/KOSDAQ Small composite market-timing signal

### 26.1 Selected boundary and source identity

The tenth migration target is the deterministic signal slice that combines KOSPI Small and KOSDAQ Small closes, calculates 3/5/10-observation moving averages, and emits the legacy BUY/SELL market-timing labels.

Primary legacy evidence:

```text
legacy revision
7574aea6b09207b9704261338c3da10071d9cc95

실험용/마켓타이머ver2.ipynb
blob 44880f0b168f117833f91811144231cdba8230ba

실험용/마켓타이머.ipynb
blob 1c866c4470c2bf20b9363252f2677fa350dd57a3
```

Both notebooks record a Python 3.7.11 kernel in notebook metadata. The notebooks and candidate CSVs first appear in Git only in the sanitized snapshot commit, so their original creation/generation history is not recoverable from repository history.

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

Selenium/browser acquisition, provider-specific HTML parsing, current-clock output, downstream stock selection, portfolio accounting, and trade execution remain outside this Gate B calculation boundary.

### 26.2 Source-version comparison

**`마켓타이머.ipynb`**

- provider: SamsungPOP domestic-index page;
- selects KOSPI Small and KOSDAQ Small through Selenium;
- parses `#grid_data div`;
- ten closes occupy positional offsets `0, 3, ..., 27`;
- `PS[0]` and `DS[0]` are treated as current.

Stored execution output includes:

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

The output verifies execution against live page state and current-first treatment. It does not establish CSV provenance because the archived pair ends before this execution date.

**`마켓타이머ver2.ipynb`**

- provider: Investing.com KOSPI Small / KOSDAQ Small historical-data pages;
- parses `tr.datatable_row__qHMpQ`;
- ten closes occupy offsets `2 ... 11`;
- numeric parsing uses brittle substring slicing after removing commas;
- `PS[2]` and `DS[2]` are treated as current.

Stored execution output records ten values for each index and then:

```text
2023-02-08 19:14:07.281603
BUY and DON'T SELL
```

The provider and parsing mechanism differ, but downstream calculations and signal conditions are equivalent.

### 26.3 Exact calculation mapping

For ten current-first observations:

```text
P[i] = KOSPI Small close at offset i
D[i] = KOSDAQ Small close at offset i
C[i] = P[i] + D[i]
i = 0 ... 9
```

The source calculates:

```text
Current = C[0]

MA3  = (C[0] + C[1] + C[2]) / 3
MA5  = (C[0] + ... + C[4]) / 5
MA10 = (C[0] + ... + C[9]) / 10
```

The current observation is included in every moving average.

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

For finite ordinary numeric values the two labels are complementary. The legacy code has no explicit NaN/non-finite validation, so complementarity is not guaranteed outside that domain. Gate B records this source behavior without making a migration decision.

### 26.4 Side effects and hidden assumptions

Observed side effects and assumptions:

- opens a live browser and uses fixed wall-clock sleeps;
- relies on provider-specific DOM order and positional parsing;
- uses machine-specific/local ChromeDriver assumptions;
- prints wall-clock `datetime.now()`;
- does not persist the signal;
- assumes corresponding current-first observations from both indices;
- does not verify dates before adding corresponding positions;
- does not validate missing values, duplicate dates, stale pages, or non-finite values;
- does not define execution timing after signal production.

The deterministic signal calculation can therefore be traced independently from acquisition without treating browser/provider behavior as desired renewal semantics.

### 26.5 Archived historical input candidates

The legacy snapshot contains two historical CSVs with matching index labels and Investing.com-style OHLCV schemas:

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

Every KOSDAQ observation in the archived range therefore has a same-date KOSPI observation.

The CSVs and notebooks all enter Git history only through the sanitized snapshot commit. Their exact generating command and original download timestamp remain unresolved. The pair is a **Gate C candidate historical input**, not a provenance-proven output of either notebook.

### 26.6 Exploratory source-rule replay

As a Gate B consistency check, the inspected rule was replayed across the archived same-date overlap.

Exploratory counts:

```text
signal observations  2098
BUY                  1500
SELL                  598
```

For the finite-value archived data, `DON'T BUY = 598` and `DON'T SELL = 1500`.

An exact current-first replay of the newest archived ten observations gives:

```text
date     2022-09-30
Current  4484.24
MA3      4482.073333333333
MA5      4543.022
MA10     4785.206
BUY      BUY
SELL     DON'T SELL
```

This demonstrates that the archived pair can execute the inspected deterministic rule. It does **not** yet make the 2,098-row replay a frozen compatibility baseline; stable fixture identity, parsing contract, and expected-output capture belong to Gate C.

### 26.7 Gate B conclusion

Gate B as-is tracing is complete for the selected deterministic boundary.

VERIFIED:

- both notebook versions share the same downstream market-timing calculation;
- acquisition provider/parsing differs;
- current close is included in MA3/MA5/MA10;
- the archived KOSPI/KOSDAQ Small CSVs provide 2,107 aligned dates and 2,098 complete ten-observation windows;
- exploratory full-overlap replay produces 1,500 BUY and 598 SELL observations.

UNRESOLVED:

- original provenance/download time of the archived CSV pair;
- whether the pair was the exact input used for any historical decision or portfolio run;
- provider timezone/session-close meaning;
- desired missing/non-finite behavior;
- trade execution timing after signal generation;
- whether BUY/SELL should remain two labels or become one regime state.

**Next gate: Gate C — freeze exact archived input identities/parsing contract and a reproducible full 2,098-row source-rule signal baseline before migration classification or implementation.**

### 26.8 Gate C frozen baseline

Gate C freezes the exact archived input identities, parsing contract, normalized aligned input, and full
source-rule expected signal oracle for the KOSPI/KOSDAQ Small pair.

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

Original acquisition/download provenance is not recoverable from the sanitized one-commit legacy history.
The baseline therefore records **archived-input identity verified / original acquisition provenance
unresolved**.

#### Frozen parsing contract

Raw header:

```text
"날짜","종가","오픈","고가","저가","거래량","변동 %"
```

Parsing rules:

- each row must contain exactly seven double-quoted fields;
- `날짜`: remove ASCII spaces and require `YYYY-MM-DD`;
- `종가`: remove thousands commas and parse as IEEE-754 binary64 float;
- raw file order must be strictly newest-to-oldest;
- duplicate dates are rejected;
- every KOSDAQ date must have a same-date KOSPI observation;
- the normalized fixture is stored oldest-to-newest;
- open/high/low/volume/change fields are excluded from this calculation baseline.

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

First row:

```text
2014-03-10,1549.74,1349.87
```

Last row:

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

Signal arithmetic freezes the legacy current-first summation order:

```text
CombinedClose[t] = KOSPI[t] + KOSDAQ[t]

MA3[t]  = (C[t] + C[t-1] + C[t-2]) / 3
MA5[t]  = (C[t] + ... + C[t-4]) / 5
MA10[t] = (C[t] + ... + C[t-9]) / 10
```

Although the normalized fixture is chronological ascending, each moving-average sum is evaluated
**current first, followed by prior observations newest-to-oldest**, matching the inspected source.

Frozen label counts:

```text
BUY          1500
DON'T BUY     598
SELL          598
DON'T SELL   1500
```

First expected row:

```text
2014-03-21,2966.48,2954.8066666666673,2942.6020000000003,2931.621,BUY,DON'T SELL
```

Last expected row:

```text
2022-09-30,4484.24,4482.073333333333,4543.022,4785.206,BUY,DON'T SELL
```

#### Gate C exclusions

The baseline does not freeze compatibility for:

- Selenium/browser acquisition;
- live SamsungPOP/Investing.com DOM parsing;
- wall-clock datetime output;
- missing/non-finite behavior not represented by the archived finite data;
- trade execution timing after signal generation;
- downstream stock selection / portfolio accounting;
- whether a renewal API should expose two labels or one regime state.

`metadata.json` preserves source identities, parsing contract, signal contract, counts, and exclusions as
canonical fixture metadata.

**Tenth-target Gate C is complete. Next active gate: Gate D — migration classification.**

### 26.9 Gate D migration decision

Gate D classifies the frozen signal arithmetic, representation, input boundary, archived parsing, live
acquisition, and unresolved edge behavior separately.

#### KEEP SEMANTICS / REIMPLEMENT

The following numerical/decision semantics are frozen by the full 2,098-row Gate C oracle and will be
reimplemented unchanged:

- same-date KOSPI Small close + KOSDAQ Small close -> `CombinedClose`;
- current-inclusive MA3 / MA5 / MA10;
- legacy current-first binary64 summation order;
- first signal after nine warm-up observations;
- BUY condition:
  `Current >= MA3 or Current >= MA5 or Current >= MA10`;
- SELL condition:
  `Current < MA3 and Current < MA5 and Current < MA10`;
- equality belongs to the BUY side.

Within the finite historical Gate C domain, the BUY and SELL conditions are exactly complementary.

#### REDESIGN

Legacy positional arrays and the duplicated pair of string labels are replaced with an explicit normalized
boundary.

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

Production does not expose both legacy string columns. It uses one explicit compatibility state:

```text
Legacy pair                       Renewal state
BUY / DON'T SELL        ->        BUY_CONDITION
DON'T BUY / SELL        ->        SELL_CONDITION
```

These state names represent legacy signal conditions only; they do not define order submission or execution
timing.

The input boundary is also redesigned:

- each calculator row already contains same-date KOSPI/KOSDAQ closes;
- dates must be strictly chronological ascending and unique;
- closes must be finite real numbers;
- at least ten observations are required; fewer observations are explicitly rejected;
- negative closes are not newly prohibited because the legacy source had no positivity validation and Gate C
  proves only the finite historical domain.

Missing/non-finite values are explicitly rejected rather than emulating legacy implicit comparison behavior.
This validation is a renewal supported-domain definition, not a claim of historical compatibility.

#### DEFER

The following are outside this Gate E production slice:

- promotion of the raw archived seven-field CSV parser into a production adapter;
- production joining/alignment of independent KOSPI/KOSDAQ series;
- SamsungPOP / Investing.com live acquisition;
- Selenium/browser lifecycle and provider DOM parsing;
- timezone/session-close interpretation;
- stale-page/download freshness semantics;
- recovery of original archived CSV download/generation provenance;
- order timing/fill/execution semantics after signal generation;
- downstream stock selection, portfolio sizing, and accounting;
- generic/shared market-regime or time-series abstractions.

The Gate C raw parsing contract remains canonical fixture/provenance evidence, but is not promoted into the
Gate E core production API. Gate E regression starts from normalized `aligned_closes.csv`.

#### DROP

The following observed legacy side effects do not affect the calculation semantics and will not be preserved
in the renewal core:

- `datetime.now()` diagnostic printing;
- ad-hoc stdout/debug formatting of BUY/SELL results.

Live acquisition itself is DEFER, not DROP.

### 26.10 Gate E acceptance direction

Gate E will implement only a target-specific pure module, not a shared market-regime framework.

Required acceptance:

1. 2,107 `aligned_closes.csv` rows produce exactly 2,098 results;
2. result date, combined close, MA3/MA5/MA10 regress against `expected_signals.csv`;
3. historical label pairs map deterministically to
   `BUY_CONDITION` / `SELL_CONDITION`;
4. full-oracle distribution is 1,500 BUY_CONDITION / 598 SELL_CONDITION;
5. current-inclusive windows and current-first addition order are preserved;
6. strictly increasing unique dates, finite closes, and minimum ten observations are validated;
7. raw legacy CSV/provider parsing, Selenium/network, and wall-clock state do not enter the core module;
8. frozen Gate C fixtures are not modified;
9. fixture regression and focused formula/boundary tests are added;
10. Gate F runs the complete repository pytest suite and Ruff.

Frozen numeric values initially require parsed-float exact regression. If exact comparison fails because of a
runtime/platform difference, Gate C evidence must be revisited rather than silently widening tolerance.

**Gate D is complete. Next active gate: Gate E — Small implementation slice.**

### 26.11 Gate E implementation status

The Gate-D-approved target-specific pure market-timing slice has been implemented.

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

The implementation preserves:

- same-row KOSPI/KOSDAQ close addition;
- current-inclusive MA3/MA5/MA10;
- the current-first accumulation order of primary legacy `마켓타이머ver2.ipynb`;
- nine-observation warm-up;
- equality on the BUY side;
- finite historical-domain mapping from the legacy label pair to one compatibility state.

Redesigned validation behavior:

- fewer than ten observations raises `ValueError`;
- dates must be strictly increasing and unique;
- the date field must be a `date`;
- close fields must be real finite numeric values;
- negative finite closes are not newly prohibited.

The core does not implement the raw legacy CSV parser, independent-series join/alignment adapter,
provider/browser acquisition, wall-clock output, execution/portfolio behavior, or a shared market-regime
framework.

Added tests:

- `tests/test_small_cap_market_timing.py`;
- `tests/test_small_cap_market_timing_regression.py`.

Focused tests cover current-inclusive windows, equality boundary, SELL condition, warm-up length,
chronological ordering/duplicates, non-finite/non-numeric closes, and the deliberate absence of a positivity
constraint.

The full regression reads the unchanged Gate C normalized input/oracle and requires:

- 2,107 input rows;
- 2,098 result rows;
- exact parsed-float equality for `CombinedClose`, `MA3`, `MA5`, `MA10`;
- exact date matching;
- exact legacy-pair -> renewal-state mapping;
- 1,500 `BUY_CONDITION` and 598 `SELL_CONDITION`.

Validation in the available environment:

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

Ruff is unavailable in the isolated execution environment, and a complete private-repository checkout is
not available here. Complete-repository pytest/Ruff remain Gate F work on the user's complete checkout.

The Gate C fixtures were not modified.

**Gate E status: implemented. Next active gate: Gate F — Validation and regression.**

### 26.12 Gate F/G validation closure

The user ran complete validation on a local checkout of the branch:

```text
python -m pytest -q
99 passed in 1.01s

python -m ruff check .
All checks passed!
```

The complete repository suite increased from the 90-test baseline after the ninth-slice integration to
99 tests with the nine tests added by this tenth slice, and all tests passed.

Gate F acceptance:

- complete repository pytest: PASS;
- Ruff: PASS;
- focused boundary tests and the full 2,098-row Gate C regression are included in the passing suite;
- Gate C fixtures remain unchanged;
- no deferred/dropped live acquisition, raw provider parsing, execution/portfolio semantics, or shared
  abstraction entered the production core;
- the one-state compatibility representation and validation boundary match the Gate D decision.

Gate G reconciliation confirms no semantic drift across Gate B source tracing, Gate C baseline, Gate D
classification, Gate E implementation, and Gate F validation. Canonical EN/KO data-flow, migration-map,
inventory, and work-log documentation are synchronized. Deferred acquisition/timezone/execution/provenance
items remain deferred.

The **KOSPI/KOSDAQ Small composite market-timing tenth migration slice is complete through Gate G**.

Final classification remains:

- **KEEP SEMANTICS / REIMPLEMENT** — same-date combined close, current-inclusive MA3/5/10, current-first
  accumulation, nine-observation warm-up, BUY/SELL threshold semantics, equality on the BUY side;
- **REDESIGN** — chronological named observations, one `BUY_CONDITION` / `SELL_CONDITION` state,
  explicit minimum-length/date-order/finite-value validation;
- **DEFER** — raw legacy CSV production adapter, independent-series alignment adapter, live acquisition,
  provider DOM parsing, timezone/session-close/freshness semantics, original download provenance, execution
  timing, downstream portfolio logic, generic/shared abstraction;
- **DROP** — wall-clock diagnostic print and ad-hoc stdout/debug formatting.

Tenth target status: **complete through Gate G and integrated into `main` via PR #5**.



## 27. Eleventh target Gate B — risk-parity-labeled dynamic quant/USD allocation

### 27.1 Selected evidence boundary

The eleventh target is code cell 8 of:

- legacy revision: `7574aea6b09207b9704261338c3da10071d9cc95`;
- notebook: `실험용/달러+퀀트 백테스트_코드만.ipynb`;
- notebook blob: `f827e2fdca8529faef499d22dad306a84e586b92`;
- selected cell: index 8, source comment `#리스크패리티`;
- notebook metadata: Python `3.7.11`;
- selected cell execution count/output: none / none.

The cell consumes the same archived inputs already traced for the fifth slice:

- FX: `실험용/원달러환율.csv`, blob `6c036dc264b5cb1f65f0885c9fffc861a2afed73`;
- quant account: `실험용/2500거래내역.csv`, blob `8688993278a5ad071c5ee1ab203653202b7ee11a`.

For Gate B analysis only, the existing source-derived normalized fifth-slice inputs
(`tests/fixtures/usd_quant_50_50/fx_input.csv` and `quant_input.csv`) were reused because
they preserve exactly the Date/Open/Close and Date/TotalAsset fields consumed by cell 8.
No eleventh-target Gate C fixture has been created yet.

### 27.2 Initialization and unchanged accounting skeleton

The cell begins with the same nominal portfolio/accounting skeleton as cell 0:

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

On 2007-01-03 it buys integer USD at `(1 + F) * current FX open`, keeps residual KRW,
and marks the FX sleeve using current close. Intra-month quant scaling, integer USD,
FX close marking, sell-side residual arithmetic, running-peak MDD, and hard-coded
`15.76`-year CAGR follow the same basic source conventions as the fifth target.

### 27.3 Previous-month volatility window

At each first quant-data row of a new month, the source walks backward through the
**previous calendar month's adjacent quant dates**. The FX return series is sampled on
those same quant dates rather than on every FX-only date.

For each adjacent pair it computes simple returns:

```text
r_quant = (TotalAsset[t] - TotalAsset[t-1]) / TotalAsset[t-1]
r_fx    = (FXClose[t] - FXClose[t-1]) / FXClose[t-1]
```

It then computes population standard deviations using division by `N` rather than
`N-1`.

The first allocation update on 2007-02-01 uses 21 adjacent-return observations from
January. Across all 189 month transitions in the inspected span, every previous-month
window has at least one adjacent pair; no zero-length volatility window was observed.

### 27.4 Observed allocation formula

The notebook comment calls the path `리스크패리티`, but Gate B does not treat that
label as a verified economic definition. The literal source sets:

```text
a = std_fx / (std_quant + std_fx)
b = 1 - a
```

Equivalently, for two positive-volatility sleeves these weights are proportional to
inverse standalone volatility:

```text
quant weight a ∝ 1 / std_quant
FX weight    b ∝ 1 / std_fx
```

No covariance/correlation term or general risk-contribution solver appears in the
selected cell. The durable Gate B description is therefore **risk-parity-labeled
2-sleeve inverse-volatility allocation**, not a claim that a general risk-parity model
has been established.

Independent source-rule replay over the existing normalized inputs observed quant
weights from approximately `0.16874832179475482` to `0.7338360280702688`.

### 27.5 Monthly rebalance ordering

After calculating `a` and `b`, the cell first decides the USD trade from the
**pre-rebalance** sleeve values:

```text
if b * SMA >= a * DMA:
    buy USD quantity = int((b * SMA - a * DMA) / ((1 + F) * open))
else:
    sell USD quantity = ceil((a * DMA - b * SMA) / open)
```

It then updates the quant sleeve using the current quant-account value and the new
weight:

```text
SMA = int(
    (quant_asset_today / quant_asset_previous_month_end)
    * (SMA_pre + DMA_pre)
    * a
)
DMA = int(W + D * current_fx_close)
```

Thus the source does not simply multiply the pre-rebalance combined value by fixed
weights and stop. The current-day quant-account return, integer/truncation rules, FX
trade, fee, residual KRW, and close mark all participate in the recorded month-start
state.

### 27.6 Source-derived replay observations

A Gate B independent binary64 replay using the existing normalized source-derived
inputs produced:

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

The replay observed 3,835 rows with negative residual KRW and minimum residual KRW
approximately `-4,305,056.2768207975`. This is recorded as observed source behavior,
not approved compatibility semantics.

### 27.7 Notebook cross-check and unresolved summary discrepancy

Cell 5 contains a hard-coded plotting point labeled `RiskParity`:

```text
Daily std = 0.004544486213524228
CAGR      = 0.18196112182709445
```

The Gate B source-rule replay reproduces the hard-coded CAGR exactly but produced daily
standard deviation approximately `0.004545056085639903`. Cell 8 itself has no stored
execution output, so the hard-coded cell-5 point is treated only as secondary historical
evidence. Gate C must reproduce the selected source path in Python and resolve or bound
this summary discrepancy before freezing a compatibility oracle.

### 27.8 Dead/reporting-only state

The following selected-cell elements do not affect the allocation/account state path:

- imported `random` is unused by cell 8;
- `TDC = TD["남은 현금"]` is assigned but not consumed;
- `MonthlyEarningRateList` is appended but does not drive allocation;
- annual `earningratelist`, `meanlist`, and `stdlist` are reporting-only summaries;
- matplotlib/numpy imports are not required for the state transition itself.

Therefore no random seed is required for the selected state path.

### 27.9 Gate B conclusion

**Gate B is complete for code cell 8, the risk-parity-labeled dynamic quant/USD allocation path.**

Verified enough for Gate C:

- exact source revision/notebook/cell/input identities are known;
- the selected path is deterministic despite an unused `random` import;
- previous-month return-window construction and population-volatility formula are traced;
- the dynamic 2-sleeve inverse-volatility weight formula is explicit;
- monthly trade/accounting order and source numerical conventions are traced;
- the full 3,897-row source-derived path is independently replayable from the existing normalized inputs;
- no stored cell-8 output exists, and the separate hard-coded summary point is insufficient as a baseline.

**Next active gate: Gate C — freeze a Python source-derived eleventh-target baseline and resolve the daily-standard-deviation discrepancy before any migration classification.**


### 27.10 Gate C frozen baseline

Gate C freezes a source-derived full-path oracle for the selected cell-8 semantics while reusing the already locked fifth-slice normalized inputs rather than duplicating them.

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

New eleventh-target fixture:

```text
tests/fixtures/usd_quant_inverse_volatility/expected_states.csv
rows      3897
git blob  f053a610d6b8085897023827906dc33f4a4d966c
sha256    553dd3bdb18a7ee18d651cf76f207186748b1722ac2b7a4dd3eb00981928a42f

tests/fixtures/usd_quant_inverse_volatility/metadata.json
git blob  7c7b0889e9fac3cf8819a15bce9339e38a2af6d4
```

The oracle freezes, per quant-driven row, date/event, previous-month volatility-window count, quant/FX weights, quant/FX population standard deviations at rebalance rows, USD trade quantity, SMA, DMA, residual KRW, USD holdings, total asset, running peak, and worst MDD.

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

The first negative residual-KRW state occurs on 2007-04-02 at approximately `-9,237.686835625045` KRW. The minimum/final residual is approximately `-4,305,056.2768207975` KRW.

The separate cell-5 hard-coded `RiskParity` point remains secondary evidence:

```text
hard-coded daily std   0.004544486213524228
Gate C replay std      0.004545056085639903
absolute difference    5.698721156745593e-7
relative difference    0.00012539857948708045
hard-coded CAGR        0.18196112182709445
Gate C replay CAGR     0.18196112182709445
```

Common alternative summary conventions tested during Gate C — sample standard deviation, dropping the first or last daily return, and coarse asset rounding — did not reproduce the hard-coded daily std more closely than the literal population-standard-deviation replay. Repository evidence contains no stored cell-8 execution output or package-version/environment state that explains the discrepancy.

Therefore Gate C does **not** widen a numerical tolerance to force agreement with cell 5. The canonical baseline is the literal selected-cell path. The hard-coded scatter point is recorded as stale/unverifiable secondary evidence except for its exact CAGR agreement.

**Gate C is complete. Next gate: Gate D migration classification.**


### 27.11 Gate D approved renewal boundary

Gate D keeps the eleventh target as a named **two-sleeve inverse-volatility quant/USD compatibility slice**.

Approved compatibility semantics:

- previous-calendar-month adjacent returns on quant dates;
- same-date FX-close returns;
- reverse/current-first binary64 accumulation;
- population standard deviation;
- `quant_weight = std_fx / (std_quant + std_fx)`;
- first-quant-row monthly rebalance timing;
- weight calculation before the USD trade;
- pre-rebalance sleeve values for trade sizing;
- current quant return plus new weight for month-start quant rescaling;
- integer USD, fee `0.00175`, `int`/`ceil` ordering, close marking;
- negative residual KRW;
- explicit legacy `15.76`-year CAGR;
- source-derived daily population standard deviation.

Approved structural redesigns:

- parsed date/month/window helpers instead of `DateList`/string slicing;
- explicit invalid/empty/zero-total-volatility validation;
- inverse-volatility naming instead of a generic risk-parity API;
- no notebook/pandas/print/plot/dead-state runtime behavior.

Deferred:

- corrected non-negative FX accounting;
- canonical calendar CAGR;
- generic portfolio/execution/rebalancing/FX-accounting engine;
- extraction of a shared fifth/eleventh accounting kernel until after the eleventh implementation passes Gate F.

The existing fifth-slice normalized input/alignment contract and shared final running-peak MDD metric are approved for reuse. The fifth-slice production core itself is not refactored during the initial eleventh Gate E implementation.

**Gate D complete. Next active gate: Gate E — implement the smallest target-specific inverse-volatility compatibility slice.**


### 27.12 Gate E implementation boundary

The target-specific renewal implementation is now:

```text
locked normalized FX/quant inputs
    ↓
usd_quant_inverse_volatility
    ├─ validate config/input/alignment
    ├─ collect previous-month adjacent returns in legacy reverse order
    ├─ population std for quant and FX sleeves
    ├─ inverse-volatility weights
    ├─ legacy monthly USD rebalance/accounting
    ├─ row-level state / running peak / worst MDD
    └─ legacy CAGR + daily population std + shared final MDD
```

The initial Gate E slice deliberately does **not** route the fifth-slice core through a new shared accounting kernel. Only existing row types/input alignment contracts and the final shared MDD metric are reused.

Regression surface:

- focused behavioral tests in `tests/test_usd_quant_inverse_volatility.py`;
- complete 3,897-row regression in `tests/test_usd_quant_inverse_volatility_regression.py`;
- frozen oracle in `tests/fixtures/usd_quant_inverse_volatility/expected_states.csv`.

Pre-Gate-E user-local baseline:

```text
99 passed in 1.50s
All checks passed!
```

Post-implementation validation passed:

```text
focused target suite: 13 passed in 0.35s
complete repository:  112 passed in 1.25s
Ruff:                 All checks passed!
```

Gate E is validated and Gate F is complete. Post-validation abstraction review keeps the fifth and eleventh accounting loops local; only the existing normalized input contract and shared final MDD remain shared.


## 28. Twelfth target Gate B — momentum-score dynamic quant/USD allocation

### 28.1 Selected evidence boundary

The twelfth target is code cell 6 of the same USD/quant notebook family already used by the fifth and eleventh slices.

- legacy revision: `7574aea6b09207b9704261338c3da10071d9cc95`;
- notebook: `실험용/달러+퀀트 백테스트_코드만.ipynb`;
- notebook blob: `f827e2fdca8529faef499d22dad306a84e586b92`;
- selected cell: index 6, source comment `#동적자분`;
- source FX input: `실험용/원달러환율.csv`, blob `6c036dc264b5cb1f65f0885c9fffc861a2afed73`;
- source quant-account input: `실험용/2500거래내역.csv`, blob `8688993278a5ad071c5ee1ab203653202b7ee11a`.

The cell consumes the same source fields as the fifth slice: FX date/open/close and quant date/total asset. The archived quant `남은 현금` field is assigned to `TDC` but is not used by the selected path.

For Gate B replay, the already locked fifth-slice normalized inputs are reused without modification:

- `tests/fixtures/usd_quant_50_50/fx_input.csv`, blob `69a6850eb89723eceac20e3656b1a2a26a4be87d`, 4,117 rows;
- `tests/fixtures/usd_quant_50_50/quant_input.csv`, blob `89784b81f71556fa75976b5b75c0326b300d5903`, 3,897 rows.

No twelfth-target Gate C oracle is frozen in this step.

### 28.2 Initialization and accounting skeleton

The selected cell starts from the same two-sleeve legacy accounting skeleton as the fifth and eleventh targets:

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

The 2007-01-02 / 2007-01-03 special initialization, integer USD holding, fee-bearing FX buy, quant-account rescaling, close marking, month-transition detection, running-peak drawdown, and hard-coded `15.76`-year CAGR convention follow the same source family.

### 28.3 Observed momentum-score allocation rule

At each first quant row of a new month, the cell first appends one quant-sleeve monthly gross return:

```text
MonthlyEarningRate
  = 1 + (SMAofEndoftheMonth - SMAofBeginningoftheMonth)
        / SMAofBeginningoftheMonth
```

For the first 11 month transitions, fewer than 12 observations exist and the next allocation remains `a = 0.5`.

Once 12 monthly gross returns exist, the source evaluates twelve trailing cumulative horizons in current-first order:

```text
one = 1
for i = 1..12:
    one *= MonthlyEarningRate[-i]
    score_i = 1 if one >= 1 else 0

MomentumScore = sum(score_i) / 12
```

This is not the fraction of individually positive months. The twelve flags represent whether the cumulative return over the most recent 1, 2, ..., 12 months is non-negative in gross-return terms.

The source then maps the raw score to the quant weight:

```text
MomentumScore == 0  -> a = 1/12
MomentumScore == 1  -> a = 11/12
otherwise           -> a = MomentumScore
b = 1 - a
```

The first dynamic update is 2008-01-02, after the twelfth monthly return is appended. All twelve cumulative horizons are at least 1 on that row, so raw `MomentumScore = 1` and the applied quant weight is `11/12`.

### 28.4 Monthly rebalance and source operation order

After the weight update, the source rebalances the FX sleeve using the same legacy arithmetic family seen in cells 0 and 8:

```text
if b * SMA >= (1 - b) * DMA:
    buy USD
else:
    sell USD
```

The source recomputes `1 - b` in trade-condition and transfer expressions rather than substituting stored `a`. This is algebraically equivalent but can be binary64-sensitive, as already demonstrated by the eleventh-slice regression failure. Gate B therefore records the literal operation order; Gate D has not yet classified whether/how it must be preserved.

After the FX trade, the quant sleeve is rescaled from archived `TotalAsset`, the FX sleeve is marked at the same-row close, and row Asset is `SMA + DMA`.

### 28.5 Source-derived Gate B replay

A complete source-derived replay over the locked normalized fifth-slice inputs produced:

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

Observed raw momentum-score frequencies across the 178 dynamic updates:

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

No raw score of zero occurs in the observed path, so the `a = 1/12` boundary exists in source but is not exercised by this dataset. Raw score 1 occurs 137 times and is capped to `a = 11/12`. The observed applied quant-weight range is therefore 0.25 through `11/12`.

The legacy residual-KRW path becomes negative on 2008-01-02, the first dynamic allocation row, and is negative on 3,651 rows.

Final source-derived state on 2022-10-07:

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

Cell 5 contains a hard-coded plot point labeled `dynamic` with daily std `0.00625807662553407` and CAGR `0.3093112519046879`. Both match the Gate B replay exactly. This is strong secondary evidence linking cell 6 to the historical `dynamic` summary, but it is not a row-level baseline because cell 6 stores no execution output.

### 28.6 Gate B boundary and next gate

**Gate B is complete.**

Verified: exact source/input identity; complete input-to-weight-to-rebalance-to-accounting flow; exact momentum-score horizon semantics; full 3,897-row source-derived replay; and exact match to the hard-coded cell-5 `dynamic` CAGR and daily standard deviation.

Not yet established: a frozen twelfth-target Gate C state oracle/checksum; Gate D classification; executable renewal implementation; regression compatibility; or permission to extract a shared fifth/eleventh/twelfth accounting kernel.

The third allocation-policy candidate increases the evidence available for a future accounting/rebalancing abstraction review, but Gate B evidence alone is insufficient to promote such an abstraction. The next step is Gate C baseline capture.


### 28.7 Gate C baseline frozen

Gate C freezes the full cell-6 state path in `tests/fixtures/usd_quant_momentum_score/expected_states.csv` and provenance/configuration in `metadata.json`.

```text
expected_states.csv
rows    3897
blob    545515ad2ed99d1296e830bd678fe799a4655061
sha256  e4602e27ee68bb69aa29fe42b30acf75142abfd6ea5b6c06bf78c2080c34e2b8

metadata.json
blob    b1f7b68ead997769f5bd1073e51205266ac2e374
```

The oracle records month-return count, positive cumulative-horizon count, raw MomentumScore, applied quant/FX weights, trade event/quantity, SMA/DMA, residual KRW, USD holdings, total Asset, running peak, and worst MDD. Locked fifth-slice normalized FX/quant inputs are reused by identity rather than duplicated.

Frozen summary: 189 rebalances; 178 dynamic updates; first dynamic row 2008-01-02; applied quant-weight range 0.25..11/12; final Asset 3,495,957,225 KRW; running peak 3,868,929,250 KRW on 2022-01-05; legacy MDD -10.62%; CAGR 0.3093112519046879; daily population std 0.00625807662553407. Cell-5 hard-coded `dynamic` CAGR/std match exactly. Raw MomentumScore 0 is unexercised and remains a later boundary-test/classification item. Gate C does not approve implementation semantics or shared-accounting extraction; Gate D is next.


### 28.8 Gate D classification and accounting-boundary decision

Gate D is complete.

The twelfth compatibility slice keeps the literal monthly momentum-score policy, warm-up, endpoint mappings, source binary64 order, quant/USD rebalance/accounting semantics, negative residual KRW, legacy CAGR, and daily population-standard-deviation reporting. Machine-specific I/O, string-based month mechanics, dead imports/state, annual statistics unused by the result contract, and print/plot side effects are redesigned or dropped. Corrected non-negative accounting and canonical calendar CAGR remain deferred.

The raw-score-zero branch (`a = 1/12`) is source-defined but unexercised by Gate C; Gate E must preserve it with a focused constructed boundary test.

A separate three-oracle diagnostic replay supplied only monthly target quant weight to a common dynamic-form accounting transition. Fifth, eleventh, and twelfth each matched all 3,897 frozen rows with zero mismatches on Event, USD trade quantity, SMA, DMA, residual KRW, USD holdings, and Asset. This is sufficient evidence to approve a **narrow quant/USD-family accounting-kernel candidate**.

Extraction is deliberately not part of initial Gate E. Twelfth must first pass its own regression. A later dedicated refactor must preserve all three frozen oracles simultaneously.


### 28.9 Gate E implementation

The target-specific runtime now exists as `stockexercise.usd_quant_momentum_score`.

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

The daily-return standard deviation intentionally includes the source's initial Asset list entry (50,000,000) before the first output row. Because the first row is also 50,000,000, this inserts the source's initial zero return; omitting it produces a different standard deviation.

No shared accounting-kernel extraction is performed in this implementation. Fifth and eleventh production modules are unchanged. USER-VERIFIED focused/full pytest and Ruff validation now pass; Gate F is complete.


### 28.10 Gate E/F validation closure

USER-VERIFIED validation:

```text
focused target: 15 passed in 0.72s
full repository: 127 passed in 3.23s
Ruff: All checks passed!
```

The Gate C fixture and predeclared tolerances are unchanged. The target-specific implementation therefore reproduces the frozen score/weight/accounting path and source-form summary metrics inside the approved compatibility contract. Shared accounting-kernel extraction remains a later separate refactor.

## 29. Thirteenth target Gate B — domestic cross-sectional factor ranking / stock selection

### 29.1 Evidence boundary

Selected target: `domestic-equity cross-sectional factor ranking / stock selection`.

Legacy revision: `7574aea6b09207b9704261338c3da10071d9cc95`.

Primary binary candidates:

- `정보 정리/엑셀/10시총+per+pbr+pcr+psr+gpa.cell` — blob `a6bba918d03c895eaf94b6503e6457828d2c723f`
- `정보 정리/엑셀/단순 트레일링PER_종가.cell` — blob `26aa01ba2f32b9e30ace89eab3b1dd141a563eb2`
- `정보 정리/엑셀/젠포트 전용 ver1 - 10시총+자산회전율성장율+자본성장율+매출액성장률+T영업이익대비시총+pbr+gpa.cell` — blob `c4b41bb0c8faf08a86abfaa8d9de0f4b236ff47c`

Supporting textual evidence: `정보 정리/정보 정리.tex`, `정보 정리/캡쳐파일전략.txt`, and `임시 낙서장.txt`.

### 29.2 Upstream factor contract already available

The ninth integrated slice already calculates stock-level legacy PER, legacy-PBR-label, PCR, PSR, legacy-ROE-label, GP/A, and supporting growth/trailing fields. Its frozen five-row fixture is a factor-calculation oracle only; it does not freeze cross-sectional ranks or selected-stock identifiers.

Therefore the thirteenth target starts downstream of factor calculation. Live KRX/WiseReport/Naver acquisition is outside the initial boundary.

### 29.3 Textually verified ranking variants

The text evidence exposes multiple related strategies, not one rule.

**Variant A — composite GP/A ordering.** `정보 정리/정보 정리.tex` records market-cap ascending, GP/A descending, PER ascending with `0.2 <= PER`, PSR ascending with `0.1 <= PSR`, PCR ascending with `0 <= PCR`, PBR ascending with `0.1 <= PBR`, plus an annual-January equal-weight variant. `캡쳐파일전략.txt` independently records substantially the same ordering and one visible `0.1 < PBR < 1` form.

This is strong direction/filter evidence, but it does not prove whether the workbook uses sequential sorting, rank summation, or another formula.

**Variant B — explicit weighted rank without GP/A.** `임시 낙서장.txt` contains:

```text
(trailing PSR ascending) * 5
+ (PCR ascending) * 4
+ (trailing PER close ascending) * 3
+ (trailing PBR close ascending) * 2
+ (trailing ROE descending)
```

This proves that a weighted cross-sectional rank formula existed, but it materially differs from Variant A and therefore must not be silently assigned to the primary GPA workbook.

**Variant C — simple PER top-20.** The research notes also record market-cap ascending, `0.2 <= PER <= approximately 15`, PER ascending, annual-January refresh, retention of the PER top 20, sale of names falling out of the top 20, and suspended-stock substitution with later ranks in one market-timed form.

### 29.4 Market-timing relationship

Selection-only and market-timed variants both exist. Observed overlays include a five-month moving-average regime filter, a KOSPI/KOSDAQ moving-average gate, and timing-dependent capital deployment for simple PER. Market timing is therefore not assumed to be intrinsic to the cross-sectional ranking function.

### 29.5 Partial as-is flow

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
[UNRESOLVED]
sequential ordering vs weighted rank combination vs another workbook rule
        ↓
[UNRESOLVED]
selected count / tie handling / exact identifier output
        ↓
optional rebalance / market-timing / portfolio layer
(outside initial target boundary)
```

### 29.6 Point-in-time / survivorship boundary

The ninth-slice baseline did not establish live filing availability, restatement timing, delisting handling, historical universe reconstruction, or survivorship policy. The thirteenth target cannot inherit assumptions that were not proved upstream.

### 29.7 Gate B status

**Gate B is in progress, not complete.**

Resolved: target boundary, variant separation, composite direction/filter evidence, existence of a separate weighted-rank formula, simple-PER top-20 semantics, and the decision not to auto-embed market timing.

Unresolved: exact primary `.cell` formula/named expressions, primary-composite rank-combination method, selected count/ties, exact output range, deterministic historical selected-stock oracle, and point-in-time/universe/survivorship semantics.

The next action is direct binary workbook formula/schema inspection. No Gate C freeze or Gate D classification is authorized before that trace.

### 29.8 Uploaded-original binary/schema inspection

The original legacy spreadsheet artifacts were supplied directly and inspected from raw bytes. Git blob identities calculated from the uploaded bytes exactly match the archived legacy repository identities for the primary evidence set, including:

- `10시총+per+pbr+pcr+psr+gpa.cell` — `a6bba918d03c895eaf94b6503e6457828d2c723f`;
- `단순 트레일링PER_종가.cell` — `26aa01ba2f32b9e30ace89eab3b1dd141a563eb2`;
- GenPort v1 — `c4b41bb0c8faf08a86abfaa8d9de0f4b236ff47c`;
- simple PER/PBR/PSR XLSX and the two 15-stock result workbooks also match their recorded legacy blob identities.

The `.cell` files are OLE Compound File containers with a BIFF-style `Workbook` stream and `SummaryInformation`. The primary composite workbook contains six performance-analysis sheets:

```text
CAGR
월표준편차
손익비
평균손익비
CPC INDEX
Sharpe Ratio
```

Direct BIFF record inspection found **zero FORMULA records** in:

- the primary `10시총+per+pbr+pcr+psr+gpa.cell`;
- `단순 트레일링PER_종가.cell`;
- GenPort v1;
- the annual-record GenPort v1 variant;
- GenPort v2;
- the capture-file GenPort backtest.

The few FORMULA records in two other "좋은지표" result workbooks are literal numeric formulas in performance sheets, not ranking/selection formulas.

The primary composite workbook's shared strings and sheet values are performance-analysis outputs. They include date-range/backtest labels, score bins, CAGR/standard-deviation/profit-loss/CPC/Sharpe values, and titles such as a ranking/PBR/market-timing backtest description. They do **not** contain a stock universe, selected stock codes/names, cross-sectional rank table, or executable selection formula.

The GenPort v1 family contains a preserved external-path reference to `1시총2단순PER.xlsx`, but the referenced XLSX is itself an output/result workbook. Its visible sheets are `요약`, `자산변동`, `MDD`, and `연도별 수익률`; it contains zero formulas and no selected-stock identifiers. The analogous simple PBR/PSR workbooks and both 15-stock backtest/direct-investment XLSX files have the same result-oriented structure and likewise expose no selected-stock list.

Therefore the previous Gate B working hypothesis that the primary `.cell` workbook might yield the authoritative ranking formula by formula-stream extraction is **rejected by direct binary evidence**.

Updated as-is evidence boundary:

```text
text notes / strategy labels
    -> factor directions, filters, some top-N semantics
performance-export .cell / XLSX
    -> strategy/result identity and historical performance only
dated stock-universe snapshots + dated recommendation/selection outputs
    -> required next evidence for deterministic selection reconstruction
```

Gate B remains in progress. The next evidence source is the local-only dated domestic-equity archive (`코스피 코스닥 정보/`), especially a matched date containing KOSPI/KOSDAQ stock snapshots plus the corresponding recommendation/selected-stock output. That pair is required to test candidate ranking rules against actual historical selected identifiers.

### 29.9 2022-01-06 dated local-archive inspection

A matched local-only archive bundle for 2022-01-06 was supplied:

- `kosdaq20220106.xlsx`
  - Git-blob identity from uploaded bytes: `127d2c6ad953b7714671acc882f843ea1072e2f8`
  - SHA-256: `8ec467dec4a083bed4c38a64ac9d3dbf2c6c111f4f19cff40a6641e298855eb1`
  - active `저장` rows: 1,455 data rows;
- `kospi20220106.xlsx`
  - Git-blob identity: `c79888f95473c46129bec33adcb547ed6d30d7fc`
  - SHA-256: `a5a018f81a2381f649203b7aea1be04be86f7fd232f97e06f797a7a02778c532`
  - active `저장` rows: 770 data rows;
- `20220106추천종목.xlsx`
  - Git-blob identity: `94cbebf97266fb098ce737c5ce3dba27e08d9687`
  - SHA-256: `f20499ad59f9c9cf12a34470d32a5e7be13cd37493e78b23f59a8ba488ebf420`
  - active `저장` rows: 2,225 data rows.

Direct row-by-row comparison shows that the file named `20220106추천종목.xlsx` is **not a selected-stock result list**.

Its company/code order is exactly:

```text
all 1,455 KOSDAQ rows
followed by
all 770 KOSPI rows
```

with the original per-market index restarting at the KOSPI boundary. All non-numeric fields match the two source snapshots exactly. Numeric fields differ only at binary64 serialization level: 22,447 textual numeric differences were observed, with maximum scale-adjusted relative difference `1.5104044869390428e-16`.

The workbook also has:

- zero hidden data rows;
- no auto-filter;
- no conditional formatting;
- zero formulas;
- no explicit selection flag column.

Therefore the filename `추천종목` does not establish selected-stock semantics. For Gate B it is classified as a **combined universe snapshot / candidate-data export**, not a deterministic recommendation oracle.

### 29.10 Diagnostic candidate-rule replay

Because the 2022-01-06 bundle contains the full factor snapshot but no selected-stock ground truth, candidate rules were replayed only as a diagnostic.

Three plausible interpretations produce materially different top-20 sets:

1. the explicit weighted PSR/PCR/PER/PBR/ROE rank expression;
2. equal-rank aggregation over the documented market-cap/GP-A/PER/PSR/PCR/PBR composite with visible filters;
3. lexicographic application of the documented composite ordering.

Top-20 overlap counts:

```text
weighted vs equal-rank      0
weighted vs lexicographic   0
equal-rank vs lexicographic 1
```

This confirms that the surviving strategy notes are insufficient to infer one authoritative ranking rule without an actual selected-stock output.

A separate replay of the historically named filter:

```text
0.1 <= PSR <= 0.5
0 <= PCR <= 2
0 <= PER <= 4
ROE >= 14
PBR <= 1
```

leaves only one stock in the 2022-01-06 combined universe. Therefore the historical `15종목` result-workbook filename cannot be treated as a directly reusable 2022-01-06 selection contract.

### 29.11 Gate B consequence

The 2022-01-06 snapshot is valuable as a point-in-time factor-universe candidate, but it does not provide the missing selected identifiers.

Gate B remains **in progress**.

The most direct next validation path is a date for which both are available:

```text
KOSPI snapshot + KOSDAQ snapshot
        +
actual selected-only recommendation output
        ↓
candidate-rule replay
        ↓
exact identifier comparison
```

The archived legacy repository already contains `20221004추천종목.txt`. If the local archive contains `kospi20221004.xlsx` and `kosdaq20221004.xlsx`, that date is the preferred next evidence pair because the selected-output side is already preserved in Git history.

### 29.12 2022-10-04/2022-10-14 upload mismatch and partial exact replay

Two additional local-archive snapshots were supplied:

- `kospi20221004.xlsx`
  - workbook core created/modified timestamp: `2022-10-04T09:31:16Z`;
  - active `저장` rows: 768;
  - uploaded-byte Git blob: `6d8865d77a3c0abf47f302bea5529e084e5f0d8f`;
  - SHA-256: `a23280812be8c9e2dfb651af61cff497a7dcd8f4f118bb85001c6d5653aafc20`.
- `kosdaq20221014.xlsx`
  - workbook core created/modified timestamp: `2022-10-14T11:59:56Z`;
  - active `저장` rows: 1,498;
  - uploaded-byte Git blob: `fdbf0d71b7897e14ea87c6670e5be63a952784a0`;
  - SHA-256: `e2812b5ea8d74b613711fc9b158b043077bafe8805c60a9f471a4513fe515879`.

The KOSDAQ file is therefore a genuine 2022-10-14 snapshot, not a filename typo for 2022-10-04. It cannot be combined with the 2022-10-04 KOSPI snapshot to form an exact point-in-time universe.

The archived `20221004추천종목.txt` contains 35 selected names. Using exact-name matching plus the historical `한솔pns` -> `한솔피엔에스` naming normalization, 11 of those names are present in the exact 2022-10-04 KOSPI snapshot:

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

This exact KOSPI-side ground truth already falsifies several previously documented filter interpretations if the 2022-10-04 recommendation file was generated from the same factor snapshot:

- 4 of the 11 KOSPI selected names have negative PER;
- 2 have negative PCR;
- all 11 have ROE below 14;
- all 11 have PBR <= 1;
- all 11 have PSR <= 0.6.

Therefore positive-PER / positive-PCR / ROE>=14 filters cannot describe the complete 2022-10-04 recommendation list under this snapshot contract.

The strongest shared characteristic is small market capitalization: the 11 KOSPI selected names occupy KOSPI market-cap ascending ranks:

```text
1, 4, 9, 10, 15, 16, 24, 29, 40, 43, 65
```

This is evidence that market-cap preference is materially relevant, but it is not enough to establish the final cross-sectional formula or joint/separate-market ranking.

A diagnostic mixed-date universe (KOSPI 2022-10-04 + KOSDAQ 2022-10-14) can find all 35 recommendation names after name normalization, but it is not admissible as a Gate C oracle because its market halves are ten calendar days apart.

### 29.13 Gate B consequence

Gate B remains **in progress**.

Newly resolved:

- the supplied KOSDAQ file is definitively 2022-10-14;
- the exact 2022-10-04 KOSPI recommendation subset can be identified;
- strict positive-PER / positive-PCR / high-ROE interpretations are incompatible with the exact KOSPI selected subset;
- low market capitalization is a strong observed feature of the KOSPI selected subset.

Still required for exact closure:

```text
kosdaq20221004.xlsx
        +
kospi20221004.xlsx
        +
archived 20221004추천종목.txt
        ↓
same-date joint/separate candidate replay
        ↓
exact 35-name comparison
```

No Gate C freeze is made from the mixed-date pair.

### 29.14 Same-date 2022-10-04 replay closure and redesign decision

The exact `kosdaq20221004.xlsx` and `kospi20221004.xlsx` files were validated as a same-date evidence pair.

- `kospi20221004.xlsx`
  - active `저장` rows: 768
  - workbook core created/modified: `2022-10-04T09:31:16Z`
  - Git blob: `6d8865d77a3c0abf47f302bea5529e084e5f0d8f`
  - SHA-256: `a23280812be8c9e2dfb651af61cff497a7dcd8f4f118bb85001c6d5653aafc20`
- `kosdaq20221004.xlsx`
  - active `저장` rows: 1,494
  - workbook core created/modified: `2022-10-04T11:50:45Z`
  - Git blob: `bb18e1684c7c4c7132329203d42653f506151239`
  - SHA-256: `c0e216f1f68661a8e5809b6166427894dd13da89a56c7ae25a6b6086e3fa1232`

The same-date domestic-equity factor universe therefore contains 768 KOSPI + 1,494 KOSDAQ = **2,262 stocks**.

All 35 names in archived `20221004추천종목.txt` are found in that same-date universe after one historical name normalization, `한솔pns` -> `한솔피엔에스`.

```text
KOSPI selected:  11
KOSDAQ selected: 24
total:            35
```

Completing the selected-output side still does not recover an authoritative transformation.

A literal interpretation of the surviving GPA-composite note's visible eligibility conditions,

```text
GP/A > 0
PER > 0.2
PSR > 0.1
PCR > 0
0.1 < PBR < 1
```

excludes **13 of the 35** historical selections. This filter set therefore cannot serve as the 2022-10-04 recommendation contract.

The separately preserved weighted-rank expression,

```text
PSR rank ascending * 5
+ PCR rank ascending * 4
+ PER rank ascending * 3
+ PBR rank ascending * 2
+ ROE rank descending
```

was also replayed directly on the same-date combined universe. Its top-35 overlaps the historical selected set by only **1/35**. Evidence that this expression existed must therefore remain separate from any claim that it generated `20221004추천종목.txt`.

The legacy `stock program_ver*`, `stock program_ver_naver*`, and `Values.*` source families preserve factor acquisition/calculation/export paths, but the repository does not preserve final cross-sectional `sort_values`, rank aggregation, top-N, or recommendation-output generation logic. Directly inspected `.cell` and result XLSX artifacts likewise expose no executable selection formula or selected-identifier table.

The maximum verified Gate B as-is boundary is therefore:

```text
dated KOSPI/KOSDAQ factor snapshot
        ↓
[final selection transform not preserved]
        ↓
dated selected-name output
```

The inputs and historical selected output are verified, but there is no source from which the intervening transformation can be deterministically replayed. This pair is therefore **not promoted to a legacy-compatible Gate C baseline**.

USER DECISION (2026-10-01):

- **DEFER** exact legacy final-selection semantics;
- **REDESIGN** the canonical renewal domestic-equity stock-selection semantics;
- preserve the 35-name `20221004추천종목.txt` set as historical evidence only, not as a compatibility oracle for the future redesigned rule.

This closes the thirteenth target's Gate B evidence trace to the limit of available evidence. No legacy-compatibility Gate C baseline is created. Gate D classification is recorded in migration-map section 23.9.

## 30. Fourteenth target Gate B — weighted-momentum/WMA quant/USD allocation

### 30.1 Selected evidence boundary

The fourteenth target is code cell 7 of the USD/quant notebook family already used by the fifth, eleventh, and twelfth migration slices.

- legacy revision: `7574aea6b09207b9704261338c3da10071d9cc95`;
- notebook: `실험용/달러+퀀트 백테스트_코드만.ipynb`;
- notebook blob: `f827e2fdca8529faef499d22dad306a84e586b92`;
- selected cell: index 7, source comment `#동적자분2`;
- source FX input: `실험용/원달러환율.csv`, blob `6c036dc264b5cb1f65f0885c9fffc861a2afed73`;
- source quant-account input: `실험용/2500거래내역.csv`, blob `8688993278a5ad071c5ee1ab203653202b7ee11a`.

The selected cell consumes FX date/open/close and quant date/total asset. The archived quant `남은 현금` field is assigned to `TDC` but is not used by the selected path.

Raw input inspection:

```text
quant rows: 3,897
quant date range: 2007-01-02 .. 2022-10-07
quant dates: strictly increasing, unique
quant TotalAsset: no missing/non-positive value

FX rows: 4,117
FX date range: 2007-01-01 .. 2022-10-10
FX dates: strictly increasing, unique

quant dates missing an FX row: 0
aligned FX open/close: no missing/non-positive value
```

The existing locked fifth-slice normalized inputs represent the same source files and remain available for Gate C reuse:

- `tests/fixtures/usd_quant_50_50/fx_input.csv`, blob `69a6850eb89723eceac20e3656b1a2a26a4be87d`;
- `tests/fixtures/usd_quant_50_50/quant_input.csv`, blob `89784b81f71556fa75976b5b75c0326b300d5903`.

No fourteenth-target Gate C oracle is frozen in this Gate B step.

### 30.2 Initialization and row-driving semantics

The source starts from the same two-sleeve compatibility skeleton:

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

Special rows:

- 2007-01-02 initializes the quant/FX sleeves;
- 2007-01-03 buys integer USD at `(1 + F) * FX open`, retains residual KRW, and marks the FX sleeve at same-row close.

The quant input rows drive the loop. Month transition detection uses the source's numeric month comparison and year-wrap condition. Across the 3,897 quant rows there are 189 month transitions, from 2007-02-01 through 2022-10-04.

On ordinary intra-month rows:

```text
SMA = int((QuantTotalAsset_today / OofSMA) * SMAofBeginningoftheMonth)
DMA = int(W + D * FXClose_today)
SMAofEndoftheMonth = QuantTotalAsset_today
```

The source therefore preserves integer truncation of both sleeves where shown and marks the FX sleeve at current close.

### 30.3 Observed weighted-momentum policy

At each month transition the source first appends:

```text
MonthlyEarningRate
  = 1 + (SMAofEndoftheMonth - SMAofBeginningoftheMonth)
        / SMAofBeginningoftheMonth
```

Before 12 monthly observations exist, `a = 0.5`.

Once 12 observations exist, the source builds current-first cumulative-return flags:

```text
one = 1
for i = 1..12:
    one *= MonthlyEarningRateList[-i]
    MomentumScoreList.append(1 if one >= 1 else 0)
```

Thus `I_h` means that the cumulative gross return over the most recent `h` months is at least 1; it is not an indicator for the sign of the individual `h`-th month.

The literal weighted-score operation is:

```text
WMAzero = 0
for i = 1..12:
    WMAzero += (13 - i) * MomentumScoreList[-i] / 78
MomentumScore = WMAzero
```

Mathematically this is `sum(h * I_h for h=1..12) / 78`. For compatibility work, however, the literal term-wise division and addition order matters. The Gate B replay observes multiple binary64 encodings for some equal mathematical weighted numerators; for example the mathematical value `48/78` appears as both approximately `0.6153846153846153` and `0.6153846153846155` depending on the active indicator combination. Replacing the source loop with integer numerator accumulation followed by one final division is therefore not yet justified.

Applied quant weight:

```text
WMA == 0  -> a = 1/12
otherwise -> a = WMA
b = 1 - a
```

Unlike the twelfth momentum-score cell, this source contains no `WMA == 1 -> 11/12` cap.

The first dynamic update occurs on 2008-01-02. All twelve cumulative horizons are positive on that row, the raw WMA is exactly 1 in the source replay, and the applied quant weight is therefore `a = 1`.

### 30.4 Monthly rebalance and accounting order

After target weight is chosen, the source uses the same legacy-form quant/USD trade arithmetic family:

```text
if b * SMA >= (1 - b) * DMA:
    buy integer USD at (1 + F) * FX open
else:
    sell ceil(required USD) at FX open and apply fee
```

The source recomputes `1 - b` inside the condition and transfer expressions rather than substituting stored `a`.

At a month transition the post-trade operation order is:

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

In particular, the quant-sleeve rescale uses the pre-close-mark `DMA` value, then the FX sleeve is marked at the same-row close. This is the source order to be frozen before any compatibility classification.

The source also computes row Asset = `SMA + DMA`, running-peak drawdown, a hard-coded 15.76-year CAGR, and daily population standard deviation. The daily-return sequence starts from an initial `Asset = [50_000_000]`, so the first output row contributes the source's initial zero return.

### 30.5 Full source-derived Gate B replay

A complete source-derived replay over the archived inputs produced:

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

Observed policy boundaries:

- first dynamic WMA update: 2008-01-02;
- raw WMA zero occurrences: 0;
- raw WMA one occurrences: 72;
- observed applied quant-weight range: `35/78` (approximately 0.44871794871794873) through `1`;
- the source-defined `WMA == 0 -> 1/12` branch exists but is not exercised by this historical path;
- the uncapped `a = 1` boundary is exercised, beginning on the first dynamic row.

The legacy residual-KRW path becomes negative on 2008-01-02 and is negative on 3,651 rows.

Final source-derived state on 2022-10-07:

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

Notebook cell 5 contains the hard-coded plot point:

```text
label: dynamic3 - WMA
daily std: 0.006582853765726935
CAGR:      0.3175466814583976
```

Both values match the Gate B replay exactly. This is strong secondary evidence connecting cell 7 to the historical WMA summary.

### 30.6 Stored-output status and Gate B conclusion

The selected code-only cell has `execution_count = null` and no stored outputs. The inspected `원본달러+퀀트 백테스트.ipynb` counterpart contains the earlier fixed-allocation path but not the selected WMA cell. A recursive legacy path survey found no separately named WMA/dynamic output artifact.

Therefore there is no inspected row-level stored WMA baseline to adopt directly. Gate C must freeze a reproducible source-derived full-state oracle from the verified source/input contract instead.

**Gate B is complete.**

Verified:

- exact source and raw input identities;
- raw input shape, date ordering, and complete quant-to-FX date alignment;
- initialization, intra-month marking, month-transition and trade/accounting order;
- exact weighted-horizon policy semantics and literal binary64-sensitive accumulation order;
- full 3,897-row source-derived replay;
- exact match to the notebook's hard-coded `dynamic3 - WMA` CAGR/std summary.

Not yet established:

- a frozen fourteenth-target Gate C full-state oracle/checksum;
- executable row-by-row equivalence to the current renewal `usd_quant_accounting` kernel;
- Gate D keep/redesign/defer classification;
- renewal implementation.

Next gate: **Gate C — Baseline capture**.



## 31. Fifteenth target — SmallMT dollar-market-timing as-is data flow

### 31.1 Gate A selection and exact source

After the fourteenth WMA target was integrated, the remaining explicitly classified Gate A `MIGRATE` candidate is the `SmallMT.csv`-driven dollar-market-timing path.

```text
legacy revision: 7574aea6b09207b9704261338c3da10071d9cc95
notebook: 실험용/달러+퀀트 백테스트_코드만.ipynb
notebook blob: f827e2fdca8529faef499d22dad306a84e586b92
cell: 10 / id f961d1e7 / #달러 마켓타이밍
execution_count: null
stored outputs: none
```

Gate A selection is complete. This is not a Gate D compatibility decision.

### 31.2 Input identities and alignment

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

All date columns are strictly increasing and unique. Every one of the 3,897 quant-driven dates exists in both FX and SmallMT input. SmallMT has 22 later dates outside the selected loop and no missing values in its eight columns.

### 31.3 Source operation order

The source keeps the fixed 50:50 monthly quant/USD rebalance. There are 189 month transitions. The monthly sell branch subtracts `ceil(required USD)` without clamping holdings to zero; the full replay contains three rows with negative `D`, first on 2017-12-01 with `D = -165`.

On an ordinary intra-month row:

```text
rescale SMA
if SmallMT_remaining_count_today == 0 and D == 0:
    buy integer USD at current FX open with fee
    OofDMA = int(D * current FX close)

entry_stop =
    (pre-current-close DMA - OofDMA) / OofDMA <= -0.03
running_dma_stop =
    (pre-current-close DMA - MAXDMAList[-1]) / MAXDMAList[-1] <= -0.035

if either stop:
    liquidate at current FX open with fee
    D = 0

DMA = int(W + D * current FX close)
```

The stop decision is therefore evaluated before current-close DMA marking, including on a row where a SmallMT entry just occurred.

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

The first actual nonzero-position stop liquidation occurs on 2008-02-29. The first SmallMT-triggered intra-month buy occurs on 2010-06-30 and is liquidated on that same row.

This replay is Gate B evidence, not yet a frozen Gate C oracle.

### 31.5 Shared-accounting boundary and Gate B conclusion

The existing `usd_quant_accounting` monthly rebalance path is related, but direct reuse of ordinary-row `mark_accounting_state(...)` is not established because that helper marks SMA and DMA together while the selected legacy source performs entry/stop logic between those updates.

No production interface change is approved in Gate B. The selected cell has no stored output, and the inspected `원본달러+퀀트 백테스트.ipynb` counterpart does not contain the selected SmallMT path.

**Gate B is complete. Next gate: Gate C — baseline capture.**


## 32. Sixteenth target Gate B — portfolio allocation / constrained random-search optimizer

### 32.1 Source and variant boundary

Primary legacy source:

```text
revision: 7574aea6b09207b9704261338c3da10071d9cc95
notebook: 실험용/변동성돌파/포트폴리오 이론.ipynb
blob: 63e686139055ccc3ea72d785dd07a5648029800a
primary optimizer: cell 0 / id ed439de7
kernel metadata: Python 3.9.13
```

The notebook contains multiple experiments and they are not equivalent.

| Cell | Observed role | Gate B treatment |
| --- | --- | --- |
| 0 | generic `n`-asset constrained random-search optimizer | **primary as-is source** |
| 1 | manually supplied fixed-weight portfolio evaluator/plotter | supporting evaluator, not optimizer |
| 2 | 751-sample test variant | experimental; excludes one input from the equity sum and stores raw signed coordinates instead of the squared weights actually used |
| 16 | hard-coded four-term experiment | experimental; uses one source twice, leaves another loaded source unused, and mixes source files with incompatible start dates |

Cell 0, 1, 2, and 16 all have `execution_count = null` and no stored output in the archived notebook. No historical selected weight vector is recoverable from notebook output.

### 32.2 Upstream workbook contract

The optimizer consumes strategy-equity workbooks produced by the volatility-breakout notebook family.

The writer source constructs:

```python
AssetDF = pd.DataFrame({
    "Date": ...,
    "Asset": Asset,
    "CAGR": ...,
    "MDD": ...
})
AssetDF.to_excel(...)
```

Because `to_excel` is called without `index=False`, the saved workbook includes the pandas index. On readback the optimizer uses:

```python
files[c].iloc[b][2]
```

so the third positional column is expected to be `Asset`. This is a positional schema dependency, not a named-column contract.

The first workbook alone supplies `DD = files[0]["Date"]`. Other workbooks are never date-joined, sorted, or checked for equal dates/lengths.

A representative archived four-ETF family exists under `실험용/변동성돌파/포폴/`:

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

The output naming code uses `DD.iloc[0]` and `DD.iloc[-1]`, so these filenames are evidence that each recorded output had the same first/last dates, 2022-01-03 and 2023-05-16. The optimizer itself still provides no row-by-row alignment check, so equal endpoints do not prove equal internal calendars.

The separate `포트폴리오 구성.txt` note names a five-stock "test portfolio", but none of those named result workbooks exists in the archived Git snapshot. Therefore that note does not establish the historical input set for cell 0.

### 32.3 Primary cell-0 data flow

Observed flow:

```text
interactive ordered workbook list
  -> pandas read_excel for each workbook
  -> dates and elapsed period from first workbook only
  -> 1,751 random hyperspherical-coordinate samples
  -> square coordinates to obtain non-negative weights
  -> static weighted sum of strategy Asset levels
  -> integer-truncated portfolio equity per row
  -> daily return series
  -> population daily standard deviation
  -> calendar-day CAGR
  -> running MDD
  -> retain samples with CAGR >= 0.543
  -> choose retained sample with minimum daily standard deviation
  -> truncate first n-1 weights to 3 decimals
  -> assign all rounding residual to the final asset
  -> re-evaluate the rounded portfolio for a plotted marker
```

The portfolio layer does not add transaction fees, slippage, leverage, or execution. Those effects, when present, are already embedded inside each input strategy equity curve.

The weights are static coefficients on strategy-equity curves. There is no portfolio-level periodic rebalancing.

### 32.4 Random sampler semantics

For cell 0:

- `Aa = np.arange(0, 1751)` supplies exactly 1,751 trials;
- Python `random.uniform` is used, not NumPy RNG;
- there is no `random.seed` call;
- the saved notebook contains no prior RNG state or selected output.

The code labels the construction an n-sphere method, but the angle draws are uniform rather than distributed for uniform spherical surface measure. After squaring coordinates, input order is therefore economically material.

For a four-input run, the source sampler's analytically derived expected weights are:

```text
input 1: 0.500
input 2: 0.250
input 3: 0.125
input 4: 0.125
```

This is a source-derived mathematical consequence, not a stored historical result. Reordering the same equity curves changes the candidate-weight distribution. The final three-decimal truncation adds another asymmetry because the final input receives the entire rounding residual.

### 32.5 Metric flow

Cell 0 uses:

- initial portfolio equity: `250000`;
- row 0: forced initial value only; weighted source equity begins at row index 1;
- portfolio equity: `int(sum(weight_i * source_asset_i))`;
- daily return: simple percentage change of integer-truncated portfolio equity;
- risk objective: population standard deviation, divisor `N`, with no annualization;
- CAGR period: `(last_date - first_date).days / 365`;
- CAGR: `(final_equity / 250000) ** (1 / Period) - 1`;
- MDD: running-peak percentage drawdown, new worst values rounded to two decimals;
- eligibility constraint: literal `CAGR >= 0.543`;
- objective among eligible candidates: minimum unannualized daily standard deviation.

MDD is reported but is not an optimization constraint or objective.

If no sampled candidate reaches the CAGR floor, `min(Dstdlist2)` raises because there is no fallback path.

### 32.6 Selected-weight representation mismatch

Two different weight vectors appear in the same source path:

1. `abcdList[minriskIndex]`: the full-precision squared-coordinate weights used when selecting the minimum-risk eligible sample;
2. `ABCDList`: first `n-1` weights truncated downward to three decimals, with the remaining mass assigned to the final weight.

The source re-evaluates and plots the rounded `ABCDList`, but the final diagnostic print still reports the original full-precision weights, original MDD, and original daily standard deviation. It does not re-check the `0.543` CAGR constraint after rounding.

Gate B treats this as observed inconsistency; Gate D has not yet classified it as compatibility behavior or a defect.

### 32.7 Non-primary variants

Cell 2 is not a reliable compatibility source:

- fixed three-coordinate generation is mixed with generic `n`;
- portfolio equity sums only `range(n-1)`;
- the stored/printed vector uses raw signed coordinates even though portfolio equity uses squared coordinates;
- threshold is `CAGR >= 0.29` and trial count is 751.

Cell 16 is also not a reliable compatibility source:

- 601 trials;
- hard-coded files;
- one KODEX 2nd-battery file is loaded twice under two variables;
- `HD` is loaded but unused;
- KODEX semiconductor is used twice in the weighted sum;
- source filenames mix 2022-01-03 and 2018-09-12 starts while rows are combined positionally;
- the referenced 2023-05-10 workbooks are absent from the archived Git revision.

These cells are experiment evidence, not the target's primary semantics.

### 32.8 Gate B conclusion

The role of target #16 is now clear: search over **static allocations across precomputed strategy-equity curves** subject to a minimum CAGR constraint, minimizing unannualized daily return volatility.

A faithful historical final-weight oracle is not available because:

- the exact historical ordered input list is not stored;
- the RNG seed/state is not stored;
- the primary cell has no saved output;
- input dates beyond endpoint evidence are not validated by the optimizer.

**Gate B: COMPLETE.**

Gate C must not invent a historical selected weight. The next baseline step should distinguish:
- immutable source characterization/invariants; and
- a deterministic representative replay using an explicitly recorded input set/order and seed, clearly labeled as source-derived characterization rather than a recovered historical run.


## 33. Target #16 renewal Gate E data flow — not yet Gate F validated

The new target-local renewal path is distinct from the as-is source flow in section 32:

```text
frozen normalized strategy equity input matrix
 -> explicitly typed PortfolioEquityCurve per ordered strategy
 -> strict matching date vectors / positive finite assets / common initial capital validation
 -> seeded, exchangeable Dirichlet(1,...,1) long-only candidates
 -> integer-truncated composite equity on each row after initialization
 -> adjacent daily simple returns / population std / shared calendar CAGR and MDD
 -> CAGR >= configured floor -> minimum daily std (first tie wins)
 -> one full-precision selected candidate and 338 row state points in the seed-0 fixture
```

No new I/O or runtime side effects occur in the core; CSV fixture loading remains in tests.
The source-form sampler and its rounded replay remain frozen under Gate C and are not runtime modes.
The path is **implemented, with executable Gate F regression pending**.

## 34. Target #16 Gate F data-flow validation state

The target-local calculation flow in section 33 is now covered by a **user-verified** complete
repository pytest run (`195 passed in 3.70s`) and clean Ruff on 2026-10-26.
The earlier Gate E pending statement describes the pre-validation state; this section records the
subsequent status. The source characterization path in section 32 remains separate and unchanged.
See `docs/validation.md` section 60.7 for validation detail.

## 35. Gate B–E cross-module test-only flow — KFAC and BTC breakout → portfolio search (2026-10-27)

**Evidence / boundary.** Read-only Gate B inspection of `main@6035ed0b742cbb247e42ea4c4d77cefc0db8a7cb` verified the complete `tests/fixtures/kfac/` and `tests/fixtures/volatility_breakout/` input/expected-equity CSV families: 2,087 aligned date rows from 2017-09-25 to 2023-06-12, 2,087 identical BTC closes, first capital 250,000 KRW, no duplicate dates or nonpositive/nonfinite frozen assets. Their individual final reference assets are 800,356.55 KRW (KFAC) and 971,838.5 KRW (breakout).

**Gate C reference.** Frozen strategy equities, not an archived historical multi-strategy execution, are the sources. A separately computed fixed 50:50 analytical composite under the existing integer truncation convention has first five assets `[250000, 250000, 258887, 254779, 255203]`, last asset `886097`, CAGR about `0.2478332333234472`, MDD `-50.21`. This reference is a check for the combining convention; it does **not** supply the seeded search's selected weight oracle.

**Gate D scope.** Reuse existing independently tested compatibility runners and the approved target-local seeded portfolio-search evaluator **unchanged**. A production orchestration adapter, actual half-funded trading simulation, generic multi-strategy engine, and altered portfolio-search defaults are outside approval. Use historical equity-curve analysis only.

**Gate E test-only implemented flow** (no production module calls another outside the test):

```text
tests/fixtures/kfac/input.csv -> load_kfac_csv -> run_kfac_backtest
  -> KFACResult.rows[date,equity] --------------------------\
                                                            |-> PortfolioEquityCurve×2
tests/fixtures/volatility_breakout/input.csv                |   -> run_constrained_portfolio_search
  -> load_volatility_breakout_csv -> run_volatility_breakout/
  -> VolatilityBreakoutResult.rows[date,equity]
```

The new `tests/test_kfac_volatility_portfolio_integration.py` packages both complete result curves in a pytest fixture and independently checks their full frozen-equity rows, exact date vectors and source initial capital. It then checks a frozen 50:50 arithmetic anchor, an expected `NoEligiblePortfolioError` at the **unchanged** default `cagr_floor=0.543` (default 1,751 sampled trials), and a successful deterministic test-only `seed=0`, `trials=32`, `cagr_floor=0.20` run. The successful selected path is replayed independently from frozen rows and the selected weights, including final asset, calendar CAGR, daily population std and MDD. The lower threshold is a testing device and not a recommended strategy criterion.

**Status:** Gate C reference defined; Gate D reuse/scope decision documented; Gate E test file implemented, Python compile check passed, exact Git blob identity established. Focused pytest against the complete repo, full pytest, Ruff, and Gate F user-local acceptance are **NOT YET VERIFIED**. See `docs/validation.md` section 62 and `docs/backtest-assumptions.md` section 27. This is not evidence of tradable combined-account returns, out-of-sample performance, or removal of KFAC same-close and breakout OHLC-path biases.
