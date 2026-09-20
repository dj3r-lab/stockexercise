# Data Flow

[한국어 버전](data-flow.ko.md)

## 1. Purpose and status

This document records observed end-to-end data lineage and state transitions for migration targets in the `stockexercise` renewal project.

Current status:

- **Legacy / as-is:** first migration target traced: `stockexercise-legacy/KFAC/백테스트.py` at legacy revision `7574aea6b09207b9704261338c3da10071d9cc95`.
- **Renewal / current:** the first legacy-compatible KFAC slice is implemented in `src/stockexercise/kfac.py` and `src/stockexercise/kfac_csv.py`.
- **Migration decision:** Gate D classification is recorded in `docs/migration/migration-map.md`; financially meaningful assumptions are recorded in `docs/backtest-assumptions.md`.
- **Validation:** Gate F complete. The complete local pytest suite passed (`8 passed in 0.55s`), including the 2,087-row / 500-trade full regression.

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
