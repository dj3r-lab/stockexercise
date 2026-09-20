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


## 8. Second target baseline captured — migration classification pending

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

Gate B and Gate C are complete for this target. The `k=0.2` stored workbook is now the verified regression reference documented in `docs/validation.md`. No `KEEP`, `REDESIGN`, `DROP`, or other Gate D migration classification has yet been made. Choosing `k=0.2` remains a representative compatibility configuration, not a parameter endorsement or optimization result.
