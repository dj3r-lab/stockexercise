# Backtest Assumptions

[한국어 버전](backtest-assumptions.ko.md)

## 1. Scope and status

The sections below record the assumptions for individual backtests. Sections 1–13 cover KFAC. For the [runnable example](../examples/review_backtests.py), see §25 for SmallMT and §26.7 for portfolio sampling.

KFAC status

- migration target: `stockexercise-legacy/KFAC/백테스트.py`
- legacy revision: `7574aea6b09207b9704261338c3da10071d9cc95`
- Gate C reference: verified in `docs/validation.md`
- Gate D decision: first slice is a **legacy-compatible reimplementation**
- implementation status: **implemented and Gate F validated against the frozen compatibility baseline**

These assumptions define compatibility for the first KFAC slice. They are not automatically the project's future canonical live-trading model.

## 2. Data and calendar assumptions

The verified baseline input contains one row per calendar day from `20170925` through `20230612`.

For the compatibility slice:

- row order is chronological and must be explicit;
- duplicate dates are invalid input rather than silently resolved by first match;
- the verified fixture contains no missing calendar days;
- no timezone is encoded by the legacy worksheet;
- no exchange trading calendar is applied;
- no upstream adjustment or provider policy is known.

The unknown provider/timezone semantics remain limitations and must not be inferred.

## 3. Price and signal convention

The strategy feature is:

`SMA_t = mean(close_{t-4}, ..., close_t)`

with a five-row window.

Signal convention:

- BUY when `close_t >= SMA_t` and the portfolio is flat;
- SELL when `close_t < SMA_t` and BTC position is positive;
- only long/flat states are allowed;
- the entire BTC position is sold on a SELL event.

Warm-up convention:

- the first four rows are not signal-valid;
- no trade is permitted before the first complete five-row SMA.

The renewal implementation should represent warm-up validity explicitly rather than relying on a numeric zero sentinel, while preserving the same outcome.

## 4. Execution timing and price

For the legacy-compatible slice, the same row's `close` is used for:

- signal evaluation;
- BUY execution;
- SELL execution;
- mark-to-market valuation.

This convention is preserved solely for regression compatibility.

It may be optimistic or look-ahead-sensitive depending on the intended real-world order timing. The project has **not** yet approved same-close execution as the future canonical execution policy. A more realistic execution rule is deferred to a separate migration decision.

## 5. Transaction costs and market frictions

Compatibility fee:

`F = 0.0005`

Application:

- BUY cash decrement: `trade_notional * (1 + F)`;
- SELL cash increment: `BTC_units * close * (1 - F)`.

The compatibility slice assumes zero additional:

- bid/ask spread;
- slippage;
- market impact;
- financing cost;
- borrow cost.

No shorting or leverage is permitted.

These omissions are historical simplifications, not claims about live execution quality.

## 6. Capital and position sizing

Baseline configuration:

- initial cash: `250000`;
- fixed BUY notional: `100000`.

The BUY notional does not scale with current portfolio equity.

For the compatibility slice these values must be explicit configuration rather than hidden constants, but the baseline values and behavior remain unchanged.

## 7. Portfolio accounting

State consists of cash and BTC units.

BUY:

`cash <- cash - 100000 * (1 + F)`

`BTC <- 100000 / close`

SELL:

`cash <- cash + BTC * close * (1 - F)`

`BTC <- 0`

Row equity:

`equity = round(cash + BTC * close, 2)`

Open BTC, when present, is marked to the same row's close.

The legacy algorithm does not force liquidation on the final row and does not deduct a hypothetical final exit fee from an open ending position. The verified Gate C baseline happens to end flat.

## 8. Numerical precision and rounding

The compatibility slice preserves legacy numerical behavior needed for the verified baseline:

- cash and BTC state remain floating-point values;
- displayed/stored row equity is rounded to two decimal places;
- the rounded equity value is the value used by the running drawdown calculation.

A future project-wide precision/accounting policy may replace this rule only through an explicit migration decision and validation baseline.

## 9. Drawdown convention

A running peak is tracked over the rounded equity series.

Per-row drawdown:

`100 * (equity - running_peak) / running_peak`

MDD is the most negative observed drawdown percentage, rounded to two decimals when a new worst value is recorded.

Verified baseline MDD:

`-14.48%`

## 10. CAGR convention

Elapsed time:

`period_years = (last_date - first_date).days / 365`

CAGR:

`(final_equity / initial_cash) ** (1 / period_years) - 1`

Verified baseline:

`0.2258095453047788`

No benchmark or risk-free rate enters the legacy CAGR calculation.

## 11. Output compatibility

Core compatibility is defined by financial values, not by legacy presentation side effects.

The first renewal slice must reproduce:

- representative SMA values;
- BUY/SELL event dates and prices;
- cash/BTC state at representative transitions;
- the full 2,087-row equity path;
- final equity `800356.55`;
- CAGR `0.2258095453047788`;
- MDD `-14.48%`.

The reusable core is not required to reproduce:

- a machine-specific working directory;
- mandatory console formatting;
- mandatory interactive plotting;
- mandatory Excel persistence;
- implicit pandas index output.

## 12. Known limitations and deferred policy

The following remain unresolved:

- original data provider;
- source timezone convention;
- historical dependency versions;
- whether same-close execution was deliberate;
- future canonical execution timing;
- future project-wide monetary precision/rounding policy.

Those unknowns do not block legacy compatibility because the inspected semantics and reference output are reproducible. They do limit claims about realism and live-trading applicability.


## 13. Current renewal implementation

The compatibility slice is now implemented in:

- `src/stockexercise/kfac.py`
  - `KFACConfig`
  - `KFACPrice`
  - `run_kfac_backtest`
  - row/trade/result state objects
- `src/stockexercise/kfac_csv.py`
  - normalized `Date,close` CSV input adapter

The implementation does not change the financial assumptions in this document. Same-row close execution, fees, fixed notional, floating-point cash/BTC state, two-decimal row equity, and the legacy CAGR/MDD conventions are preserved.

The normalized input boundary explicitly rejects duplicate or non-monotonic dates. This is a Gate D REDESIGN item that does not affect the verified baseline result.

The complete local pytest suite passed (`8 passed in 0.55s`), including the full 2,087-row / 500-trade regression. The compatibility assumptions in this document are therefore validated for the first KFAC slice.


## 14. BTC volatility-breakout compatibility assumptions

Status:

- Gate B as-is trace: complete;
- Gate C baseline: verified for `k=0.2`;
- Gate D migration decision: complete;
- Gate E implementation: implemented;
- Gate F validation: **complete — 17 pytest tests passed and Ruff passed**.

The first renewal slice for this target is explicitly a **legacy-compatibility slice**. These assumptions are not automatically the future canonical execution or venue rules.

### 14.1 Input

The compatibility slice uses normalized positive integer-KRW OHLC rows with strictly increasing unique dates.

The frozen regression configuration uses:

- initial cash = `250000`;
- fee = `0.0005`;
- `k = 0.2`;
- dates 2017-09-25 through 2023-06-12.

### 14.2 Warm-up and signal

The first two rows remain cash-only.

From row 2 onward:

```text
target_raw = current_open + k * (previous_high - previous_low)
target = legacy Goal() downward grid truncation
entry iff current_high > target
```

The strict inequality is preserved for compatibility.

### 14.3 Legacy price and quantity rules

The compatibility slice preserves:

- `AP()` legacy price-step table;
- `Goal()` downward truncation;
- `MinimumOrder(current_open)` quantity-step rule based on `5000 / price`.

These are historical rules. They must not be described as current exchange rules unless separately verified.

### 14.4 Execution and holding period

If BTC is carried from the previous row, it is sold at the current open with the sell fee before evaluating the current day's breakout.

Same-day re-entry is allowed.

If the breakout condition is true, the strategy enters using the legacy target-cost and quantity-step convention and marks the position at the current close.

This defines an ordinary holding interval from entry-day target crossing to next-row open liquidation.

The final row is not forcibly liquidated. The verified baseline ends with an open BTC position of `0.0285`.

### 14.5 Numerical compatibility

The following source semantics are baseline-sensitive and must be preserved in the compatibility implementation:

- `LGoal = int((1 + Decimal(F)) * goal)`;
- BTC quantity flooring to the legacy quantity step;
- integer cash truncation after `Decimal(Lbudget) * Decimal(LGoal)`;
- integer sell-proceeds truncation.

Gate C demonstrated that replacing these with ordinary floating-point multiplication can cause integer-KRW divergence over a long path.

The implementation may encapsulate these rules behind clearer helpers, but it must reproduce the verified baseline.

### 14.6 Equity and metrics

Volatility-breakout equity is not rounded to two decimal places before metric calculation.

The compatibility slice should use shared CAGR and running-peak drawdown functions only if they preserve both existing KFAC behavior and the volatility-breakout baseline.

Shared metrics must consume each strategy's already-produced equity path; they must not impose a shared equity-rounding policy.

### 14.7 Deferred policies

The following remain explicitly deferred:

- future canonical intraday fill/execution model;
- future canonical exchange tick-size policy;
- future canonical minimum-order/quantity-precision policy;
- project-wide monetary precision/rounding policy;
- generic shared execution/accounting engine;
- optional benchmark/reporting layer.

These deferred items do not block the compatibility implementation.

## 15. Inverse ETF compatibility assumptions

### 15.1 Input and chronology

The frozen inverse fixture contains 400 aligned rows spanning the 99-row KOSPI
lookback plus 301 trading rows. The stored fixture is reverse chronological, but
the renewal CSV adapter normalizes it to strictly increasing unique dates before
the core runs.

The compatibility core consumes only:

- date;
- inverse ETF open;
- inverse ETF close;
- KOSPI open;
- KOSPI close.

KOSPI Small and KOSDAQ Small moving-average values are not runtime strategy
inputs because Gate B proved those calculations are dead in the selected cell.

### 15.2 Signal compatibility

The legacy variable named `PMA100` is preserved as:

`sum(previous 99 KOSPI closes) + current KOSPI open / 100`

and is **not** treated as a conventional 100-observation moving average.

The BUY condition also uses current-day KOSPI close in its denominator while
execution is modeled at current-day inverse open. This is acknowledged
look-ahead-dependent legacy behavior and is preserved only for historical
compatibility.

A corrected moving-average formula and causal signal/execution timing are
deferred to a separately validated strategy.

### 15.3 Execution, sizing, and costs

Compatibility assumptions:

- initial cash: KRW 5,000,000;
- BUY price: inverse open + KRW 5 when open < 5,000, otherwise + KRW 10;
- SELL price: inverse open - KRW 5 when open < 5,000, otherwise - KRW 10;
- quantity: whole shares via integer flooring of cash / adjusted BUY price;
- explicit transaction fee: none;
- no partial-fill, volume, financing, borrow, or market-impact model.

The +/-5/10 rule is a frozen legacy execution convention, not a verified current
market tick/spread rule.

### 15.4 Legacy counter state

The source `HOLDINGLENGTH` variable is preserved under the non-misleading
renewal name `legacy_counter`.

It is not interpreted as actual days in position:

- it increments while flat on HOLD;
- it increments when a BUY signal cannot purchase one share;
- a successful BUY does not reset it;
- SELL resets it to zero.

Redefining this state as true holding duration is deferred.

### 15.5 Equity and final state

Daily equity is:

`equity = cash + stock * inverse_close`

The final row is not forcibly liquidated. The validated compatibility baseline
ends with:

- cash: `1,650`;
- stock: `1,010`;
- equity / POCKET: `5,501,100`;
- OUTPUTRATE: `10.022%`.

### 15.6 Validation and deferred policy

The full inverse state regression covers 301 rows with BUY 88 / SELL 44 / HOLD
169. Current repository validation passed:

```text
26 passed in 0.24s
All checks passed!
```

Corrected PMA100, causal timing, true holding duration, and a canonical
spread/slippage/tick policy remain deferred and require new explicit baselines.

## 16. Bidirectional breakout compatibility assumptions

### 16.1 Input contract

The compatibility path consumes the frozen normalized 4,717-row leverage/inverse OHLC fixture in strictly increasing unique-date order. The archived synthetic product values are historical inputs, not reconstructed market data.

The two source skip dates, 2004-01-02 and 2004-01-05, remain part of the compatibility contract.

### 16.2 Signal semantics

Both products use `k=0.5` and integer-truncated OHLC values.

The inverse fields are not corrected: the frozen input has inverse high below inverse low on every populated row, so the inverse previous-day range is always negative.

When both products satisfy their breakout conditions, LONG has priority because the source uses `if ... elif`. This affects 48 frozen rows.

### 16.3 Execution and bar-path semantics

A carried position is liquidated on the next row at integer-truncated current-day low less `F=0.00153`, after which the same daily bar may generate a new breakout entry.

This is a compatibility rule with unresolved intraday bar-path ambiguity. It must not be presented as a causal/live-executable model.

### 16.4 Decimal/accounting semantics

The compatibility implementation must use an explicit local Decimal context equivalent to Python's default precision 28 and ROUND_HALF_EVEN.

Quantity uses `int(Decimal(budget) / Decimal(entry_price))`. Once values become sufficiently large, precision-28 rounding differs from exact integer flooring. The frozen path contains 431 negative residual-cash events and compatibility code must allow them.

A corrected non-negative-cash sizing policy is deferred.

### 16.5 Equity and metrics

End-of-row equity marks the selected position at integer-truncated current close. The final position is not forcibly liquidated.

The legacy running-peak MDD target is `-38.78%`. Shared `running_peak_mdd` may be used only if the full regression proves exact compatibility.

The source CAGR hard-codes `2.01` years. Compatibility reporting may expose this only under an explicit legacy name. Correct calendar-span CAGR belongs to a separate corrected/reporting path.

### 16.6 Deferred corrections

Deferred:
- corrected/reinterpreted inverse high-low semantics;
- causal liquidation/fill timing;
- intraday simultaneous-trigger ordering;
- exact-integer/non-negative-cash accounting;
- correct calendar CAGR;
- upstream reconstruction of the synthetic product series;
- generic execution/accounting or multi-series alignment engines.

### 16.7 Validation status

The bidirectional compatibility assumptions above are now validated by the
complete current repository suite:

```text
37 passed in 0.43s
All checks passed!
```

The 4,717-row full regression confirms the frozen state path, including 48
LONG-priority simultaneous triggers, 431 negative residual-cash events,
Decimal precision-28 behavior, final state, legacy MDD `-38.78%`, and legacy
CAGR reporting. These validated compatibility assumptions are not approval of
the deferred corrected/live-oriented alternatives.


## 17. Fifth-target observed assumptions — fixed 50:50 quant/USD path

This section records **Gate B observed legacy behavior only** for code cell 0 of
`실험용/달러+퀀트 백테스트_코드만.ipynb`. It is not yet a Gate D migration
decision and does not imply that suspicious accounting behavior should be
preserved.

### 17.1 Initial state and consumed inputs

- initial portfolio value: KRW 50,000,000;
- nominal initial split: KRW 25,000,000 quant sleeve / KRW 25,000,000 FX sleeve;
- FX fee constant: `F = 0.00175`;
- quant sleeve driver: archived `총자산` series;
- archived `남은 현금` is assigned to `TDC` but is not used by the selected cell;
- FX state: integer USD units `D` plus residual KRW `W`.

The loop is driven by the 3,897 quant-account dates. Every quant date has an FX
row, so no interpolation or forward-fill is performed.

### 17.2 FX initialization and marking

USD is not purchased on 2007-01-02. On 2007-01-03 the source buys integer USD at
`(1 + F) * current FX open` and retains residual KRW. The FX sleeve is then
marked using current FX close. Later monthly/intra-month paths integer-truncate
`DMA`.

### 17.3 Monthly rebalance timing

The source derives the month from `str(date)[4:-2]`. A rebalance occurs on the
first available quant-data row after a month transition when
`previous_month < current_month` or `previous_month + current_month == 13`.
There are 189 such transitions: 123 USD-buy branches and 66 USD-sell branches.

### 17.4 Quant-sleeve scaling

The selected cell does not reconstruct the underlying quant positions. At a
month transition it rescales the 50% target by the current quant-account return
relative to the previous month's final `총자산`. Intra-month it rescales the
month-start quant sleeve by current `총자산 / month-start 총자산`. Both
calculations are integer-truncated.

### 17.5 Residual-KRW behavior

The sell-side rebalance formula subtracts the FX fee from residual KRW. Under the
literal source path, `W` first becomes negative on 2008-12-01 and is negative on
2,188 rows. The final residual is approximately `-224,341.878429...` KRW.

Gate B does **not** classify this as correct, erroneous, or required for
compatibility. That decision belongs to Gate D after a Gate C source-derived
baseline is frozen.

### 17.6 Source reporting

The replayed source path ends on 2022-10-07 with:

```text
SMA = 436,851,266 KRW
DMA = 428,638,384 KRW
D = 302,974 USD
W = -224,341.878429... KRW
Asset = 865,489,650 KRW
MDD = -6.35%
```

Source CAGR uses a hard-coded `15.76`-year exponent. The active date span is
5,757 days, approximately 15.76180698 years at 365.25 days/year, so `15.76` is
numerically consistent with the active span to about 0.66 day. The author's
intent is undocumented.

No compatibility assumption in this section is approved yet. Gate C is next.


## 18. Fifth-target approved compatibility assumptions

Gate D approves the following assumptions **only for the named
`usd_quant_50_50` legacy-compatibility slice**.

### 18.1 Input and alignment contract

- normalized FX input: date/open/close;
- normalized quant input: date/total asset;
- dates must be strictly increasing and unique within each input;
- every quant date must have an FX row;
- extra FX dates are permitted and ignored by the state loop;
- no interpolation or forward-fill;
- initial quant dates must match the frozen 2007-01-02 / 2007-01-03
  compatibility boundary.

Machine-specific source paths, pandas loading, and CP949 handling are not part
of the renewal core.

### 18.2 Portfolio state semantics

Compatibility config preserves:

- initial asset KRW 50,000,000;
- nominal quant/FX split 50:50;
- FX fee `0.00175`;
- integer USD holdings;
- binary64 residual KRW;
- current-close FX marking;
- source integer truncation.

The quant sleeve is an exogenous equity sleeve driven by archived `TotalAsset`;
the selected cell does not reconstruct underlying quant holdings or cash.

### 18.3 Rebalance semantics

A rebalance occurs on the first quant-data row whose calendar `(year, month)`
differs from the previous quant row. This is the approved reimplementation of
the source's brittle string/month-list mechanism and must reproduce all 189
frozen rebalance events.

USD buy and sell formulas, including `ceil` on sell quantity and fee treatment,
are preserved in the compatibility path. Negative residual KRW is allowed there
because it is frozen behavior and no intended corrected rule has been proven.

### 18.4 Numerical and metric semantics

Python binary64 `float`, `int`, and `math.ceil` semantics are part of this
compatibility boundary. A Decimal or exact-rational rewrite is not approved.

Final MDD should reuse shared `running_peak_mdd` when the full regression proves
the frozen `-6.35%` result. The source CAGR remains explicit
`legacy_cagr(years=15.76)`; canonical calendar CAGR is deferred.

For regression, event/integer fields are exact. Floating state fields use
`pytest.approx(rel=0, abs=1e-8)`, which is intentionally tight enough to detect
changed arithmetic/order while allowing insignificant binary64 representation
noise.

### 18.5 Deferred corrected behavior

Deferred outside the compatibility slice:

- non-negative/economically reconciled FX cash-transfer accounting;
- a canonical calendar-span CAGR for this portfolio;
- a generic portfolio/rebalancing/execution/FX-accounting abstraction;
- any reinterpretation of the 50:50 monthly process beyond the frozen source
  semantics.

These require separate evidence and, where results change, a separate baseline.


## 19. Sixth-target observed assumptions — ETF volatility breakout

This section records **Gate B observed behavior only** for KODEX semiconductor
ETF full-period `k=0.2`, notebook cell 2. No Gate D compatibility decision is
made here.

Observed source assumptions:

- initial capital KRW 250,000;
- `ETF='네'`, fee `F=0.0000420870`, sell tax `FS=0`;
- no zero OHLC rows in the representative input;
- ETF price step is 5 KRW in every legacy price band;
- breakout range uses previous-row high/low and `k=0.2`;
- trigger uses strict `current_high > goal`;
- purchase target is three 5-KRW ticks above the rounded trigger goal before
  fee/truncation;
- position size is whole shares using Decimal-based division and integer
  truncation;
- every carried long is liquidated at the next row's open before any same-row
  re-entry;
- when current open equals current high, liquidation uses
  `open - 10 KRW` as the price basis before fee;
- end-of-row equity marks any newly entered position at current close;
- final position is not force-liquidated;
- period years use elapsed days divided by 365;
- archived output broadcasts final CAGR and MDD scalars to every output row.

Observed full-path counts/results:

- 4,181 rows;
- entries 2,559;
- actual held-position next-row exits 2,558;
- same-row exit/re-entry 1,579;
- held-position `open == high` penalty exits 493;
- final holdings 61,095 shares, cash 25,599 KRW;
- final Asset 1,808,437,599 KRW;
- source CAGR 0.6907810985258158;
- source MDD -19.53%;
- archived Asset row mismatch count under literal replay: 0.

These are characterization facts, not approved future semantics.


## 20. Sixth-target approved compatibility assumptions

Gate D approves the following **only for the named ETF volatility-breakout
legacy-compatibility slice**.

### 20.1 Input contract

Normalized input fields:

```text
Date,Open,High,Low,Close
```

Approved behavior:

- strictly increasing unique dates;
- integer OHLC values;
- source-compatible zero-open / previous-zero-open guards remain representable;
- Volume and the unnamed Excel index are not runtime inputs.

### 20.2 Signal and price-grid semantics

- first two rows are warm-up/INIT;
- breakout range is previous-row `High - Low`;
- trigger goal starts from current Open plus `k * previous_range`;
- `k=0.2` default;
- ETF price step is 5 KRW under the observed legacy ETF mode;
- goal is floored to the legacy 5-KRW grid;
- entry price basis is goal plus 3 ticks (+15 KRW) before fee/truncation;
- trigger uses strict `High > Goal`;
- current-open and previous-open zero guards are preserved.

### 20.3 Execution/accounting semantics

- initial cash 250,000 KRW;
- fee rate 0.000042087;
- sell tax 0;
- whole-share quantity;
- source Decimal/float/int operation ordering is compatibility material;
- a held long is liquidated at the next row before entry evaluation;
- liquidation normally uses current Open less fee;
- when current Open equals current High, compatibility liquidation uses
  `Open - 10 KRW` before fee;
- same-row re-entry is allowed after liquidation;
- entered holdings are marked at current Close at end of row;
- final open position is not force-liquidated.

The `Open == High` penalty is not approved as canonical future execution. It is
only approved for this compatibility slice.

### 20.4 Metrics and comparison semantics

- final CAGR uses existing shared `calendar_cagr` (elapsed days / 365);
- final MDD uses existing shared `running_peak_mdd`;
- buy-and-hold comparison uses first/last Close with the same calendar CAGR
  convention and is returned as a summary;
- historical per-row broadcast of scalar CAGR/MDD is not preserved.

### 20.5 Architecture boundary

Approved reuse:

- `stockexercise.metrics.calendar_cagr`;
- `stockexercise.metrics.running_peak_mdd`.

Not approved for extraction/reuse in Gate E:

- BTC execution/accounting state machine;
- generic OHLC runtime model;
- generic volatility-breakout signal framework;
- generic benchmark engine;
- generic execution/accounting engine.

These remain deferred until materially identical responsibilities appear in
additional concrete cases.

### 20.6 Regression contract

The 4,181-row Gate C state fixture is the compatibility source of truth for
Gate E/F.

Exact row fields:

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

Summary requirements:

- entries 2,559;
- actual held-position exits 2,558;
- same-row exit/re-entry 1,579;
- `open == high` penalty exits 493;
- final cash 25,599 KRW;
- final holdings 61,095;
- final Asset 1,808,437,599 KRW;
- MDD -19.53%;
- CAGR 0.6907810985258158.

No tolerance weakening is authorized for row-level integer state.

## 21. Seventh-target observed assumptions — TradingView strategy-4 accounting/analytics

Status: **Gate B/C evidence only. No compatibility decision has been approved.**

Observed legacy boundary:

- input to this artifact is already-computed daily account state:
  `Date / position event / cash / BTC units / BTC price`;
- upstream market-data acquisition, signal generation, exact execution-price
  sourcing, and position-sizing logic are not present as formulas in the selected
  workbook and remain outside the current baseline;
- the active accounting/analytics period is 2017-01-01 through 2023-02-15
  (2,237 rows);
- the workbook also contains 105 trailing date-only rows through 2023-05-31.

Observed analytics semantics:

```text
Asset             = Cash + BTC * BTCPrice
RunningPeak       = running MAX(Asset)
DrawdownPercent   = 100 * (Asset - RunningPeak) / RunningPeak
RunningMDDPercent = running MIN(DrawdownPercent)
```

Observed position-state characteristics:

- LONG 172 / CLOSE 171 / NONE 1,894;
- LONG and CLOSE events alternate;
- no-event rows keep cash and BTC unchanged;
- positive BTC holdings are multiples of 0.05 BTC.

Inferred but **not verified as an executable contract**:

- most trade-state transitions are consistent with 0.05% buy and sell fees;
- most entries are consistent with using available cash and a 0.05-BTC quantity
  step;
- exceptions exist, so exact execution-price and sizing semantics remain unknown.

Observed legacy reporting CAGR:

```text
(F2236 / F2)^(1 / 6.01) - 1 = 0.8417149507
```

This formula references the 2023-02-13 Asset rather than the final active
2023-02-15 Asset and hard-codes the annualization period. Gate C freezes this
reporting behavior as evidence; Gate D must decide whether to preserve, correct,
redesign, or drop it.

## 22. Seventh-target approved migration assumptions

Gate D approves the following only for the named
`tradingview_strategy4_accounting_analytics` slice.

### 22.1 Normalized state input

Runtime input is normalized to:

```text
Date, Event, Cash, BTC, BTCPrice
```

The compatibility boundary starts from stored account state. No market-data,
signal, execution, fee, or sizing reconstruction occurs in this slice.

Dates must be strictly increasing and unique. Event values are
`LONG/CLOSE/NONE`. Numeric fields must be finite, BTC is non-negative, and
BTCPrice is positive. The 105 trailing date-only legacy rows and corrupted CSV
action encodings are not runtime semantics.

### 22.2 Preserved accounting/analytics semantics

The row path preserves:

```text
Asset                 = Cash + BTC * BTCPrice
RunningPeak           = running MAX(Asset)
DrawdownPercent       = 100 * (Asset - RunningPeak) / RunningPeak
RunningMDDPercent     = running MIN(DrawdownPercent)
```

These values are calculated with ordinary Python binary64 `float` operations in
the same straightforward dependency order. No row rounding is introduced.

The existing shared `running_peak_mdd` API is not the runtime implementation for
this path because it returns a rounded final summary rather than the frozen
unrounded row sequence.

### 22.3 Corrected CAGR reporting

The legacy workbook CAGR is a verified stale reporting formula:

```text
(F2236 / F2)^(1 / 6.01) - 1 = 0.8417149507
```

It references 2023-02-13 although active state continues through 2023-02-15 and
uses a hard-coded period rather than the active date span.

The renewal slice intentionally fixes that reporting defect while preserving the
role of a summary CAGR. It uses the existing shared:

```text
calendar_cagr(first Asset, last Asset, first Date, last Date)
```

with the frozen active state:

```text
999.5 -> 39224.196
2017-01-01 -> 2023-02-15
CAGR = 0.8203877816202603
```

The legacy value remains in Gate C metadata for auditability and must not be
returned as the canonical renewal CAGR.

### 22.4 Deferred upstream semantics

Explicitly deferred:

- market-data provenance used to create the stored state;
- TradingView symbol/timeframe/provider configuration;
- signal-generation rule;
- execution-price source;
- fee rule;
- quantity-sizing rule;
- any generic strategy/execution/accounting reconstruction.

Observed 0.05% fee-like transitions and 0.05-BTC quantity increments are not
promoted into production assumptions because exceptions exist.

### 22.5 Numerical regression contract

Gate E must reproduce all 2,237 frozen analytics rows.

Per-row tolerance is fixed at:

```text
pytest.approx(rel=0, abs=1e-9)
```

for Asset, RunningPeak, DrawdownPercent, and RunningMDDPercent. Gate C observed a
maximum replay residual below `5e-10`, so this tolerance covers source
serialization noise without permitting materially different arithmetic.

Corrected canonical CAGR uses `abs=1e-12`.

No production implementation may relax these thresholds or modify the fixture in
order to pass regression.


## 23. Eleventh-target approved compatibility assumptions

Gate D approves the following assumptions **only for the named
`usd_quant_inverse_volatility` legacy-compatibility slice**.

### 23.1 Naming and scope

The legacy notebook labels code cell 8 `리스크패리티`, but the executable
formula is a two-sleeve inverse-volatility allocation:

```text
quant_weight = std_fx / (std_quant + std_fx)
fx_weight    = 1 - quant_weight
```

No covariance matrix, correlation term, or general equal-risk-contribution solver
is present. Renewal therefore uses explicit inverse-volatility terminology and
does not claim general risk-parity compatibility.

### 23.2 Input and alignment contract

The slice reuses the fifth-target normalized inputs:

- FX: date/open/close;
- quant: date/total asset;
- strictly increasing unique dates;
- every quant date requires an exact FX row;
- extra FX-only dates are permitted and ignored;
- no interpolation or forward-fill;
- frozen 2007-01-02 / 2007-01-03 compatibility initialization boundary.

Machine-specific paths, pandas notebook loading, and raw-source encoding details
are outside the core.

### 23.3 Previous-month volatility contract

At the first available quant row of each new calendar month, the allocation
policy uses adjacent return pairs from the previous calendar month.

Quant return:

```text
(TotalAsset[t] - TotalAsset[t-1]) / TotalAsset[t-1]
```

FX return:

```text
(FXClose[t] - FXClose[t-1]) / FXClose[t-1]
```

FX returns are sampled on the same quant-account dates. The source's
reverse/current-first binary64 accumulation order is preserved.

Volatility uses population standard deviation:

```text
sqrt(sum((r - mean_r)^2) / N)
```

A missing/empty previous-month window is invalid renewal input. If both sleeve
volatilities are zero, allocation is undefined and the renewal compatibility
core must fail loudly. A single zero-volatility sleeve is permitted when the
sum is positive and naturally produces a boundary weight.

### 23.4 Dynamic allocation and monthly ordering

The approved compatibility weights are:

```text
a = std_fx / (std_quant + std_fx)
b = 1 - a
```

where `a` is the quant-sleeve weight and `b` is the FX-sleeve weight.

The exact source ordering is financially material and preserved:

1. calculate previous-month volatilities and new weights;
2. decide the USD trade using pre-rebalance `SMA` / `DMA` and the new weights;
3. apply integer USD quantity / fee / residual-KRW arithmetic;
4. rescale the quant sleeve using the current archived quant-account return and
   the new quant weight;
5. mark the FX sleeve using current FX close.

A rebalance remains the first available quant-data row whose calendar
`(year, month)` differs from the previous quant row.

### 23.5 Portfolio/accounting compatibility

The slice preserves:

- initial asset KRW 50,000,000;
- nominal initial 50:50 state;
- FX fee `0.00175`;
- exogenous archived `TotalAsset` quant sleeve;
- integer USD holdings;
- Python binary64 residual KRW;
- Python `int` / `math.ceil` operation order;
- current-close FX marking;
- source month-start and intra-month quant rescaling;
- negative residual KRW.

Negative residual KRW is suspicious but is not corrected inside the compatibility
slice because the intended corrected accounting rule is not evidenced. Gate C
freezes 3,835 negative-residual rows.

Corrected/non-negative FX cash-transfer accounting remains a separate,
intentionally incompatible future path.

### 23.6 Metrics and reporting

Final running-peak MDD may reuse shared `running_peak_mdd` after regression
confirms the frozen `-6.04%` result. Row-level running peak and worst-MDD fields
remain target-specific regression evidence.

The source-form CAGR is preserved only as explicit legacy reporting:

```text
(final_asset / 50_000_000) ** (1 / 15.76) - 1
```

Frozen Gate C result:

```text
legacy_cagr = 0.18196112182709445
```

A canonical calendar CAGR remains deferred.

Cell 8's daily return standard deviation is preserved as a target-local,
source-derived **population** standard deviation over the produced Asset path:

```text
0.004545056085639903
```

The separate hard-coded cell-5 `RiskParity` daily std
`0.004544486213524228` is not executable compatibility. It remains
secondary/unverifiable historical evidence; regression tolerance must not be
widened to match it.

### 23.7 Dropped source-only behavior

The renewal runtime does not reproduce:

- unused `random` import;
- NumPy/Matplotlib imports not needed by state calculation;
- dead `TDC = TD["남은 현금"]` state;
- reporting-only `MonthlyEarningRateList` and unused annual mean/std lists;
- per-row print statements;
- plot side effects;
- notebook cell execution mechanics.

### 23.8 Shared-abstraction boundary

Gate D breadth survey found strong common accounting structure across legacy
cells 0/6/7/8, while cell 10 adds materially different FX market-timing state.

Approved reuse for the initial eleventh Gate E slice:

- existing normalized FX/quant input types/contracts;
- exact-date alignment semantics;
- existing shared final running-peak MDD metric.

Not approved inside the initial Gate E slice:

- generic portfolio engine;
- generic execution engine;
- generic rebalancing engine;
- generic FX-accounting engine;
- refactoring the already validated fifth-slice core into a shared accounting
  kernel.

After the eleventh implementation passes full regression and Gate F, a separate
behavior-preserving abstraction review may extract only policy-independent
behavior proven identical across the fifth and eleventh renewal implementations.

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

Gate E must preserve this frozen financial path except for explicitly approved
structural redesigns above.


## 24. Twelfth-target approved compatibility assumptions — momentum-score quant/USD

Gate D approves the following assumptions **only for the named `usd_quant_momentum_score` legacy-compatibility slice**.

### 24.1 Input and alignment

The slice reuses the same normalized FX/quant input contract as the fifth and eleventh slices:

- FX: date/open/close;
- quant: date/total asset;
- strictly increasing unique dates;
- every quant date requires an exact FX row;
- extra FX-only rows are permitted and ignored;
- no interpolation or forward-fill;
- frozen 2007-01-02 / 2007-01-03 initialization boundary.

### 24.2 Monthly momentum-score policy

At the first available quant row of each new calendar month, append:

```text
1 + (SMA_end - SMA_begin) / SMA_begin
```

as the monthly quant-sleeve gross return.

With fewer than 12 monthly observations, the quant weight remains 0.5.

With 12 or more observations, calculate current-first trailing cumulative gross returns for horizons 1..12 months. Each horizon receives flag 1 when cumulative gross return is at least 1, otherwise 0.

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

Raw score 0 does not occur in the frozen historical path, but the explicit source branch is preserved as compatibility semantics and covered by a focused constructed test.

### 24.3 Monthly accounting order

The financially material source ordering is preserved:

1. compute monthly score and new quant/FX weights;
2. decide the USD trade using pre-rebalance SMA/DMA and new weights;
3. recompute `1 - fx_weight` inside trade arithmetic rather than substituting the stored quant weight;
4. apply FX fee 0.00175, integer USD, Python `int` / `ceil`, and residual-KRW arithmetic;
5. rescale the quant sleeve using current archived quant TotalAsset return and the new quant weight;
6. mark the FX sleeve using current FX close.

Negative residual KRW is preserved for compatibility and is not silently clamped or corrected.

### 24.4 Warm-up, calendar, and source mechanics

- rebalance on the first quant-data row whose calendar `(year, month)` differs from the previous quant row;
- redesign string slicing / MonthList mechanics as date-aware transitions while preserving outcomes;
- do not reproduce machine-specific paths, pandas notebook loading, or print/plot side effects;
- drop dead TDC state and unused annual mean/std bookkeeping.

### 24.5 Metrics

Final running-peak MDD reuses shared `running_peak_mdd`.

The source-form CAGR is preserved only as explicit legacy reporting:

```text
(final_asset / 50_000_000) ** (1 / 15.76) - 1
```

Frozen value:

```text
legacy CAGR = 0.3093112519046879
```

Daily return population standard deviation includes the source's initial Asset list value of 50,000,000 before the first output row. Because the first output row is also 50,000,000, the population includes one initial zero return.

Frozen value:

```text
daily population std = 0.00625807662553407
```

Omitting that initial zero return would produce approximately `0.006258854443712557`, which is not source-compatible.

Canonical calendar CAGR remains deferred.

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

Gate F approves the policy-independent fifth/eleventh/twelfth quant/USD accounting transition as a narrow future refactor candidate. It is not extracted inside this slice.

Any later refactor must use all three frozen oracles simultaneously and keep the following outside the shared kernel:

- fixed / inverse-volatility / momentum-score allocation policy;
- policy-specific history/statistics;
- corrected/non-negative cash accounting;
- canonical CAGR;
- generic project-wide execution/portfolio semantics.


## 25. Fifteenth-target corrected assumptions — SmallMT dollar market timing

Gate D classifies the fifteenth target as **KEEP WITH FIX**.

Preserved semantics: 50:50 quant/USD role, fee 0.00175, 2007-01-02/03 initialization, exact date alignment, SmallMT `RemainingCount == 0` entry signal, -3% entry-DMA stop, -3.5% running-DMA stop, current-open execution/current-close marking, and source-form legacy reporting metrics.

Approved corrections:

1. **New-entry stop deferral.** A position opened on the current row is not stop-eligible until a later row. A position already held at row start retains the source's previous-mark DMA stop timing.
2. **Long-only monthly sell fallback.** If the legacy monthly sell quantity would exceed USD holdings, do not short USD. Use non-negative residual KRW first, then sell at most the USD actually held. Rescale the quant sleeve from the actual transferred value.

The existing shared `usd_quant_accounting` compatibility kernel is not changed, because its legacy behavior is already part of validated fifth/eleventh/twelfth/fourteenth compatibility slices.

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


Capping the USD sale does not guarantee sufficient KRW. The [corrected reference](../tests/fixtures/usd_quant_smallmt/expected_corrected_states.csv) and the current run both show a negative KRW balance on 2017-10-10 and 2017-10-11 (−4,244.12 KRW each day) and 2022-07-01 (−13,574.67 KRW). These are two sales and one carry-over day. Amounts are rounded for display. A fully cash-funded implementation would need a separate rule for these shortfalls.

## 26. Sixteenth-target observed assumptions — portfolio random-search optimizer

Sections 26.1–26.6 record the historical behavior. Section 26.7 describes the accepted redesign.

### 26.1 Portfolio meaning

- the input objects are precomputed strategy-equity curves, not raw security returns;
- every candidate is a static capital allocation across those curves;
- the portfolio layer applies no additional fees, slippage, financing, leverage, or rebalance schedule;
- source-level execution costs remain embedded in the input equity curves;
- initial portfolio equity is hard-coded to 250,000 KRW.

### 26.2 Input/alignment assumptions

- `Date` comes only from the first workbook;
- portfolio values use the third positional column of each dataframe, expected to be `Asset`;
- row index, not date key, aligns inputs;
- no duplicate-date, missing-date, equal-length, or equal-calendar validation exists;
- a shorter later workbook fails by positional access;
- a longer later workbook is silently truncated to the first workbook's length;
- equal length with different dates silently combines different dates;
- input order is semantically material.

### 26.3 Random search assumptions

- 1,751 samples;
- Python `random.uniform`;
- no explicit seed;
- no saved RNG state;
- squared hyperspherical coordinates make weights non-negative and sum to approximately one;
- the sampling distribution is not permutation-invariant.

For four inputs, source-form expected candidate weights are 0.5 / 0.25 / 0.125 / 0.125 by input position. This is analytically derived from the code and must not be mistaken for a historical selected portfolio.

### 26.4 Objective and constraints

- eligibility requires `CAGR >= 0.543`;
- risk objective is unannualized population standard deviation of daily simple returns;
- MDD is diagnostic only;
- no turnover, covariance matrix, Sharpe ratio, or explicit mean-variance solver is used;
- no candidate means an uncaught empty-list/minimum failure.

### 26.5 Numerical/output assumptions

- composite equity is integer-truncated every row;
- elapsed years use calendar days / 365;
- MDD records new worst drawdowns rounded to two decimals;
- selected full-precision weights are later transformed to a three-decimal displayed/replayed vector;
- first `n-1` weights are downward-truncated and the final input receives the residual;
- source does not re-enforce the CAGR floor after that rounding;
- source does not persist optimizer results to a file.

### 26.6 Environment evidence

Archived notebook metadata identifies Python 3.9.13 / `python3` ipykernel. Exact pandas, NumPy, Plotly, and Python-random process state are not recorded.


### 26.7 Gate D approved renewal assumptions

The sixteenth target is **not** a legacy-compatible selected-portfolio reproduction. Gate C is retained as
source characterization, while Gate D approves the following renewal semantics:

- long-only static weights on the simplex;
- explicit seeded stochastic search;
- exchangeable Dirichlet(1, ..., 1) candidate sampling implemented with standard-library exponential
  transforms;
- exact common-calendar validation across all input equity curves;
- all curves must start from the configured common initial asset;
- source integer truncation of composite equity after the initial row;
- source daily-simple-return population standard deviation as the constrained risk objective;
- calendar-day / 365 CAGR and shared running-peak MDD;
- full-precision selected weights are the only financial weight vector;
- no post-selection three-decimal truncation/replay;
- explicit failure when no sampled candidate satisfies the CAGR floor.

The Gate C source-form sampler and rounded replay remain historical characterization evidence, not renewal
production semantics.

The redesigned search still does not claim optimality beyond the sampled candidate set. It is a reproducible
constrained random search, not a convex/global optimizer.

## 27. KFAC/breakout analytical equity composition — approved test-only boundary (2026-10-27)

The added cross-module **test** passes existing KFAC and BTC volatility-breakout end-of-row equity values to the *existing* target-local `PortfolioEquityCurve` search; it does not modify either strategy's financial behavior or introduce live/account-level rebalancing. KFAC forms a signal using the current close and executes at that same close (legacy compatibility). Breakout uses the previous range, the current open and intraday `high > target` condition, with next-row open liquidation. Each strategy has its own sizing and fee/rounding rules.

For fixed `w_i ≥ 0` and `Σw_i=1`, the existing evaluator computes `A_0=250000` and `A_t=int(Σw_i·E_(i,t))` for `t≥1`, on the **same exact 2,087-date vector**. The integer conversion and first-row initialization are **preserved existing search semantics**, not newly approved portfolio accounting. The date span is 2017-09-25 to 2023-06-12. The frozen final strategy assets are 800,356.55 and 971,838.5 KRW. Accordingly all long-only blended terminal assets are ≤971,838.5, hence calendar CAGR ≤0.2681637426495731, strictly below the production default floor `0.543`. `NoEligiblePortfolioError` at the default threshold is correct, not a defect. A test-only `cagr_floor=0.20` with seed 0 and 32 trials checks the eligible deterministic path without altering production defaults.

**Financial limitations:** weighted already-backtested full-capital equities do not prove the same payoff as re-running KFAC's fixed 100,000 KRW notional and breakout's stepwise position sizing on actual funded subaccounts. Portfolio-level cash allocation, rebalancing trades and additional fees/slippage/impact are absent. Both curves use the *same* underlying BTC price series. The selected sampled weights and reported metrics use the same historical interval, so optimization is in-sample and may overfit. Unknown source provider/timestamp provenance and legacy timing assumptions remain unresolved. This is retrospective analytical composition, **not** a tradable multi-strategy portfolio backtest.
