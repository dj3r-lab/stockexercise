# Migration Map

[한국어 버전](migration-map.ko.md)

## 1. Purpose and scope

This document is the canonical migration-decision/status map for the `stockexercise` renewal project.

The first classified target is:

- legacy source: `stockexercise-legacy/KFAC/백테스트.py`
- legacy revision: `7574aea6b09207b9704261338c3da10071d9cc95`
- verified baseline: `docs/validation.md`
- Gate D scope: define the first **legacy-compatible KFAC vertical slice** that can be implemented and regression-tested without silently changing financially meaningful behavior.

The first slice is a compatibility migration, not an endorsement of every legacy assumption as the future canonical trading model. A later change may intentionally replace a preserved assumption, but such a change must be recorded as a new migration decision and, when financially or behaviorally meaningful, as an intentional legacy deviation.

## 2. Decision rule for the first slice

For the first KFAC renewal slice:

1. Preserve financially meaningful behavior needed to reproduce the verified Gate C baseline.
2. Replace machine-specific paths, hidden global state, inefficient lookup structure, and mixed I/O/reporting responsibilities without changing the baseline result.
3. Make ambiguous or risky legacy assumptions explicit rather than presenting them as realistic trading assumptions.
4. Do not design a generalized execution framework before a second concrete use case justifies one.
5. Keep the future canonical execution-timing model separate from the compatibility slice.

## 3. KFAC migration decisions

| Legacy component / behavior | Evidence | Classification | Planned destination | Compatibility impact | Validation method | Rationale | Status |
|---|---|---|---|---|---|---|---|
| Machine-specific `os.chdir(.../stockexercise/KFAC)` | Legacy source | **DROP** | None; caller/data boundary supplies input explicitly | No financial impact | Run from repository-independent working directory | Personal absolute paths are not part of strategy semantics | dropped |
| Excel file loading coupled directly to backtest | Legacy source + verified input workbook | **REDESIGN** | Data-adapter boundary; exact module path chosen in Gate E | I/O interface changes; input values must remain identical | Load frozen fixture and compare normalized values/checksum-backed source identity | Separate I/O from reusable calculation path | implemented — normalized CSV adapter |
| Implicit row-order / duplicate-date behavior and repeated `.iloc[0]` lookup | Legacy source + verified fixture has unique strictly increasing dates | **REDESIGN** | Normalized data boundary with explicit ordering/uniqueness contract | Invalid/ambiguous inputs may fail instead of silently using first match; verified baseline unaffected | Positive fixture test plus negative tests for duplicate/non-monotonic/missing required data | Silent ambiguity is unsafe; current baseline already satisfies the stricter contract | implemented |
| 5-row rolling mean of `close` | Legacy source + Gate C intermediate reproduction | **KEEP SEMANTICS / REIMPLEMENT** | Factor/signal calculation | Compatible | Compare representative SMA values and full regression output | Core strategy feature is reproducible and economically meaningful | implemented |
| Warm-up: no trade until 5-row SMA exists | Legacy source + Gate C warm-up reproduction | **KEEP SEMANTICS / REIMPLEMENT** | Factor/signal calculation using explicit validity rather than numeric-zero sentinel | Compatible | First four rows flat; first valid SMA and first trade match baseline | Preserve outcome while removing sentinel coupling | implemented |
| Buy when `close >= sma`; sell when `close < sma` | Legacy source + Gate C trade reproduction | **KEEP SEMANTICS / REIMPLEMENT** | Strategy signal rule | Compatible | Trade-event dates/directions and 500 total events match baseline | This is the defining KFAC rule in the inspected script | implemented |
| Long/flat only; buy only while flat; sell entire position | Legacy source | **KEEP SEMANTICS / REIMPLEMENT** | Strategy + execution/accounting state transition | Compatible | Position state and trade events match baseline | Preserve historical position-state semantics | implemented |
| Initial cash `250000` and fixed trade notional `100000` | Legacy source + Gate C reproduction | **KEEP SEMANTICS / REIMPLEMENT** | Explicit KFAC configuration consumed by execution/accounting | Compatible for baseline parameters | Baseline final state and representative trade cash/BTC states | Preserve semantics but remove hidden constants from calculation logic | implemented |
| Buy/sell fee `F = 0.0005` on notional/proceeds | Legacy source + Gate C reproduction | **KEEP SEMANTICS / REIMPLEMENT** | Explicit KFAC cost configuration in execution/accounting | Compatible | Representative trade cash states and full equity regression | Fee materially affects PnL and is fully reproducible | implemented |
| No spread, slippage, market impact, borrow, financing, shorting, or leverage | Legacy source | **KEEP SEMANTICS / REIMPLEMENT** for compatibility slice | Explicit compatibility assumptions at execution/accounting boundary | Compatible; not a live-trading realism claim | Baseline regression under zero additional costs/exposures | Required to reproduce baseline; limitations must remain explicit | implemented |
| Same-row `close` used for signal, execution, and mark-to-market | Legacy source + Gate C reproduction | **KEEP SEMANTICS / REIMPLEMENT** for compatibility slice | KFAC compatibility execution rule | Compatible but potentially optimistic/look-ahead-sensitive | Exact trade dates/prices and 2,087-row equity regression | Changing timing now would destroy the frozen comparison; preservation does not endorse it as canonical | implemented |
| Future canonical execution timing beyond KFAC compatibility mode | Legacy ambiguity; no approved target timing | **DEFER** | Future execution-policy decision | Future intentional incompatibility likely | Requires separate baseline/experiment after timing rule is approved | Evidence does not determine whether next-open, next-close, MOC, or another convention is intended | deferred |
| Cash/BTC accounting; mark open BTC to current close; no forced final liquidation | Legacy source + Gate C reproduction | **KEEP SEMANTICS / REIMPLEMENT** | Execution + portfolio accounting | Compatible | Representative cash/BTC states, final position, full equity regression | Financially meaningful and reproducible; final baseline happens to be flat | implemented |
| Equity rounded to 2 decimals before storage and MDD tracking | Legacy source + Gate C reproduction | **KEEP SEMANTICS / REIMPLEMENT** for compatibility slice | Compatibility accounting/metrics path | Compatible; future precision policy may intentionally differ | Exact `Asset` and MDD row comparison | Baseline depends on this numerical convention; changing it belongs in a later explicit deviation | implemented |
| Running MDD convention | Legacy source + Gate C reproduction | **KEEP SEMANTICS / REIMPLEMENT** | Metrics | Compatible | Final MDD `-14.48%` plus representative worst-drawdown state | Reproducible reference metric | implemented |
| CAGR = `(final_equity / 250000) ** (1 / ((last-first).days/365)) - 1` | Legacy source + Gate C reproduction | **KEEP SEMANTICS / REIMPLEMENT** | Metrics | Compatible | CAGR equals `0.2258095453047788` within documented tolerance | Reproducible reference metric; alternative annualization conventions are not silently substituted | implemented |
| Global mutable state and per-date DataFrame filtering inside signal functions | Legacy source | **REDESIGN** | Pure/sequential calculation with explicit inputs/state | Financial output intended compatible | Full baseline regression and representative intermediate-state comparison | Improves testability and removes hidden state without changing semantics | implemented |
| Result workbook shape: pandas index + per-row `Date/Asset/CAGR/MDD` with repeated summary metrics | Legacy source + verified output workbook | **REDESIGN** | Core result separates time-series state from summary metrics; reporting adapter may materialize a legacy-comparable table | Core API intentionally changes; financial values remain comparable | Compare equity path and summary metrics to verified workbook | Repeated summary values and implicit pandas index are persistence artifacts, not core domain state | implemented |
| Mandatory Excel write, console print, and `plt.show()` inside backtest script | Legacy source | **REDESIGN** | Optional reporting/presentation boundary outside reusable core | Side-effect behavior intentionally changes; financial result unaffected | Core can execute headlessly; reporting tested separately when implemented | Calculation should not require filesystem/GUI side effects | implemented in core; optional reporting not implemented |
| Existing PNG artifacts whose provenance is not established by inspected script | KFAC directory + source has no `savefig` | **DEFER** | None for first slice | None for first-slice financial compatibility | No Gate E acceptance requirement | Evidence is insufficient to attribute them to this source path | deferred |
| Unused `FS`, unused imports, unused `date = []`, and similar dead local state | Legacy source | **DROP** | None | No financial impact | Static review plus unchanged regression output | Demonstrably unused by the active inspected path | dropped |

## 4. Compatibility boundary

For the first KFAC vertical slice, **compatibility means**:

- the frozen input identified in `docs/validation.md` produces the same 2,087-row equity path;
- representative SMA values and trade events match;
- all 250 BUY and 250 SELL events match in date and execution price;
- final cash/BTC state matches;
- final equity is `800356.55`;
- CAGR is `0.2258095453047788`;
- MDD is `-14.48%`.

The following are **not** required for core compatibility:

- the machine-specific working directory;
- global-variable structure;
- repeated DataFrame lookup implementation;
- implicit pandas index persistence;
- mandatory Excel write;
- console text formatting;
- interactive matplotlib display.

## 5. Gate E acceptance evidence

The first implementation slice should not be considered validated merely because final CAGR/MDD match. The planned acceptance path is:

1. deterministic fixture derived from or tied to the verified KFAC input;
2. unit checks for 5-row SMA and warm-up behavior;
3. signal/trade-event checks around representative transitions;
4. accounting checks for buy fee, sell fee, cash, BTC units, and equity;
5. metric checks for MDD and CAGR;
6. full 2,087-row regression against the verified Gate C reference output;
7. explicit confirmation that no intentional financial deviation was introduced.

Exact module/file names and test-file names belong to Gate E design and are not fixed by this migration map.

## 6. Deferred decisions

The most material deferred decision is the **future canonical execution-timing convention**. The legacy-compatible slice will preserve same-row close execution solely to make the historical result reproducible.

Before any future strategy result is presented as a more realistic or live-oriented backtest, the project must separately decide and document the signal timestamp and executable price/timing convention. That later decision may require `docs/migration/legacy-deviations.md` / `.ko.md`, updated backtest assumptions, and a new validation baseline.

## 7. Gate D / Gate E / Gate F status

**Gate D decisions, Gate E implementation, and Gate F validation are complete for the first legacy-compatible KFAC migration slice.**

Current renewal implementation:
- `src/stockexercise/kfac.py`: compatibility backtest core;
- `src/stockexercise/kfac_csv.py`: normalized CSV input adapter;
- `tests/fixtures/kfac/`: deterministic regression fixtures derived from the verified legacy input/output;
- `tests/test_kfac*.py`: unit and full-regression tests.

The complete local pytest suite was reported as `8 passed in 0.55s`. The suite includes the full 2,087-row / 500-trade regression test, so the first KFAC slice is now validated against the frozen Gate C baseline.

Future canonical execution timing remains deferred and is not changed by this compatibility validation.


## 8. Second target — complete through Gate G

The next Gate B target is the **BTC volatility-breakout backtest path** in
`실험용/변동성돌파/변동성 돌파.ipynb` at legacy revision
`7574aea6b09207b9704261338c3da10071d9cc95`.

Initial inspection/configuration scope:

- source: the notebook code cell labeled `BTC ver`;
- input candidate: `실험용/변동성돌파/KRW-BTC_20230613.xlsx`;
- input Git blob: `db2c9ff361f5e972e7d8b016deed028652c2a600`;
- representative parameter: `k = 0.2`;
- candidate stored output:
  `KRW-BTC_20230613_Asset_20170925-20230612_k=0.2.xlsx`;
- candidate output Git blob:
  `142dd587019eea8adf40818a94a70ff7d3b554bd`.

This target is complete through Gates B/C/D/E/F/G. The `k=0.2` stored workbook is the verified regression reference, and the renewal implementation plus shared-metric extraction have passed final regression validation. Choosing `k=0.2` remains a representative compatibility configuration, not a parameter endorsement or optimization result.


## 9. BTC volatility-breakout Gate D migration decisions

### 9.1 Decision rule for the second slice

The second implementation slice will again be a **legacy-compatible migration first**.

Gate C has shown that the stored `k=0.2` output is reproducible, including numerical behavior that depends on Python `Decimal(float)` plus integer truncation. Therefore financially material behavior required by the frozen baseline is preserved in the compatibility path even when a cleaner or more realistic convention could be chosen.

The second use case is also the first point at which reuse may be evidence-based. Only behavior genuinely shared by KFAC and volatility breakout should be extracted. In particular:

- **shared metrics are now justified** because both targets use the same calendar-day CAGR formula and the same running-peak drawdown formula once each strategy's own equity series has been produced;
- **shared execution/accounting is not yet justified** because KFAC and volatility breakout have materially different sizing, holding-period, execution-price, rounding, and final-position semantics.

### 9.2 Classification

| Legacy component / behavior | Classification | Planned treatment | Compatibility / rationale | Status |
|---|---|---|---|---|
| Notebook parameter/input prompts and direct Excel loading | **REDESIGN** | Explicit config + normalized OHLC input adapter/fixture | I/O is not strategy semantics; exact frozen values remain reproducible | implemented / validated |
| Implicit row order / no duplicate-date validation | **REDESIGN** | Explicit strictly increasing unique-date input contract | Verified baseline already satisfies stricter contract | implemented / validated |
| Repeated `int(...)` conversion of OHLC | **REDESIGN** | Normalize BTC OHLC as positive integer-KRW values at input boundary | Verified input is integer-valued; remove hidden coercion from calculation core | implemented / validated |
| Initial cash `250000` | **KEEP SEMANTICS / REIMPLEMENT** | Explicit configuration | Financially material baseline parameter | implemented / validated |
| Breakout parameter `k` with representative baseline `0.2` | **KEEP SEMANTICS / REIMPLEMENT** | Explicit strategy parameter; fixture uses `0.2` | `0.2` is compatibility configuration, not an optimized recommendation | implemented / validated |
| First two rows remain cash; first trading/benchmark initialization occurs on row 2 | **KEEP SEMANTICS / REIMPLEMENT** for compatibility slice | Explicit warm-up rule | Baseline depends on it; source intent is unclear, so do not silently reduce warm-up to one row | implemented / validated |
| Previous-row range `k * (high[-1] - low[-1])` | **KEEP SEMANTICS / REIMPLEMENT** | Strategy signal calculation | Defining volatility-breakout feature | implemented / validated |
| `AP()` price-band table | **KEEP SEMANTICS / REIMPLEMENT** for compatibility slice | Explicit legacy price-step helper with boundary tests | Baseline BTC path uses 1,000 KRW step; external exchange-rule meaning/version remains unverified | implemented / validated |
| Future canonical exchange tick-size policy | **DEFER** | Separate market-microstructure policy later | Legacy table must not be presented as current exchange truth without external verification | deferred |
| `Goal()` downward truncation to the active price grid | **KEEP SEMANTICS / REIMPLEMENT** | Pure target-price helper | Directly affects entries and baseline | implemented / validated |
| Strict entry condition `high > goal` | **KEEP SEMANTICS / REIMPLEMENT** for compatibility slice | Preserve strict inequality | Changing to `>=` can change trades; intent cannot be inferred safely | implemented / validated |
| Daily OHLC crossing assumption: full-day high determines fill at target | **KEEP SEMANTICS / REIMPLEMENT** for compatibility slice | Explicit compatibility execution rule | Needed for frozen result; not a claim of realistic intraday execution | implemented / validated |
| Future canonical intraday/execution-fill model | **DEFER** | Separate execution-policy decision | OHLC alone cannot establish queue/path/fill realism | deferred |
| Start-of-day liquidation of carried BTC at current open less 0.05% sell fee | **KEEP SEMANTICS / REIMPLEMENT** | Strategy-specific execution/accounting | Defines overnight holding interval and baseline PnL | implemented / validated |
| Same-day re-entry after start-of-day liquidation | **KEEP SEMANTICS / REIMPLEMENT** | Strategy-specific state transition | Baseline contains this behavior | implemented / validated |
| `current_open == current_high` special liquidation branch with `0 * tick` adjustment | **DROP** | Remove branch; use ordinary liquidation price | Numerically identical in inspected source, so no compatibility effect | dropped |
| Zero-open / previous-zero-open fallback branches | **REDESIGN** | Reject non-positive required OHLC values at normalized BTC input boundary | Frozen BTC input has no zero OHLC; fail-fast is safer than preserving unreachable ambiguity | implemented / validated |
| Fee `F = 0.0005` | **KEEP SEMANTICS / REIMPLEMENT** | Explicit cost configuration | Material and reproducible | implemented / validated |
| `FS = 0` additional sell-cost variable | **DROP** | No separate compatibility parameter | It is fixed at zero and has no effect; future slippage/impact should be modeled explicitly | dropped |
| `MinimumOrder(current_open)` quantity-step formula based on `5000 / price` | **KEEP SEMANTICS / REIMPLEMENT** for compatibility slice | Explicit legacy quantity-step helper with branch tests | Material to position sizing; external interpretation remains unknown | implemented / validated |
| Future canonical minimum-order / quantity-precision rules | **DEFER** | Separate venue-rule policy later | Legacy formula is evidence of historical behavior, not verified current venue policy | deferred |
| Fee-adjusted integer `LGoal = int((1 + Decimal(F)) * goal)` | **KEEP SEMANTICS / REIMPLEMENT** | Encapsulated legacy-compatibility helper preserving exact float-to-Decimal truncation | Gate C proved ordinary float arithmetic diverges by integer KRW over time | implemented / validated |
| BTC quantity flooring to `MinimumOrder` step and residual-cash calculation | **KEEP SEMANTICS / REIMPLEMENT** | Strategy-specific sizing/accounting | Material and fully baseline-sensitive | implemented / validated |
| `Decimal(Lbudget) * Decimal(LGoal)` then integer cash truncation | **KEEP SEMANTICS / REIMPLEMENT** | Same explicit compatibility numerical helper/policy | Required for row-by-row reproduction | implemented / validated |
| Future project-wide monetary precision / rounding model | **DEFER** | Separate numerical/accounting policy | KFAC and volatility breakout already demonstrate different precision paths | deferred |
| No spread, slippage, impact, financing, borrow, shorting, or leverage | **KEEP SEMANTICS / REIMPLEMENT** for compatibility slice | Explicit limitations | Needed for regression; not a realism claim | implemented / validated |
| Equity = residual cash + BTC marked at same-row close, without KFAC-style 2-decimal rounding | **KEEP SEMANTICS / REIMPLEMENT** | Strategy-specific portfolio state | Baseline depends on unrounded equity path | implemented / validated |
| Final open BTC position; no forced final liquidation or hypothetical exit fee | **KEEP SEMANTICS / REIMPLEMENT** for compatibility slice | Preserve open ending state | Baseline ends with 0.0285 BTC and no final liquidation | implemented / validated |
| Calendar-day CAGR formula shared with KFAC | **REDESIGN — EXTRACT SHARED** | Shared metrics function operating on final/initial equity and dates | Second independent target confirms identical formula | implemented / validated |
| Running-peak drawdown formula shared with KFAC | **REDESIGN — EXTRACT SHARED** | Shared drawdown metric consumes strategy-produced equity series; metric itself rounds reported worst drawdown to 2 decimals | Common formula is reusable, while each strategy keeps its own equity precision rules | implemented / validated |
| Generic shared execution/accounting engine across KFAC and volatility breakout | **DEFER** | Keep strategy-specific execution/accounting in second slice | Two targets differ materially; current evidence does not support a safe generic engine | deferred |
| Plotted Buy-and-Hold account curve | **REDESIGN** | Optional explicitly named benchmark/reporting helper, outside strategy core | Useful analysis output but not persisted regression reference | deferred for first Gate E slice |
| Separately printed close-to-close Buy-and-Hold CAGR | **REDESIGN** | If retained, expose under a distinct name from the account-curve benchmark | Legacy source contains two different benchmark definitions; they must not be silently conflated | deferred for first Gate E slice |
| Mandatory plotting, Malgun Gothic setup, console printing, Excel write | **REDESIGN** | Optional presentation/reporting boundary | Core must execute headlessly | implemented / validated |
| `MonthList`, `date`, `Ibudget`, unused imports and equivalent dead state | **DROP** | None | No active financial effect | dropped |

### 9.3 Compatibility boundary for Gate E/F

The first volatility-breakout renewal slice is compatible when the frozen `k=0.2` fixture reproduces:

- 2,087 dates and strategy equity values within the Gate C tolerance;
- 1,491 entry events;
- 1,490 next-row liquidation events;
- representative target, `LGoal`, quantity-step, cash, BTC, and equity states;
- final cash `1157`;
- final BTC `0.0285`;
- final equity `971838.5`;
- CAGR `0.2681637426495731`;
- MDD `-66.79`.

The optional benchmark curves/console reporting are not required for the first core compatibility slice.

### 9.4 Gate E implementation direction

The smallest coherent implementation should:

1. add a volatility-breakout-specific normalized OHLC/config/result path;
2. implement the legacy target/tick/quantity/numerical helpers explicitly;
3. keep execution and portfolio accounting strategy-specific;
4. extract only the now-evidenced shared CAGR and drawdown metrics from KFAC without changing KFAC results;
5. add deterministic volatility-breakout fixtures and tests tied to the verified Gate C reference;
6. run both KFAC and volatility-breakout regression suites after shared-metric extraction.

**Gate D is complete for the BTC volatility-breakout `k=0.2` compatibility slice.**

### 9.5 Gate E implementation status

**Gate E implementation is complete for the `k=0.2` compatibility slice.**

Implemented:

- `src/stockexercise/volatility_breakout.py`: strategy-specific compatibility core;
- `src/stockexercise/volatility_breakout_csv.py`: normalized OHLC CSV adapter;
- `src/stockexercise/metrics.py`: shared calendar CAGR and running-peak MDD;
- `src/stockexercise/kfac.py`: minimally refactored to use the shared metrics;
- `tests/fixtures/volatility_breakout/`: deterministic input/equity fixtures and provenance;
- `tests/test_metrics.py`, `tests/test_volatility_breakout*.py`: unit and regression tests.

No generic execution/accounting engine was introduced.

Gate F is complete. The final repository validation passed all 17 pytest tests and Ruff, confirming both KFAC and volatility-breakout compatibility after shared-metric extraction.

### 9.6 Gate F validation status

**Gate F is complete for the `k=0.2` compatibility slice.**

Final user-local checks after Ruff cleanup:

```text
17 passed
All checks passed!
```

This confirms both full regression suites after shared-metric extraction and a clean Ruff quality gate.

Validated compatibility evidence includes:

- KFAC frozen baseline unchanged;
- volatility-breakout 2,087-row equity baseline reproduced;
- 1,491 entries and 1,490 next-row liquidations;
- final cash `1157`, BTC `0.0285`, equity `971838.5`;
- CAGR `0.2681637426495731`;
- MDD `-66.79`;
- shared CAGR/MDD functions accepted by both migrated strategy paths.

The next stage is Gate G documentation and handoff. Deferred canonical execution/venue/precision decisions remain deferred.

## 10. Third selected target — inverse ETF backtest cell 1

The next Gate B target is **code cell 2 of
`stockexercise-legacy/실험용/인버스 백테스트.ipynb`** at legacy revision
`7574aea6b09207b9704261338c3da10071d9cc95`.

Why this target:

- it is a deterministic local-data backtest rather than a live web-scraping utility;
- the notebook stores a candidate final result (`POCKET=5,501,100`,
  `OUTPUTRATE=10.022%`);
- it adds multi-series date alignment, inverse-ETF whole-share trading,
  holding-duration state, moving-average filters, and explicit buy/sell price
  adjustments without jumping immediately to the much larger USD+quant family;
- it can test whether a third strategy justifies any further shared data/alignment
  or portfolio boundary beyond the already-shared metrics.

Initial source dependencies referenced by the cell:

- `인버스 가격.csv` — blob `2df2fa794bb0ee34eb86d13ed203759c4561f1dc`;
- `KOSPI Small Sized 내역.csv` — blob `6da3c27db2a871725691c1ae7eafa5f485379787`;
- `KOSDAQ Small 내역.csv` — blob `7c78ac287b8cc8dec6719483d5397dd47a3cab53`;
- source text references root-level `코스피지수 내역.csv`, but no file exists at that exact archived path.

A candidate file with matching column family and date coverage exists at
`코인전략/코스피지수 내역.csv` (blob
`26a0e70d9711d93e17ccfc0d3229cf34a9b5fa21`). Its **content is now accepted as the Gate C reproducing KOSPI input** because it reproduces all 301 stored notebook states exactly. The original root-path/file identity remains unverified.

Gate B established zero date mismatches across the 400-row dependency window and documented the selected cell's exact state transitions. Gate C then froze deterministic fixtures under `tests/fixtures/inverse_etf/` and reproduced all 301 stored daily states with zero mismatches, including final `POCKET=5,501,100` and `OUTPUTRATE=10.022%`.

Current status: **complete through Gate G**.

The migration classification is recorded below.

## 11. Inverse ETF Gate D migration decisions

### 11.1 Decision rule for the third slice

The third implementation slice remains **legacy-compatible first**.

Gate C proved that the selected notebook state sequence is exactly reproducible from archived content. Therefore financially material behavior required for the frozen 301-row baseline is preserved in the compatibility path unless it can be removed or structurally improved with zero financial effect.

This does not endorse suspicious legacy behavior as economically correct. The compatibility path may preserve known look-ahead and anomalous state arithmetic solely to reproduce the historical result. Any corrected or live-oriented strategy must use a separately documented baseline.

### 11.2 Classification

| Legacy component / behavior | Classification | Planned treatment | Compatibility / rationale | Status |
|---|---|---|---|---|
| Hard-coded local CSV paths and direct pandas loading | **REDESIGN** | Normalized explicit input adapter/fixture | File-system layout is not strategy semantics | implemented |
| Implicit same-row multi-series alignment | **REDESIGN** | Explicit date-keyed/aligned input contract; reject missing, duplicate, or mismatched required dates | Gate C verified 400/400 required dates already align, so stricter validation can preserve the baseline | implemented |
| KOSPI Small 3/5/10-row MA calculations | **DROP** | Do not implement in compatibility core | Computed but never consumed by an active condition | implemented |
| KOSDAQ Small 3/5/10-row MA calculations | **DROP** | Do not implement; retain only date/calendar information actually needed | Price MA values are dead; dates only act as the legacy loop/calendar anchor | implemented |
| KOSPI Small price series as a runtime strategy dependency | **DROP** | Exclude from compatibility execution core | Its only active use is dead MA computation | implemented |
| Legacy `PMA100 = sum(99 closes) + open/100` arithmetic | **KEEP SEMANTICS / REIMPLEMENT** for compatibility slice | Implement explicitly under a legacy-specific name; do not call it a conventional 100-day moving average | Financially material and required for the frozen baseline; intended formula cannot be proven | implemented |
| Corrected conventional 100-observation moving average | **DEFER** | Separate intentional-deviation strategy/baseline if later desired | Replacing PMA100 now would silently change trades and invalidate Gate C | deferred |
| BUY gap expression using current-day KOSPI close in the denominator | **KEEP SEMANTICS / REIMPLEMENT** for compatibility slice | Preserve exact formula and mark it as look-ahead-dependent | Required for baseline reproduction; current close is unavailable at current open | implemented |
| Future causal signal/execution timing | **DEFER** | Separate backtest-timing policy and new validation baseline | Compatibility result must not be presented as a realistic executable strategy | deferred |
| Initial cash `5,000,000` KRW | **KEEP SEMANTICS / REIMPLEMENT** | Explicit config/default for compatibility fixture | Material baseline parameter | implemented |
| Whole-share sizing via `int(CASH / adjusted_open)` | **KEEP SEMANTICS / REIMPLEMENT** | Explicit integer-share sizing | Directly determines position and residual cash | implemented |
| BUY execution at inverse open + KRW 5 below 5,000 / + KRW 10 otherwise | **KEEP SEMANTICS / REIMPLEMENT** for compatibility slice | Explicit legacy buy-price adjustment helper with boundary tests | Financially material; external slippage/tick interpretation is unverified | implemented |
| SELL execution at inverse open - KRW 5 below 5,000 / - KRW 10 otherwise | **KEEP SEMANTICS / REIMPLEMENT** for compatibility slice | Explicit legacy sell-price adjustment helper with boundary tests | Financially material; external slippage/tick interpretation is unverified | implemented |
| Future canonical spread/slippage/tick model | **DEFER** | Separate execution-cost policy | Legacy +/-5/10 rule is historical behavior, not verified market truth | deferred |
| Exact `HOLDINGLENGTH` counter behavior | **KEEP SEMANTICS / REIMPLEMENT** for compatibility slice | Preserve transitions under an explicit legacy-state name rather than interpreting it as true holding days | Counter increments while flat/failed BUY and is not reset by successful BUY; baseline depends on this behavior | implemented |
| Redefining `HOLDINGLENGTH` as actual days-in-position | **DEFER** | Separate corrected state model and baseline | Intent cannot be recovered safely and a semantic change can alter exits | deferred |
| Commented-out stop-loss block | **DROP** | Do not implement in compatibility core | Inactive in the selected source cell and has zero Gate C effect | implemented |
| Explicit transaction fee | **KEEP SEMANTICS: none** | Do not add a fee to the compatibility core | Adding a fee would alter the frozen baseline; +/-5/10 execution adjustment remains separate | implemented |
| Daily mark-to-market `POCKET = CASH + STOCK * inverse_close` | **KEEP SEMANTICS / REIMPLEMENT** | Explicit portfolio-equity calculation | Defines all stored daily equity values | implemented |
| Final open position retained and marked at close | **KEEP SEMANTICS / REIMPLEMENT** | Do not force liquidation on the final row | Required for final `POCKET=5,501,100` | implemented |
| Notebook console printing and exploratory presentation code | **DROP / REDESIGN** | Core returns structured result; optional reporting remains outside strategy logic | Presentation is not financial semantics | implemented |
| Unused imports / unused OHLC columns | **DROP** | Omit from compatibility core/input contract | No active financial effect | implemented |

### 11.3 Compatibility boundary for Gate E/F

The inverse ETF compatibility slice is accepted when the implementation reproduces the frozen Gate C reference:

- 301 chronological daily states;
- action sequence: BUY 88, SELL 44, HOLD 169;
- daily inverse open/close reference values;
- cash, integer share count, and POCKET for every row;
- exact legacy counter state where recorded in the fixture;
- final cash `1,650`;
- final stock `1,010`;
- final POCKET `5,501,100`;
- final OUTPUTRATE `10.022%`.

Explicit date alignment and removal of dead calculations are not financial deviations because Gate C proves zero effect on the selected baseline.

### 11.4 Third-use-case abstraction review

The third target does **not** justify a generic execution/accounting engine. KFAC, volatility breakout, and inverse ETF have materially different position sizing, execution, fee, holding, and final-position semantics.

A generic multi-series alignment abstraction is also **not yet justified** from one multi-series strategy. Gate E should implement the smallest inverse-specific normalized/aligned input boundary and revisit reuse only after another concrete multi-series use case appears.

### 11.5 Gate E implementation direction

The smallest coherent Gate E slice should:

1. add an inverse-ETF-specific normalized input model/adapter with explicit unique-date alignment;
2. implement the exact legacy PMA100 arithmetic and BUY/SELL signal formulas;
3. implement whole-share sizing and +/-5/10 open-price adjustments explicitly;
4. preserve exact legacy counter transitions under a non-misleading compatibility name;
5. omit dead small-index MA computations, inactive stop-loss code, unused columns, and notebook presentation;
6. add unit tests for price-adjustment boundaries, counter transitions, PMA100 arithmetic, and look-ahead-dependent signal cases;
7. add a full 301-row regression against `tests/fixtures/inverse_etf/expected_states.csv`;
8. rerun existing KFAC and volatility-breakout tests.

No shared execution/accounting abstraction should be introduced in this slice.

### 11.6 Gate D conclusion

**Gate D is complete for inverse ETF backtest cell 1.**

No user decision is blocking Gate E. Suspicious but financially material semantics are preserved only in the explicitly legacy-compatible path; structural input weaknesses and dead computations are redesigned or removed where Gate C demonstrates zero compatibility impact.


### 11.7 Gate E implementation status

**Gate E implementation is complete.**

Implemented:

- `src/stockexercise/inverse_etf.py`: strategy-specific compatibility core;
- `src/stockexercise/inverse_etf_csv.py`: chronology-normalizing CSV adapter;
- `tests/test_inverse_etf.py`: legacy helper/state unit tests;
- `tests/test_inverse_etf_csv.py`: adapter validation tests;
- `tests/test_inverse_etf_regression.py`: frozen 301-row state regression.

The implementation follows the Gate D boundary: dead small-index moving averages and the inactive stop-loss are omitted, while anomalous PMA100/look-ahead/counter/+/-5/10 semantics are preserved explicitly only in the compatibility path.

Isolated unit tests passed with `8 passed in 0.07s`; compileall passed; and an independent fixture-state comparison produced 301/301 exact matches.

Historical Gate-E note: the complete current-main pytest/Ruff suite had not yet been executed at that point. Gate F later passed as recorded below.

### 11.8 Gate F validation status

**Gate F is complete for the inverse ETF compatibility slice.**

Final user-local checks on current main:

```text
26 passed in 0.24s
All checks passed!
```

This confirms the new inverse-ETF full regression together with the existing KFAC and volatility-breakout regression suites and a clean Ruff quality gate.

Validated compatibility boundary:

- 301 daily states;
- BUY 88 / SELL 44 / HOLD 169;
- final cash `1,650`;
- final stock `1,010`;
- final POCKET `5,501,100`;
- final OUTPUTRATE `10.022%`.

The next stage is Gate G documentation and handoff. Deferred corrected-strategy semantics remain deferred and are not changed by this validation.

## 12. Fourth selected target — bidirectional leverage/inverse breakout cell 0

The next Gate B target is **code cell 0 of
`stockexercise-legacy/실험용/양방향백테스트_코드만.ipynb`** at legacy revision
`7574aea6b09207b9704261338c3da10071d9cc95`.

Stable source identities:

- notebook blob: `31774e802c08c2796470c210c789a31382d8a723`;
- referenced archived input:
  `실험용/코스피지수 내역20040102-20230125실험용.csv`;
- input blob: `35cb1c161aa63908c57bd2bf26bb1012c649f686`.

Why this target is selected:

- cell 0 is a bounded, self-contained backtest path despite the larger exploratory notebook;
- it introduces simultaneous leverage/inverse product data, long-vs-inverse breakout branch priority, two position states, and liquidation/accounting rules not covered by the first three slices;
- it remains materially smaller than the USD+quant portfolio family, which contains several allocation variants, FX-account state, monthly rebalancing, and multiple inputs;
- the market-timer notebooks remain live Selenium/web-scraping workflows and therefore are weaker deterministic migration targets.

Preliminary source observations only:

- initial cash is KRW 250,000;
- fee constant is `F = 0.00153`;
- after the first two dates, carried leverage/inverse positions are liquidated using current-day **low** prices less fee;
- separate leverage and inverse breakout goals use current open plus `0.5 * previous-day range`;
- the leverage branch is evaluated before the inverse branch through `if ... elif`;
- position quantity and residual cash use integer/Decimal truncation;
- the notebook stores no output for this cell, so no baseline claim exists yet.

Gate B has now completed the exact input inspection and end-to-end source trace.

Verified:
- 4,717 strictly increasing unique rows from 2004-01-02 through 2023-01-25;
- inverse `high < low` on all 4,716 populated rows, so the inverse previous-day range is always negative;
- LONG 1,782 / INVERSE 2,903 / FLAT 30 / SKIP 2;
- 48 simultaneous leverage+inverse triggers, all selecting LONG due branch priority;
- next-row current-day-low liquidation plus same-day re-entry creates daily-bar path ambiguity;
- source-derived final cash 219 and final equity `1,909,413,410,451,378,878,265,850,045,489,249,784`;
- hard-coded CAGR exponent `2.01` is inconsistent with the active 2004-2023 input.

**Current status: complete through Gate G.**

The selected cell has no stored output, so Gate C must label its frozen reference as source-derived rather than notebook-output-derived.

### 12.1 Gate C baseline status

Gate C froze `tests/fixtures/bidirectional_breakout/input.csv`, `expected_states.csv`, and `metadata.json` as a **source-derived** reference from the exact archived blob.

The baseline contains all 4,717 rows and preserves Python Decimal default precision 28. This precision becomes financially material from 2018-05-30 onward and produces 431 negative residual-cash events in the frozen source run.

Final frozen equity is `1,909,413,410,451,378,580,965,544,463,804,051,285`, with LONG 1,782 / INVERSE 2,903 / FLAT 30 / SKIP 2.

No migration classification has yet been made for the suspicious source semantics. Gate D is next.

## 13. Bidirectional breakout Gate D migration decisions

### 13.1 Decision rule for the fourth slice

The fourth slice remains **legacy-compatible first**.

Gate C froze a source-derived 4,717-row state path from the exact archived input. Therefore financially material behavior required for that frozen path is preserved in the compatibility implementation even where the behavior is suspicious, non-causal, numerically pathological, or likely stale.

Preservation is not endorsement. Corrected or live-oriented semantics require a separate baseline.

### 13.2 Classification

| Legacy component / behavior | Classification | Planned treatment | Compatibility / rationale | Status |
|---|---|---|---|---|
| Hard-coded CP949 CSV path and direct pandas loading | **REDESIGN** | Explicit normalized input adapter over the frozen UTF-8 fixture | File path/encoding mechanics are not financial semantics | planned |
| Repeated DataFrame lookup by date | **REDESIGN** | Ordered typed rows with strict unique/increasing-date validation | Same exact row sequence; simpler deterministic access | planned |
| Exact archived synthetic leverage/inverse OHLC values | **KEEP INPUT DATA** for compatibility | Treat frozen values as opaque historical inputs | Upstream generation intent is not verified | planned |
| Upstream reconstruction of synthetic leverage/inverse series | **DEFER** | Separate provenance/generator audit | Not required to reproduce selected-cell behavior | deferred |
| Explicit skip of 2004-01-02 and 2004-01-05 | **KEEP SEMANTICS / REIMPLEMENT** | Explicit compatibility warm-up/skip configuration with exact-date regression | Determines first active row and previous-day reference | planned |
| Breakout coefficient `0.5` | **KEEP SEMANTICS / REIMPLEMENT** | Explicit compatibility config | Material target parameter | planned |
| Integer truncation of OHLC before range/target/mark calculations | **KEEP SEMANTICS / REIMPLEMENT** | Preserve source `int(...)` boundaries explicitly | Changes target, trigger, price, and equity if removed | planned |
| Inverse `high < low` on all populated rows and always-negative inverse range | **KEEP SEMANTICS / REIMPLEMENT** for compatibility slice | Consume frozen fields exactly; do not swap or relabel in core | Gate C baseline depends on negative range; intended column semantics are unverified | planned |
| Corrected/reinterpreted inverse high-low semantics | **DEFER** | Separate corrected strategy/input baseline if upstream intent is established | Silent correction would invalidate the source-derived baseline | deferred |
| Next-row liquidation at current-day low × `(1-F)` | **KEEP SEMANTICS / REIMPLEMENT** for compatibility slice | Explicit legacy liquidation helper | Financially material and baseline-defining despite non-causal/bar-path concerns | planned |
| Causal liquidation timing using information available at execution | **DEFER** | Separate execution model and baseline | Daily bars cannot resolve the legacy intraday order | deferred |
| Same-day re-entry after current-day-low liquidation | **KEEP SEMANTICS / REIMPLEMENT** for compatibility slice | Preserve source state order and document bar-path ambiguity | Required for full state-path compatibility | planned |
| LONG-first `if ... elif` branch priority | **KEEP SEMANTICS / REIMPLEMENT** | Explicit priority rule with simultaneous-trigger tests | Changes 48 rows if replaced by another tie-break | planned |
| Future simultaneous-trigger policy based on intraday trigger order | **DEFER** | Requires higher-frequency/order-path evidence and a new baseline | Daily OHLC cannot identify the actual first trigger | deferred |
| Fee constant `F=0.00153` | **KEEP SEMANTICS / REIMPLEMENT** | Explicit compatibility config used on entry and liquidation | Material baseline parameter | planned |
| Entry price `int((1 + Decimal(F)) * target)` | **KEEP SEMANTICS / REIMPLEMENT** | Preserve exact source operation | Defines share quantity and residual cash | planned |
| Decimal default context precision 28 / ROUND_HALF_EVEN | **KEEP SEMANTICS / REIMPLEMENT EXPLICITLY** | Use an explicit local Decimal context instead of ambient process state | First materially changes quantity on 2018-05-30; required for reproducibility | planned |
| `int(Decimal(budget) / Decimal(entry_price))` quantity semantics | **KEEP SEMANTICS / REIMPLEMENT** for compatibility | Preserve precision-28 division before `int` | Exact integer floor diverges from source after large compounding | planned |
| Negative residual cash caused by Decimal precision | **KEEP SEMANTICS** for compatibility slice | Do not enforce non-negative cash in compatibility core; regression-lock the 431 events | It is a direct consequence of frozen source arithmetic | planned |
| Corrected exact-integer/non-negative-cash sizing | **DEFER** | Separate corrected accounting policy and baseline | Would intentionally diverge from Gate C | deferred |
| End-of-row close mark for selected product | **KEEP SEMANTICS / REIMPLEMENT** | Explicit equity mark | Defines frozen daily equity states | planned |
| Final open position retained without forced liquidation | **KEEP SEMANTICS / REIMPLEMENT** | Preserve final state | Required for frozen final equity | planned |
| Legacy running-peak MDD | **KEEP SEMANTICS / REUSE SHARED METRIC** | Use `stockexercise.metrics.running_peak_mdd` only if full regression reproduces `-38.78%` exactly | Algorithm matches the evidence-backed shared metric boundary | planned |
| Hard-coded CAGR exponent `1/2.01` | **KEEP SEMANTICS / REIMPLEMENT AS LEGACY REPORTING ONLY** | Expose under an explicit legacy name; do not call it canonical calendar CAGR | Baseline/source behavior is material, but the period is stale for active input | planned |
| Correct calendar-span CAGR for 2004-2023 | **DEFER** | Use shared `calendar_cagr` only in a separately identified corrected/reporting path | Replacing source CAGR silently would erase a known legacy deviation | deferred |
| Notebook printing/plotting and unused exploratory variables/imports | **DROP / REDESIGN** | Return structured result; presentation remains outside core | No financial state effect | planned |

### 13.3 Gate E/F compatibility boundary

The compatibility implementation is accepted when it reproduces the frozen Gate C fixture:

- all 4,717 row states;
- LONG 1,782 / INVERSE 2,903 / FLAT 30 / SKIP 2;
- 48 simultaneous-trigger rows with LONG selected;
- target values, breakout flags, entry prices, cash, both position quantities, and equity for every row;
- Decimal precision-28 behavior including the first quantity divergence on 2018-05-30;
- **431** negative residual-cash events;
- final cash `604,051,285`;
- final long shares `0`;
- final inverse shares `1,727,975,937,060,071,113,995,967,840,000,000`;
- final equity `1,909,413,410,451,378,580,965,544,463,804,051,285`;
- legacy MDD `-38.78%`;
- legacy CAGR calculation using the source exponent `1/2.01`.

### 13.4 Abstraction review after the fourth target

The fourth target still does **not** justify a generic execution/accounting engine. Its current-day-low liquidation, dual-product branch priority, huge integer state, Decimal precision dependency, and negative-cash compatibility semantics differ materially from KFAC, volatility breakout, and inverse ETF.

This is the second migrated multi-product/multi-series case, but it also does **not** yet justify a generic multi-series alignment engine:

- inverse ETF originally combined distinct series and needed explicit alignment validation;
- bidirectional breakout already stores leverage/inverse product values in one date-aligned source row;
- their source-boundary problems are therefore different.

Gate E should keep a strategy-specific typed row/adapter. A smaller shared date-sequence validation helper may be reconsidered only if implementation-level duplication is concrete and behavior-identical.

The shared `running_peak_mdd` boundary has enough evidence to be reused, subject to regression. The source's stale CAGR is **not** eligible for shared `calendar_cagr` in the compatibility path.

No project-wide Decimal/accounting precision abstraction is introduced: volatility breakout and this slice both use Decimal, but their operations and material precision effects differ.

### 13.5 Gate E implementation direction

The smallest coherent Gate E slice should:

1. add a bidirectional-specific typed input model and CSV adapter for the frozen normalized fixture;
2. validate strictly increasing unique dates and the exact compatibility warm-up boundary;
3. implement integer-truncated leverage/inverse target calculations with `k=0.5`;
4. preserve negative inverse ranges exactly as supplied;
5. implement current-day-low liquidation, same-day re-entry, and LONG-first tie priority explicitly;
6. use an explicit local Decimal context with precision 28 and ROUND_HALF_EVEN;
7. preserve precision-28 quantity/multiplication behavior and allow compatibility negative cash;
8. preserve final open position and close mark;
9. reuse shared running-peak MDD only if regression proves exact compatibility;
10. expose the `2.01` CAGR only as explicitly legacy reporting;
11. add focused unit tests for negative inverse range, simultaneous trigger priority, liquidation order, Decimal precision divergence, and negative cash;
12. add a full 4,717-row regression against `expected_states.csv`;
13. rerun all existing migration regressions and Ruff.

No generic execution/accounting, multi-series alignment, or monetary-precision engine should be introduced in this slice.

### 13.6 Gate D conclusion

**Gate D is complete for bidirectional leverage/inverse breakout cell 0.**

No user decision blocks Gate E. Suspicious financially material behavior is preserved only in the explicit legacy-compatibility path; corrected inverse semantics, causal execution, non-negative accounting, and correct calendar CAGR remain separate future deviations requiring new baselines.

### 13.7 Gate E implementation status

**Gate E is implemented for bidirectional breakout cell 0.**

Implemented:
- `src/stockexercise/bidirectional_breakout.py`;
- `src/stockexercise/bidirectional_breakout_csv.py`;
- focused core tests;
- CSV adapter tests;
- full 4,717-row source-derived regression.

The implementation uses an explicit local Decimal context with precision 28 /
ROUND_HALF_EVEN and follows the Gate D compatibility boundary. No generic
execution/accounting, multi-series alignment, or monetary-precision engine was
introduced.

Historical Gate-E note: current-main pytest/Ruff were still pending at this point. Gate F later passed as recorded below.

### 13.8 Gate F validation status

**Gate F is complete for bidirectional breakout cell 0.**

Final user-local checks:

```text
37 passed in 0.43s
All checks passed!
```

This validates the new 4,717-row bidirectional source-derived regression
together with all earlier migration regressions and a clean Ruff quality gate.

No production compatibility semantics changed during remediation. The focused
negative-cash unit example was corrected, and two Ruff I001 import-formatting
findings were fixed.

The next stage is Gate G documentation and handoff.

## 14. Fifth selected target — fixed 50:50 quant/USD monthly rebalancing

The next Gate B target is **code cell 0 of
`stockexercise-legacy/실험용/달러+퀀트 백테스트_코드만.ipynb`** at legacy revision
`7574aea6b09207b9704261338c3da10071d9cc95`.

Stable source identities:

- notebook blob: `f827e2fdca8529faef499d22dad306a84e586b92`;
- FX input: `실험용/원달러환율.csv`, blob
  `6c036dc264b5cb1f65f0885c9fffc861a2afed73`;
- quant-account input: `실험용/2500거래내역.csv`, blob
  `8688993278a5ad071c5ee1ab203653202b7ee11a`.

Why this target is selected:

- cell 0 is deterministic and bounded: unlike later cells it has no random
  allocation sweep, momentum weighting, risk parity, or market-timing overlay;
- it introduces a new portfolio layer: a quant sleeve plus an FX/USD sleeve,
  monthly rebalancing, integer USD holdings, KRW residual cash, and FX fees;
- both required inputs are archived and directly readable;
- the quant input has 3,897 unique dates from 2007-01-02 through 2022-10-07;
- the FX input has 4,117 unique dates from 2007-01-01 through 2022-10-10;
- every quant date is present in the FX input;
- the selected cell has no stored notebook output, so any Gate C reference will
  need to be explicitly source-derived.

Preliminary source observations only:

- initial portfolio value: KRW 50,000,000;
- initial allocation: 50% quant sleeve / 50% FX sleeve;
- FX fee constant: `F=0.00175`;
- special initialization dates: 2007-01-02 and 2007-01-03;
- later rebalancing is triggered by month transitions derived from date strings;
- the FX sleeve holds integer USD units plus KRW residual cash;
- the source reports CAGR with a hard-coded `15.76`-year exponent.

### Gate B result

Gate B is complete for the selected cell.

Verified as-is evidence:

- FX input: 4,117 unique strictly increasing dates, 2007-01-01 through
  2022-10-10; the selected cell consumes date/open/close only;
- quant-account input: 3,897 unique strictly increasing dates, 2007-01-02
  through 2022-10-07; all named fields are non-missing;
- all 3,897 quant dates have matching FX rows; 220 FX-only dates are not part of
  the portfolio state path;
- archived `남은 현금` is read into `TDC` but is dead for this selected cell;
- 2007-01-03 initializes 26,975 integer USD with residual KRW;
- month transition uses `str(date)[4:-2]` plus an explicit December-to-January
  condition and produces 189 rebalances: 123 USD-buy / 66 USD-sell;
- the quant sleeve is rescaled from archived `총자산`, not reconstructed from
  underlying holdings;
- the sell-side residual formula permits negative KRW cash: first observed on
  2008-12-01, negative on 2,188 rows, final approximately
  `-224,341.878429...` KRW;
- independently replayed final 2022-10-07 state:
  `SMA=436,851,266`, `DMA=428,638,384`, `D=302,974 USD`,
  `Asset=865,489,650`, running-peak MDD `-6.35%`;
- source CAGR `(Asset/50,000,000)**(1/15.76)-1` is approximately
  `0.19831727297872437`; `15.76` is numerically consistent with the active
  date span to about 0.66 day.

No migration classification is made here. Negative residual cash, integer
truncation, exact rebalance semantics, and source CAGR reporting remain Gate D
questions.

The selected cell has no stored output. Gate C must therefore freeze a
source-derived characterization baseline and must not claim historical notebook
output reproduction. This is also only the first deeply inspected
portfolio-rebalancing case, so no generic portfolio/execution/FX-accounting
abstraction is approved.


### Gate C result

Gate C is complete for the fifth target.

Frozen baseline:

- `tests/fixtures/usd_quant_50_50/fx_input.csv` — normalized 4,117-row FX
  date/open/close fixture;
- `tests/fixtures/usd_quant_50_50/quant_input.csv` — normalized 3,897-row
  quant date/total-asset fixture;
- `tests/fixtures/usd_quant_50_50/expected_states.csv` — full 3,897-row
  source-derived state characterization;
- `tests/fixtures/usd_quant_50_50/metadata.json` — provenance, fixture blob
  identities, SHA-256 checksums, configuration, comparison contract, and expected
  summary.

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

Event counts are `INIT=1`, `FX_INIT_BUY=1`, `REBAL_BUY_USD=123`,
`REBAL_SELL_USD=66`, and `HOLD=3706`. The state path contains 2,188
negative residual-KRW rows.

The baseline is source-derived because the notebook cell has no stored output.
No migration classification is implied. Gate D must decide the treatment of
negative residual KRW, source integer truncation, rebalance timing/accounting,
hard-coded source CAGR, and the scope of any future portfolio abstraction.


### Gate D classification — fifth target

The fifth target is migrated as an **explicit legacy-compatibility slice**. No
financially material source behavior is corrected inside that slice unless a
verified defect and intentional incompatibility are separately approved.

| Legacy behavior / component | Decision | Renewal treatment | Compatibility / evidence |
|---|---|---|---|
| Machine-specific absolute paths, pandas raw-source loading, CP949/thousands handling inside the notebook | **REDESIGN** | Use narrow UTF-8 CSV adapters over the frozen normalized fixtures; core receives typed rows | Structural replacement only; Gate C values are already normalized and frozen |
| Dead `TDC = TD["남은 현금"]` assignment | **DROP** | Do not expose or carry the unused field in the compatibility core | Gate B proved it is never consumed by selected cell 0 |
| Initial KRW 50,000,000 and nominal 50:50 sleeve split | **KEEP SEMANTICS / REIMPLEMENT** | Explicit config defaults | Material to every state |
| 2007-01-02 initialization and 2007-01-03 first USD purchase | **KEEP SEMANTICS / REIMPLEMENT** | Explicit compatibility dates with validation | Frozen first two states depend on this boundary |
| Quant dates drive the loop; FX is exact-date lookup; FX-only dates are ignored; no interpolation/forward-fill | **KEEP SEMANTICS / REIMPLEMENT** | Core validates all quant dates exist in FX and permits extra FX dates | Gate C freezes 3,897 quant states from 4,117 FX rows |
| Literal `str(date)[4:-2]`, mutable `MonthList`, and `month_a + month_b == 13` mechanism | **REDESIGN** | Parse real dates and detect a change in `(year, month)` | Preserve the observed first-quant-row-of-new-month behavior without brittle string arithmetic |
| Rebalance on first available quant row of each new month, including December→January | **KEEP SEMANTICS / REIMPLEMENT** | Date-aware month-transition helper local to this slice | Frozen path contains exactly 189 rebalances |
| Quant sleeve uses archived `TotalAsset` only; month-start and intra-month rescaling formulas; integer truncation | **KEEP SEMANTICS / REIMPLEMENT** | Preserve operation order and Python `int` truncation | Material to the full 3,897-row state path |
| Initial FX buy at `(1 + F) * open`, integer USD floor, retained KRW residual | **KEEP SEMANTICS / REIMPLEMENT** | Slice-specific compatibility arithmetic using Python float | Produces frozen `D=26,975` and residual KRW |
| USD-buy rebalance formula | **KEEP SEMANTICS / REIMPLEMENT** | Preserve source formula and operation order | 123 frozen branches |
| USD-sell rebalance formula using `ceil`, residual-KRW update, and fee deduction | **KEEP SEMANTICS / REIMPLEMENT** for compatibility | Preserve literally in the compatibility core, including negative residual KRW | 66 sell branches; 2,188 frozen negative-residual rows. Source intent is insufficient to call this a verified defect |
| Corrected/non-negative FX cash-transfer accounting | **DEFER** | Separate future corrected path with its own baseline | Would intentionally change frozen financial results |
| Binary64 float behavior plus source `int` / `ceil` operation ordering | **KEEP SEMANTICS / REIMPLEMENT** | Use Python `float`, `int`, and `math.ceil`; do not introduce Decimal/exact-rational accounting | Gate C contains material fractional residual-KRW state |
| FX sleeve marked at current close; later `DMA` integer truncation | **KEEP SEMANTICS / REIMPLEMENT** | Preserve selected-cell order of operations | Material to monthly/intra-month states |
| Running-peak MDD semantics | **KEEP SEMANTICS / REUSE SHARED** | Reuse `stockexercise.metrics.running_peak_mdd` for final MDD only if full regression reproduces `-6.35%`; row-level running peak/worst state stays slice-specific for regression localization | Shared function implements the same running-peak/2-decimal rule and is already multi-slice evidence |
| Hard-coded `15.76` CAGR | **KEEP SEMANTICS / REIMPLEMENT** only as explicit legacy reporting | Expose as `legacy_cagr` / `legacy_cagr_years`; do not present it as canonical calendar CAGR | Numerically close to active span but author intent is undocumented |
| Canonical calendar-span CAGR for this portfolio | **DEFER** | Future corrected/reporting path may use an approved calendar convention with a separate expected result | Must not silently replace the frozen source report |
| Per-row prints, `"다음달로 넘어감"`, notebook presentation, and transient `Asset`/list bookkeeping not needed by the result contract | **DROP** | Return structured state/results; no print side effects | Presentation/nonessential implementation detail |
| Generic portfolio, execution, FX-accounting, rebalancing, or monetary-precision engine | **DEFER** | Keep the fifth core strategy/domain-specific | This is only the first deeply inspected allocation/rebalancing case |

No **KEEP WITH FIX** decision is made in this Gate D pass. In particular,
negative residual KRW is suspicious but not sufficiently evidenced as a defect
whose intended corrected semantics are known.

### Gate E implementation direction — fifth target

The smallest coherent Gate E slice should:

1. add `src/stockexercise/usd_quant_50_50.py` with narrow typed models such as
   `FXRateRow`, `QuantEquityRow`, compatibility config, row state, and result;
2. add `src/stockexercise/usd_quant_50_50_csv.py` with separate normalized FX
   and quant CSV loaders;
3. keep the core pure and independent of pandas, notebook state, absolute paths,
   and file-system assumptions;
4. validate strictly increasing unique dates, positive finite numeric inputs,
   the exact compatibility initialization dates, and that every quant date has
   an FX row while allowing extra FX dates;
5. preserve the initial 50:50 state, second-row USD initialization, quant-driven
   alignment, month-transition rebalance semantics, all buy/sell formulas,
   integer USD holdings, float residual KRW, integer truncation, and close mark;
6. implement month changes with parsed `date` values rather than source string
   slicing while reproducing all 189 frozen rebalance events;
7. allow negative residual KRW in the explicit compatibility result and expose a
   count for regression diagnostics;
8. preserve source binary64 operation order using ordinary Python `float`;
   introduce no Decimal or generic monetary-precision layer;
9. expose the hard-coded-period result only as explicit `legacy_cagr`;
10. use shared `running_peak_mdd` for final MDD only after the full regression
    confirms exact `-6.35%` compatibility;
11. add focused tests for initialization, December→January transition,
    buy/sell rebalance branches, negative residual KRW, intra-month quant
    rescaling, missing FX dates, duplicate/non-monotonic dates, and invalid
    numeric values;
12. add a full 3,897-row regression against
    `tests/fixtures/usd_quant_50_50/expected_states.csv`;
13. compare Date/Event/trade quantity/integer state exactly; compare
    `ResidualKRW`, floating `DMA`, and floating `Asset` with
    `pytest.approx(rel=0, abs=1e-8)`; require exact event counts, negative-row
    count, final integer state, running peak, and MDD; compare legacy CAGR with a
    tight relative tolerance;
14. rerun the complete repository pytest suite and Ruff.

Allowed intentional differences from the notebook are limited to structure and
I/O: normalized UTF-8 fixtures, typed rows/results, date-aware month detection,
explicit validation, no dead `TDC`, and no print/notebook side effects. These
differences must not change the frozen 3,897-row financial state path.

### Gate D conclusion — fifth target

**Gate D is complete for fixed 50:50 quant/USD monthly-rebalancing cell 0.**

The Gate E acceptance boundary is now explicit. Suspicious accounting is
preserved only inside the named compatibility slice; corrected non-negative
accounting and canonical calendar CAGR remain deferred and would require their
own intentional-deviation evidence. No generic portfolio/rebalancing engine is
approved.


### Gate E implementation status — fifth target

**Gate E is implemented for fixed 50:50 quant/USD cell 0.**

Commit `a6f87549d47f94ca2186a27c08c20b8a95e33848` adds the approved narrow
compatibility slice:

- `src/stockexercise/usd_quant_50_50.py`;
- `src/stockexercise/usd_quant_50_50_csv.py`;
- focused core and CSV tests;
- full 3,897-row source-derived regression test.

The implementation preserves the Gate D financial compatibility semantics and
does not introduce a generic portfolio/rebalancing/accounting engine.

Available-sandbox checks passed focused tests (`12 passed in 0.04s`), syntax,
line-length inspection, and an independent 3,897-state committed-fixture replay
with zero mismatches. Complete repository pytest/Ruff has not yet been run in
this environment, so Gate F remains pending.


### Gate F/G closure — fifth target

Complete user-local validation on current `main`:

```text
50 passed in 1.07s
All checks passed!
```

Therefore the fifth `usd_quant_50_50` compatibility slice is validated and
complete through Gate G. The Gate D deferred items remain deferred: corrected
non-negative FX accounting, canonical calendar CAGR, and any generic
portfolio/rebalancing/accounting abstraction.


## 15. Sixth-target selection — ETF volatility breakout

Selected Gate B target:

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

### Why this target

This target is selected ahead of the remaining domestic-stock scraping,
portfolio-theory, market-timer, and crypto/TradingView candidates because it
combines:

1. deterministic archived market input;
2. a candidate archived full-period output;
3. financially meaningful execution differences from the already migrated BTC
   volatility-breakout case;
4. architectural value for testing whether signal/target calculation can remain
   shared while ETF execution, tick-size rounding, whole-share sizing, fee, and
   liquidation semantics stay strategy/domain-specific.

The source cell visibly contains ETF-specific behavior not present in the BTC
compatibility slice, including KRX-style price-step logic (`AP`), target-price
rounding, whole-share sizing, ETF fee `0.0000420870`, and open-based
liquidation logic.

### Selection boundary

This subsection records the **initial target-selection state**. The Gate B result below supersedes these open items.

At selection time, the following were not yet verified:

- exact row range represented by the candidate input/output pair;
- whether the candidate output was generated by the exact inspected cell/revision;
- complete input schema/order/missingness;
- all execution branches and special cases;
- row-level baseline reproducibility;
- whether any existing volatility-breakout abstraction can be reused without
  changing behavior.

Gate B must establish those facts before any baseline or architecture decision.


### Gate B result — sixth target

Gate B is complete for the KODEX semiconductor ETF full-period `k=0.2` path.

Correction to initial target selection:

- the exact archived output is generated by **notebook cell 2 ("test ver")**,
  not cell 1;
- cell 1 has a stored interrupted execution;
- cell 2 contains the ETF-mode branch and its literal semantics reproduce the
  archived full-period output exactly.

Verified evidence:

- input rows: **4,181**;
- output rows: **4,181**;
- date range: 2006-06-27 through 2023-05-25;
- date order strictly increasing, duplicates 0;
- missing Date/Open/High/Low/Close/Volume: 0;
- zero OHLC rows: 0;
- archived Asset mismatches under literal cell-2 replay: **0**;
- entries: **2,559**;
- held-position next-row exits: **2,558**;
- same-row exit/re-entry: **1,579**;
- held-position `open == high` two-tick penalty exits: **493**;
- final holdings: **61,095 shares**;
- final cash: **25,599 KRW**;
- final Asset: **1,808,437,599 KRW**;
- source CAGR: **0.6907810985258158**;
- source MDD: **-19.53%**.

Gate C should freeze normalized OHLC input plus row-level source state and retain
the archived 4,181-row workbook as historical-output evidence. No migration
classification is made yet.


### Gate C result — sixth target

Gate C baseline capture is complete.

Frozen fixtures:

```text
tests/fixtures/etf_volatility_breakout/input.csv
tests/fixtures/etf_volatility_breakout/expected_states.csv
tests/fixtures/etf_volatility_breakout/metadata.json
```

The baseline freezes normalized 4,181-row OHLC input and full row-level
characterization state, while retaining the exact archived input/output Git blob
identities as provenance.

Key verified results:

- literal cell-2 replay vs archived Asset: 4,181 / 4,181, mismatch 0;
- input/state fixture checksums reverified after commit;
- entries 2,559;
- held-position exits 2,558;
- same-row exit/re-entry 1,579;
- `open == high` penalty exits 493;
- final cash 25,599 KRW;
- final holdings 61,095;
- final Asset 1,808,437,599 KRW;
- CAGR 0.6907810985258158;
- MDD -19.53%.

No KEEP/REDESIGN/DROP/DEFER classification is made by Gate C. Gate D is next.


### Gate D classification — sixth target

The sixth target is migrated as a **separate ETF legacy-compatibility slice**.
The existing BTC volatility-breakout core is not generalized into an execution
engine.

| Legacy behavior / component | Decision | Renewal treatment | Compatibility / evidence |
|---|---|---|---|
| Machine-specific Excel path, pandas notebook I/O, prompt/input-driven execution, plotting, Excel persistence | **REDESIGN / DROP** | Use normalized CSV adapter + pure core + structured result; no prompt/plot/write side effects in core | Structural only; Gate C freezes the consumed input/state |
| Unnamed Excel index and unused Volume | **DROP** | Do not expose in normalized runtime contract | Not consumed by selected cell state transition |
| Initial cash 250,000 KRW | **KEEP SEMANTICS / REIMPLEMENT** | Explicit compatibility config | Material to every state |
| ETF mode fee `F=0.000042087`, sell tax `FS=0` | **KEEP SEMANTICS / REIMPLEMENT** | Explicit config defaults | Material to 4,181-row baseline |
| Two-row warm-up | **KEEP SEMANTICS / REIMPLEMENT** | Preserve first two INIT rows | Frozen state contract starts with INIT x2 |
| Previous-row `high-low`, `k=0.2`, current-open target calculation | **KEEP SEMANTICS / REIMPLEMENT** | Slice-local target function | Same conceptual breakout family as BTC, but extraction into shared runtime helper is **DEFERRED** because the formula is trivial and price-grid responsibility differs |
| ETF `AP` behavior: 5-KRW tick across source price bands | **KEEP SEMANTICS / REIMPLEMENT** | Slice-local ETF price-grid helper | Financially material to target and exit penalty |
| Target rounding to legacy grid | **KEEP SEMANTICS / REIMPLEMENT** | Preserve source floor/truncation order | Material to all entry decisions |
| Entry price basis `goal + 3 ticks` before fee/int truncation | **KEEP SEMANTICS / REIMPLEMENT** | Preserve +15 KRW compatibility offset | Material to sizing and cash |
| Strict trigger `current_high > goal` | **KEEP SEMANTICS / REIMPLEMENT** | Preserve strict inequality | Frozen entries 2,559 |
| Guards `current_open != 0` and `previous_open != 0` | **KEEP SEMANTICS / REIMPLEMENT** | Preserve in compatibility core even though representative fixture has no zero OHLC rows | Source branch semantics; existing BTC validation contract is intentionally not reused |
| Whole-share sizing | **KEEP SEMANTICS / REIMPLEMENT** | Integer ETF holdings | Material to all entry states |
| Decimal-based fee-adjusted entry/sizing expressions + Python `int` truncation | **KEEP SEMANTICS / REIMPLEMENT** | Preserve source operation ordering and Decimal(float) behavior where observed | Numerical behavior is baseline material |
| Next-row open liquidation before same-row re-entry | **KEEP SEMANTICS / REIMPLEMENT** | Preserve event order | 2,558 actual exits; 1,579 exit/re-entry rows |
| Normal liquidation at open less fee | **KEEP SEMANTICS / REIMPLEMENT** | Preserve source arithmetic | Material to cash path |
| `open == high` liquidation basis `open - 2 ticks` (10 KRW) | **KEEP SEMANTICS / REIMPLEMENT** for compatibility | Preserve literally in named compatibility slice | 493 frozen held-position penalty exits; intended corrected rule is not proven |
| Corrected/canonical liquidation model for `open == high` | **DEFER** | Separate future corrected path with a new baseline | Would intentionally change financial results |
| End-of-row mark at current close | **KEEP SEMANTICS / REIMPLEMENT** | Preserve source state timing | Material to row Asset |
| No forced liquidation of final open position | **KEEP SEMANTICS / REIMPLEMENT** | Preserve final holdings/cash mark | Final holdings 61,095 are frozen |
| Running-peak MDD | **KEEP SEMANTICS / REUSE SHARED** | Reuse `stockexercise.metrics.running_peak_mdd` after full regression confirms `-19.53%` | Already shared across multiple validated slices |
| Days/365 CAGR | **KEEP SEMANTICS / REUSE SHARED** | Reuse `stockexercise.metrics.calendar_cagr` | Function implements the same date convention |
| Buy-and-hold close CAGR | **KEEP SEMANTICS / REIMPLEMENT SUMMARY** | Expose comparison summary only; do not create a generic benchmark engine | Source produces BnH comparison but does not persist it |
| Broadcast CAGR/MDD columns in every historical output row | **DROP** | Return scalar summary once | Persistence artifact, not financial state |
| Generic OHLC bar class shared with BTC | **DEFER** | ETF-specific bar/adapter for now | Zero-open source guards conflict with existing BTC positive-price runtime contract |
| Generic volatility-breakout signal framework | **DEFER** | Keep target logic local | Repeated conceptual pattern exists, but extraction does not yet remove a coherent independent responsibility |
| Generic execution/accounting engine | **DEFER** | Separate ETF compatibility core | BTC and ETF differ in sizing, price grid, fee/precision, liquidation penalty, and state types |

No **KEEP WITH FIX** decision is made. The `open == high` penalty is unusual,
but Gate B/C do not establish a verified defect or an intended corrected rule.

### Gate E implementation direction — sixth target

The smallest coherent Gate E slice should:

1. add `src/stockexercise/etf_volatility_breakout.py` with ETF-specific bar,
   config, row-state, event/result models;
2. add `src/stockexercise/etf_volatility_breakout_csv.py` for normalized
   `Date/Open/High/Low/Close` input;
3. keep the core pure and independent of pandas, Excel, prompts, plotting, and
   filesystem assumptions;
4. validate strictly increasing unique dates and integer OHLC values while
   preserving source-compatible zero-open guard capability instead of forcing
   the BTC core's strictly-positive price contract;
5. preserve the two-row warm-up, previous-row range, strict trigger, 5-KRW
   target grid, +3-tick entry basis, whole-share sizing, fee/truncation order,
   next-open liquidation, same-row re-entry, `open == high` two-tick penalty,
   close mark, and final open position;
6. preserve mixed Decimal/float/int operation ordering exactly where Gate C
   proves it is material;
7. reuse only `calendar_cagr` and `running_peak_mdd` from shared metrics;
8. expose buy-and-hold CAGR as an ETF result summary without adding a generic
   benchmark subsystem;
9. add focused tests for target-grid boundaries, strict trigger equality,
   +3-tick entry basis, whole-share sizing, normal liquidation,
   `open == high` penalty liquidation, exit/re-entry ordering, final open
   position, zero-open guard, and invalid/non-monotonic input;
10. add CSV adapter tests for required fields, parsing, duplicate/non-monotonic
    dates, and representative zero-open support;
11. add a full 4,181-row regression against
    `tests/fixtures/etf_volatility_breakout/expected_states.csv`;
12. compare Date/Event/Goal/EntryPriceBasis/ExitPriceBasis/TradeQty/Cash/Holdings/
    Asset/RunningPeak/WorstMDDPercent **exactly** because the frozen path is
    integer-valued at row level;
13. require exact event counts, penalty-exit count, final cash/holdings/Asset,
    and MDD; compare CAGR values with tight floating tolerance;
14. verify that renewal Asset also matches the archived historical output for all
    4,181 rows;
15. run the complete repository pytest suite and Ruff.

Allowed intentional differences are limited to structure/I/O/validation:
normalized UTF-8 CSV, typed models, explicit configuration, structured result,
no interactive prompt, no plotting/persistence side effects, and explicit input
validation. These must not change the frozen financial state path.

### Gate D conclusion — sixth target

**Gate D is complete for KODEX semiconductor ETF full-period `k=0.2`,
notebook cell 2.**

The Gate E boundary is a separate ETF compatibility core with shared metrics
only. No generic volatility-breakout execution engine, OHLC model, or signal
framework is approved. Corrected `open == high` execution remains deferred.


### Gate E implementation status — sixth target

**Gate E is implemented for the KODEX semiconductor ETF full-period
`k=0.2` compatibility slice.**

Implementation commit:

```text
1ee6e1e39dd8abfdc23372556f7bdab8b47482cc
feat: implement ETF volatility breakout compatibility
```

Added:

- `src/stockexercise/etf_volatility_breakout.py`;
- `src/stockexercise/etf_volatility_breakout_csv.py`;
- focused core tests;
- CSV adapter tests;
- full 4,181-row Gate C regression test.

Available-sandbox validation:

- focused tests: `10 passed in 0.10s`;
- Python syntax compilation: passed;
- line-length scan against 100 characters: passed;
- all committed implementation/test blob SHAs match the locally validated source.

The full 4,181-row regression test is committed but the complete private
repository suite and Ruff were not executable in this sandbox. Gate F therefore
remains pending.

No generic volatility-breakout execution/accounting engine was introduced.


### Gate F/G closure — sixth target

Complete user-local validation on current `main`:

```text
61 passed in 1.07s
All checks passed!
```

Therefore the sixth `etf_volatility_breakout` compatibility slice is validated
and complete through Gate G. Deferred items remain deferred: corrected
`open == high` liquidation and broader generic volatility-breakout
OHLC/signal/execution/accounting abstractions.

## 16. Seventh selected target — TradingView strategy-4 accounting/analytics

Selected evidence:

```text
코인전략/트레이딩뷰 모의투자전략 4_170101-.cell
코인전략/트레이딩뷰 모의투자전략 4_170101-.csv
legacy revision 7574aea6b09207b9704261338c3da10071d9cc95
```

### 16.1 Selection boundary

The target is intentionally scoped to the accounting/analytics workbook, not the
entire upstream TradingView strategy. Gate B established that Date, position,
cash, BTC units, and BTC price are stored values, while Asset/peak/drawdown/MDD
are workbook formulas. The executable upstream signal/execution source is not
established by this artifact.

### 16.2 Gate B result

Verified:

- OLE/BIFF workbook with 2,342 consecutive calendar-date rows;
- 2,237 active state/analytics rows through 2023-02-15;
- 105 trailing date-only rows;
- LONG 172 / CLOSE 171 / NONE 1,894;
- downstream analytics formulas recovered and replayed;
- workbook/CSV state relation cross-checked across all rows.

Unresolved:

- signal-generation logic;
- exact execution-price source;
- exact sizing rule;
- original TradingView symbol/timeframe/provider contract;
- whether the stale/hard-coded CAGR behavior is intentional.

### 16.3 Gate C result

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

Gate C freezes precomputed account state plus downstream analytics only. The
legacy CAGR value/formula is retained as reporting evidence, not approved
renewal semantics.

### 16.4 Current migration status

```text
Gate A  complete for target selection
Gate B  complete
Gate C  complete / baseline captured
Gate D  pending
Gate E  not started
Gate F  not started
Gate G  not started
```

No KEEP/FIX/REDESIGN/DROP decision has been made yet.

### 16.5 Next decision

Gate D must classify separately:

- Asset calculation;
- running-peak drawdown/MDD calculation;
- the stale/hard-coded CAGR reporting formula;
- event/account-state adapter boundary;
- unrecovered upstream signal/execution semantics.

### 16.6 Gate D classification — seventh target

Gate D classifies the selected accounting/analytics slice as follows.

| Component | Classification | Decision |
|---|---|---|
| Asset calculation | **KEEP SEMANTICS / REIMPLEMENT** | Preserve `Asset = Cash + BTC * BTCPrice` using the normalized account-state input. |
| Running peak / drawdown / running MDD path | **KEEP SEMANTICS / REIMPLEMENT** | Preserve the exact row-level formulas and binary64-scale precision. Keep this logic local to the named analytics slice rather than changing the existing summary-only shared MDD API. |
| Legacy CAGR reporting | **KEEP WITH FIX** | Preserve the CAGR reporting role but replace the stale `(F2236/F2)^(1/6.01)-1` formula with the existing shared `calendar_cagr` using the first and last active Asset/date. |
| Account-state input boundary | **REDESIGN** | Replace OLE/BIFF/encoding-specific ingestion with a narrow normalized CSV adapter for `Date,Event,Cash,BTC,BTCPrice`. Runtime input uses canonical `LONG/CLOSE/NONE`; corrupted legacy tokens and trailing blank rows are extraction concerns, not runtime semantics. |
| Unrecovered upstream signal/execution logic | **DEFER** | Do not implement or infer signal, execution-price, fee, or sizing rules from the account-state artifact. No upstream compatibility claim is authorized. |

#### Compatibility impact

The seventh slice is intended to be:

- behaviorally compatible for the 2,237-row Asset / RunningPeak /
  DrawdownPercent / RunningMDDPercent path within the Gate C tolerance;
- intentionally **not** behaviorally compatible for the stale legacy CAGR value;
- interface-compatible only with the new normalized account-state contract;
- explicitly non-compatible / unclaimed for upstream signal and execution
  generation.

The legacy CAGR `0.8417149507` remains fixture metadata/evidence. The corrected
renewal summary must use:

```text
calendar_cagr(
    initial_equity = 999.5,
    final_equity   = 39224.196,
    start_date     = 2017-01-01,
    end_date       = 2023-02-15,
)
= 0.8203877816202603
```

This is an intentional Gate-D-approved reporting correction.

#### Shared-abstraction review

Existing `stockexercise.metrics.calendar_cagr` is approved for reuse because
multiple completed slices already support its days/365 contract and the
seventh-target correction needs exactly that convention.

Existing `stockexercise.metrics.running_peak_mdd` is **not** expanded or used as
the row-path implementation. Its current contract returns one rounded final MDD,
whereas this target requires the full unrounded running-peak/drawdown/MDD path.
One additional row-analytics use case does not justify widening the shared API.

No generic account-state, execution, position, or analytics framework is approved.
The seventh target therefore strengthens the separation between:

```text
upstream strategy/execution state generation
    ↓
normalized stored account state
    ↓
narrow accounting/analytics calculation
```

without claiming that all legacy strategies fit this boundary.

### 16.7 Gate E implementation and acceptance boundary

Approved Gate E files:

```text
src/stockexercise/tradingview_strategy4_analytics.py
src/stockexercise/tradingview_strategy4_analytics_csv.py
tests/test_tradingview_strategy4_analytics.py
tests/test_tradingview_strategy4_analytics_csv.py
tests/test_tradingview_strategy4_analytics_regression.py
```

No notebook, spreadsheet runtime dependency, pandas dependency, or network
dependency is required.

Normalized input contract:

```text
Date,Event,Cash,BTC,BTCPrice
```

Boundary rules:

- dates are strictly increasing and unique;
- event is one of `LONG`, `CLOSE`, `NONE`;
- numeric fields must be finite;
- BTC must be non-negative;
- BTCPrice must be positive;
- trailing date-only legacy rows are not runtime input;
- the adapter does not accept the corrupted legacy CSV action tokens.

Required row calculations:

```text
Asset                 = Cash + BTC * BTCPrice
RunningPeak           = max(previous RunningPeak, Asset)
DrawdownPercent       = 100 * (Asset - RunningPeak) / RunningPeak
RunningMDDPercent     = min(previous RunningMDDPercent, DrawdownPercent)
```

Required summary:

- corrected `calendar_cagr` = `0.8203877816202603`;
- final active date = `2023-02-15`;
- final Asset = `39224.196`;
- final RunningPeak = `48501.04`;
- final RunningMDDPercent = `-39.312488969`.

Regression acceptance:

- exactly 2,237 output rows;
- dates must match fixture rows exactly;
- event/input state must be preserved unchanged in the structured result;
- Asset / RunningPeak / DrawdownPercent / RunningMDDPercent compare with
  `pytest.approx(rel=0, abs=1e-9)` on every row;
- the `1e-9` tolerance is fixed before implementation and is justified by Gate C
  maximum source-replay residual below `5e-10`;
- canonical CAGR compares with `abs=1e-12`;
- no weakening of the Gate C fixture or tolerance is authorized to make Gate E
  pass.

Gate D is complete. Gate E is the next active gate.

### 16.8 Gate E implementation status

Gate E is implemented on the named seventh-target boundary.

Production files:

```text
src/stockexercise/tradingview_strategy4_analytics.py
src/stockexercise/tradingview_strategy4_analytics_csv.py
```

Tests:

```text
tests/test_tradingview_strategy4_analytics.py
tests/test_tradingview_strategy4_analytics_csv.py
tests/test_tradingview_strategy4_analytics_regression.py
```

Implemented behavior:

- normalized `Date,Event,Cash,BTC,BTCPrice` adapter;
- strict date/event/numeric boundary validation;
- row Asset / RunningPeak / DrawdownPercent / RunningMDDPercent;
- input account state preserved in structured row results;
- shared `calendar_cagr` used for the corrected summary;
- no upstream signal/execution reconstruction;
- no generic analytics/account-state abstraction.

Validation available in Gate E:

- focused tests: `8 passed in 0.06s`;
- independent 2,237-row fixture replay: mismatch 0;
- row residuals remain within the fixed `abs=1e-9` contract;
- corrected CAGR exactly matches `0.8203877816202603`;
- Python syntax checks pass;
- new-file line-length scan passes;
- Ruff unavailable in this sandbox.

Gate E is **implemented**. Gate F remains pending until complete repository pytest
and Ruff run on the full checkout.

### 16.9 Gate F/G closure

Complete user-local validation on the Gate E implementation:

```text
70 passed in 1.04s
All checks passed!
```

Closure result:

- Gate F complete-repository pytest: PASS;
- Ruff: PASS;
- 2,237-row full analytics regression included in the passing suite;
- no Gate C fixture changes;
- no regression-tolerance weakening;
- no production semantic correction required after Gate E;
- canonical EN/KO documentation and handoff synchronized.

Therefore the seventh slice is complete through Gate G.

Final compatibility classification remains unchanged:

- **KEEP SEMANTICS / REIMPLEMENT** — Asset;
- **KEEP SEMANTICS / REIMPLEMENT** — row RunningPeak/Drawdown/MDD;
- **KEEP WITH FIX** — stale legacy CAGR replaced by shared `calendar_cagr`;
- **REDESIGN** — normalized account-state CSV input boundary;
- **DEFER** — upstream signal/execution/fee/sizing reconstruction.

No generic account-state analytics, execution, position, or TradingView
framework was introduced.

## 17. Eighth selected target — Upbit fixed-return risk-management experiment

Selected evidence:

```text
legacy source: 코인전략/트레이딩뷰 업비트 비트코인 전략.ipynb
legacy revision: 7574aea6b09207b9704261338c3da10071d9cc95
notebook blob: f4512a46d810cf476b3e4f6f84a95cbecbb17926
selected cells: 6, 7, 9, 13, 14, 15
Gate C fixture: tests/fixtures/upbit_risk_management/
```

### 17.1 Gate D decision rule

The eighth slice is a narrow **fixed-return transformation compatibility slice**.
It does not claim to reconstruct an Upbit execution model, a TradingView strategy,
or a historically verified trade record.

Gate D applies the following rules:

1. Preserve deterministic behavior that is directly reproduced by the Gate C
   fixtures and stored notebook outputs.
2. Replace notebook-embedded data and interactive-state coupling with explicit,
   testable input/result boundaries.
3. Do not infer economic intent from the legacy name `Kriskmanagement`.
4. Do not classify unusual asymmetric reallocation as a defect without evidence
   of an intended alternative.
5. Do not promote this one transformation into a project-wide portfolio or
   risk-management abstraction.
6. Exclude stale notebook outputs that demonstrably reference a different state
   path rather than silently correcting them inside this compatibility slice.

### 17.2 Gate D classification — eighth target

| Legacy component / behavior | Classification | Renewal treatment | Compatibility / evidence |
|---|---|---|---|
| Cell-6 embedded 65-return list as an implicit runtime input | **REDESIGN** | Replace the notebook literal with an explicit ordered return-input boundary. The frozen `Index,ReturnPercent` fixture is the compatibility input; runtime code must not invent dates, symbols, fills, or market metadata. | The exact 65 values and order are frozen, but their historical provenance is unknown. |
| Percentage-to-gross normalization `g = 1 + r / 100` | **KEEP SEMANTICS / REIMPLEMENT** | Implement as an explicit pure normalization step. | Direct dependency of every frozen state; deterministic and fully reproduced. |
| Initial state `Cash=0.5, Invested=0.5, TotalAccount=1.0` | **KEEP SEMANTICS / REIMPLEMENT** | Make the initial state explicit in the named compatibility core. | Material to all 66 frozen states. |
| `Kriskmanagement` branch condition `GrossReturn >= 1` vs `< 1` | **KEEP SEMANTICS / REIMPLEMENT** | Preserve the exact non-negative/negative-return branch split. | Gate C freezes 38 non-negative and 27 negative branches. |
| `Kriskmanagement` cash/invested state transition equations | **KEEP SEMANTICS / REIMPLEMENT** | Preserve the exact branch-local arithmetic and operation order in a narrow compatibility function. | All 66 TotalAccount states match stored cell-14 output exactly; no intended corrected rule is established. |
| Total-account identity `TotalAccount_next = Cash + GrossReturn * Invested` | **KEEP SEMANTICS / REIMPLEMENT** | Expose/validate the identity as part of row-state calculation. | Verified on the frozen path and useful as an invariant. |
| Cell-13 managed-return calculation `B_t / B_(t-1)` | **KEEP SEMANTICS / REIMPLEMENT** | Derive one managed gross return from each adjacent total-account pair. | All 65 stored managed gross returns match the source replay exactly. |
| Cell-7 `avg/var` helper and cell-15 population standard deviation role | **KEEP SEMANTICS / REIMPLEMENT** | Preserve population-standard-deviation semantics with explicit deterministic code; do not make the legacy helper itself a shared project utility. | Stored value `0.14927252104811034` is reproduced by binary64 replay; a current Python/NumPy check differs only by `2.7755575615628914e-17`. |
| Cell-14 print/display of the total-account vector | **DROP** as runtime behavior | Keep the frozen values as regression evidence, but return structured state rather than reproducing notebook display side effects. | Display is persistence/presentation behavior, not the transformation semantics. |
| Cell-24 `MDD(B)` stale-variable output | **DROP** from this slice | Do not migrate or silently reinterpret this output. It references the earlier cell-5 `B` path rather than the selected cell-13 managed path. | Dependency tracing and execution counts establish that it is outside the selected coherent baseline. |
| A corrected MDD computed from the selected managed path | **DEFER** | Add only if a later requirement explicitly defines that analytics responsibility and baseline. | The selected source path does not provide a dependency-coherent stored MDD for this state path. |
| Historical provenance of the 65 embedded returns | **DEFER** | Preserve only source/blob/fixture provenance; do not label the sequence as verified historical Upbit or TradingView trades. | No date, symbol, order, fee, OHLCV, or external provenance exists in the selected path. |
| Alternate 64-return experiment, random simulations, and plots | **DEFER** | Keep outside the eighth slice; inspect separately only if selected as later migration targets. | They are independent exploratory paths and are not needed for this baseline. |
| Generic portfolio/risk-management abstraction | **DEFER** | Keep the implementation target-specific. | One deterministic transformation does not justify a project-wide abstraction. |

No **KEEP WITH FIX** decision is made. The asymmetric reallocation policy is
unusual, but Gate B/C establish reproducible behavior rather than a verified
defect. The only clearly invalid notebook result in scope is the stale
cell-24 `MDD(B)` output; because it belongs to a different state path, it is
dropped from this slice instead of being "fixed" and presented as legacy-compatible.

### 17.3 Compatibility boundary

For the eighth slice, compatibility means:

- the exact ordered 65 `ReturnPercent` inputs are consumed without invented
  historical metadata;
- the same 38/27 branch split is produced;
- all 66 `Cash`, `Invested`, and `TotalAccount` states reproduce the Gate C
  state fixture;
- all 65 managed gross returns reproduce the Gate C fixture;
- final state remains:
  `Cash=5.772139005015864`,
  `Invested=22.378562058401503`,
  `TotalAccount=28.150701063417365`;
- population standard deviation preserves the cell-15 population-statistic
  semantics, with cross-environment last-bit variation treated as numerical
  tolerance rather than a behavioral deviation.

Compatibility does **not** include:

- a historical-trade provenance claim;
- Upbit/TradingView execution, fee, fill, order, or market-data semantics;
- the alternate cell-5 64-return path;
- stale cell-24 `MDD(B)`;
- random simulation or plotting behavior;
- a generic risk-management or portfolio framework.

### 17.4 Shared-abstraction review

No new shared abstraction is approved.

The project already has evidence-backed shared metrics for calendar CAGR and
running-peak MDD, but neither is required to reproduce the selected eighth-target
state transition. The legacy cell-7 statistic is a local population-standard-
deviation summary and does not justify a new project-wide statistics layer.

The Gate E implementation should therefore use a named, narrow compatibility
module rather than extending an existing execution, portfolio, or analytics
engine.

### 17.5 Gate E implementation and acceptance direction

The smallest coherent Gate E slice should:

1. implement an explicit ordered return-input model and a pure
   `Kriskmanagement` compatibility calculation;
2. keep notebook, pandas, network, plotting, and interactive-state dependencies
   outside the calculation core;
3. preserve the exact initial state, branch condition, branch equations,
   total-account identity, and adjacent managed-return calculation;
4. expose structured row states rather than notebook print/display output;
5. preserve population-standard-deviation semantics locally;
6. reject non-finite return inputs and ambiguous/reordered CSV input rather than
   silently coercing them;
7. add focused tests for both branch equations, `GrossReturn == 1`, the total
   identity, input validation, and summary-statistic semantics;
8. add a full regression over all 65 inputs / 66 states / 65 managed returns;
9. require exact branch counts and final state;
10. compare frozen state and managed-return values at binary64-scale tolerance
    without weakening the Gate C fixture; compare the population standard
    deviation with a fixed `abs=1e-15` tolerance, which is wider than the
    observed `2.78e-17` environment residual while still detecting material
    drift;
11. run the complete repository pytest suite and Ruff before Gate F closure.

Allowed intentional differences are limited to explicit input/output structure,
validation, removal of notebook side effects, and omission of stale/unrelated
cells. No financial/state-transition semantic difference is approved.

### 17.6 Gate D conclusion — eighth target

**Gate D is complete for the fixed 65-return `Kriskmanagement` transformation.**

Approved Gate E boundary:

- **REDESIGN** the embedded notebook input into an explicit ordered return
  boundary;
- **KEEP SEMANTICS / REIMPLEMENT** normalization, initial state,
  `Kriskmanagement` state transitions, managed returns, and population-standard-
  deviation semantics;
- **DROP** notebook display side effects and stale cell-24 `MDD(B)` from this
  slice;
- **DEFER** return provenance, corrected managed-path MDD, unrelated exploratory
  cells, and any generic risk-management abstraction.

Gate E is the next active gate.

### 17.7 Gate E implementation status

Gate E is **implemented** for the fixed 65-return compatibility boundary.

Added production modules:

- `src/stockexercise/upbit_risk_management.py`;
- `src/stockexercise/upbit_risk_management_csv.py`.

Added tests:

- `tests/test_upbit_risk_management.py`;
- `tests/test_upbit_risk_management_csv.py`;
- `tests/test_upbit_risk_management_regression.py`.

Implemented behavior matches the Gate D decision:

- explicit ordered `Index,ReturnPercent` input boundary;
- exact initial state and `GrossReturn >= 1` / `< 1` branch semantics;
- exact cash/invested state-transition arithmetic;
- structured 66-row state result;
- 65 adjacent managed gross returns;
- local population-standard-deviation summary;
- no stale cell-24 MDD, no notebook display side effects, and no generic
  portfolio/risk-management abstraction.

Independent committed-fixture replay produced mismatch 0 for all 66 states and
all 65 managed returns, with branch counts 38 / 27 and the exact frozen final
state. Complete repository pytest and Ruff remain Gate F work.

Gate E status: **implemented**. Gate F status: **pending**.

### 17.8 Gate F/G closure

User-local complete-checkout validation:

```text
79 passed in 1.14s
All checks passed!
```

Closure result:

- Gate F complete-repository pytest: PASS;
- Ruff: PASS;
- the full 65-input / 66-state / 65-managed-return regression is included;
- no Gate C fixture or tolerance change was required;
- no post-Gate-E state-transition semantic change was required;
- canonical EN/KO documentation and handoff are synchronized.

Therefore the eighth fixed-return risk-management compatibility slice is
complete through Gate G.

Final classification remains unchanged:

- **REDESIGN** — embedded notebook return input -> explicit ordered CSV boundary;
- **KEEP SEMANTICS / REIMPLEMENT** — normalization, initial state,
  `Kriskmanagement` transitions, managed returns, population-standard-deviation
  semantics;
- **DROP** — notebook display side effects and stale cell-24 `MDD(B)`;
- **DEFER** — historical return provenance, corrected managed-path MDD, unrelated
  exploratory cells, and generic portfolio/risk-management abstractions.

## 18. Ninth selected target — domestic-equity fundamental factor calculation

### 18.1 Gate B result

The selected boundary is the deterministic factor-calculation slice operating on normalized historical
financial/market inputs, not the full live web-acquisition workflow.

Primary evidence includes legacy revision
`7574aea6b09207b9704261338c3da10071d9cc95`, `실험용/Values.py`,
`실험용/stock program_ver_naver007KOSPI.ipynb`, and historical workbook
`kospi20220823.xlsx`.

Gate B recorded, without correcting, three material discrepancies: standalone
`Values.py::EPSGrowthYOY` lacks `return A` while the selected notebook returns the value; the
legacy PBR/ROE labels use the positional total-assets denominator; and share-count display/EPS indices
do not match the indices used by the labeled share-count-change helpers.

### 18.2 Gate C frozen baseline

Committed fixture:

- `tests/fixtures/domestic_fundamental_factors/input_fundamentals.csv`;
- `tests/fixtures/domestic_fundamental_factors/expected_factors.csv`;
- `tests/fixtures/domestic_fundamental_factors/metadata.json`.

Source-family provenance is verified while the exact generating notebook version remains unresolved.

Five representative workbook rows freeze twelve primary-path calculations: PER/PBR/PCR/PSR,
legacy ROE/GP/A, sales QoQ/YoY, net-income QoQ/YoY, trailing operating cash flow, and trailing net
income.

Fixture SHA-256:

- input: `2899935bc726c71aa1064c129baeb1d0e7cdb6c0f97b6bdc38490d1dd0703fad`;
- expected: `d443f163fcad72931b6abee0b28bdaf40fb752cfe745c7beccad874c01532a45`.

The five-row replay has maximum absolute residual `2.2737367544323206e-13` and maximum
scale-adjusted relative residual `4.4368519110436454e-16`. Frozen replay policy is
`rel_tol=1e-12`, `abs_tol=1e-12`.

EPS growth, share-count changes, annual fallback paths, live acquisition, and point-in-time filing
availability remain outside Gate C.

### 18.3 Current migration state

- Gate A: complete for ninth-target selection;
- Gate B: complete;
- Gate C: complete;
- Gate D: complete;
- Gate E: implemented;
- Gate F: validated;
- Gate G: complete;
- Integration: merged into `main` via PR #4 (merge commit `ef89365cf0d9d44d6a7f7446a69685889b54b268`).

Gate D must explicitly decide how to treat the legacy PBR/ROE label-formula mismatch before any
production implementation.

### 18.4 Gate D classification — ninth target

Gate D classification:

- **KEEP SEMANTICS / REIMPLEMENT**
  - sales QoQ / YoY;
  - net-income QoQ / YoY;
  - trailing operating cash flow;
  - trailing net income;
  - PER / PCR / PSR / GP/A;
  - the numerical formula behind legacy `PBR`: `MarketCap / TotalAssets`;
  - the numerical formula behind legacy `ROE`: `100 * TrailingNetIncome / TotalAssets`.
- **REDESIGN**
  - replace positional `fin_elementN*` plus global `stock_tvalue` with named, unit-explicit,
    target-specific input data;
  - replace mixed float/`"NA"` output behavior with an explicitly validated finite-numeric supported domain;
  - rename legacy `PBR` compatibility output to `LegacyMarketCapToAssetsRatio`;
  - rename legacy `ROE` compatibility output to `LegacyTrailingNetIncomeToAssetsPercent`.
- **DEFER**
  - conventional PBR/ROE;
  - EPS growth;
  - share-count changes;
  - annual fallback;
  - isolated `Values.py::EPSGrowthYOY` missing-return fix;
  - live web acquisition;
  - point-in-time filing policy;
  - exact notebook-version provenance;
  - generic/shared factor abstraction.
- **DROP**
  - none at project-wide scope.

The Gate C fixture remains immutable. Historical `LegacyPBR` / `LegacyROEPercent` columns stay as
regression-oracle identities and map to explicitly named renewal compatibility fields.

Gate E acceptance requires a target-specific pure calculator, 5-row x 12-output fixture regression,
unchanged `rel_tol=1e-12` / `abs_tol=1e-12`, explicit typed/unit-bearing boundaries, no network or
global state in the core calculation, explicit rejection of non-finite/required-zero-denominator inputs,
focused formula tests, and no shared factor framework.

**Gate D complete. Gate E next.**

### 18.5 Gate E implementation status

Gate E is **implemented**.

Added production:

- `src/stockexercise/domestic_fundamental_factors.py`.

Added tests:

- `tests/test_domestic_fundamental_factors.py`;
- `tests/test_domestic_fundamental_factors_regression.py`.

The implementation matches Gate D: named/unit-explicit inputs, a pure calculation core, all twelve frozen
numerical semantics, explicit compatibility names for the historical PBR/ROE behaviors, no conventional
`pbr`/`roe` public fields, finite numeric validation, required zero-denominator rejection, and no
network/Selenium/global-state/shared-factor framework.

The Gate C fixture and tolerance are unchanged.

Isolated targeted pytest:

```text
11 passed in 0.06s
```

Python compilation passed. Ruff is unavailable in the current execution environment. Complete-repository
pytest and Ruff remain Gate F work.

Gate E status: **implemented**. Gate F status: **pending**.

### 18.6 Gate F/G closure

Complete local branch validation reported:

```text
90 passed in 0.98s
All checks passed!
```

Closure confirms:

- complete-repository pytest PASS;
- Ruff PASS;
- the five-row / twelve-output Gate C regression is included in the passing suite;
- fixture/tolerance unchanged;
- no semantic drift between Gate D classification and Gate E implementation;
- canonical documentation/worklog synchronized.

The ninth domestic-equity fundamental factor calculation slice is complete through Gate G.

Final classification remains unchanged from section 18.4.

Gate A-G status: **complete**.

## 19. Tenth selected target — KOSPI/KOSDAQ Small composite market-timing signal

### 19.1 Gate B result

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

The two notebooks use different live acquisition providers/parsers but the same downstream signal formula.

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

The parsing contract freezes strict seven-field quoted rows, date-space removal, close comma
removal/binary64 parsing, strict newest-first source order, duplicate rejection, same-date alignment, and
oldest-first normalized fixture order.

The signal contract includes the current observation in MA3/5/10 and preserves the legacy current-first
floating-point summation order.

Excluded: live browser acquisition, provider DOM parsing, datetime output, missing/non-finite semantics,
trade execution timing, downstream portfolio logic, and one-state API redesign.

### 19.3 Current migration state

- Gate A: complete;
- Gate B: complete;
- Gate C: complete;
- Gate D: complete;
- Gate E: implemented;
- Gate F: validated;
- Gate G: complete;
- Integration: merged into `main` via PR #5 (merge commit `66a5cad26acd00953c0c31083dd1ec5351ead847`).

Gate D must decide in particular whether the two complementary legacy labels remain public compatibility
outputs or are redesigned into one regime state, and how much of parsing/alignment belongs in the
production boundary.

### 19.4 Gate D classification — tenth target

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
  - duplicated two-label output -> one compatibility state:
    `BUY_CONDITION` or `SELL_CONDITION`;
  - implicit non-finite/missing behavior -> explicit validation;
  - minimum ten observations, strictly increasing unique dates, and finite closes define the supported
    production domain.
- **DEFER**
  - raw legacy CSV parser as a production adapter;
  - independent-series join/alignment adapter;
  - live SamsungPOP/Investing.com acquisition;
  - Selenium/provider DOM parsing;
  - timezone/session-close/freshness semantics;
  - source-download provenance recovery;
  - execution timing;
  - downstream selection/portfolio logic;
  - generic market-regime/time-series abstraction.
- **DROP**
  - `datetime.now()` diagnostic output;
  - ad-hoc stdout/debug signal formatting.

Gate E core starts from normalized `aligned_closes.csv`; the raw parsing contract remains Gate C
provenance evidence.

Gate E acceptance requires 2,107 inputs -> 2,098 outputs, exact date/numeric oracle regression, 1,500/598
state counts, focused boundary tests, no network/browser/global state, and unchanged fixtures.

**Gate D complete. Gate E next.**

### 19.5 Gate E implementation status

Gate E is **implemented**.

Added production:

- `src/stockexercise/small_cap_market_timing.py`.

Added tests:

- `tests/test_small_cap_market_timing.py`;
- `tests/test_small_cap_market_timing_regression.py`.

The implementation matches Gate D: chronological named observations, a pure current-inclusive MA3/5/10
signal core, primary legacy current-first accumulation order, one `BUY_CONDITION` /
`SELL_CONDITION` compatibility state, and explicit minimum-length/date-order/finite-close validation.
No raw provider parser, browser/network, wall-clock state, execution behavior, or shared framework was added.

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

Complete local branch validation:

```text
99 passed in 1.01s
All checks passed!
```

Closure confirms:

- complete-repository pytest PASS;
- Ruff PASS;
- focused tests and the full 2,098-row Gate C regression are in the passing suite;
- frozen fixtures unchanged;
- no semantic drift between Gate D classification and Gate E implementation;
- deferred/drop boundaries retained;
- canonical documentation/worklog synchronized.

The tenth KOSPI/KOSDAQ Small composite market-timing slice is complete through Gate G.

Gate A-G status: **complete**.  
Integration status: **merged into `main` via PR #5; merge commit `66a5cad26acd00953c0c31083dd1ec5351ead847`**.



## 20. Eleventh selected target — dynamic quant/USD inverse-volatility allocation

### 20.1 Gate B result

Selected target: code cell 8 of `실험용/달러+퀀트 백테스트_코드만.ipynb`, notebook blob
`f827e2fdca8529faef499d22dad306a84e586b92`, legacy revision
`7574aea6b09207b9704261338c3da10071d9cc95`.

The source labels the path `리스크패리티`, but observed semantics are a deterministic two-sleeve
inverse-volatility allocation using previous-month population standard deviations:

```text
a_quant = std_fx / (std_quant + std_fx)
b_fx    = 1 - a_quant
```

The cell reuses the same archived FX/quant-account inputs as the fifth target. Gate B traces the
volatility window, dynamic weight, USD trade, quant-sleeve rescaling, FX marking, fee/truncation,
residual-KRW, MDD, and reporting flow end to end. Full source-derived replay is possible from the
existing normalized fifth-slice inputs, but no eleventh-target Gate C fixture has been frozen.

A hard-coded cell-5 `RiskParity` point agrees exactly on source-form CAGR
`0.18196112182709445` but differs slightly in daily standard deviation from the Gate B replay, so it is
not promoted to baseline evidence.

### 20.2 Current migration state

- Gate A: complete for eleventh-target selection;
- Gate B: complete;
- Gate C: complete;
- Gate D: complete;
- Gate E: validated;
- Gate F: complete;
- Gate G: **complete**;
- Integration: merged into `main` via PR #6; merge commit `0a2b0b1a78f85c64425e33c2654b5aba12aec1a1`.

Gate C freezes a 3,897-row source-derived state/weight oracle in `tests/fixtures/usd_quant_inverse_volatility/`, reusing the exact locked fifth-slice normalized inputs by stable Git blob and SHA-256 identity. The separate cell-5 hard-coded `RiskParity` CAGR matches the baseline exactly, while its daily standard deviation remains a small unresolved secondary-summary discrepancy and is explicitly excluded from the compatibility oracle.

Gate D classification is recorded below in sections 20.4-20.6. The frozen inverse-volatility weighting and legacy accounting path are preserved inside the named compatibility slice, brittle mechanics and misleading naming are redesigned, unsupported/reporting-only behavior is dropped, and corrected accounting plus broad shared abstraction remain deferred.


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

### 20.4 Gate D classification — eleventh target

The eleventh target is migrated as a named **legacy-compatibility inverse-volatility allocation slice**. Gate D distinguishes the observed allocation policy from the notebook's broader `리스크패리티` label and does not infer a covariance-aware/general risk-parity model.

| Legacy behavior / component | Decision | Renewal treatment | Compatibility / evidence |
|---|---|---|---|
| Machine-specific paths, pandas notebook loading, CP949/thousands source parsing | **REDESIGN** | Reuse the locked normalized FX/quant input contract; production core receives typed normalized rows | Structural only; Gate C reuses the exact fifth-slice normalized inputs |
| Notebook label/comment `리스크패리티` | **REDESIGN** | Public/domain name: **two-sleeve inverse-volatility quant/USD allocation**; do not expose a generic `risk_parity` API | Selected cell uses standalone volatilities only; no covariance or risk-contribution solver |
| Initial KRW 50,000,000, initial 50:50 state, 2007-01-02 / 2007-01-03 initialization | **KEEP SEMANTICS / REIMPLEMENT** | Explicit compatibility config and initialization validation | Frozen first states share the fifth-target boundary |
| Quant dates drive the state loop; exact-date FX lookup; FX-only dates ignored | **KEEP SEMANTICS / REUSE CONTRACT** | Reuse the fifth-target alignment contract; no interpolation/forward-fill | Same exact archived inputs and dates |
| Previous-calendar-month adjacent-return window sampled on quant dates | **KEEP SEMANTICS / REIMPLEMENT** | Date-aware previous-month window over adjacent quant observations; FX close returns sampled on the same quant dates | Gate C freezes 189 windows and their counts |
| Reverse/current-first source accumulation order inside the previous-month window | **KEEP SEMANTICS / REIMPLEMENT** | Preserve binary64 accumulation order for means/variances | Material to frozen volatility/weight values |
| Population standard deviation, denominator `N` | **KEEP SEMANTICS / REIMPLEMENT** | Preserve exactly for quant and FX sleeve return volatility | Frozen `QuantStd` / `FXStd` fields |
| Empty/invalid window or `std_quant + std_fx == 0` implicit failure | **REDESIGN** | Fail loudly with explicit validation; allow one zero-vol sleeve if the sum remains positive | Gate C observes no zero-length windows and no zero denominator, so validation does not change the baseline |
| Dynamic weight `a = std_fx / (std_quant + std_fx)`, `b = 1-a` | **KEEP SEMANTICS / REIMPLEMENT** | Preserve as the named inverse-volatility allocation policy | 189 frozen monthly weights; quant-weight range `0.168748...` to `0.733836...` |
| Literal `DateList`/string slicing/month-list mechanics | **REDESIGN** | Use parsed dates and explicit previous-month/window helpers | Preserve exact membership, order, and first-quant-row month transition semantics |
| Rebalance on first available quant row of each new month | **KEEP SEMANTICS / REIMPLEMENT** | Same date-aware month-transition rule as the fifth compatibility slice | Exactly 189 frozen rebalances |
| Weight is computed before the USD trade; trade uses pre-rebalance `SMA/DMA`; quant sleeve is then rescaled using current quant return and new weight | **KEEP SEMANTICS / REIMPLEMENT** | Preserve exact ordering | Material to the 3,897-row oracle |
| Quant sleeve remains exogenous archived `TotalAsset`; month-start/intra-month rescaling and integer truncation | **KEEP SEMANTICS / REIMPLEMENT** | Preserve operation order and Python `int` behavior | Material to state path |
| Initial FX buy, integer USD, FX fee `0.00175`, USD-buy/sell formulas, `ceil` sell quantity, current-close FX mark | **KEEP SEMANTICS / REIMPLEMENT** | Preserve selected-cell arithmetic | 103 buy / 86 sell frozen branches |
| Negative residual KRW | **KEEP SEMANTICS / REIMPLEMENT** for compatibility | Permit and expose diagnostic count/minimum; do not silently clamp or borrow-correct | 3,835 frozen negative-residual rows; intended corrected semantics are not evidenced |
| Corrected/non-negative FX cash-transfer accounting | **DEFER** | Separate intentionally incompatible path with its own baseline | Would change financial results |
| Python binary64 plus source `int` / `ceil` operation order | **KEEP SEMANTICS / REIMPLEMENT** | Do not replace with Decimal/exact-rational arithmetic in compatibility path | Weight/state fixture is binary64-derived |
| Running-peak MDD | **KEEP SEMANTICS / REUSE SHARED FINAL METRIC** | Reuse `stockexercise.metrics.running_peak_mdd` for final MDD after regression proves `-6.04%`; retain row-level peak/worst fields for localization | Same convention already validated across multiple slices |
| Hard-coded `15.76` CAGR exponent | **KEEP SEMANTICS / REIMPLEMENT** only as explicit `legacy_cagr` reporting | Do not present as canonical calendar CAGR | Gate C freezes exact source-form CAGR `0.18196112182709445` |
| Canonical calendar CAGR for this portfolio | **DEFER** | Separate corrected/reporting result if later required | Must not silently replace legacy reporting in the compatibility slice |
| Cell-8 daily-return population std calculation | **KEEP SEMANTICS / REIMPLEMENT** as explicit legacy/source-derived reporting | Compute from the produced Asset path using population denominator; keep target-local until broader metric conventions are approved | Gate C baseline `0.004545056085639903` |
| Cell-5 hard-coded `RiskParity` daily std `0.004544486213524228` | **DROP FROM EXECUTABLE CONTRACT / RETAIN AS EVIDENCE** | Keep only in metadata/docs as unresolved secondary historical evidence | No stored cell-8 output or recoverable environment reproduces it; CAGR alone matches |
| `random`, NumPy/Matplotlib imports, dead `TDC`, `MonthlyEarningRateList`, unused annual mean/std lists, print/plot side effects | **DROP** | No runtime equivalent | Do not affect the frozen state/weight path |
| Generic project-wide portfolio/execution/rebalancing engine | **DEFER** | Do not introduce | Evidence is still heterogeneous and materially different across strategies |
| Shared quant/USD accounting kernel with fifth slice | **DEFER EXTRACTION; REVIEW AFTER GATE F** | Initial Gate E may reuse existing input/metric contracts but keeps the new allocation/accounting implementation target-specific; after both fifth and eleventh regressions pass, perform a behavior-preserving abstraction review | Cells 0/6/7/8 share a strong skeleton, but cell 10 already modifies FX-state behavior; second renewal implementation is not yet validated |

No **KEEP WITH FIX** financial decision is made. Suspicious negative residual cash is preserved only inside the named compatibility path because intended corrected semantics are not established.

#### Shared-abstraction review

Gate D breadth survey of notebook cells 0, 6, 7, 8, and 10 found:

- cells 0/6/7/8 share the same quant-driven monthly state loop, FX buy/sell arithmetic, quant-sleeve scaling, current-close marking, and integer/truncation skeleton;
- cells 6/7 change the monthly allocation policy through momentum-style weights;
- cell 8 changes the monthly allocation policy through inverse volatility;
- cell 10 retains much of the skeleton but adds a separate dollar market-timing state path and therefore is not evidence for a universal accounting engine.

This is enough evidence to reuse the **existing normalized input/alignment contract and shared final MDD metric**, but not enough to widen the current slice into a generic portfolio engine during Gate E. The post-Gate-F review should compare the two validated renewal implementations and extract only behavior that is exact and policy-independent.

### 20.5 Gate E implementation direction — eleventh target

The smallest coherent Gate E slice should:

1. add a named module such as `src/stockexercise/usd_quant_inverse_volatility.py` rather than a generic `risk_parity` module;
2. reuse the fifth-slice normalized FX/quant input contract and exact-date alignment semantics without duplicating raw-source parsing;
3. implement a pure previous-month volatility/weight policy using adjacent quant-date returns, same-date FX closes, reverse/current-first binary64 accumulation, population standard deviation, and explicit degenerate-window validation;
4. preserve initial 50:50 state, compatibility dates, first USD purchase, first-quant-row monthly rebalancing, pre-rebalance trade decision, current-return quant rescaling, integer USD, fee, `int`/`ceil` ordering, current-close FX mark, and negative residual KRW;
5. expose the allocation policy under explicit inverse-volatility terminology and retain the notebook `리스크패리티` label only as provenance;
6. expose source-form `legacy_cagr` and source-derived daily-return population std with names that make their conventions explicit;
7. reuse shared final `running_peak_mdd` only after the 3,897-row regression confirms exact `-6.04%` compatibility;
8. do not make the cell-5 hard-coded daily std an acceptance target;
9. add focused tests for previous-month window membership/order, population variance, a one-zero-volatility sleeve, all-zero volatility rejection, first dynamic weight, buy/sell branches, December→January transition, negative residual KRW, missing FX dates, and invalid/non-finite data;
10. add full regression against `tests/fixtures/usd_quant_inverse_volatility/expected_states.csv` and metadata summary;
11. compare exact integer/event/date/window fields exactly and use a predeclared tight tolerance for binary64 weight/std/residual fields; tolerance must be justified from replay and must not be widened to match cell 5;
12. keep the initial implementation target-specific; do not refactor the fifth-slice accounting core in the same Gate E change;
13. after focused/full regression passes, perform a separate abstraction review before any shared accounting-kernel extraction;
14. rerun complete repository pytest and Ruff in Gate F.

### 20.6 Gate D conclusion — eleventh target

**Gate D is complete for the dynamic quant/USD inverse-volatility allocation target.**

The compatibility boundary preserves the literal inverse-volatility allocation and legacy accounting/numerical path while redesigning brittle source mechanics and misleading naming. Corrected non-negative cash accounting and canonical calendar CAGR remain deferred. The cell-5 hard-coded daily std is excluded from executable compatibility. A generic/shared accounting kernel is not approved inside the initial Gate E slice; abstraction review moves to after the second renewal implementation is regression-validated.


### 20.7 Gate E implementation status — eleventh target

The smallest target-specific implementation slice is now present on the working branch.

Added:

- `src/stockexercise/usd_quant_inverse_volatility.py`;
- `tests/test_usd_quant_inverse_volatility.py`;
- `tests/test_usd_quant_inverse_volatility_regression.py`.

The implementation:

- reuses `FXRateRow` / `QuantEquityRow` and the existing normalized CSV adapter contract;
- does not modify or refactor `usd_quant_50_50.py`;
- implements reverse/current-first previous-month return accumulation;
- implements population standard deviation and explicit zero-total-volatility rejection;
- preserves the approved inverse-volatility weight and legacy monthly accounting order;
- preserves integer USD, fee, `int`/`ceil`, current-close marking, and negative residual KRW;
- exposes explicit `legacy_cagr`, source-derived daily-return population std, and shared final running-peak MDD;
- excludes the cell-5 hard-coded daily std from executable acceptance.

Focused tests cover volatility convention, one-zero-volatility and all-zero-volatility cases, previous-month window ordering, buy/sell branches, December→January transition, missing FX, non-finite input, negative residual compatibility, and invalid initialization.

The full regression test compares all 3,897 frozen rows. Date/event/window/integer state is exact; binary64 weight/std/residual fields use predeclared `rel=0, abs=1e-9`. The tolerance is fixed before execution and is not related to the cell-5 discrepancy.

Static connector-side review found no >100-character Python lines, tabs, trailing whitespace, or unintended fifth-slice production changes. The repository has no CI workflow available for remote execution.

**Gate E is validated. User-local focused regression passed `13 passed in 0.35s`; complete repository validation passed `112 passed in 1.25s`; Ruff returned `All checks passed!`. Gate F is complete.**


### 20.8 Gate F validation and post-validation abstraction review

User-local post-fix validation on the complete working branch:

```text
python -m pytest -q tests/test_usd_quant_inverse_volatility.py tests/test_usd_quant_inverse_volatility_regression.py
13 passed in 0.35s

python -m pytest -q
112 passed in 1.25s

python -m ruff check .
All checks passed!
```

The initial `12 passed, 1 failed` residual-KRW mismatch was corrected by restoring the legacy `(1 - b)` rebalance arithmetic. The frozen Gate C fixture and predeclared `abs=1e-9` row tolerance were not changed.

Gate F result:

- focused behavioral + 3,897-row regression: PASS;
- complete repository suite: PASS;
- Ruff: PASS;
- frozen final Asset / MDD / CAGR / daily population std: regression-validated;
- fifth-slice production core: unchanged.

#### Post-validation shared-abstraction review

The now-validated fifth and eleventh renewal implementations share:

- `FXRateRow` / `QuantEquityRow`;
- input validation shape and exact-date FX alignment;
- initialization dates and initial FX purchase structure;
- first-quant-row monthly rebalance trigger;
- integer USD, fee, `int` / `ceil`, current-close marking;
- quant-sleeve month-start/intra-month rescaling;
- running-peak row diagnostics and shared final MDD;
- legacy CAGR structure.

However, Gate F also confirms that policy-independent appearance is not enough to justify a shared accounting kernel. The eleventh regression failure demonstrated that the legacy dynamic path depends on a source-specific binary64 detail: trade arithmetic recomputes `1 - b` instead of reusing stored `a`. A generic kernel introduced now would either need policy-specific arithmetic hooks or risk erasing exactly the compatibility semantics the regression is designed to protect.

Decision after Gate F:

- **KEEP** shared row/input contracts and shared final MDD;
- **KEEP LOCAL** each slice's monthly accounting loop for now;
- **DEFER** shared accounting/rebalancing kernel extraction;
- revisit only with a separate refactor baseline, preferably after another allocation-policy slice provides a third validated concrete use.

No code refactor is authorized as part of the eleventh slice closure.

**Gate F is complete. Next gate: Gate G documentation/handoff and PR preparation.**


### 20.9 Gate G documentation and handoff

Gate G was completed on the working branch and the slice is now integrated into `main` via PR #6.

Synchronized current-state documentation includes:

- README EN/KO: eleven-slice status and latest `112 passed in 1.25s` validation;
- architecture EN/KO: implemented eleventh inverse-volatility boundary and post-validation abstraction decision;
- data-flow EN/KO: Gate E/F completion and current validation;
- validation EN/KO: Gate E failure/fix history plus Gate F full-suite evidence;
- backtest-assumptions EN/KO: approved eleventh compatibility assumptions;
- legacy inventory EN/KO: migrated/validated and integrated;
- migration map EN/KO: Gates A-G complete;
- operational work log: final Gate F/G handoff.

No executable changes were made after the user-local `112 passed in 1.25s` / Ruff PASS run; subsequent changes are documentation-only.

**Eleventh migration slice status: complete through Gate G and integrated into `main` via PR #6 (merge commit `0a2b0b1a78f85c64425e33c2654b5aba12aec1a1`).**


## 21. Twelfth selected target — momentum-score dynamic quant/USD allocation

### 21.1 Gate A selection and Gate B result

Selected target: legacy revision `7574aea6b09207b9704261338c3da10071d9cc95`, notebook `실험용/달러+퀀트 백테스트_코드만.ipynb` blob `f827e2fdca8529faef499d22dad306a84e586b92`, code cell 6 (`#동적자분`).

This is the third materially distinct allocation policy in the same quant/USD source family while reusing the already characterized two-sleeve accounting skeleton and archived inputs. Gate B is complete.

The policy appends monthly quant-sleeve gross returns, keeps 50:50 allocation until 12 observations exist, then scores the most recent 1..12-month cumulative gross-return horizons. `MomentumScore` is the mean of twelve `cumulative >= 1` flags. Score 0 maps to `1/12`, score 1 maps to `11/12`, and other scores are used directly as the quant weight.

Full source-derived replay over the locked fifth-slice inputs produced 3,897 rows, 189 month transitions, 178 dynamic updates, 126 USD-buy and 63 USD-sell rebalances. First dynamic allocation: 2008-01-02.

Final source-derived result: Asset `3,495,957,225` KRW; legacy MDD `-10.62%`; CAGR `0.3093112519046879`; daily population std `0.00625807662553407`. CAGR and daily std exactly match the hard-coded cell-5 `dynamic` point.

### 21.2 Current migration state

- Gate A: complete for twelfth-target selection;
- Gate B: complete;
- Gate C: **complete**;
- Gate D: **complete**;
- Gate E: **complete / validated**;
- Gate F: **complete**;
- Gate G: **complete — integrated into `main` via PR #7**;

Gate D classification is recorded below. The narrow shared-accounting evidence threshold is now met, but extraction is deliberately sequenced after twelfth-target executable validation rather than mixed into the initial Gate E slice.

### 21.3 Current integration state

Gates A-G are complete and the slice is integrated into `main` via PR #7 (merge commit `63efd6257fc385aa57a454f1ddbdbbf0864c9d83`).


### 21.4 Gate C baseline identity

`expected_states.csv`: 3,897 rows; blob `545515ad2ed99d1296e830bd678fe799a4655061`; SHA-256 `e4602e27ee68bb69aa29fe42b30acf75142abfd6ea5b6c06bf78c2080c34e2b8`. `metadata.json` blob `b1f7b68ead997769f5bd1073e51205266ac2e374`. Locked fifth-slice inputs are reused by identity. Current next gate: **Gate D — migration classification**. No shared accounting/rebalancing kernel is approved by this capture.


### 21.5 Gate D classification — twelfth target

The twelfth target is migrated as a named **legacy-compatibility momentum-score quant/USD allocation slice**. The notebook comment `#동적자분` is provenance only; renewal names the observed policy rather than exposing a generic “dynamic allocation” API.

| Legacy behavior / component | Decision | Renewal treatment | Compatibility / evidence |
|---|---|---|---|
| Machine-specific paths, pandas notebook loading, CP949/thousands parsing | **REDESIGN** | Reuse the locked normalized FX/quant input contract; core receives typed normalized rows | Structural only; Gate C reuses the exact fifth-slice inputs |
| Generic source label/comment `#동적자분` | **REDESIGN** | Public/domain name: **momentum-score quant/USD allocation** | The observed rule is specifically a 1..12-month cumulative-horizon score |
| Dead `TDC`, unused `random`/NumPy/Matplotlib imports, print side effects | **DROP** | No runtime equivalent | Do not affect the frozen state path |
| Initial KRW 50,000,000, initial 50:50 state, 2007-01-02 / 2007-01-03 initialization | **KEEP SEMANTICS / REUSE CONTRACT** | Reuse the established quant/USD compatibility initialization contract | Same frozen first states as fifth/eleventh |
| Quant dates drive the loop; exact-date FX lookup; FX-only dates ignored | **KEEP SEMANTICS / REUSE CONTRACT** | Reuse fifth-slice row/alignment contract; no interpolation/forward-fill | Same locked source inputs |
| Literal string slicing / mutable `MonthList` transition mechanics | **REDESIGN** | Parsed dates and explicit year-month transition | Preserve first-quant-row-of-new-month behavior |
| Rebalance on the first available quant row of each new month | **KEEP SEMANTICS / REIMPLEMENT** | Date-aware monthly transition | 189 frozen transitions |
| Monthly quant gross return `1 + (SMA_end - SMA_begin) / SMA_begin` | **KEEP SEMANTICS / REIMPLEMENT** | Target-local allocation-policy state | Defines the monthly score input |
| Fewer than 12 monthly returns -> quant weight 0.5 | **KEEP SEMANTICS / REIMPLEMENT** | Explicit warm-up rule | First 11 transitions use 50:50 |
| Current-first cumulative products over trailing horizons 1..12 | **KEEP SEMANTICS / REIMPLEMENT** | Preserve literal horizon order and binary64 multiplication order | Defines the frozen score path |
| Horizon flag `cumulative gross return >= 1` | **KEEP SEMANTICS / REIMPLEMENT** | Explicit score predicate | Gate C freezes positive-horizon counts |
| Raw `MomentumScore = sum(flags) / 12` | **KEEP SEMANTICS / REIMPLEMENT** | Explicit named policy output | 178 frozen dynamic updates |
| Raw score 0 -> quant weight `1/12` | **KEEP SEMANTICS / REIMPLEMENT WITH FOCUSED BOUNDARY TEST** | Preserve the explicit source branch even though historical fixture does not hit it | Source-defined but Gate C occurrence count is 0 |
| Raw score 1 -> quant weight `11/12` | **KEEP SEMANTICS / REIMPLEMENT** | Preserve endpoint cap | Exercised 137 times in Gate C |
| Other raw scores -> quant weight = raw score; FX weight = `1 - a` | **KEEP SEMANTICS / REIMPLEMENT** | Preserve exactly | Observed applied quant-weight range 0.25..11/12 |
| Weight update occurs before USD trade; trade uses pre-rebalance SMA/DMA; quant sleeve then rescales with the new weight | **KEEP SEMANTICS / REIMPLEMENT** | Preserve operation order | Material to row-level oracle |
| Quant sleeve remains exogenous archived `TotalAsset`; month-start/intra-month rescaling; Python `int` truncation | **KEEP SEMANTICS / REIMPLEMENT** | Preserve literal numerical order | Material across all 3,897 rows |
| Initial FX buy, fee 0.00175, integer USD, buy/sell formulas, `ceil` sell quantity, current-close mark | **KEEP SEMANTICS / REIMPLEMENT** | Preserve the quant/USD compatibility arithmetic | 126 buy / 63 sell branches |
| Rebalance arithmetic recomputes `1 - b` rather than substituting stored `a` | **KEEP SEMANTICS / REIMPLEMENT** | Preserve literal binary64 operation order | Eleventh regression already proved this distinction can be material |
| Negative residual KRW | **KEEP SEMANTICS / REIMPLEMENT** for compatibility | Permit and expose diagnostics; do not silently clamp/correct | 3,651 frozen negative-residual rows |
| Corrected/non-negative FX cash-transfer accounting | **DEFER** | Separate intentionally incompatible path and baseline | Would change frozen financial results |
| Running-peak MDD | **KEEP SEMANTICS / REUSE SHARED FINAL METRIC** | Reuse existing shared final MDD after regression; keep row diagnostics for localization | Same convention already validated |
| Daily-return population standard deviation | **KEEP SEMANTICS / REIMPLEMENT** as explicit legacy/source-derived reporting | Compute from produced Asset path with denominator N | Gate C exactly matches cell-5 `dynamic` value |
| Hard-coded `15.76` CAGR exponent | **KEEP SEMANTICS / REIMPLEMENT** only as explicit `legacy_cagr` | Do not present as canonical calendar CAGR | Gate C exactly matches cell-5 `dynamic` CAGR |
| Canonical calendar CAGR | **DEFER** | Separate corrected/reporting result if later approved | Must not silently replace legacy reporting |
| Annual `earningratelist` mean/std bookkeeping whose result is not used by the final contract | **DROP** | Do not reproduce unused annual-stat bookkeeping | Does not affect state, CAGR, daily std, or frozen evidence |
| Generic project-wide portfolio/execution engine | **DEFER** | Do not generalize beyond this source family | Other migrated strategies retain materially different execution/accounting semantics |
| Narrow fifth/eleventh/twelfth quant/USD accounting transition | **DEFER EXTRACTION; APPROVE AS POST-GATE-F REFACTOR CANDIDATE** | Initial twelfth Gate E stays target-specific. After its regression validation, a separate behavior-preserving refactor may extract only the proven common state transition | Three-oracle diagnostic replay gives exact accounting-field reproduction; sequencing remains separate to preserve regression locality |

No **KEEP WITH FIX** financial decision is made. Suspicious legacy accounting/reporting behavior is either preserved inside the named compatibility slice or deferred to an intentionally incompatible future path.

### 21.6 Shared-abstraction review after the third frozen allocation policy

The architectural evidence threshold is now met for a **narrow quant/USD-family accounting transition**, not for a project-wide portfolio engine.

Evidence:

- fifth and eleventh are already validated renewal implementations;
- twelfth has a frozen 3,897-row Gate C oracle;
- legacy cells 6 and 8 use the same post-policy rebalance/accounting source block;
- breadth survey shows cell 7 also keeps that block while changing only the allocation-score policy;
- cell 10 introduces separate dollar market-timing state, so the boundary must not expand to the whole notebook family;
- a diagnostic replay treated monthly target quant weight as an external policy output and applied one common dynamic-form accounting transition to the frozen fifth, eleventh, and twelfth paths;
- for each path, all 3,897 rows matched on `Event`, `USDTradeQty`, `SMA`, `DMA`, `ResidualKRW`, `USDHoldings`, and `Asset`: **0 mismatches in each of the three oracles**;
- for the fixed 50:50 fifth path, the common `b * SMA` / `(1-b) * DMA` form with `a=b=0.5` is binary64-identical to its source-specialized half-difference formulas over the full frozen oracle.

Candidate shared responsibility after twelfth validation:

1. established typed FX/quant row contract and exact-date alignment;
2. compatibility initialization and first USD purchase;
3. monthly/intra-month accounting state transition given an externally supplied target quant weight;
4. literal `b = 1 - a`, then trade-side recomputation `legacy_quant_weight = 1 - b`;
5. integer USD, fee, `int`/`ceil`, residual-KRW update, current-close FX marking;
6. quant-sleeve rescaling and accounting row state.

Explicitly excluded from the candidate kernel:

- fixed / momentum-score / inverse-volatility weight generation;
- momentum return history and horizon scoring;
- inverse-volatility return-window/statistics logic;
- corrected cash accounting;
- canonical CAGR;
- project-wide execution semantics.

**Timing decision:** do not extract the kernel during the initial twelfth Gate E implementation. First obtain a passing twelfth full regression. Then perform a dedicated refactor whose acceptance contract is all three frozen oracles simultaneously. The deferral is now about sequencing and regression locality, not lack of architectural evidence.

### 21.7 Gate E implementation direction — twelfth target

The smallest coherent Gate E slice should:

1. add a named module such as `src/stockexercise/usd_quant_momentum_score.py`, not a generic dynamic-allocation module;
2. reuse existing `FXRateRow`, `QuantEquityRow`, event/input validation and normalized CSV contracts where behavior is already established;
3. implement target-local monthly gross-return history and the exact current-first 1..12 cumulative-horizon score;
4. preserve the <12-observation 50:50 warm-up, raw-score endpoint mappings, and `b = 1 - a`;
5. preserve legacy accounting order including trade-side `1 - b` recomputation, fee, integer USD, `int`/`ceil`, residual KRW, quant rescaling, and current-close mark;
6. expose source-form `legacy_cagr` and daily-return population std explicitly;
7. reuse shared final running-peak MDD only after regression proves exact compatibility;
8. add focused score tests including crafted raw-score 0 and 1 endpoint cases, mixed horizon scores, warm-up, cumulative-horizon order, and a month transition;
9. add accounting-focused tests for buy/sell branches, negative residual KRW, missing FX dates, invalid/non-finite inputs, and December→January;
10. add full 3,897-row regression against `tests/fixtures/usd_quant_momentum_score/expected_states.csv`;
11. compare discrete/integer fields exactly and use a predeclared tight binary64 tolerance for score/weight/residual fields; do not widen tolerance to absorb arithmetic rewrites;
12. assert exact summary CAGR and daily population std against Gate C metadata with tight tolerance;
13. keep fifth/eleventh production accounting loops unchanged in this Gate E change;
14. run focused tests, complete repository pytest, and Ruff before Gate F;
15. only after twelfth Gate F passes, open a separate all-three-oracle refactor task for the approved narrow accounting-kernel candidate.

### 21.8 Gate D conclusion — twelfth target

**Gate D is complete for the momentum-score dynamic quant/USD allocation target.**

The compatibility boundary preserves the literal momentum-score policy and the legacy numerical/accounting path while redesigning brittle notebook mechanics and removing dead/reporting-only state. Corrected non-negative FX accounting and canonical calendar CAGR remain deferred.

The third allocation-policy case provides sufficient evidence to define a narrow shared quant/USD accounting transition, including an exact zero-mismatch replay against all three frozen oracles. Extraction itself remains deferred until the twelfth executable implementation is regression-validated, and must be a separate behavior-preserving refactor rather than part of the initial Gate E migration.

**Next gate: Gate E — smallest coherent target-specific implementation.**


### 21.9 Gate E implementation status — twelfth target

Gate E target-specific implementation is now present on the working branch.

Added:

- `src/stockexercise/usd_quant_momentum_score.py`;
- `tests/test_usd_quant_momentum_score.py`;
- `tests/test_usd_quant_momentum_score_regression.py`.

The implementation follows the Gate D boundary:

- reuses `FXRateRow`, `QuantEquityRow`, `USDQuantEvent`, normalized CSV inputs, and shared final MDD;
- keeps momentum monthly-return history / cumulative-horizon scoring target-local;
- preserves <12-month 50:50 warm-up;
- preserves score-0 -> 1/12 and score-1 -> 11/12 endpoints;
- preserves trade-side `legacy_quant_weight = 1 - fx_weight` binary64 order;
- preserves fee, integer USD, `int`/`ceil`, negative residual KRW, current-close marking, and quant rescaling;
- computes source-form daily population std with the initial 50,000,000 -> first-row return included, matching cell-6 source semantics;
- does not modify fifth/eleventh production modules and does not extract the approved shared accounting candidate yet.

Focused test coverage includes score floor/cap, current-first horizon accumulation, 12-month requirement, initial-zero-return daily std, frozen initialization, warm-up, buy/sell branches, negative residual KRW, December->January, missing FX, non-finite input, and invalid initialization dates.

The full regression test predeclares:

```text
score / weight abs tolerance: 1e-15
other binary64 row fields:   1e-9
CAGR / daily std:            1e-15
```

and compares the entire 3,897-row Gate C oracle plus first/last dynamic state and final summary.

Available execution evidence in this environment:

- Python syntax compilation for new module and both test files: PASS;
- focused direct Python sanity execution of score endpoints/order, initialization, warm-up buy, sell/negative residual, and initial-zero-return std: PASS;
- repository pytest: NOT RUN;
- full 3,897-row pytest regression: NOT RUN as pytest test command;
- Ruff: NOT RUN (not available in the sandbox).

Therefore Gate E implementation is complete, but executable acceptance remains pending. Fifth/eleventh production loops remain unchanged.

**Next action:** run the focused twelfth tests, then the full repository pytest suite and Ruff; do not advance to Gate F until those results are recorded.


### 21.10 Gate E acceptance and Gate F validation — twelfth target

USER-VERIFIED executable validation:

```text
focused twelfth suite: 15 passed in 0.72s
complete repository: 127 passed in 3.23s
Ruff: All checks passed!
```

The frozen Gate C fixture and predeclared tolerances were unchanged. The full 3,897-row regression and complete repository regression/lint passed without tolerance widening, fixture edits, or post-run production correction.

Gate F keeps the narrow quant/USD accounting-kernel candidate approved, but extraction remains a separate behavior-preserving refactor after twelfth migration closure with fifth/eleventh/twelfth frozen oracles as simultaneous acceptance evidence.

**Gate E: PASS. Gate F: PASS. Next gate: Gate G.**


### 21.11 Gate G documentation / handoff closure — twelfth target

Gate G canonical synchronization is complete.

Updated/reviewed canonical pairs:

- `README.md` / `README.ko.md`;
- `docs/architecture.md` / `docs/architecture.ko.md`;
- `docs/data-flow.md` / `docs/data-flow.ko.md`;
- `docs/backtest-assumptions.md` / `docs/backtest-assumptions.ko.md`;
- `docs/validation.md` / `docs/validation.ko.md`;
- `docs/migration/legacy-inventory.md` / `docs/migration/legacy-inventory.ko.md`;
- `docs/migration/migration-map.md` / `docs/migration/migration-map.ko.md`;
- operational `docs/worklog/renewal-worklog.ko.md`.

No new intentional incompatibility or verified legacy-defect correction is introduced by this slice, so a new `legacy-deviations` document is not created. Corrected/non-negative FX accounting and canonical calendar CAGR remain deferred and do not silently replace compatibility results.

The README now distinguishes eleven slices integrated into `main` from the twelfth slice completed through Gate G on the working branch and pending integration. Current complete-repository validation is synchronized to `127 passed in 3.23s` with Ruff `All checks passed!`.

The twelfth slice has completed Gates A-G. Integration/merge is a separate Git action and is not performed without explicit user approval.


### 21.12 Integration review / PR #7

PR #7 `renewal: migrate momentum-score quant/USD allocation` is open against `main`.

Integration review result:

- changed files: 20;
- PR scope is limited to the twelfth production module, Gate C fixture/metadata, focused/regression tests, canonical EN/KO docs, and work log;
- fifth/eleventh production accounting modules are unchanged;
- GitHub reports `mergeable=true`;
- commit status checks report `total_count=0`, so no automated CI evidence is exposed;
- USER-VERIFIED executable evidence remains focused `15 passed in 0.72s`, full `127 passed in 3.23s`, and Ruff `All checks passed!`;
- no blocking code or documentation findings were identified.

The PR is review-ready and has not been merged. Merge requires separate explicit approval.


### 21.13 Main integration closure — PR #7

PR #7 was merged into `main` with merge commit `63efd6257fc385aa57a454f1ddbdbbf0864c9d83`.

- twelfth momentum-score quant/USD slice: Gates A-G complete / integrated;
- user-local executable evidence: focused `15 passed in 0.72s`, full `127 passed in 3.23s`, Ruff `All checks passed!`;
- no executable code change after merge;
- post-merge changes are current-state documentation synchronization only;
- narrow fifth/eleventh/twelfth accounting-kernel extraction remains a separate follow-up refactor.

## 22. Shared quant/USD accounting-kernel refactor

### 22.1 Implemented boundary

After the twelfth target passed Gate F, the previously approved narrow
fifth/eleventh/twelfth quant/USD accounting candidate was extracted as a separate
behavior-preserving refactor.

Implemented destination:

- `src/stockexercise/usd_quant_accounting.py`.

Shared responsibility:

- initial two-sleeve accounting state;
- source-compatible second-row USD purchase;
- monthly USD buy/sell rebalance;
- literal binary64 `b = 1 - a` and trade-side `1 - b` arithmetic;
- FX fee, integer USD, Python `int` / `ceil`, residual KRW;
- intra-month quant rescaling and current-close FX marking.

The fifth `usd_quant_50_50`, eleventh `usd_quant_inverse_volatility`, and
twelfth `usd_quant_momentum_score` runners now delegate that monetary transition
to the shared module.

The following remain target-specific or deferred:

- fixed / inverse-volatility / momentum-score allocation-policy generation;
- policy-specific history/statistics and public result/reporting contracts;
- corrected/non-negative cash accounting;
- canonical calendar CAGR for the legacy quant/USD portfolio family;
- generic project-wide execution/rebalancing semantics.

This refactor implements the boundary approved in section 21; it does not revise
the earlier legacy compatibility classifications or broaden them to a generic
portfolio engine.

### 22.2 Validation and integration

Initial local validation found three failures in newly added synthetic kernel
unit tests plus one Ruff import warning. The failures were traced to test
preconditions that omitted the source-like intra-month mark before the first
rebalance. The test helper and lint import were corrected; production kernel
code, strategy runners, frozen fixtures, and tolerances were unchanged.

Final USER-VERIFIED acceptance:

```text
selected refactor + fifth/eleventh/twelfth regressions: 13 passed in 1.24s
complete repository: 135 passed in 1.96s
Ruff: All checks passed!
```

PR #8, `refactor: extract shared quant/USD accounting kernel`, was merged into
`main` with merge commit
`6ebaf4c983b4ca210b6b1fe88e2840cc8b0108a9`.

Current status:

- shared accounting kernel: **implemented / validated / integrated**;
- allocation policies: **strategy-local**;
- corrected cash accounting and canonical CAGR: **deferred**;
- generic project-wide execution/rebalancing abstraction: **not approved**;
- active migration target: **none selected**.

No executable code changed after the PR #8 merge; post-merge reconciliation is
documentation-only.

## 23. Remaining Legacy Triage and Thirteenth Target Selection

### 23.1 Reclassification result

After PR #9 closed the twelfth-slice/accounting reconciliation, the remaining legacy landscape was re-surveyed breadth-first. The detailed candidate map is recorded in `docs/migration/legacy-inventory.md`, section 11.

Gate A planning labels are `MIGRATE`, `INSPECT`, `ARCHIVE`, and `DROP-CANDIDATE`. They are intentionally distinct from the formal Gate D migration classifications and do not authorize deletion.

The strongest remaining migration candidates are:

1. domestic cross-sectional factor ranking / stock selection;
2. weighted-momentum/WMA quant/USD allocation;
3. quant/USD dollar market timing.

Portfolio optimization, lower-timeframe Pine/TradingView logic, remaining crypto `.cell` strategies, domestic acquisition provenance, and the local-only KOSPI/KOSDAQ archive remain inspection targets.

### 23.2 Thirteenth target

The thirteenth migration target is selected as:

```text
domestic-equity cross-sectional factor ranking / stock selection
```

Initial boundary:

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

Order pricing, fills, portfolio accounting, market timing, and performance analytics remain outside the initial Gate B boundary.

Selection rationale:

- the ninth integrated slice already provides domestic fundamental-factor calculation;
- the tenth integrated slice already provides domestic small-cap market timing;
- the missing adjacent layer is the cross-sectional decision that transforms stock-level measurements into a selected set;
- fixed-identity strategy/result/factor-analysis artifacts exist for this family;
- historical OLE string evidence and research notes support a real ranking workflow, even though exact workbook formulas remain unresolved.

### 23.3 Working branch and historical branch treatment

Current working branch:

```text
renewal/domestic-factor-ranking-gate-b-v2
```

Base:

```text
main@02d7a1f1700397aec881539861b89f9a1a8c7234
```

The older `renewal/domestic-factor-ranking-gate-b` branch is 168 commits behind current `main` and contains only five documentation/work-log commits not present on `main`. It is evidence only; it must not be merged wholesale. Verified artifact identities and prior inspection observations may be re-used after reconciliation against current canonical state.

### 23.4 Gate B questions

Gate B must establish:

- the authoritative source artifact(s) for the selection rule;
- exact factor filters and rank direction;
- rank-combination formula;
- universe and eligibility exclusions;
- top-N count and tie handling;
- rebalance-date semantics;
- whether market timing is upstream, downstream, or orthogonal to stock selection;
- point-in-time / survivorship / statement-availability assumptions;
- a deterministic historical selected-stock oracle suitable for Gate C.

No implementation or Gate D compatibility decision is implied yet.

### 23.5 Gate B progress — textual source trace

Gate B has separated at least three historical strategy variants rather than treating the factor archive as one rule: a GP/A composite direction/filter variant, a separate weighted PSR/PCR/PER/PBR/ROE rank formula, and a simple-PER top-20 path.

These are verified source observations, not one migration contract. The primary GPA composite `.cell` formula remains unresolved, so Gate B remains **in progress**. See `docs/data-flow.md` section 29.

No Gate C baseline or Gate D classification has been created.

### 23.6 Gate B binary inspection result

Uploaded originals were hash-matched to the archived legacy blobs and parsed directly.

Key result: the primary composite `.cell` and the directly linked simple/GenPort result workbooks are **performance exports, not executable selection workbooks**. The primary composite, simple trailing-PER, and GenPort v1/v2 candidate workbooks contain zero BIFF FORMULA records relevant to ranking; the related XLSX result files likewise contain no formulas or selected-stock identifiers.

This invalidates the prior plan to close Gate B by extracting an authoritative selection formula from the primary `.cell` workbook.

Gate B remains **in progress**. The required next evidence is a matched historical date from the local-only domestic archive:

```text
KOSPI/KOSDAQ stock snapshot(s)
        +
recommendation / selected-stock output
        ↓
candidate rule replay
        ↓
exact selected identifier comparison
```

Only after one candidate rule reproduces a stable historical selected-stock set can Gate C freeze an oracle. No Gate C or Gate D transition is made in this step.

### 23.7 Gate B dated-snapshot replay result

The 2022-01-06 local archive pair was inspected and candidate ranking rules were replayed.

The file `20220106추천종목.xlsx` is not a selection oracle. It contains exactly all KOSDAQ rows followed by all KOSPI rows, with no hidden rows, filtering, formulas, conditional formatting, or selection flag.

Diagnostic replay confirms that the surviving textual interpretations are not interchangeable: plausible weighted-rank, equal-rank composite, and lexicographic composite interpretations have top-20 overlaps of 0 / 0 / 1 pairwise.

Gate B therefore cannot select an authoritative rule from this date alone.

Preferred next evidence: local `kospi20221004.xlsx` + `kosdaq20221004.xlsx`, because `20221004추천종목.txt` already exists in the archived legacy repository and can serve as the selected-output side of an exact replay comparison.

No Gate C baseline is frozen.

### 23.8 Gate B 2022-10 partial replay

The uploaded KOSPI file is the required 2022-10-04 snapshot, but the KOSDAQ file is a verified 2022-10-14 snapshot.

The exact KOSPI half of `20221004추천종목.txt` identifies 11 selected KOSPI names. Four have negative PER, two negative PCR, and all eleven have ROE below 14; therefore the previously observed positive-PER / positive-PCR / ROE>=14 historical filter cannot be the complete rule for this recommendation set.

The same eleven names are concentrated in the low-market-cap tail (ascending market-cap ranks 1, 4, 9, 10, 15, 16, 24, 29, 40, 43, 65), supporting market-cap preference but not yet a unique formula.

Gate B remains **in progress**. Exact joint/separate-market replay requires `kosdaq20221004.xlsx`. No Gate C baseline is created from the mixed-date bundle.

### 23.9 Gate B closure, Gate C limitation, and Gate D classification

The exact same-date 2022-10-04 KOSPI/KOSDAQ snapshot pair was combined with archived `20221004추천종목.txt`, completing the historical input/output pair.

Verified boundary:

```text
KOSPI 2022-10-04:    768 rows
KOSDAQ 2022-10-04: 1,494 rows
combined universe:  2,262 rows
historical selected names: 35 / 35 identifiable
```

The final selection transform is not recoverable from the surviving code/result artifacts. The visible GPA-composite eligibility interpretation excludes 13 of the 35 historical selections, while the separate weighted-rank expression's combined-universe top-35 overlaps the historical set by only one name. Selecting one exact legacy rule from the current evidence would therefore promote inferred intent into a compatibility claim.

Gate C compatibility-baseline decision:

- preserve the same-date snapshots and 35-name output as historical evidence;
- do not freeze an exact legacy-selection compatibility baseline because no deterministic transform is available;
- do not use exact reproduction of the 35-name set as an acceptance criterion for the redesigned rule.

USER DECISION — 2026-10-01:

#### DEFER

Defer reconstruction of the following exact legacy compatibility semantics:

- final cross-sectional score/rank-combination semantics;
- joint KOSPI/KOSDAQ versus market-separated ranking;
- exact eligibility/exclusion rules;
- top-N and tie handling;
- whether an external GenPort/manual step produced the recommendation output;
- historical point-in-time, survivorship, and statement-availability semantics.

Reason: the input and output are verified, but no executable/source evidence survives for deterministic replay of the intervening transformation.

#### REDESIGN

Design a new explicit contract for renewal domestic-equity cross-sectional stock selection.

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

This redesign is scoped **only to the domestic-equity selection layer**. Market timing, order execution, portfolio/accounting, and performance analytics are not automatically included.

Compatibility impact:

- the new rule will not be claimed as a legacy-compatible reproduction of the 35 names in `20221004추천종목.txt`;
- the 35-name set remains historical diagnostic evidence only;
- existing integrated semantics of the upstream domestic fundamental-factor calculation remain unchanged;
- no production code/tests/fixtures are changed by this decision step.

Before Gate E implementation, the acceptance contract must explicitly define and receive approval for:

- universe and point-in-time policy;
- factor inputs and direction/weight or ordering;
- eligibility/exclusion policy;
- selected count and tie behavior;
- rebalance/selection timestamp;
- NaN/non-finite/duplicate handling;
- deterministic fixture and expected selected identifiers.

**Gate D classification is complete. The next active gate is Gate E — Small implementation slice; production implementation must not begin until the canonical redesign contract is approved.**

### 23.10 Approved Gate E contract — redesigned domestic-equity selection

On 2026-10-01, the user requested and approved the concrete REDESIGN contract referenced by migration-map section 23.9.

The canonical contract lives in `docs/architecture.md` section 47. This section records only migration status and acceptance boundary.

Approved decisions:

- joint KOSPI + KOSDAQ ranking universe;
- upstream as-of membership / no-survivorship-backfill / availability-time contract;
- factors: market cap, PER, PCR, PSR, and GP/A;
- positive-value eligibility for all five ranking inputs;
- equal-weight competition-rank sum;
- lower composite score is better;
- exact ties broken by stock code;
- `selected_count` is required explicit configuration with no default;
- the misleading legacy PBR/ROE outputs are excluded from the initial score;
- selection output is for downstream use after `selection_at`, not same-close execution;
- no sector filter, market quota, market timing, execution, portfolio/accounting, or analytics in this slice.

Deterministic acceptance fixture:

```text
tests/fixtures/domestic_equity_selection/
```

The fixture is synthetic evidence for redesigned semantics and must not be described as a legacy regression baseline.

The Gate E implementation target is `src/stockexercise/domestic_equity_selection.py`. No generic ranking framework or pandas/runtime dependency is approved.

**Contract status: APPROVED. Gate E implementation may begin.**

### 23.11 Gate E implementation status — redesigned domestic-equity selection

The approved section 23.10 contract has been implemented.

Added:

- `src/stockexercise/domestic_equity_selection.py`;
- `tests/test_domestic_equity_selection.py`;
- `tests/test_domestic_equity_selection_regression.py`.

The implementation consumes the frozen synthetic fixture under `tests/fixtures/domestic_equity_selection/` and implements the exact approved ranking, exclusion, tie, availability, and shortfall semantics.

Targeted validation:

```text
15 passed in 0.09s
Python compile: passed
>100-character lines in changed Python files: 0
Ruff: not run — module unavailable in current execution environment
```

No pandas or network dependency was introduced. Legacy compatibility claims are unchanged: this selector is a REDESIGN and is not required to reproduce the historical 35-name set.

**Gate E status: implemented. Next active gate: Gate F — Validation and regression.**

### 23.12 Gate F validation and PR readiness — thirteenth target

USER-VERIFIED complete-repository validation on 2026-10-02:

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
- the approved synthetic selection contract is unchanged;
- no legacy compatibility claim is added;
- the historical 35-name recommendation remains diagnostic evidence only.

**Gate F status: COMPLETE.**

The target now enters **Gate G — Documentation and handoff**. The branch becomes PR-ready after this
validation/documentation commit. PR creation and merge are separate externally visible actions and
are not performed by this preparation step.

### 23.13 Integration review / PR #10

PR #10 was opened after final review of the thirteenth-target branch diff.

PR:

```text
#10 feat: add redesigned domestic equity selection
head: renewal/domestic-factor-ranking-gate-b-v2
base: main
```

Pre-PR review findings:

- the branch was 10 commits ahead / 0 behind `main`;
- changed files are limited to canonical docs, work log, the domestic-equity selector, synthetic fixture, and focused tests;
- production selector semantics match the approved architecture contract for factor direction, competition ranking, equal-rank sum, tie breaking, availability, and exclusions;
- fixture metadata and regression expectations match the approved contract;
- Gate F evidence records USER-VERIFIED `150 passed in 3.84s` and Ruff `All checks passed!`;
- exact legacy selection semantics remain DEFERRED and the historical 35-name output is not a compatibility oracle.

At the time section 23.13 was recorded, PR #10 was **open / not merged**. Its subsequent merge is recorded in section 23.14.

### 23.14 Main integration closure — PR #10

PR #10 `feat: add redesigned domestic equity selection` was merged into `main` on 2026-10-02 17:26:17 KST.

Integration identity:

```text
head: renewal/domestic-factor-ranking-gate-b-v2@7098619fd52b6dd1085d4f741817dbd15e529739
base: main
merge commit: 900e6a39119cfc1b247ec6449ba3b561d0db2e87
```

The executable acceptance carried into the merge remains:

```text
python -m pytest -q
150 passed in 3.84s

python -m ruff check .
All checks passed!
```

No post-merge production-code change is introduced by this closure record.

Thirteenth-target status:

- redesigned domestic-equity selection is integrated on `main`;
- Gate F remains PASS;
- Gate G integration/handoff closure is complete;
- exact legacy final-selection semantics remain DEFERRED;
- the historical 35-name recommendation remains diagnostic evidence only and is not a compatibility oracle.

## 24. Fourteenth migration target — weighted-momentum/WMA quant/USD allocation

### 24.1 Target selection

The fourteenth migration target is selected as:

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

Selection rationale:

- PR #10 has closed the previously highest-priority domestic-selection candidate;
- the remaining strongest Gate A `MIGRATE` candidates are the WMA allocation policy and the separate `SmallMT.csv` dollar-market-timing policy;
- the WMA source path contains explicit executable policy logic rather than only result/provenance evidence;
- it is a direct policy variant adjacent to the already integrated fixed-50:50, inverse-volatility, and momentum-score quant/USD slices;
- the family-specific monetary transition is already represented by the validated `usd_quant_accounting` boundary, allowing the next investigation to focus on the distinct allocation-policy semantics;
- the WMA path does not require the additional `SmallMT.csv` dependency that the dollar-market-timing candidate requires.

This is a Gate A target-selection decision only. It does not yet approve compatibility semantics or implementation.

### 24.2 Verified source-policy observations

The selected legacy cell computes the quant allocation weight from monthly quant-sleeve performance.

Observed source sequence:

1. compute one monthly gross return at each month transition;
2. before twelve monthly returns exist, keep `a = 0.5`;
3. once twelve returns exist, build cumulative gross return for horizons `h = 1..12`;
4. define `I_h = 1` when the cumulative gross return over horizon `h` is at least `1`, otherwise `0`;
5. compute the weighted score `WMA = sum(h * I_h for h in 1..12) / 78`;
6. if `WMA == 0`, set quant weight `a = 1/12`; otherwise set `a = WMA`;
7. set FX weight `b = 1 - a` and feed the resulting target weight into the legacy-form monthly quant/USD rebalance/accounting block.

The source cell does **not** contain the momentum-score cell's explicit `score == 1 -> 11/12` cap; if all twelve weighted indicators are positive, the observed source expression permits `a = 1`. This observation must be frozen and regression-tested before any compatibility claim.

### 24.3 Initial Gate B boundary

Initial as-is trace boundary:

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

Gate B must establish:

- exact source input identities, date coverage, ordering, and alignment;
- the exact binary64 operation order of cumulative products and the weighted score;
- warm-up semantics before twelve monthly observations;
- exact `WMA == 0` and `WMA == 1` boundary behavior;
- initialization and month-transition timing;
- whether a stored historical output exists and can serve as a deterministic oracle;
- otherwise, a reproducible source-execution baseline with representative intermediate policy states and full portfolio state;
- whether the existing renewal `usd_quant_accounting` kernel reproduces the selected cell unchanged when supplied the frozen WMA target weights.

Out of scope for this Gate B target:

- the separate `SmallMT.csv` dollar-market-timing policy;
- corrected/canonical cash accounting;
- generic project-wide portfolio or execution abstractions;
- unrelated domestic-equity or crypto strategies.

### 24.4 Current status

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

Next action: trace the `#동적자분2` source path end-to-end and record the verified as-is flow in `docs/data-flow.md` / `docs/data-flow.ko.md` before baseline capture or implementation.

### 24.5 Gate B closure — WMA source/data-flow trace

Gate B is complete for the fourteenth target.

Verified evidence:

- exact selected source: notebook cell 7 / `#동적자분2`;
- exact raw FX/quant input identities and complete date alignment;
- 3,897 quant-driven rows, 189 month transitions, and 178 dynamic WMA updates;
- current-first 1..12 month cumulative-return flags;
- literal term-wise weighted accumulation with binary64-sensitive order;
- source mapping `WMA == 0 -> 1/12`, otherwise `a = WMA`, with no `WMA == 1` cap;
- first dynamic row 2008-01-02 uses `a = 1`;
- full source-derived accounting replay ending at Asset `3,859,067,234` KRW;
- exact replay match to notebook hard-coded `dynamic3 - WMA` CAGR `0.3175466814583976` and daily std `0.006582853765726935`.

No row-level stored WMA output was identified in the inspected primary/counterpart artifacts. The source-defined raw-WMA-zero branch is not exercised by the historical path.

Gate B does not yet establish executable compatibility with renewal `usd_quant_accounting`; that comparison belongs with Gate C/D evidence after the full-state oracle is frozen.

**Next gate: Gate C — Baseline capture.**

Next action: freeze the 3,897-row source-derived WMA state path as a target-specific oracle, record provenance/checksum in `docs/validation.md` / `docs/validation.ko.md`, and preserve the literal WMA accumulation order in the baseline generator.

### 24.6 Gate C baseline frozen — WMA full-state oracle

Gate C is complete.

Frozen target fixture:

```text
tests/fixtures/usd_quant_wma/expected_states.csv
rows:   3,897
blob:   a9e0eab0857f8ebbe8aee7d83fb5aba130072b91
sha256: 22c004177cf727c514d4467c56ed619ffbcc348ac7050b76ca529c799ac6f333

tests/fixtures/usd_quant_wma/metadata.json
blob:   18ebb244d99445764598cb8b60f061442071884f
```

The oracle freezes the complete source-derived row state from notebook cell 7 / `#동적자분2`, including:

- monthly-return observation count;
- cumulative-horizon positive count;
- exact mathematical weighted numerator;
- literal source-order RawWMA;
- quant/FX weights;
- event and USD trade quantity;
- SMA / DMA / residual KRW / USD holdings / Asset;
- running peak and worst MDD.

Frozen key boundaries:

- 189 month transitions;
- 178 dynamic WMA updates;
- first dynamic update 2008-01-02 with `RawWMA = 1` and `quant weight = 1`;
- raw-WMA-zero branch remains unexercised;
- 72 raw-WMA-one rows;
- final Asset `3,859,067,234` KRW;
- legacy CAGR `0.3175466814583976`;
- daily population std `0.006582853765726935`;
- exact match to notebook `dynamic3 - WMA` summary.

Gate C freezes behavior only. Renewal accounting-kernel equivalence and migration semantics are not yet classified.

**Next gate: Gate D — Migration classification and compatibility contract.**

### 24.7 Gate D classification — WMA compatibility contract

Gate D is complete.

- **KEEP / REIMPLEMENT:** literal WMA policy, endpoint behavior, legacy compatibility metrics and monetary semantics.
- **REUSE:** existing `usd_quant_accounting`.
- **REDESIGN / DROP:** notebook-local I/O, month-string mechanics, unused/dead exploratory state, side effects.
- **DEFER / NOT APPROVED:** corrected accounting, canonical CAGR, generic allocation framework, project-wide execution, separate `SmallMT.csv` policy.

Kernel diagnostic: **3,897 rows / 189 rebalances / 0 exact mismatches** for Event, USDTradeQty, SMA, DMA, ResidualKRW, USDHoldings, and Asset.

Approved Gate E target: `src/stockexercise/usd_quant_wma.py` with `USDQuantWMAConfig`, `USDQuantWMARowResult`, `USDQuantWMAResult`, and `run_usd_quant_wma(...)`.

Gate E must preserve exact RawWMA/weight binary64 values and add constructed raw-WMA-zero and uncapped raw-WMA-one boundary coverage.

### 24.8 Current status after Gate D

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

Implemented in `src/stockexercise/usd_quant_wma.py` at commit `27c490337cf2e5c585a1b494015ff25062d0e81f`.

The implementation reuses `usd_quant_accounting`, preserves literal term-wise WMA floating-point order, exposes weighted numerator/raw WMA/weights in row state, and adds dedicated unit/full-oracle regression tests.

Checkout-equivalent focused boundary validation: **8 passed in 0.06s**.

Repository-backed full-oracle/full-suite pytest and Ruff are still pending and belong to Gate F.

Next action: run the WMA focused tests, the shared-accounting regression including all four policy consumers, the full repository test suite, and Ruff in the repository environment.

### 24.10 Gate F acceptance — repository validation

USER-VERIFIED repository execution:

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

Gate F result: **PASS**.

The 3,897-row WMA oracle regression, the four-policy shared-accounting regression, the full repository suite, and Ruff all pass in the user's repository environment.

No additional production change is required by Gate F.

The fourteenth migration target is now in Gate G documentation/handoff. Next action: perform final branch diff review against `main`, confirm PR scope/title/body, and open the PR only with explicit authorization.

### 24.11 Gate G final diff review and PR-ready handoff

Final branch review against `main`:

```text
branch: renewal/pr10-closure-target14-wma
ahead: 8 commits
behind: 0 commits
```

The changed-file set is limited to:

- paired canonical architecture/data-flow/migration/validation documentation;
- operational worklog;
- WMA production module;
- WMA Gate C fixture/metadata;
- WMA unit/full-oracle regression tests;
- four-consumer shared-accounting regression update.

No unrelated production module or fixture is included.

Historical phrases stating that Gate F was still pending remain only inside the earlier Gate E record and are intentionally retained as time-local history; current sections 24.10–24.11 and validation section 51 are authoritative for the present status.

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

Gate G status: **PR READY**. Opening the pull request remains an explicit external action and is not performed by this documentation step.

### 24.12 Pull request created — PR #11

PR #11 was created on 2026-10-02 18:46:20 KST.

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

PR scope matches the reviewed Gate G branch: WMA source-derived oracle/provenance, target-local compatibility implementation, shared-accounting regression extension, and synchronized canonical/operational documentation.

The pull request is **open / not merged**. Merge remains a separate external action requiring explicit authorization after integration review.

Next action: review PR #11 state/checks and mergeability; if integration review is clean, request explicit authorization before merge.

### 24.13 PR #11 integration review

Current PR state was re-read after the PR-creation documentation commit updated the head branch.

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

GitHub-hosted automated check evidence for the current head:

```text
combined commit statuses: 0
pull-request workflow runs: 0
```

Interpretation:

- GitHub reports the PR as mergeable;
- no merge conflict is reported;
- no GitHub-hosted CI/status gate exists for the current head;
- executable acceptance therefore remains the USER-VERIFIED Gate F evidence recorded in validation section 51.

Integration review result: **CLEAN / READY FOR MERGE AUTHORIZATION**.

No merge is performed by this review. Merge remains a separate explicitly authorized external action.

### 24.14 Main integration closure — PR #11

PR #11 `feat: add legacy-compatible WMA quant USD allocation` was merged into `main` on 2026-10-02 18:51:27 KST.

Integration identity:

```text
head: renewal/pr10-closure-target14-wma@89cc8e07a1e8d2168ced4a1d323fc9387f614e37
base before merge: main@900e6a39119cfc1b247ec6449ba3b561d0db2e87
merge commit: d4627aa1ee2d4ec96330bb21aa051889d67d05de
```

Executable acceptance carried into the merge:

```text
WMA focused tests: 10 passed in 0.47s
shared-accounting regression: 4 passed in 0.58s
complete repository: 161 passed in 2.75s
Ruff: All checks passed!
```

Fourteenth-target final status:

- Gate A: COMPLETE
- Gate B: COMPLETE
- Gate C: COMPLETE
- Gate D: COMPLETE
- Gate E: IMPLEMENTED
- Gate F: PASS
- Gate G: COMPLETE
- main integration: COMPLETE

No post-merge production-code change is introduced by this closure record, and the executable suite was not re-run after the merge because the merged head is the exact USER-VERIFIED branch head reviewed before integration.

The weighted-momentum/WMA quant/USD allocation is now integrated on `main`. The separate `SmallMT.csv` dollar-market-timing policy remains a future migration candidate.

Next action: return to Gate A inventory and select the fifteenth migration target from the remaining evidence-backed candidates.



## 25. Fifteenth migration target — SmallMT dollar-market timing

### 25.1 Gate A selection

The fifteenth target is the `SmallMT.csv`-driven dollar-market-timing policy in legacy notebook cell 10 / `#달러 마켓타이밍`.

Gate A selection: **COMPLETE**.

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

The entry-DMA -3% stop never triggers; all observed stop triggers come from the running-DMA -3.5% condition. These are observed as-is semantics only. Gate B makes no keep/fix/redesign decision.

### 25.3 Current boundary

The existing `usd_quant_accounting` monthly rebalance arithmetic is related, but direct reuse of ordinary-row `mark_accounting_state(...)` is not established because that helper marks DMA before target-local entry/stop logic.

```text
Gate A: COMPLETE
Gate B: COMPLETE
Gate C: NEXT
Gate D: NOT STARTED
Gate E: NOT STARTED
Gate F: NOT STARTED
Gate G: NOT STARTED
```

Next action: freeze a deterministic 3,897-row source-derived full-state oracle with provenance/checksum and enough intermediate state to localize divergence.


### 25.4 Gate C baseline frozen

Gate C is complete.

```text
fixture: tests/fixtures/usd_quant_smallmt/expected_states.csv
rows: 3,897
Git blob: 784a49c56e9f5d967238b677d2aeb1346099d354
SHA-256: 99dc63929c2e7629b509e21338dae7654856c87ebc128788d0dbb6a99fe6a5a6
metadata: tests/fixtures/usd_quant_smallmt/metadata.json
```

The frozen oracle includes entry/stop/liquidation intermediate state in addition to monetary row state, so a future implementation can identify the first semantic divergence instead of comparing only final portfolio value.

Frozen boundaries include 83 SmallMT entries, 321 stop-trigger rows, 103 monetary liquidations, 83 same-row entry/liquidations, three negative-USD-holding rows, final Asset `600856828`, MDD `-13.85%`, CAGR `0.17088782893922638`, and daily population std `0.0037733967293719795`.

Gate C freezes observed behavior only.

**Next gate: Gate D — classify preserve/fix/redesign/defer semantics before implementation.**


### 25.5 Gate D classification — KEEP WITH FIX

The user selected corrected semantics (option B).

- **KEEP SEMANTICS / REIMPLEMENT:** inputs/alignment, initialization, fixed 50:50 role, SmallMT entry signal, fee, open/close timing, stop thresholds, previous-mark stop timing for positions held at row start, legacy-style metrics.
- **KEEP WITH FIX:** same-row entry/liquidation and negative USD holdings.
- **REDESIGN:** notebook/pandas/path/print mechanics into typed target-local implementation.
- **DEFER:** generic execution/portfolio/stop abstraction, canonical performance metrics, upstream SmallMT production semantics.

The shared compatibility accounting kernel remains unchanged. Gate D is **COMPLETE**. Gate E may implement the target-specific corrected slice.


### 25.6 Gate E implementation

Implemented:

```text
src/stockexercise/usd_quant_smallmt.py
src/stockexercise/usd_quant_smallmt_csv.py
tests/test_usd_quant_smallmt.py
tests/test_usd_quant_smallmt_regression.py
```

The implementation follows the Gate D corrected contract and keeps all corrected accounting target-local. Existing shared compatibility accounting code is unchanged.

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

Next action: run focused SmallMT tests, corrected full-oracle regression, complete repository pytest, and Ruff.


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

The corrected 3,897-row path is executable and repository regression is clean. Next action: Gate G documentation/handoff and final branch-vs-main integration review.


### 25.8 Gate G final branch review

Final branch-vs-main tree review:

```text
base main: d50c84bef9987f984587b8b76cc8ee18d669ee1d
reviewed branch head: 467ef74b5093c7bd09ad3a2a55a6644d1068ceac
changed paths: 22
```

Scope review is clean:

- production additions are limited to `usd_quant_smallmt.py` and its CSV adapter;
- no pre-existing production strategy module is modified;
- `usd_quant_accounting` is unchanged;
- target fixtures/tests and synchronized canonical/operational documentation account for the remaining changes;
- legacy and corrected oracles remain separate;
- Gate F acceptance is USER-VERIFIED: focused 4 passed, full 165 passed, Ruff clean.

Integration review result: **CLEAN / PR READY**.

Gate G documentation/handoff is complete for the branch. Pull-request creation and merge remain separate external actions.


### 25.9 Pull request created and integration review — PR #12

PR #12 was created on 2026-10-06.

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

GitHub initially returned a transient non-mergeable snapshot immediately after creation. A direct PR re-read then reported:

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

Interpretation:
- no merge conflict is reported;
- the PR scope contains the expected target-local production code, fixtures/tests, and synchronized documentation;
- there is no GitHub-hosted CI/status gate on the reviewed head;
- executable acceptance remains the USER-VERIFIED Gate F evidence: focused 4 passed, full 165 passed, Ruff clean.

Integration review result: **CLEAN / READY FOR MERGE AUTHORIZATION**.

No merge is performed by this review. Merge remains a separate external action requiring explicit authorization.


### 25.10 Main integration closure — PR #12

PR #12 was merged into `main` on 2026-10-06.

```text
PR: #12
title: feat: add corrected SmallMT dollar market timing
merged head: 8398af6bb099bc5a5c2e634292b4b7f8a410c1ad
previous main: d50c84bef9987f984587b8b76cc8ee18d669ee1d
merge commit: 716f9100f58e0ac839cb6856f0d328fc36084af4
```

The merged head is the exact branch head reviewed immediately before merge. USER-VERIFIED executable acceptance carried into integration:

```text
focused SmallMT: 4 passed in 0.24s
complete repository: 165 passed in 2.59s
Ruff: All checks passed!
```

Fifteenth-target final status:

- Gate A: COMPLETE
- Gate B: COMPLETE
- Gate C: COMPLETE
- Gate D: COMPLETE — KEEP WITH FIX
- Gate E: IMPLEMENTED
- Gate F: PASS
- Gate G: COMPLETE
- main integration: COMPLETE

This closure record introduces no production-code change. The suite was not re-run after the merge because the merged head is the exact USER-VERIFIED head; this post-merge commit changes documentation only.

After this integration, no candidate from the 2026-09-28 backlog remains under the explicit `MIGRATE` label. Next action: re-open Gate A for the six remaining `INSPECT` families and decide whether any should be promoted to a sixteenth migration target.


## 26. Sixteenth migration target — portfolio allocation / constrained random-search optimizer

### 26.1 Gate A selection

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

Selection rationale:

- the family has independent portfolio-construction semantics not represented by an existing renewal module;
- representative strategy-equity input workbooks exist in the archived subtree;
- the source defines an explicit risk/return constrained search role rather than only acquisition or reporting;
- other remaining INSPECT families are either archival/helper artifacts or still lack the execution/baseline evidence needed for safe target promotion.

Observed primary-cell role:

```text
strategy-equity workbooks
  -> random non-negative weight generation on a hyperspherical parameterization
  -> portfolio equity synthesis
  -> daily population std / CAGR / MDD
  -> hard-coded CAGR floor filter
  -> minimum-risk retained portfolio
```

Known Gate B risks already visible at selection time:

- no random seed and no stored output;
- exact historical input combination is not fixed;
- source assumes positional row alignment across input workbooks;
- hard-coded initial capital and CAGR floor;
- multiple notebook variants/cells contain different trial counts and thresholds;
- the primary cell is therefore not yet a reproducible compatibility oracle.

Gate A: **COMPLETE**.

Next action: Gate B deep trace of the portfolio-optimizer source variants and representative input
workbooks before deciding whether Gate C can capture a faithful baseline or Gate D must treat the
target primarily as REDESIGN.


### 26.2 Gate B deep trace

Gate B is complete for target #16.

Primary source remains cell 0 / `ed439de7`. The inspected notebook variants are not interchangeable:

- cell 0: primary generic constrained random-search optimizer;
- cell 1: manual fixed-weight evaluator;
- cell 2: inconsistent test variant;
- cell 16: hard-coded experiment with duplicated/unused inputs and positional date mismatch.

The as-is role is now defined as:

```text
ordered strategy-equity curves
  -> 1,751 source-form random non-negative allocations
  -> static portfolio-equity combination
  -> CAGR / unannualized daily std / MDD
  -> CAGR >= 0.543 filter
  -> minimum daily-std candidate
  -> asymmetric 3-decimal weight truncation for replay/plot
```

Material source defects/ambiguities observed but not yet classified:

- no seed or stored selected output;
- no date alignment across inputs;
- positional `Asset` access;
- order-biased random sampler;
- exact historical ordered input set absent;
- final rounded portfolio is not the same weight vector whose risk/MDD are printed;
- rounded portfolio does not re-check the CAGR constraint;
- no qualifying candidate causes an uncaught failure.

Representative archived four-ETF result workbooks provide a viable future characterization set because their generated filenames share 2022-01-03~2023-05-16 endpoints. They do not prove the historical run's exact inputs.

**Gate B: COMPLETE. Gate C: NEXT.**

Gate C must freeze source invariants and, if a representative replay is created, explicitly record the chosen input order and seed as characterization parameters rather than historical provenance.


### 26.3 Gate C characterization baseline design

Gate C will not invent a historical selected portfolio because no historical selected output is
recoverable.

Committed replay procedure:

```text
tests/fixtures/portfolio_optimizer/build_fixture.py
```

Representative characterization uses the archived four-ETF family, explicit input order, seed `0`,
source trial count `1751`, source CAGR floor `0.543`, and initial Asset `250000`.

The builder validates exact calendars before replay and generates normalized input, all trial metrics,
rounded selected-equity state, and SHA-256 metadata.

**Gate C at baseline-design commit: IN PROGRESS.** Generated fixture creation and readback closure are
recorded in section 26.4.


### 26.4 Gate C characterization baseline closure

The deterministic characterization replay has been generated and read back.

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

The exact four archived workbook blobs and raw SHA-256 digests were revalidated against the fixed
legacy revision. Generated CSV byte counts and SHA-256 digests match `metadata.json`, and the
normalized calendar is strictly increasing and unique.

This remains a characterization-only baseline. It does not establish historical selected-weight
equivalence and does not decide whether the observed sampling distribution, positional alignment,
rounding, hard-coded thresholds, or failure behavior should be preserved.

**Gate C: COMPLETE. Gate D: NEXT.**

Gate D must classify the observed defects/ambiguities and define the smallest evidence-backed
implementation contract before any renewal production module is added.


### 26.5 Gate D migration decision — explicit redesigned constrained search

Gate D classifies the source evaluator separately from the parts that make the optimizer
non-reproducible, order-biased, or internally inconsistent.

#### KEEP SEMANTICS / REIMPLEMENT

The following source semantics remain the target-local portfolio-evaluation contract:

- inputs are precomputed strategy-equity curves;
- candidate weights are non-negative and sum to one;
- a candidate represents one static allocation over the complete date range;
- portfolio equity starts at explicit `initial_asset`;
- for every later row, composite equity is
  `int(sum(weight[i] * curve[i].asset[row]))`, preserving source integer truncation;
- daily returns are simple adjacent-period returns;
- risk objective is the unannualized population standard deviation of those daily returns;
- eligibility is `CAGR >= cagr_floor`;
- the selected candidate is the eligible candidate with minimum daily population standard deviation;
- CAGR uses calendar-day span divided by 365;
- MDD remains a diagnostic metric and uses the existing shared running-peak / two-decimal convention;
- no new fee, slippage, financing, turnover, leverage, or rebalance model is added at this portfolio layer.

The existing shared `calendar_cagr` and `running_peak_mdd` metric functions are approved for reuse because
their formulas match the observed target semantics.

#### REDESIGN — random sampler

The legacy hyperspherical-angle sampler is **not** preserved.

Verified source evidence shows that for four inputs its expected candidate weights are
`0.5 / 0.25 / 0.125 / 0.125` by input position. File order is supplied interactively and no evidence
shows that those positions were intended to encode different priors.

The renewal target therefore uses an explicit exchangeable simplex distribution:

```text
u_i = random.Random(seed).random()
e_i = -log1p(-u_i)
weight_i = e_i / sum(e)
```

for every coordinate of every candidate. This is the standard Dirichlet(1, ..., 1) construction using
only the Python standard library. Every coordinate has the same marginal distribution; the sampler
therefore has no systematic position preference.

This is a deliberate **REDESIGN**, not a claim that a uniform-simplex sampler was the unrecoverable
historical intent. Finite seeded runs still depend on the exact input order as part of run identity, but
the sampling distribution itself is exchangeable.

#### REDESIGN — input/alignment contract

Legacy row-position alignment is replaced by explicit curve contracts.

Gate E must require:

- at least two curves;
- each curve has a unique non-empty name;
- each curve has at least two observations;
- every curve has the exact same date vector;
- dates are strictly increasing and unique;
- every asset value is positive and finite;
- every curve starts at `config.initial_asset`;
- calendar mismatch, length mismatch, duplicate/non-monotonic dates, non-finite values, non-positive
  values, or initial-capital mismatch fail explicitly.

The first Gate E slice does **not** rescale curves with different starting capital. Automatic rescaling
is deferred because no inspected legacy behavior establishes that policy.

#### DROP from financial state — asymmetric post-selection rounding

The source truncates the first `n-1` selected weights downward to three decimals, gives the residual to
the final input, and then replays a second portfolio. The printed risk/MDD still refer to the original
full-precision candidate, so the source exposes two different portfolios as if they were one result.

Gate E drops this post-selection mutation from financial calculation:

- selected weights remain full precision;
- selected equity and all reported metrics are computed from that same weight vector;
- no residual is assigned to the final curve merely because of display rounding;
- optional human-facing decimal formatting is outside the Gate E core and is not allowed to mutate the
  result.

The Gate C rounded replay remains frozen as historical characterization evidence only.

#### REDESIGN — hard-coded parameters and randomness

Source literals become an explicit immutable target-local configuration:

```text
PortfolioSearchConfig
  seed: int                         # required; no historical default exists
  trials: int = 1751
  cagr_floor: float = 0.543
  initial_asset: int = 250000
```

Validation:

- `trials >= 1`;
- `cagr_floor` finite;
- `initial_asset > 0`;
- `seed` is explicitly supplied for every run.

Seed `0` remains only the Gate C characterization seed. It is not described as a recovered legacy
parameter or an investment recommendation.

#### KEEP WITH FIX — zero eligible candidates

The financial meaning is still “no feasible portfolio was found”, but the legacy uncaught empty-list
failure is replaced with a deterministic domain error:

```text
NoEligiblePortfolioError
  trials
  cagr_floor
  max_sampled_cagr
```

Gate E must raise this error when no sampled candidate satisfies the floor. It must not silently select
the unconstrained best candidate or lower the floor.

#### REDESIGN / DROP — notebook mechanics

Do not migrate pandas/NumPy/Plotly requirements, `input(...)` prompts, Excel-path coupling, plotting,
console prints, or exploratory scatter/list state into the calculation core. The production module must
remain standard-library only apart from reuse of existing `stockexercise.metrics`.

#### DEFER / NOT APPROVED

Outside the sixteenth Gate E slice:

- deterministic/global optimization replacing random search;
- covariance-matrix, Sharpe-ratio, turnover-aware, or mean-variance objectives;
- short weights, leverage, or weights outside the long-only simplex;
- automatic normalization of curves with different initial capital;
- a generic project-wide portfolio/optimizer framework;
- persistence/reporting UI and display-rounding helpers;
- claims that the redesigned sampler reproduces any historical selected portfolio.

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

Optional normalized CSV boundary for the frozen matrix-shaped input:

```text
src/stockexercise/constrained_portfolio_search_csv.py
load_constrained_portfolio_search_csv(...)
```

The names deliberately describe a constrained random-search slice rather than a canonical or
project-wide “portfolio optimizer”.

**Gate D: COMPLETE. Gate E: NEXT.**


### 26.6 Gate E implementation — not yet Gate F validated

The target-local `src/stockexercise/constrained_portfolio_search.py` implementation, focused tests,
regression tests, and independent renewal seed-0 acceptance reference have been prepared.

The implementation applies the Gate D-approved Dirichlet(1,...,1) distribution; exact input
calendar/initial-asset validation; source integer-composite-equity/daily-return population-std/CAGR/MDD
conventions; full-precision selected weights; and explicit `NoEligiblePortfolioError` diagnostics.

The target remains **IMPLEMENTED — GATE F PENDING**, not `validated`. The original Gate C
`input.csv`, `expected_trials.csv`, `expected_selected_equity.csv`, and `metadata.json` are unchanged.
The redesigned reference is a separate
`tests/fixtures/portfolio_optimizer/renewal_acceptance_seed0.json`, not a recovered legacy run.

Next: user-local focused/complete pytest and Ruff checks, then acceptance readback/reconciliation and Gate G.

### 26.7 Gate F acceptance and Gate G handoff preparation

Target #16 Gate E is implemented in `stockexercise.constrained_portfolio_search`; the separate
redesigned acceptance reference was corrected following the first equity-path divergence.
No approved Gate D contract changed, and no immutable Gate C characterization fixture was revised.

Gate F: **PASS, user-verified** on 2026-10-26: complete pytest `195 passed in 3.70s`,
Ruff `All checks passed!`, and `git diff --check` with no output.
The exact correction and validation evidence is in `docs/validation.md`, sections 60.6–60.7.

Gate G: **IN PROGRESS**. The paired canonical documentation and work-log handoff are being
reconciled. Target #16 is **not yet committed/pushed or integrated into main** at this handoff.
The redesigned Dirichlet sampler remains an explicit intentional incompatibility with the historical
source, not a reconstructed historical selected portfolio.

Next: review the local working-tree diff and staged file list, then prepare a reviewable branch commit.

### 26.8 Gate G branch handoff — pushed implementation, PR pending

Target #16 implementation and paired handoff documentation were committed and pushed to
`renewal/target16-portfolio-optimizer-gate-b` as implementation commit
`c4bf655133369ad2430288614fe4b1be8c396889` on 2026-10-26.
At remote readback before the follow-up documentation commit, the branch was
22 commits ahead of `main` and 0 behind, with 27 files changed across Gates A–G.
There was no open pull request for the target at that readback.

Gate F evidence remains **user-local**, not GitHub CI: `195 passed in 3.70s`, Ruff
`All checks passed!`, and Git whitespace checks clean. GitHub Actions reported no
workflow runs, and commit status contained no reported checks. Frozen Gate C
characterization fixtures remain unchanged. The separate seed-0 renewal acceptance
reference is a redesigned result, **not** a recovered historical portfolio.

Gate G paired documentation and branch handoff: **COMPLETE**. PR creation,
review, merge authorization, and `main` integration: **PENDING**.
Next action: open a target-16 pull request with `base=main` and this branch as head;
review its diff, mergeability, and available checks before separately authorizing merge.

### 26.9 PR #13 main integration closure

PR #13 `feat: add validated constrained portfolio search` was merged into `main`
on 2026-10-26 13:59:39 KST. GitHub readback confirms:

```text
PR: #13
state: closed
merged: true
reviewed head: 107730095f71cb96a3a98678958301d14b980761
merge commit: 75b2875c07bfea5dd7eec1f095d9d3aafd68b004
previous main: 4a2cd2770c8dc683cd358f309024467f3ddc1327
changed files: 27
```

The Gate D-approved target-local Dirichlet search, separate Gate C characterization,
and corrected seed-0 renewal acceptance are now integrated. Gate F remains **PASS
(user-local)**: complete suite `195 passed in 3.70s`, Ruff PASS, Git whitespace checks
PASS, obtained before the merge on the source branch. No independent post-merge `main`
pytest/Ruff run or GitHub-hosted CI pass is claimed. Gate G code and branch handoff:
**COMPLETE**; `main` integration: **COMPLETE**. This documentation-only closure
does not modify the approved financial behavior or frozen Gate C artifacts.
Next: verify and commit the post-merge documentation closure on `main`; then return
to Gate A selection of the next evidence-backed target.
