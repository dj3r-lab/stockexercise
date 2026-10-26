# Architecture

[한국어 버전](architecture.ko.md)

## Guiding rule

The reusable backtest/research core must not depend on notebooks, Selenium,
broker GUI automation, messaging integrations, or machine-specific filesystem
paths.

## Planned layers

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

Broker and notification integrations will be optional boundary adapters.

## Current implemented slice — KFAC

The first renewal implementation is intentionally smaller than the full planned
layer structure. It implements only the boundaries justified by the migrated
KFAC use case:

```text
CSV fixture / normalized research input
    ↓
stockexercise.kfac_csv.load_kfac_csv
    ↓
list[KFACPrice]
    ↓
stockexercise.kfac.run_kfac_backtest
    ↓
KFACResult
    ├─ rows: per-row SMA/action/cash/BTC/equity state
    ├─ trades: BUY/SELL execution events
    └─ summary: final cash/BTC, CAGR, MDD
```

Responsibilities:

- `src/stockexercise/kfac_csv.py` is an I/O boundary. It parses only the
  normalized `Date` and `close` fields required by this compatibility slice.
- `src/stockexercise/kfac.py` contains the deterministic compatibility
  calculation: explicit configuration, SMA/warm-up, signal state transition,
  same-close execution, fee/accounting behavior, row equity, CAGR, and MDD.
- The calculation core has no filesystem-path assumption, pandas dependency,
  plotting side effect, Excel write, broker integration, or network dependency.
- Regression fixtures live under `tests/fixtures/kfac/` and are not runtime
  package data.

At the time of the first KFAC slice, one use case did not justify shared
strategy, execution, portfolio, or metric abstractions. The second migrated
strategy later provided evidence to extract only the shared CAGR and drawdown
metric boundary documented below. Shared strategy, execution, and portfolio
abstractions remain deferred.

## Compatibility boundary

The KFAC core deliberately preserves the financial semantics approved in
`docs/migration/migration-map.md` and
`docs/backtest-assumptions.md`. In particular, same-row close execution is a
compatibility rule, not the approved future canonical execution model.

The normalized input boundary intentionally differs from the legacy Excel
script: duplicate or non-monotonic dates are rejected rather than silently
resolved through repeated first-match DataFrame lookup.

## Migration principle

Do not mechanically move legacy files. For each migrated component:

1. identify the legacy source and dependencies;
2. state the intended behavior;
3. create a small reproducible fixture;
4. write tests;
5. implement the renewed module;
6. compare renewed output with the frozen legacy reference;
7. document deliberate behavior changes.


## Implemented second slice — volatility breakout and shared metrics

The second concrete migration target is implemented with the smallest evidence-backed shared boundary.

```text
normalized OHLC CSV
    ↓
stockexercise.volatility_breakout_csv.load_volatility_breakout_csv
    ↓
list[VolatilityBreakoutBar]
    ↓
stockexercise.volatility_breakout.run_volatility_breakout
    ↓
VolatilityBreakoutResult
```

Shared metrics:

```text
strategy-produced equity series
    ├─ stockexercise.metrics.calendar_cagr
    └─ stockexercise.metrics.running_peak_mdd
```

`stockexercise.kfac` now uses the same shared metric functions, but KFAC still produces its own two-decimal row equity before passing the series to metrics. Volatility breakout keeps its own unrounded equity path, so the shared metric layer does not impose a portfolio precision policy.

Volatility-breakout execution/accounting remains strategy-specific in `stockexercise.volatility_breakout`. The implementation preserves the Gate-D-approved target-price, quantity-step, next-open liquidation, same-day re-entry, fee, Decimal(float) truncation, and final-open-position semantics.

A generic execution/accounting engine remains deferred. Regression fixtures for the second slice live under `tests/fixtures/volatility_breakout/`.

## Implemented third slice — inverse ETF compatibility

The third migration slice adds an inverse-ETF-specific normalized/aligned input
boundary and compatibility core:

```text
normalized Date / inverse open-close / KOSPI open-close CSV
    ↓
stockexercise.inverse_etf_csv.load_inverse_etf_csv
    ↓
list[InverseETFBar] with strictly increasing unique dates
    ↓
stockexercise.inverse_etf.run_inverse_etf_backtest
    ↓
InverseETFResult
```

The slice deliberately keeps its execution/accounting state separate from KFAC
and volatility breakout. It preserves the Gate-D-approved legacy PMA100
arithmetic, current-day-close-dependent BUY condition, whole-share sizing,
+/- KRW 5/10 execution-price adjustment, anomalous legacy counter, no explicit
fee, and final open-position mark-to-market.

The adapter normalizes reverse chronology and rejects ambiguous date ordering.
Dead KOSPI/KOSDAQ Small moving-average calculations, the inactive stop-loss,
and notebook presentation are not part of the core.

This third use case still does not justify a generic execution/accounting
engine. It is also the first migrated multi-series strategy, so a generic
multi-series alignment abstraction remains premature. The current evidence-backed
shared boundary remains the CAGR/MDD metric layer already established by KFAC
and volatility breakout.

Gate F validation passed with all 26 repository tests and Ruff. The third slice
is complete through Gate G.

## Implemented fourth slice — bidirectional breakout compatibility

Gate E implements the strategy-specific fourth compatibility slice.

Implemented boundary:

```text
normalized bidirectional OHLC fixture
    ↓
bidirectional-specific CSV adapter
    ↓
typed date/leverage/inverse row sequence
    ↓
bidirectional compatibility core
    ↓
structured 4,717-row state result
    └─ optional shared running_peak_mdd after exact regression
```

No generic execution/accounting engine is introduced. The fourth target's liquidation timing, tie priority, large-integer state, Decimal precision-28 behavior, and negative residual cash differ materially from the existing strategy cores.

No generic multi-series alignment engine is introduced either. Inverse ETF required alignment across distinct source series, whereas the bidirectional source is already one row containing both product series. A common date-sequence validation helper may be extracted later only if Gate E exposes concrete behavior-identical duplication.

No generic Decimal/monetary precision engine is approved. The fourth core should own an explicit local Decimal context required by its frozen compatibility baseline.

Gate F validation passed with all **37** repository tests and Ruff. The shared
`running_peak_mdd` call reproduced the frozen `-38.78%` target inside the
full regression. The fourth slice is complete through Gate G.

## Implemented fifth slice — USD/quant 50:50 compatibility

Gate E implements the deterministic fixed-50:50 quant/USD compatibility slice.
The boundary remains strategy/domain-specific:

```text
normalized FX CSV ──────→ FXRateRow sequence ───┐
                                                ├─→ usd_quant_50_50 compatibility core
normalized quant CSV ───→ QuantEquityRow sequence┘
                                                     ↓
                                           structured 3,897-row state result
                                                     ├─ legacy_cagr(15.76 years)
                                                     └─ shared running_peak_mdd
```

The core preserves source binary64/int/ceil arithmetic, quant-driven
exact-date FX alignment, first-row/second-row initialization, first-quant-row
monthly rebalancing, integer USD holdings, residual KRW including negative
values, and source legacy CAGR reporting. Machine-specific paths, pandas
notebook I/O, date-string slicing, dead `TDC`, and print side effects are not
architectural compatibility requirements.

This remains the first deeply inspected portfolio-rebalancing/FX-account case.
Therefore no generic portfolio, rebalancing, execution, FX-accounting, or
monetary-precision engine is introduced. Corrected non-negative accounting and
canonical calendar CAGR remain separate deferred paths with separate evidence
requirements.


Gate E implementation is committed in:

- `src/stockexercise/usd_quant_50_50.py`;
- `src/stockexercise/usd_quant_50_50_csv.py`;
- focused core tests;
- normalized CSV adapter tests;
- full 3,897-row regression test.

Focused tests executed in the available sandbox passed `12 passed in 0.04s`.
The committed Gate C normalized inputs were also replayed independently with the
date-aware month-transition rule and matched all 3,897 frozen states with zero
mismatches. Complete current-main pytest/Ruff remains Gate F work; it could not
be executed in this sandbox because a complete repository checkout is not
available and Ruff is not installed, while network access is blocked.


Gate F/G closure for the fifth slice:

- user local current-main pytest: `50 passed in 1.07s`;
- Ruff: `All checks passed!`;
- full 3,897-row regression is included in that complete suite;
- the fifth slice is therefore complete through Gate G.

The fifth concrete case still does not justify a generic portfolio/rebalancing
engine because its accounting, alignment, and precision semantics remain
strategy-specific. The next architectural step is selection and inspection of a
new migration target, not extraction of a broader portfolio framework.


## Implemented sixth slice — ETF volatility-breakout compatibility

Gate E implements the **separate named compatibility core** approved for the KODEX
semiconductor ETF path. The existing BTC `volatility_breakout` core is not
extended into a generic execution engine.

Planned boundary:

```text
tests/fixtures/etf_volatility_breakout/input.csv
    ↓
ETF-specific normalized CSV adapter
    ↓
ETFVolatilityBreakoutBar sequence
    ↓
etf_volatility_breakout compatibility core
    ↓
structured 4,181-row state result
    ├─ shared calendar_cagr
    ├─ shared running_peak_mdd
    └─ buy-and-hold CAGR summary
```

The ETF core will preserve:

- two-row warm-up;
- previous-row range and `k` breakout formula;
- strict `high > goal` trigger;
- 5-KRW ETF target grid;
- three-tick (+15 KRW) entry offset;
- source fee/truncation arithmetic and whole-share sizing;
- next-row open liquidation before same-row re-entry;
- the source `open == high` two-tick liquidation penalty;
- final open-position mark-to-market;
- source days/365 CAGR and running-peak MDD.

It will not reuse the BTC execution/accounting state machine. BTC uses
fractional quantity stepping and a different price ladder, while the ETF path
uses whole shares, fixed 5-KRW ticks, a special liquidation penalty, and mixed
Decimal/float truncation semantics.

The repeated BTC/ETF evidence is sufficient to confirm the **conceptual**
volatility-breakout family, but not to justify a generic execution engine or a
new shared signal framework. Extracting the one-line raw breakout formula would
add indirection without removing a materially meaningful responsibility.
Therefore the only approved shared runtime boundary remains the existing metric
layer.

A generic OHLC data model is also deferred. The ETF source has explicit
zero-open guards that do not match the existing BTC input-validation contract.

Corrected market-execution behavior for the `open == high` penalty remains a
separate deferred path because no intended corrected rule is proven.


Gate E implementation is committed in:

- `src/stockexercise/etf_volatility_breakout.py`;
- `src/stockexercise/etf_volatility_breakout_csv.py`;
- `tests/test_etf_volatility_breakout.py`;
- `tests/test_etf_volatility_breakout_csv.py`;
- `tests/test_etf_volatility_breakout_regression.py`.

Available-sandbox validation for the implementation:

- focused core/CSV tests: `10 passed in 0.10s`;
- Python syntax compilation: passed;
- new-file line-length scan against 100 characters: passed;
- committed implementation/test blob SHAs match the locally validated source.

Complete current-main pytest and Ruff remain Gate F work because this sandbox
does not contain the full private repository checkout and Ruff is not installed.


Gate F/G closure for the sixth slice:

- user local complete current-main pytest: `61 passed in 1.07s`;
- Ruff: `All checks passed!`;
- the committed 4,181-row ETF full regression is included in the passing suite;
- no tolerance relaxation or financial-semantic change was required;
- the sixth slice is complete through Gate G.

The validation result reinforces the Gate D boundary: the ETF compatibility
core remains separate from the BTC execution/accounting state machine, while
the shared metric layer remains the justified cross-slice abstraction.

## Implemented seventh slice — TradingView strategy-4 analytics boundary

Gate D approves a narrow state-to-analytics slice rather than reconstructing the
upstream TradingView strategy.

```text
normalized account-state CSV
Date / Event / Cash / BTC / BTCPrice
    ↓
tradingview_strategy4_analytics_csv adapter
    ↓
typed state sequence
    ↓
tradingview_strategy4_analytics core
    ↓
row analytics
Asset / RunningPeak / DrawdownPercent / RunningMDDPercent
    ↓
summary
calendar_cagr
```

Architecture decisions:

- keep the account-state boundary explicit;
- do not invent or infer upstream signal/execution behavior;
- reuse existing shared `calendar_cagr` for the corrected summary;
- keep row-level running peak/drawdown/MDD local to this slice because the
  current shared `running_peak_mdd` API returns only a rounded final summary;
- do not broaden the shared metrics API solely for this one new row-path use case;
- do not introduce a generic account-state analytics engine, execution engine,
  position engine, or TradingView abstraction.

The seventh target therefore supplies new architecture evidence for a
**post-execution analytics boundary** while preserving the project rule that
shared abstractions are promoted only after multiple behavior-identical uses.

The legacy CAGR value remains evidence only. The approved renewal summary uses
the existing calendar-day CAGR convention over the first/last active rows.

### Seventh-slice Gate E implementation

The planned seventh-slice boundary is now implemented without broadening any
shared execution/accounting abstraction.

```text
normalized account-state CSV
    ↓
load_tradingview_strategy4_analytics_csv
    ↓
list[TradingViewStrategy4State]
    ↓
run_tradingview_strategy4_analytics
    ↓
TradingViewStrategy4AnalyticsResult
    ├─ full row analytics path
    └─ corrected shared calendar_cagr summary
```

The core owns its unrounded row-level running peak/drawdown/MDD path. The existing
summary-only `running_peak_mdd` API remains unchanged.

This implementation adds concrete evidence for a post-execution analytics
boundary but still does not justify a generic account-state analytics framework.

## Implemented eighth slice — fixed-return risk-management compatibility

The eighth Gate E slice adds a narrow transformation boundary:

```text
ordered ReturnPercent CSV
    ↓ upbit_risk_management_csv
typed ordered observations
    ↓ upbit_risk_management
structured Cash / Invested / TotalAccount state path
    ├─ managed gross returns
    └─ local population standard deviation
```

This boundary is intentionally not an execution, portfolio, or market-data
engine. It has no date, symbol, OHLCV, order, fee, fill, or exchange semantics.
The input order is explicit and validated; historical provenance remains outside
the runtime contract.

No new shared abstraction is introduced. The implementation is named and
target-specific because one fixed-return reallocation transformation is not
sufficient evidence for a project-wide risk-management or portfolio API.


## Implemented ninth slice — domestic-equity fundamental-factor compatibility

The ninth slice adds a target-specific pure calculation boundary around the primary-path factor formulas reproducible from frozen historical workbook evidence.

```text
named finite fundamental inputs with explicit units
    ↓ domestic_fundamental_factors
named compatibility factor outputs
    ↓
five-row / twelve-output frozen regression
```

The boundary excludes Selenium/network acquisition, browser state, positional scraping, exact historical notebook-version recovery, and unsupported fallback paths. The observed legacy formulas labeled PBR and ROE divide by total assets, so renewal exposes them only through explicit compatibility names rather than conventional factor names.

No generic factor framework is introduced; one deterministic domestic-equity calculation slice is insufficient evidence for a project-wide factor engine.

## Implemented tenth slice — small-cap composite market timing

```text
chronological SmallCapMarketTimingObservation sequence
    ↓
current-inclusive MA3 / MA5 / MA10
    ↓
BUY_CONDITION / SELL_CONDITION
```

The primary legacy current-first binary64 accumulation order is preserved for compatibility. Live provider/browser acquisition, raw provider parsing, timezone/session-close/freshness semantics, execution timing, downstream portfolio logic, and source-download provenance remain outside this boundary. No shared market-regime or generic time-series abstraction is introduced from this single signal family.

## Implemented eleventh slice — dynamic quant/USD inverse-volatility compatibility

The eleventh slice adds a target-specific compatibility boundary around legacy code cell 8 from the USD/quant notebook family.

```text
locked normalized FX/quant rows
    ↓
usd_quant_inverse_volatility
    ├─ previous-month reverse-order adjacent returns
    ├─ population std for quant / FX sleeves
    ├─ two-sleeve inverse-volatility allocation
    ├─ legacy monthly USD accounting / close marking
    └─ legacy CAGR + daily population std + shared final MDD
```

Architecture decisions:

- reuse the fifth-slice normalized row/input contract and exact-date alignment semantics;
- retain the new implementation as a named inverse-volatility compatibility slice rather than a generic risk-parity API;
- preserve source-specific binary64 operation order where regression proves it material;
- reuse only the existing shared final running-peak MDD metric;
- keep fifth- and eleventh-slice monthly accounting loops local after post-validation review;
- defer a shared accounting/rebalancing kernel until a separate refactor baseline and preferably a third validated allocation-policy implementation exist.

Gate F evidence is complete: focused target validation `13 passed in 0.35s`, complete repository validation `112 passed in 1.25s`, Ruff `All checks passed!`. The initial residual-KRW regression failure was fixed by restoring the legacy `1 - b` rebalance arithmetic without changing the frozen fixture or tolerance.


## Gate D architecture decision for the twelfth slice — narrow quant/USD accounting candidate

The twelfth Gate D review changes the status of the deferred quant/USD accounting abstraction.

The evidence threshold is now met for a **narrow family-specific accounting transition**:

- fifth fixed-50:50 and eleventh inverse-volatility are validated renewal implementations;
- twelfth momentum-score has a frozen full-state Gate C oracle;
- cells 6 and 8 have the same post-policy accounting block, and cell 7 provides another breadth-survey instance;
- a policy-independent diagnostic replay, supplied only with the target monthly quant weight, reproduced the frozen accounting fields for fifth, eleventh, and twelfth with zero mismatches across all 3,897 rows of each oracle;
- the common dynamic-form arithmetic also reproduces the fifth source-specialized 50:50 formulas exactly over its oracle.

The candidate boundary is intentionally narrow:

```text
allocation policy
(fixed / momentum score / inverse volatility)
            ↓ target quant weight
quant/USD compatibility accounting transition
    ├─ established initialization
    ├─ legacy b = 1 - a and trade-side 1 - b arithmetic
    ├─ USD buy/sell + fee + int/ceil
    ├─ residual KRW + current-close FX mark
    └─ quant sleeve rescaling
            ↓
target-local row/result + shared final MDD
```

Allocation-policy history/statistics remain outside the accounting boundary. Corrected cash accounting, canonical CAGR, and any project-wide execution model also remain outside it.

**Extraction is not performed during the initial twelfth Gate E slice.** The twelfth implementation must first pass its own focused and 3,897-row regression validation. A subsequent dedicated refactor may migrate fifth/eleventh/twelfth to the narrow kernel only if all three frozen oracles remain unchanged. This separates target migration risk from refactor risk and preserves regression locality.

Therefore:

- architectural candidate boundary: **approved**;
- immediate extraction: **deferred until post-twelfth Gate F**;
- generic project-wide portfolio/rebalancing engine: **not approved**.


## Twelfth post-validation architecture review

USER-VERIFIED validation is focused `15 passed in 0.72s`, full repository `127 passed in 3.23s`, and Ruff `All checks passed!`. The Gate D sequencing condition is therefore satisfied: the third allocation-policy implementation is regression-validated before any shared-accounting extraction.

The narrow quant/USD accounting boundary remains approved exactly as defined. Gate F does not perform the refactor. A later behavior-preserving refactor must use the fifth fixed-50:50, eleventh inverse-volatility, and twelfth momentum-score frozen oracles simultaneously as acceptance evidence. Allocation-policy generation, corrected cash accounting, canonical CAGR, and project-wide execution semantics remain outside the shared kernel.


## Narrow quant/USD accounting-kernel refactor — integrated

The approved fifth/eleventh/twelfth shared-accounting candidate has now been extracted on a separate behavior-preserving refactor branch.

Extracted boundary:

```text
target-specific allocation policy
        ↓ target quant weight
usd_quant_accounting
    ├─ initial two-sleeve accounting state
    ├─ source-compatible second-row USD purchase
    ├─ monthly buy/sell rebalance
    ├─ legacy b = 1 - a / trade-side 1 - b binary64 order
    ├─ fee + integer USD + int/ceil + residual KRW
    └─ intra-month quant rescaling + FX-close mark
        ↓
target-specific row/result + metrics
```

Public strategy runner/result APIs and allocation-policy logic remain in the fifth, eleventh, and twelfth target modules.

The first FX-initialization quant-side SMA is deliberately supplied by each caller:
- fifth preserves the source form `TotalAsset`;
- eleventh/twelfth preserve `2 * TotalAsset * quant_weight`.

The shared kernel therefore does not erase strategy-specific source expressions.

This refactor does not include corrected cash accounting, canonical CAGR, allocation policy, or a project-wide execution engine.

Acceptance requires simultaneous preservation of all three frozen oracles. The refactor-specific all-three regression, direct kernel unit tests, complete repository suite, and Ruff now all pass.


### Refactor validation closure

USER-VERIFIED:

```text
selected refactor + fifth/eleventh/twelfth regressions: 13 passed in 1.24s
complete repository: 135 passed in 1.96s
Ruff: All checks passed!
```

The previously approved narrow quant/USD accounting candidate is therefore now an **implemented and regression-validated shared boundary**.

Architecture consequence:

- `usd_quant_accounting` is the validated shared monetary transition for the fifth/eleventh/twelfth family;
- allocation-policy layers remain strategy-local;
- corrected accounting, canonical CAGR, and project-wide execution generalization remain unapproved.


### Main integration closure — PR #8

PR #8 `refactor: extract shared quant/USD accounting kernel` was merged into `main` with merge commit `6ebaf4c983b4ca210b6b1fe88e2840cc8b0108a9`.

- the `usd_quant_accounting` shared boundary is now in production;
- allocation-policy layers remain strategy-local;
- frozen fixtures/tolerances are unchanged;
- no executable code correction was made after merge;
- corrected accounting, canonical CAGR, and generic project-wide execution abstraction remain unapproved.

## 47. Approved thirteenth-slice design — domestic-equity cross-sectional stock selection

By user approval on 2026-10-01, the thirteenth migration target is REDESIGNED as a renewal-specific canonical selection contract rather than a reconstruction of the lost legacy final-selection rule.

This boundary is responsible **only for domestic-equity cross-sectional selection**. It does not include market timing, order execution, portfolio sizing/accounting, transaction costs, performance analytics, or data acquisition.

### 47.1 Target module boundary

Gate E implementation target:

```text
src/stockexercise/domestic_equity_selection.py
```

Approved public concepts:

```text
DomesticEquitySelectionCandidate
DomesticEquitySelectionConfig
DomesticEquityRankedCandidate
DomesticEquityExcludedCandidate
DomesticEquitySelectionResult
select_domestic_equities(...)
```

This API is not a project-wide generic ranking engine. Its scope is the observed domestic-equity factor-selection use case.

### 47.2 Universe and point-in-time contract

The selection universe is a **single joint KOSPI + KOSDAQ cross-sectional pool**. No per-market quota is applied.

The upstream snapshot builder must guarantee that:

- only KOSPI/KOSDAQ common equities actually belonging to the universe at selection time are supplied;
- current survivors are not backfilled into historical universes;
- each candidate carries `data_available_at` equal to the latest availability time among the market-cap and factor inputs used;
- only information with `data_available_at <= selection_at` is eligible for selection.

`selection_at` and `data_available_at` must be timezone-aware timestamps. The selector does not infer a trading calendar or rebalance cadence; the caller supplies the selection instant explicitly.

Because market cap may incorporate the selection-date close, the output is valid only for **downstream decisions/execution after `selection_at`**. Same-close execution semantics are outside this contract.

### 47.3 Required candidate fields

Each candidate contains at least:

```text
stock_code: str
market: KOSPI | KOSDAQ
data_available_at: timezone-aware datetime
market_cap_won: float | None
per: float | None
pcr: float | None
psr: float | None
gross_profit_to_assets_ratio: float | None
```

The selector uses only these upstream `domestic_fundamental_factors` outputs:

- `per`;
- `pcr`;
- `psr`;
- `gross_profit_to_assets_ratio`.

`market_cap_won` is used as the size factor.

The initial score explicitly excludes:

- `legacy_market_cap_to_assets_ratio` — historically labeled PBR, but its denominator is total assets rather than book equity;
- `legacy_trailing_net_income_to_assets_percent` — historically labeled ROE, but its denominator is total assets rather than equity.

Growth factors and other fundamental outputs are also outside the initial Gate E slice and must not be added without a separate evidence-backed decision.

### 47.4 Eligibility policy

The entire snapshot is rejected for structural contract violations:

- empty candidate sequence;
- `selected_count <= 0`;
- `stock_code` is not a six-digit numeric string;
- duplicate `stock_code`;
- market is not KOSPI/KOSDAQ;
- timezone-naive `selection_at` or `data_available_at`;
- a supplied numeric value is NaN or infinity.

A structurally valid candidate is excluded from the ranking universe, with explicit result reasons, when:

- any required numeric field is missing;
- `data_available_at > selection_at`;
- `market_cap_won <= 0`;
- `per <= 0`;
- `pcr <= 0`;
- `psr <= 0`;
- `gross_profit_to_assets_ratio <= 0`.

All applicable exclusion reasons are preserved when a candidate violates more than one rule. No sector/industry exclusion is part of this contract.

### 47.5 Ranking semantics

All eligible candidates are ranked in the joint KOSPI/KOSDAQ pool.

The five factors have **equal weight**.

| Factor | Direction |
|---|---|
| market cap | ascending — smaller is better |
| PER | ascending |
| PCR | ascending |
| PSR | ascending |
| GP/A | descending — larger is better |

Each factor uses competition rank:

```text
ascending_rank(x)  = 1 + count(value < x)
descending_rank(x) = 1 + count(value > x)
```

Equal factor values therefore receive the same rank and the next rank is skipped, e.g. `1, 1, 3`.

Composite score:

```text
composite_rank_sum =
    market_cap_rank
    + per_rank
    + pcr_rank
    + psr_rank
    + gpa_rank
```

**Lower is better.** No legacy weight, z-score, percentile transform, or market quota is applied.

Final ordering:

1. `composite_rank_sum` ascending;
2. exact ties by `stock_code` ascending.

The second key is intentionally non-economic and exists only to guarantee deterministic exact-N selection.

### 47.6 selected_count semantics

`selected_count` is a **required explicit configuration** with no library default. The library therefore does not infer or hard-code legacy top-20/top-35 behavior.

- eligible count >= selected_count: select exactly selected_count;
- eligible count < selected_count: select every eligible candidate and expose the shortfall in result metadata;
- ranking and selection must be invariant to input row order.

### 47.7 Deterministic Gate E acceptance fixture

The synthetic acceptance fixture is frozen at:

```text
tests/fixtures/domestic_equity_selection/
    input.csv
    expected_ranking.csv
    expected_exclusions.csv
    metadata.json
```

This fixture is **acceptance evidence for the approved redesigned semantics**, not a legacy compatibility oracle.

Config:

```text
selection_at   = 2026-09-30T18:00:00+09:00
selected_count = 3
```

Expected selected order:

```text
1. 990002
2. 990004
3. 990006
```

`990004` and `990006` both have composite score 17; `990004` precedes `990006` under the stock-code tie break.

Expected exclusions:

```text
990007 -> NONPOSITIVE_PER
990008 -> NOT_YET_AVAILABLE
990009 -> MISSING_PSR
```

Gate E implementation acceptance must verify at least:

- exact fixture component ranks, composite scores, and final order;
- exact selected_count=3 selection;
- exact exclusion reasons;
- ranking/selection invariance under input-row permutation;
- explicit rejection of duplicate stock codes, malformed codes, invalid market, naive datetimes, non-finite numeric values, and non-positive selected_count;
- eligible-count-shortfall behavior;
- no external-network or pandas dependency.

### 47.8 Compatibility and scope

This contract is not a legacy-compatible reproduction of the 35 names in `20221004추천종목.txt`.

- the historical 35-name set remains diagnostic evidence only;
- exact legacy final-selection semantics remain DEFERRED;
- upstream `domestic_fundamental_factors` compatibility semantics are unchanged;
- the selector is not automatically coupled to small-cap market timing, execution, or portfolio/accounting;
- no generic cross-asset ranking abstraction is introduced.

This section is the canonical redesign contract for the thirteenth slice.

### 47.9 Gate E implementation status

The approved contract is implemented as a target-specific pure-Python module.

Production:

```text
src/stockexercise/domestic_equity_selection.py
```

Focused tests:

```text
tests/test_domestic_equity_selection.py
tests/test_domestic_equity_selection_regression.py
```

Implemented behavior includes:

- timezone-aware `selection_at` / `data_available_at` validation;
- six-digit stock-code, KOSPI/KOSDAQ market, and duplicate-code validation;
- separation of finite-numeric structural validation from missing/non-positive eligibility exclusion;
- preservation of all applicable exclusion reasons per candidate;
- joint KOSPI/KOSDAQ competition ranking;
- ascending market cap/PER/PCR/PSR and descending GP/A;
- equal-weight rank sum;
- deterministic stock-code ascending tie break for equal composite scores;
- explicit `selected_count` with eligible-count shortfall metadata;
- ranking/selection/exclusion ordering independent of input row order.

The approved synthetic fixture and focused boundary tests were run in an isolated checkout-equivalent scratch environment:

```text
15 passed in 0.09s
```

Python compile checks also passed, and no implementation/test line exceeds 100 characters. Ruff is not installed in the current execution environment, so targeted Ruff could not be run.

Gate E is therefore **implemented**. Gate F validation, including complete-repository pytest and Ruff, remains pending.

## 48. Fourteenth-slice Gate D architecture — WMA quant/USD compatibility

The frozen WMA target is classified as a **named legacy-compatibility slice** that reuses the validated narrow `usd_quant_accounting` kernel.

Approved boundary:

```text
normalized FX / quant rows
  -> target-local WMA policy
  -> target quant weight
  -> usd_quant_accounting
  -> WMA row/result + compatibility metrics
```

### 48.1 KEEP SEMANTICS / REIMPLEMENT

Preserve:

- initial 50,000,000 KRW and 50:50 split;
- FX fee `0.00175` and 2007-01-02 / 2007-01-03 initialization;
- quant-row chronology and exact FX-date alignment;
- monthly gross-return formula;
- warm-up weight `0.5` before 12 monthly returns;
- current-first cumulative horizons 1..12;
- `I_h = 1` when cumulative gross return >= 1;
- literal source WMA accumulation: add each `h * I_h / 78` term individually in source order;
- `RawWMA == 0 -> 1/12`, otherwise `quant_weight = RawWMA`;
- no cap at RawWMA 1; observed quant weight 1 is compatibility behavior;
- existing legacy accounting semantics including integer USD, `int`, `ceil`, fees, and negative residual KRW;
- fixed-15.76-year legacy CAGR, source daily population std including the initial zero return, and compatibility MDD.

### 48.2 REUSE — existing accounting kernel

A full Gate D diagnostic supplied the frozen WMA target weights to the current `usd_quant_accounting` transition.

```text
rows compared:       3,897
month rebalances:      189
exact mismatches:        0

fields:
Event
USDTradeQty
SMA
DMA
ResidualKRW
USDHoldings
Asset
```

**Decision:** Gate E must reuse `usd_quant_accounting`; it must not copy the legacy accounting loop.

### 48.3 REDESIGN / DROP

Do not preserve machine-specific paths, pandas notebook I/O, string/numeric month parsing, dead imports/state, unused `TDC`, print/plot side effects, or exploratory annual-statistics state not required by the result contract.

Use typed normalized rows, explicit validation, `datetime.date` chronology, and deterministic result dataclasses.

### 48.4 DEFER / NOT APPROVED

Still outside scope:

- corrected non-negative cash accounting;
- canonical calendar CAGR;
- generic allocation-policy framework;
- project-wide portfolio/execution engine;
- separate `SmallMT.csv` dollar-market-timing policy.

The WMA policy remains target-local.

### 48.5 Approved Gate E target

```text
src/stockexercise/usd_quant_wma.py

USDQuantWMAConfig
USDQuantWMARowResult
USDQuantWMAResult
run_usd_quant_wma(...)
```

Gate E must regress against the full 3,897-row oracle. `RawWMA`, `QuantWeight`, and `FXWeight` must match exact binary64 values. Constructed tests must cover warm-up, raw-WMA-zero -> 1/12, uncapped raw-WMA-one -> 1, a nontrivial floating-order case, and input/missing-FX validation.

### 48.6 Gate E implementation

The approved WMA compatibility slice is now implemented.

Production:

```text
src/stockexercise/usd_quant_wma.py
```

Implemented public types/functions:

```text
USDQuantWMAConfig
USDQuantWMARowResult
USDQuantWMAResult
run_usd_quant_wma(...)
```

The implementation preserves the approved target-local policy boundary and delegates all monetary transitions to `usd_quant_accounting`. No WMA-specific accounting fork was introduced.

Implemented policy details include:

- warm-up weight 0.5 before 12 monthly observations;
- current-first 1..12 cumulative-horizon flags;
- exact weighted numerator exposure;
- literal source-order term-wise WMA accumulation;
- raw-WMA-zero -> 1/12 mapping;
- uncapped raw-WMA-one -> quant weight 1;
- source-form legacy CAGR / daily population std / compatibility MDD.

Focused tests include explicit coverage for the binary64-order case, zero endpoint, uncapped-one endpoint, warm-up, year transition, input validation, and missing-FX rejection.



### 49.1 Gate E implementation

The approved corrected SmallMT slice is implemented as a target-local module:

```text
src/stockexercise/usd_quant_smallmt.py
src/stockexercise/usd_quant_smallmt_csv.py
```

The implementation reuses normalized `FXRateRow` / `QuantEquityRow` types and shared final MDD semantics, but does not modify `usd_quant_accounting`. Corrected monthly long-only fallback and intra-month SmallMT stop handling remain local to this target.

Focused tests:

```text
tests/test_usd_quant_smallmt.py
tests/test_usd_quant_smallmt_regression.py
```

Gate E is **implemented**. Repository-backed pytest/Ruff execution remains Gate F pending.


## 50. Planned sixteenth-slice Gate D architecture — constrained portfolio search

The sixteenth target introduces a **target-local constrained random-search component**, not a
project-wide portfolio optimization framework.

Approved planned flow:

```text
normalized aligned strategy-equity curves
        ↓
strict curve/calendar/initial-capital validation
        ↓
exchangeable seeded simplex candidate sampler
        ↓
target-local static portfolio evaluator
        ├─ integer composite equity
        ├─ daily population std
        ├─ calendar CAGR
        └─ running-peak MDD
        ↓
CAGR-floor filter
        ↓
minimum-daily-std eligible candidate
        ↓
full-precision selected result
```

Planned module boundary:

```text
stockexercise.constrained_portfolio_search
    PortfolioSearchConfig
    PortfolioEquityCurve
    PortfolioSearchCandidate
    PortfolioSearchPoint
    PortfolioSearchResult
    NoEligiblePortfolioError
    run_constrained_portfolio_search
```

A normalized matrix CSV adapter may be added as
`stockexercise.constrained_portfolio_search_csv`, but Excel/pandas/Plotly/notebook behavior remains
outside the reusable core.

The module may reuse `stockexercise.metrics.calendar_cagr` and
`stockexercise.metrics.running_peak_mdd`. It must not introduce a new generic portfolio engine,
execution model, optimizer hierarchy, or sampler mode flag. The sampler is one explicit target-local
renewal rule justified by Gate D.

The Gate C source sampler and rounded replay are retained only as characterization evidence. They are not
alternate runtime modes.


### 50.1 Gate E implemented boundary — Gate F pending

`stockexercise.constrained_portfolio_search` now has the six approved types/exception and
`run_constrained_portfolio_search(curves, config)`. It consumes explicit normalized calendar-date
curves (not XLSX/pandas), keeps sampled/evaluation accounting within the target, and reuses the
existing `stockexercise.metrics` functions for CAGR and MDD. Its internal evaluator is testable
separately from the seeded sampler. No generic optimizer hierarchy, execution engine, or persistence
adapter is added. This is an **implemented but not Gate F validated** slice.

### 50.2 Gate F validation state

The target-local module boundary described in section 50.1 was **user-validated** on
2026-10-26 with complete repository pytest (195 passed) and Ruff (all checks passed).
This is a validation-state update, not a new shared portfolio framework or architecture decision.
See `docs/validation.md` section 60.7 for the executable acceptance record.
