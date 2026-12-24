# Validation

[한국어 버전](validation.ko.md)

## 1. Current validation

On 2026-12-24 the renewal branch passed **204 tests** and Ruff in an isolated environment with Python 3.12.16, pytest 9.2.0 and Ruff 0.17.8. This includes the 203 tests that passed on the base revision `d914d20` and [one new example test](../tests/test_review_example.py). These are local runs. Historical counts below refer to the revisions at which they were recorded.

From the repository root in an active virtual environment, run the following commands.

```bash
python -m pip install -e ".[dev]"
python examples/review_backtests.py
python -m pytest -q
python -m ruff check .
```

### Reproducing the two comparisons

[The example](../examples/review_backtests.py) reads bundled data and prints its report to standard output. It leaves the fixtures unchanged.

- **SmallMT.** Compare the saved legacy states with the current runner over 3,897 matching dates. Same-day exits fell from 83 of 83 entries to 0 of 44. Negative USD holdings fell from three days to zero. The remaining three negative KRW balances are documented in [Backtest assumptions](backtest-assumptions.md) §25. [Row-level regression](../tests/test_usd_quant_smallmt_regression.py) checks the current run against a separate corrected reference.
- **Portfolio sampling.** Compare the [saved legacy draws](../tests/fixtures/portfolio_optimizer/expected_trials.csv) with the current search on the same four strategy curves. Seed 0 fixes both comparisons. Average all 1,751 draws per sampler before filtering on CAGR. The [chart](figures/portfolio-weights.svg) rounds the means to two decimal places in percent. [Separate tests](../tests/test_constrained_portfolio_search_regression.py) check the evaluator and the redesigned search.

These checks establish behavior on fixed inputs. They do not establish live execution quality or out-of-sample performance.

### Earlier milestones

Section 62.1 records the user’s October 27 run of 203 tests on `a9d5900`. At the earlier PR #8 milestone (`6ebaf4c983b4ca210b6b1fe88e2840cc8b0108a9`), the selected accounting regressions passed 13 tests in 1.24s, the full suite passed 135 tests in 1.96s and Ruff passed.

### First migration target

- **Target:** `stockexercise-legacy/KFAC/백테스트.py`
- **Legacy reference revision:** `7574aea6b09207b9704261338c3da10071d9cc95`
- **Baseline state:** **captured and verified for the inspected legacy semantics**
- **Input identity and structural integrity:** verified
- **Legacy execution/reference output:** verified against the stored full-period workbook
- **Renewal implementation:** Gate E implementation complete
- **Renewal validation:** **Gate F validated — complete local pytest suite passed, including the 2,087-row / 500-trade full regression**

The historical Python/package environment has not been reconstructed. The verified claim is narrower: the exact inspected input and the behavior encoded by the inspected legacy source reproduce the stored full-period reference output row-for-row.

## 2. KFAC input workbook identity

The Gate C input is the exact workbook stored at:

`KFAC/KRW-BTC_20230613.xlsx`

under legacy revision `7574aea6b09207b9704261338c3da10071d9cc95`.

Stable identity:

| Field | Verified value |
|---|---|
| Git blob SHA | `db2c9ff361f5e972e7d8b016deed028652c2a600` |
| File size | 162,265 bytes |
| SHA-256 | `17069b227d7082601fa2f060ea1f2d10a92e0c41af1f205b967a130ebf6646f8` |
| Workbook sheet | `Sheet1` |
| Used range | `A1:G2088` |
| Header rows | 1 |
| Data rows | 2,087 |

The workbook bytes were inspected from the exact GitHub blob at the reference revision. The workbook was not modified during inspection.

## 3. Verified schema

The workbook contains the following columns, in order:

| Column | Field | Missing values | Observed numeric range |
|---|---|---:|---:|
| A | `Date` | 0 | 20170925 to 20230612 |
| B | `open` | 0 | 3,620,000 to 81,402,000 |
| C | `high` | 0 | 3,685,000 to 82,700,000 |
| D | `low` | 0 | 3,562,000 to 79,987,000 |
| E | `close` | 0 | 3,619,000 to 81,403,000 |
| F | `volume` | 0 | 3.35282452 to 101681.96225121 |
| G | `value` | 0 | 21667485.97149 to 2070532197879.682 |

All columns directly referenced by the inspected legacy backtest — `Date`, `open`, `high`, `low`, and `close` — are present.

## 4. Date integrity

Verified over all 2,087 data rows:

- first date: `20170925`;
- last date: `20230612`;
- dates are strictly increasing;
- unique date count: 2,087;
- duplicate dates: 0;
- invalid YYYYMMDD calendar dates: 0;
- calendar-day gaps between adjacent rows: 0.

The input therefore represents one row for every calendar day from 2017-09-25 through 2023-06-12 inclusive.

No timezone metadata or exchange/trading-calendar object is encoded by the inspected worksheet. The upstream timezone/data-provider semantics remain unknown.

## 5. Basic structural integrity checks

Verified over all data rows:

- missing cells in the seven observed columns: 0;
- OHLC ordering violations under `high >= max(open, low, close)` and `low <= min(open, high, close)`: 0;
- negative `volume` rows: 0;
- negative `value` rows: 0;
- worksheet formulas: 0.

These checks establish basic input integrity only. They do not establish market-data provenance, correctness against an external data provider, or point-in-time semantics.

## 6. Legacy execution parameters

The inspected source encodes:

- `DateFrom = 20170925`
- `DateTo = 20230612`
- initial cash = `250000`
- fixed trade notional = `100000`
- fee `F = 0.0005`
- SMA window = `5`
- elapsed period = `2086 / 365 = 5.715068493150685` years
- same-row `close` is used for signal evaluation, trade execution, and mark-to-market
- equity is rounded to two decimal places on every row before drawdown tracking

The first four rows have an incomplete 5-row rolling mean and are converted to `sma = 0`, so no trade occurs during those rows.

## 7. Reproduced intermediate behavior

Representative warm-up and first transition:

| Date | close | SMA | Action | Cash after row | BTC after row | Equity |
|---:|---:|---:|---|---:|---:|---:|
| 20170925 | 4,322,000 | 0 | — | 250,000 | 0 | 250,000.00 |
| 20170926 | 4,321,000 | 0 | — | 250,000 | 0 | 250,000.00 |
| 20170927 | 4,657,000 | 0 | — | 250,000 | 0 | 250,000.00 |
| 20170928 | 4,586,000 | 0 | — | 250,000 | 0 | 250,000.00 |
| 20170929 | 4,657,000 | 4,508,600 | BUY | 149,950 | 0.021473051320592657 | 249,950.00 |
| 20171004 | 4,895,000 | 4,948,200 | SELL | 255,008.03092119392 | 0 | 255,008.03 |

Trade count over the full period:

- BUY: 250
- SELL: 250
- total trade events: 500
- final position: flat

The final sell occurs on `20230607` at `34,952,000`, leaving cash `800356.5522959797` and zero BTC.

The worst recorded drawdown is first reached on `20171214`:

- equity: `406277.33`
- running peak: `475087.39`
- MDD: `-14.48%`

## 8. Verified reference output

The stored full-period output workbook is:

`KFAC/KRW-BTC_20230613_Asset_20170925-20230612.xlsx`

Stable identity:

| Field | Verified value |
|---|---|
| Git blob SHA | `38857ea05f9deb6cb7857dae0acbd7276e9b3e70` |
| File size | 64,489 bytes |
| SHA-256 | `a5abea4cf9eb1fea95c43f7fb7d78f0238f24d05ba098a5c53d181aa096b4fc2` |
| Workbook sheet | `Sheet1` |
| Used range | `A1:E2088` |
| Data rows | 2,087 |
| Stored columns | pandas index, `Date`, `Asset`, `CAGR`, `MDD` |

Reproduced final values:

| Metric | Reproduced | Stored workbook |
|---|---:|---:|
| Final cash | 800356.5522959797 | not stored separately |
| Final BTC | 0 | not stored separately |
| Final equity / Asset | 800356.55 | 800356.55 |
| CAGR | 0.2258095453047788 | 0.2258095453047788 |
| MDD | -14.48% | -14.48% |

## 9. Row-by-row comparison result

All 2,087 stored data rows were compared with the reproduced legacy behavior.

Comparison result:

- pandas index mismatches: **0**
- `Date` mismatches: **0**
- `Asset` mismatches: **0**
- maximum absolute `Asset` difference: **0**
- `CAGR` mismatches at absolute tolerance `1e-12`: **0**
- `MDD` mismatches at absolute tolerance `1e-12`: **0**

No first divergence exists because every stored row matched.

This establishes the stored full-period workbook as the verified Gate C reference output for the inspected source semantics and exact input identified above.

## 10. Remaining limitations

The following remain unknown and are not inferred from the successful reproduction:

- original market-data provider and acquisition process;
- upstream timezone convention;
- historical Python, pandas, openpyxl, matplotlib, and related dependency versions;
- whether same-row close signal/execution was an intentional trading convention or an implementation shortcut;
- whether omission of final forced liquidation/exit fee was intentional.

These limitations affect interpretation and later migration decisions, but they no longer block use of the captured output as a regression reference for the inspected legacy semantics.

## 11. Gate C / Gate E current status

**Gate C baseline capture and the Gate E implementation are complete.**

The renewal implementation now exists in `src/stockexercise/kfac.py` and `src/stockexercise/kfac_csv.py`. It implements the Gate D-approved same-row close execution, fees, fixed notional, accounting, rounding, CAGR, and MDD semantics.

The full renewal-versus-reference regression passed, so renewal compatibility is validated against the frozen Gate C baseline.

## 12. Renewal implementation and Gate F validation

Gate E implemented the compatibility slice in:

- `src/stockexercise/kfac.py`
- `src/stockexercise/kfac_csv.py`

with deterministic fixtures and tests under `tests/fixtures/kfac/` and `tests/test_kfac*.py`.

Fixture-independent checks previously executed during Gate E:

```text
PYTHONPATH=src python -m pytest -q tests/test_kfac.py tests/test_kfac_csv.py
6 passed in 0.04s
```

Syntax/import check:

```text
PYTHONPATH=src python -m compileall -q src tests/test_kfac.py tests/test_kfac_csv.py tests/test_kfac_regression.py
PASS
```

On 2026-09-20 KST, the user executed the complete local pytest suite and reported:

```text
........                                                                 [100%]
8 passed in 0.55s
```

The current repository test inventory contains exactly eight tests:

- 1 package smoke test;
- 4 KFAC core/unit tests;
- 2 CSV-adapter tests;
- 1 full legacy-regression test.

Therefore the reported complete-suite pass includes `test_kfac_full_legacy_regression`, which asserts:

- 2,087 input/result rows;
- exact date and equity equality for all 2,087 rows;
- 500 trade events with exact date, side, and price;
- 250 BUY and 250 SELL events;
- representative first BUY and first SELL cash/BTC state;
- final cash `800356.5522959797`;
- final BTC `0`;
- final equity `800356.55`;
- CAGR `0.2258095453047788` within `1e-12`;
- MDD `-14.48`.

The exact local Git commit SHA was not separately included in the user-provided command output, so this document does not claim that it was independently captured. At the time the result was received, repository `main` contained the eight-test suite described above.

### Gate F conclusion

**Gate F is complete for the first legacy-compatible KFAC migration slice.**

The renewal implementation is validated against the frozen Gate C compatibility baseline. No intentional financial deviation was introduced in this slice.

This validation does not change the previously documented limitations: same-row close execution remains compatibility-only, and future canonical execution timing remains deferred.


## 13. BTC volatility-breakout Gate C baseline

### 13.1 Scope

Second migration target:

- source: `stockexercise-legacy/실험용/변동성돌파/변동성 돌파.ipynb`;
- source cell: code cell index 11, labeled `BTC ver`;
- legacy revision: `7574aea6b09207b9704261338c3da10071d9cc95`;
- representative configuration:
  - `filename1 = KRW-BTC_20230613`
  - `DateFrom = 20170925`
  - `DateTo = 20230612`
  - `k = 0.2`.

Gate B behavior is documented in `docs/data-flow.md`.

### 13.2 Verified input identity

The volatility-breakout target uses the same exact BTC workbook blob previously verified for KFAC:

`실험용/변동성돌파/KRW-BTC_20230613.xlsx`

| Field | Verified value |
|---|---|
| Git blob SHA | `db2c9ff361f5e972e7d8b016deed028652c2a600` |
| File size | 162,265 bytes |
| SHA-256 | `17069b227d7082601fa2f060ea1f2d10a92e0c41af1f205b967a130ebf6646f8` |
| Used range | `A1:G2088` |
| Data rows | 2,087 |

Its schema/date-integrity evidence is shared with the already verified KFAC input because the Git blob is identical.

### 13.3 Verified reference output identity

Stored full-period output:

`실험용/변동성돌파/KRW-BTC_20230613_Asset_20170925-20230612_k=0.2.xlsx`

| Field | Verified value |
|---|---|
| Git blob SHA | `142dd587019eea8adf40818a94a70ff7d3b554bd` |
| File size | 71,034 bytes |
| SHA-256 | `a95273c0b304d3817bfe783577fe26704fc1114a7967f9ba0fac0a37af731c6d` |
| Workbook sheet | `Sheet1` |
| Used range | `A1:E2088` |
| Data rows | 2,087 |
| Stored columns | pandas index, `Date`, `Asset`, `CAGR`, `MDD` |
| Worksheet formulas | 0 |

All five stored columns contain values on every data row.

### 13.4 Numerical reproduction method

The source uses Python `Decimal(float)` followed by `int(...)` in financially material places.

A first numerical reproduction using ordinary IEEE-754 multiplication matched dates, index, and MDD but accumulated integer-cash differences beginning on 2019-02-12. This was not treated as a legacy divergence.

The final reproduction explicitly modeled the exact binary value passed by Python floats into `Decimal(float)` for the relevant truncation operations:

- `int((1 + Decimal(F)) * goaln)`;
- `int(Decimal(Lbudget) * Decimal(LGoal))`.

This removes the approximation artifact and reproduces the stored legacy output within the comparison tolerances below.

### 13.5 Representative state transitions

First entry, 2017-09-27:

| Field | Value |
|---|---:|
| current open | 4,322,000 |
| current high | 4,677,000 |
| previous high | 4,418,000 |
| previous low | 4,311,000 |
| target | 4,343,000 |
| fee-adjusted integer `LGoal` | 4,345,171 |
| quantity step | 0.001 BTC |
| cash available before entry | 250,000 |
| BTC after entry | 0.057 |
| residual cash | 2,326 |
| close-marked equity | 267,775 |

On 2017-09-28 the carried 0.057 BTC is liquidated at the current open before the next day's entry logic. The resulting available cash is 267,642.

Full-period observed execution counts:

- entry events: **1,491**;
- next-row liquidation events: **1,490**;
- final position: **open**;
- final BTC: `0.0285`.

The final row, 2023-06-12, enters again and is marked at the same row's close. There is no final forced liquidation or hypothetical final sell fee.

### 13.6 Final reproduced values

| Metric | Reproduced | Stored workbook |
|---|---:|---:|
| Final cash | 1,157 | not stored separately |
| Final BTC | 0.0285 | not stored separately |
| Final equity / Asset | 971,838.5 | 971,838.5 |
| CAGR | 0.2681637426495731 | 0.2681637426495731 |
| MDD | -66.79% | -66.79% |

The worst drawdown is first reached on 2018-12-16, before the later numerical-sensitivity region.

The source also prints a separate close-to-close Buy-and-Hold CAGR. That benchmark is not part of the persisted `AssetDF` reference and is not used as a Gate C compatibility criterion here.

### 13.7 Row-by-row comparison

All 2,087 stored rows were compared with the reproduced legacy behavior.

Results:

- pandas index mismatches: **0**
- `Date` mismatches: **0**
- `Asset` mismatches at absolute tolerance `1e-9`: **0**
- maximum absolute `Asset` difference: `4.656612873077393e-10`
- `CAGR` mismatches at absolute tolerance `1e-12`: **0**
- `MDD` mismatches at absolute tolerance `1e-12`: **0**

There is no first divergence under the documented tolerances.

The sub-nanowon `Asset` maximum difference comes from reproducing the Python numerical path outside the original Python runtime; it is many orders of magnitude below the source's integer cash truncations and does not change any stored economic state.

### 13.8 Gate C conclusion

**Gate C is complete for the BTC volatility-breakout `k=0.2` target.**

The stored `k=0.2` workbook is promoted from candidate artifact to the verified regression reference for the inspected source semantics and exact input.

Remaining interpretation questions — including whether the first-two-row skip, tick/quantity rules, integer truncations, strict `high > goal`, benchmark mismatch, and final open position should be preserved — belong to Gate D. No migration classification is made by this validation result.

## 14. BTC volatility-breakout Gate E implementation checks

Gate E implementation now exists in:

- `src/stockexercise/volatility_breakout.py`;
- `src/stockexercise/volatility_breakout_csv.py`;
- `src/stockexercise/metrics.py`;
- minimally refactored `src/stockexercise/kfac.py`.

Deterministic regression fixtures exist under `tests/fixtures/volatility_breakout/` and are tied to the verified Gate C input/output identities.

### 14.1 Checks actually executed

An isolated local test workspace containing the new shared metrics, volatility-breakout implementation, KFAC shared-metric refactor, and fixture-independent unit/adapter tests was executed:

```text
14 passed in 0.06s
```

The covered behavior includes:

- shared calendar CAGR;
- shared running-peak MDD;
- KFAC warm-up/accounting/metric behavior after shared-metric extraction;
- volatility-breakout AP price-step boundaries;
- MinimumOrder quantity-step boundaries;
- first Gate C entry target and `LGoal=4345171` Decimal(float) behavior;
- first entry BTC/cash/equity state;
- next-row liquidation state;
- two-row warm-up;
- strict `high > target` behavior;
- invalid/non-monotonic OHLC rejection;
- CSV schema and integer-OHLC validation.

Python bytecode compilation also passed:

```text
python -m compileall -q src tests
PASS
```

`ruff` was not run in the current sandbox because the executable is not installed there.

### 14.2 Full regression not yet executed

The repository now contains 17 pytest tests in total, including both full regression tests:

- `test_kfac_full_legacy_regression`;
- `test_volatility_breakout_full_legacy_regression`.

The complete repository suite has **not** yet been executed after this Gate E change in the current environment because private-repository fixture files cannot be materialized into the sandbox filesystem through the current connector boundary.

Therefore current status is:

- Gate E: **implemented**;
- Gate F: **pending full repository regression**.

Gate F must verify that KFAC still matches its frozen baseline after shared-metric extraction and that volatility breakout matches all 2,087 expected equity rows within the Gate C tolerance plus the recorded entry/liquidation/final-state assertions.

### 14.3 User local Gate F pre-validation and Ruff cleanup

On 2026-09-20 KST, before the Ruff-only cleanup commits, the user ran the complete local repository suite and reported:

```text
.................                                                                                                [100%]
17 passed in 0.22s
```

This run includes both full regression tests and therefore verifies the KFAC and volatility-breakout financial baselines for the pre-cleanup Gate E implementation state.

The user then ran:

```text
python -m ruff check .
```

Ruff reported five non-financial style violations:

- 3 × `UP035`: import `Sequence` from `collections.abc` rather than `typing`;
- 2 × `B008`: avoid constructing config dataclass instances in default arguments.

These were corrected by:

- moving `Sequence` imports to `collections.abc`;
- changing config defaults to `None` and constructing the immutable default config inside each function.

No strategy formula, fee, signal, execution, sizing, equity, CAGR, or MDD logic was changed.

Because these cleanup commits were applied **after** the successful 17-test run, final Gate F closure requires one last local rerun of:

```text
python -m pytest -q
python -m ruff check .
```

Expected acceptance condition: all 17 tests pass and Ruff reports no errors.

### 14.4 Final Gate F validation

After pulling the Ruff-cleanup changes, the user reran the required local checks and reported:

```text
17 passed
All checks passed!
```

Therefore the current Gate F acceptance conditions are satisfied:

- all 17 pytest tests pass;
- both KFAC and volatility-breakout full regression tests pass;
- the shared-metric extraction preserves the validated KFAC baseline;
- the volatility-breakout implementation reproduces the verified `k=0.2` baseline;
- Ruff reports zero errors.

The exact local Git commit SHA was not included in the user-provided command output, so this document does not claim that the tested SHA was independently captured.

### 14.5 Gate F conclusion

**Gate F is complete for the BTC volatility-breakout compatibility slice and the associated KFAC shared-metric regression.**

Current validation state:

- KFAC financial compatibility: validated;
- BTC volatility-breakout `k=0.2` compatibility: validated;
- shared CAGR/MDD extraction: validated against both migrated strategies;
- lint quality gate: passed.

No intentional financial deviation was introduced. Deferred execution-realism, venue-rule, and project-wide precision policies remain outside this compatibility validation.

## 15. Inverse ETF Gate C baseline capture

### 15.1 Reference identity

Legacy reference:
- revision: `7574aea6b09207b9704261338c3da10071d9cc95`;
- source notebook: `실험용/인버스 백테스트.ipynb`;
- notebook blob: `ede8eb5254d1026054d64c94becb3d3cd715b1b1`;
- selected cell: index 1, stored execution count `13`;
- notebook-recorded Python version: `3.7.11`.

Exact historical pandas/numpy versions are not recorded and remain unknown.

### 15.2 Input identities and provenance

Archived source identities:
- `인버스 가격.csv`: blob `2df2fa794bb0ee34eb86d13ed203759c4561f1dc`, 2,317 data rows;
- `KOSPI Small Sized 내역.csv`: blob `6da3c27db2a871725691c1ae7eafa5f485379787`, 2,691 rows;
- `KOSDAQ Small 내역.csv`: blob `7c78ac287b8cc8dec6719483d5397dd47a3cab53`, 2,107 rows;
- content-matching KOSPI file `코인전략/코스피지수 내역.csv`: blob `26a0e70d9711d93e17ccfc0d3229cf34a9b5fa21`, 3,894 rows.

The exact root-level KOSPI path referenced by source is unavailable in the archive. The archived candidate's content is accepted for this baseline because it reproduces every stored daily state and the final result, but the original path/file identity is not claimed.

The first 400 rows of all four series have zero date mismatches and cover 2022-09-30 back through 2021-02-19. They therefore cover all 301 trading rows and the longest selected-cell lookback.

### 15.3 Frozen deterministic fixtures

Created under `tests/fixtures/inverse_etf/`:

- `input.csv`: 400 aligned, reverse-chronological normalized rows containing only fields required by the selected cell;
- `expected_states.csv`: 301 chronological legacy states containing action, inverse open/close, cash, shares, equity, and source-derived `HOLDINGLENGTH`;
- `metadata.json`: legacy revision, blob identities, provenance limitation, date alignment, configuration, and expected summary values.

No production implementation or regression test is added in Gate C. These fixtures freeze the reference that a later Gate E implementation can test.

### 15.4 Reproduction comparison

The selected cell semantics were independently reproduced against the archived inputs.

Results:
- compared daily states: **301**;
- date mismatches: **0**;
- action mismatches: **0**;
- inverse open/close mismatches: **0**;
- cash mismatches: **0**;
- stock mismatches: **0**;
- POCKET mismatches: **0**.

Action counts:
- BUY: **88**;
- SELL: **44**;
- HOLD: **169**.

Final state:

```text
CASH       = 1,650
STOCK      = 1,010
POCKET     = 5,501,100
OUTPUTRATE = 10.022%
```

This exactly matches the notebook-stored result.

### 15.5 Baseline interpretation boundary

This baseline freezes **observed behavior**, including behavior that may later be classified as defective or intentionally redesigned:
- nonstandard `PMA100` arithmetic;
- same-day KOSPI-close look-ahead in the BUY condition;
- row-index rather than date-key alignment;
- nonstandard `HOLDINGLENGTH` state;
- +/- KRW 5 or 10 inverse-open execution adjustment;
- no active stop loss in the selected cell;
- no explicit transaction fee;
- final open position marked at inverse close.

Gate C does not decide whether these semantics should be kept.

### 15.6 Gate C conclusion

**Gate C is complete for inverse ETF backtest cell 1.**

The notebook-stored 301-row state sequence and final `POCKET=5,501,100 / OUTPUTRATE=10.022%` are promoted to the frozen legacy baseline under the documented input-content provenance limitation.

The next stage is Gate D migration classification.

## 16. Inverse ETF Gate E implementation checks

Gate E implementation now exists in:

- `src/stockexercise/inverse_etf.py`: inverse-ETF-specific compatibility core;
- `src/stockexercise/inverse_etf_csv.py`: normalized CSV adapter with chronology validation;
- `tests/test_inverse_etf.py`: execution-price, PMA100, look-ahead-signal, legacy-counter, and input-window unit checks;
- `tests/test_inverse_etf_csv.py`: CSV schema and chronology checks;
- `tests/test_inverse_etf_regression.py`: full 301-row regression against the frozen Gate C state fixture.

### 16.1 Checks executed during implementation

The new core and adapter were executed in an isolated local workspace:

```text
8 passed in 0.07s
```

The eight executed tests cover:

- BUY/SELL +/- KRW 5/10 boundary behavior around inverse open 5,000;
- exact anomalous PMA100 arithmetic;
- the fact that the BUY condition depends on current-day KOSPI close;
- nonstandard legacy counter transitions;
- the 400-row minimum compatibility window;
- strictly increasing/unique core dates;
- reverse-chronology normalization by the CSV adapter;
- required-column and non-monotonic-date rejection.

Python bytecode compilation also passed:

```text
python -m compileall -q src tests
PASS
```

A line-length scan found no lines above the repository Ruff limit of 100 characters in the new files.

Ruff itself was not executable in the current sandbox because the `ruff` module is not installed there.

### 16.2 Frozen-state reproduction check

Before repository write, the implementation formula was independently evaluated against the committed Gate C fixtures. The result matched all **301/301** expected states with zero mismatches across:

- Date;
- Action;
- InverseOpen;
- InverseClose;
- Cash;
- Stock;
- Pocket;
- HoldingLength / legacy counter.

The reproduced action counts were:

- BUY 88;
- SELL 44;
- HOLD 169.

The reproduced final state was:

```text
CASH       = 1,650
STOCK      = 1,010
POCKET     = 5,501,100
OUTPUTRATE = 10.022%
```

This is supporting implementation evidence, but it is not a substitute for running the committed Python full-regression test.

### 16.3 Gate E conclusion and Gate F boundary

**Gate E is implemented for the inverse ETF compatibility slice.**

No shared execution/accounting engine or generic multi-series alignment abstraction was introduced.

Historical pre-Gate-F note: at the end of Gate E, the complete current repository suite had not yet been executed. The required commands were:

```text
python -m pytest -q
python -m ruff check .
```

That acceptance condition was subsequently satisfied in sections 16.4-16.5.

### 16.4 Final Gate F validation

After pulling the Gate E changes, the user ran the complete current-main checks and reported:

```text
.......................... [100%]
26 passed in 0.24s
```

and:

```text
All checks passed!
```

Therefore the Gate F acceptance conditions are satisfied:

- all 26 pytest tests pass together;
- the new inverse-ETF 301-row full regression passes;
- the previously validated KFAC full regression still passes;
- the previously validated BTC volatility-breakout full regression still passes;
- no regression was introduced into the earlier migration slices;
- Ruff reports zero errors.

The exact local tested Git commit SHA was not included in the reported command output, so this document does not claim that the tested SHA was independently captured.

### 16.5 Gate F conclusion

**Gate F is complete for the inverse ETF compatibility slice.**

Current validated compatibility evidence includes:

- 301/301 frozen inverse daily states reproduced;
- BUY 88 / SELL 44 / HOLD 169;
- final cash `1,650`;
- final stock `1,010`;
- final POCKET `5,501,100`;
- final OUTPUTRATE `10.022%`;
- KFAC and BTC volatility-breakout regressions remain green;
- Ruff quality gate passed.

No intentional financial deviation was introduced. Deferred corrected-PMA100, causal-timing, true-holding-duration, and canonical execution-cost policies remain outside this compatibility validation.

## 17. Bidirectional breakout Gate C source-derived baseline

### 17.1 Reference identity

This baseline is **source-derived**, not notebook-output-derived.

- legacy revision: `7574aea6b09207b9704261338c3da10071d9cc95`;
- notebook: `실험용/양방향백테스트_코드만.ipynb`;
- notebook blob: `31774e802c08c2796470c210c789a31382d8a723`;
- selected cell: index 0;
- stored notebook outputs: none;
- exact source input: `실험용/코스피지수 내역20040102-20230125실험용.csv`;
- source input blob: `35cb1c161aa63908c57bd2bf26bb1012c649f686`.

### 17.2 Frozen fixtures

Created under `tests/fixtures/bidirectional_breakout/`:

- `input.csv`: 4,717 normalized rows with only the selected leverage/inverse OHLC fields and date;
- `expected_states.csv`: 4,717 literal source-semantic states including pre-state, liquidation budget, targets, breakout flags, selected entry price, cash, both position quantities, and equity;
- `metadata.json`: provenance, source environment, configuration, expected summaries, known ambiguities, and the source-derived-baseline label.

### 17.3 Expected baseline summary

Frozen branch counts:

- LONG: **1,782**;
- INVERSE: **2,903**;
- FLAT: **30**;
- SKIP: **2**;
- simultaneous leverage+inverse breakout conditions: **48**.

Frozen final state on 2023-01-25:

```text
Action        = INVERSE
Cash          = 604,051,285
Long shares   = 0
Inverse shares= 1,727,975,937,060,071,113,995,967,840,000,000
Equity        = 1,909,413,410,451,378,580,965,544,463,804,051,285
Legacy MDD    = -38.78%
Legacy CAGR   ≈ 2,315,563,506,357,038  (ratio, using source exponent 1/2.01)
```

The huge values are frozen source behavior from the synthetic product series and repeated all-in compounding. They are not presented as economically realistic.

### 17.4 Decimal context dependency

The notebook does not override the Python `decimal` context, so default precision **28** is part of the selected-cell runtime semantics.

This matters materially once account values exceed 28 significant digits. The first quantity divergence between exact integer floor and `int(Decimal(budget)/Decimal(price))` occurs on **2018-05-30**:

```text
budget             = 263877042301381050781692592621
entry price        = 1825
exact integer floor= 144590160165140301798187721
Decimal(prec=28)   = 144590160165140301798187722
```

The rounded-up quantity can produce negative residual cash. The frozen run contains **431** negative residual-cash events. Therefore a future compatibility implementation must reproduce Decimal context behavior rather than silently replacing it with exact integer division.

### 17.5 Interpretation boundary

The baseline intentionally freezes observed source behavior without endorsing it:

- inverse high is below inverse low on every populated row;
- inverse previous-day range is therefore always negative;
- liquidation uses exact current-day low before possible same-day re-entry;
- 48 simultaneous triggers always prefer LONG;
- `Decimal(float)` / precision-28 arithmetic is preserved;
- source CAGR hard-codes `2.01` years despite the 2004-2023 active input;
- no final forced liquidation.

### 17.6 Gate C conclusion

**Gate C is complete for bidirectional leverage/inverse breakout cell 0.**

This is a deterministic source-derived characterization baseline. It does **not** claim to reproduce a historical stored notebook output because none exists. The next stage is Gate D migration classification.

## 18. Bidirectional breakout Gate E implementation checks

Implemented:
- `src/stockexercise/bidirectional_breakout.py`;
- `src/stockexercise/bidirectional_breakout_csv.py`;
- `tests/test_bidirectional_breakout.py`;
- `tests/test_bidirectional_breakout_csv.py`;
- `tests/test_bidirectional_breakout_regression.py`.

Focused tests cover negative inverse-range arithmetic, simultaneous-trigger LONG
priority, Decimal precision-28 divergence, negative cash, entry-price semantics,
current-day-low liquidation, active-row validation, and CSV schema/date handling.

The full regression compares all 4,717 committed states against
`expected_states.csv`.

Post-commit static inspection found maximum new-file line length 92, with no
line above the repository limit of 100.

Gate F is still pending. Run on current main:

```text
python -m pytest -q
python -m ruff check .
```

Acceptance requires the prior 26 tests plus 11 new bidirectional tests to pass
together, including exact reproduction of 4,717 states, 48 LONG-priority ties,
431 negative-cash events, final state, MDD `-38.78%`, and legacy CAGR.

### 18.4 First Gate F run — focused-test fixture correction

The user's first full pytest run after Gate E reported:

```text
1 failed, 36 passed in 0.53s
```

The only failure was `test_precision_rounding_can_produce_negative_cash`.

Diagnosis:
- production/full-regression behavior was not contradicted;
- the full 4,717-row regression and its `negative_cash_events == 431` assertion passed;
- the unit test incorrectly assumed the **first Decimal quantity divergence**
  (2018-05-30) also had negative residual cash;
- that row's residual cash is actually `+21`.

The frozen fixture shows the first actual negative-cash event on **2018-06-29**:

```text
budget      = 425291690683977096552347861009
entry price = 2006
shares      = 212009815894305631382027847
cash        = -91
```

The focused test was corrected to use this real first negative-cash event.
Production code and the Gate C baseline were not changed.

Gate F remains pending until pytest is rerun after pulling this test correction,
followed by Ruff.

### 18.5 Final Gate F validation

After pulling the Ruff-remediation commits, the user reran the complete
current-main quality gates:

```text
..................................... [100%]
37 passed in 0.43s
```

```text
All checks passed!
```

Therefore the fourth-slice Gate F acceptance conditions are satisfied:

- all 37 pytest tests pass together;
- the full 4,717-row bidirectional source-derived regression passes;
- the previously validated KFAC, BTC volatility-breakout, inverse-ETF, and
  shared-metric regressions remain green;
- the Decimal precision-28 compatibility path, 431 negative-cash events,
  simultaneous-trigger priority, final state, legacy MDD, and legacy CAGR
  assertions all pass inside the suite;
- Ruff reports zero findings.

The exact local tested Git SHA was not included in the command output, so this
document does not claim that the local tested revision was independently
captured.

### 18.6 Gate F conclusion

**Gate F is complete for bidirectional leverage/inverse breakout cell 0.**

No production logic or Gate C fixture changed during Gate F remediation; only
the incorrect focused-test example and Ruff import formatting were corrected.

The next stage is Gate G documentation and handoff.

### 18.7 Gate G handoff status

**The fourth bidirectional compatibility slice is complete through Gate G.**

Gate G changes no validated financial behavior. Canonical project status,
architecture, data flow, assumptions, migration inventory, and handoff records
are reconciled to the final Gate F result:

```text
37 passed in 0.43s
All checks passed!
```

The next selected target is code cell 0 of
`실험용/달러+퀀트 백테스트_코드만.ipynb`, a deterministic fixed-50:50
quant/USD monthly-rebalancing path. No validation or compatibility claim is made
for that fifth target yet.


## 19. USD/quant 50:50 Gate C source-derived baseline

### 19.1 Reference identity

This baseline is **source-derived**, not notebook-output-derived.

- legacy revision: `7574aea6b09207b9704261338c3da10071d9cc95`;
- notebook: `실험용/달러+퀀트 백테스트_코드만.ipynb`;
- notebook blob: `f827e2fdca8529faef499d22dad306a84e586b92`;
- selected cell: index 0;
- recorded notebook Python version: `3.7.11`;
- stored notebook outputs: none;
- FX source: `실험용/원달러환율.csv`, blob
  `6c036dc264b5cb1f65f0885c9fffc861a2afed73`;
- quant-account source: `실험용/2500거래내역.csv`, blob
  `8688993278a5ad071c5ee1ab203653202b7ee11a`.

The historical pandas version is not recorded, so this baseline does not claim
historical environment reconstruction.

### 19.2 Frozen fixtures

Created under `tests/fixtures/usd_quant_50_50/`:

| Fixture | Rows | Git blob SHA | SHA-256 |
|---|---:|---|---|
| `fx_input.csv` | 4,117 | `69a6850eb89723eceac20e3656b1a2a26a4be87d` | `eb369d27d8024be771ebf1a4835bbb96bfddaa5ea4bb956fe5a6ab0e76c694e4` |
| `quant_input.csv` | 3,897 | `89784b81f71556fa75976b5b75c0326b300d5903` | `9ea858ddd9cbc22cc9655244522b2b6dd398a26935d8b8c70d6a86b81b406da5` |
| `expected_states.csv` | 3,897 | `6c117d911df6920e4aeb8d28df7a9fb784dde18d` | `c27f0d761aeb0be39a4c7988063881ea74d49c6c5fa379969381ea023ccee0c3` |
| `metadata.json` | — | `e9456cba430b8aca71a6b5277805a1af8789732a` | provenance/config/expected summary |

The normalized FX fixture keeps only `Date`, `Open`, and `Close`, the fields
consumed by selected cell 0. The normalized quant fixture keeps only `Date` and
`TotalAsset`. The archived `남은 현금` field is not included because Gate B
proved that the cell only assigns it to `TDC` and never consumes it.

The FX fixture intentionally retains all 4,117 source rows, including 220 dates
that are not quant-account dates. The state path remains driven by the 3,897
quant-account dates, preserving the source alignment behavior without
interpolation or forward-fill.

### 19.3 Frozen state contract

`expected_states.csv` freezes one row per quant-account date with:

- `Date`;
- `Event`;
- `USDTradeQty`;
- quant sleeve `SMA`;
- FX sleeve `DMA`;
- residual KRW `ResidualKRW`;
- integer USD holdings `USDHoldings`;
- total `Asset`;
- `RunningPeak`;
- `WorstMDDPercent`.

Frozen event counts:

- `INIT`: **1**;
- `FX_INIT_BUY`: **1**;
- `REBAL_BUY_USD`: **123**;
- `REBAL_SELL_USD`: **66**;
- `HOLD`: **3,706**;
- total month-transition rebalances: **189**.

### 19.4 Frozen expected summary

Final state on 2022-10-07:

```text
SMA             = 436,851,266 KRW
DMA             = 428,638,384 KRW
Residual KRW    = -224,341.87842994693
USD holdings    = 302,974
Asset           = 865,489,650 KRW
Running peak    = 879,502,375 KRW
Running peak day= 2022-08-26
Legacy MDD      = -6.35%
Legacy CAGR     ≈ 0.19831727297872437
```

The first negative residual-KRW state occurs on 2008-12-01 at approximately
`-1,842.1806999965484` KRW. The frozen path contains **2,188** rows with
negative residual KRW.

The `-6.35%` worst running-peak drawdown is first reached on 2008-10-14.

### 19.5 Reproducibility and comparison boundary

The fixture files were regenerated from the exact archived blobs and literal
selected-cell state transition, then re-read from committed `main`. Re-read
row counts and SHA-256 values matched the generation values exactly.

As an additional frozen-state check, the committed normalized FX/quant fixtures
were read back independently and the selected-cell transition was replayed
across all 3,897 quant rows. All 3,897 committed `expected_states.csv` rows
matched with **0 mismatches**, including event counts, 2,188 negative
residual-KRW rows, final state, running peak, and MDD.

Integer/event fields can be compared exactly. `ResidualKRW`, and the
2007-01-03 pre-truncation `DMA`/total asset values, contain source binary64
floating-point values. A future executable regression should therefore use
exact comparison for event/integer fields and an explicitly justified tight
tolerance for floating fields rather than silently converting the source path to
decimal or exact-rational accounting.

No random seed is required because the selected cell is deterministic.

### 19.6 Interpretation boundary

This baseline freezes characterization evidence; it does not approve migration
semantics.

In particular:

- negative residual KRW is frozen as observed behavior, not approved as correct;
- source integer truncation is frozen, not yet classified for compatibility;
- exact month-transition/rebalance timing remains a Gate D decision;
- source CAGR reporting with hard-coded `15.76` remains a Gate D decision;
- no generic portfolio, execution, FX-accounting, or rebalancing abstraction is
  justified by this single portfolio case.

### 19.7 Gate C conclusion

**Gate C is complete for fixed 50:50 quant/USD monthly-rebalancing cell 0.**

The deterministic source-derived characterization baseline is now frozen with
stable source identities, normalized inputs, fixture Git blob identities,
SHA-256 checksums, a full 3,897-row expected state path, and expected summary
metrics.

No historical notebook-output reproduction is claimed because selected cell 0
has no stored output. Gate D has subsequently completed the migration
classification; the approved decisions are owned by
`docs/migration/migration-map.md` and the next active stage is Gate E.


## 20. USD/quant 50:50 Gate E implementation checks

Implemented:

- `src/stockexercise/usd_quant_50_50.py`;
- `src/stockexercise/usd_quant_50_50_csv.py`;
- `tests/test_usd_quant_50_50.py`;
- `tests/test_usd_quant_50_50_csv.py`;
- `tests/test_usd_quant_50_50_regression.py`.

The implementation follows the Gate D compatibility boundary: parsed calendar
month changes replace brittle string parsing, while financial state arithmetic,
quant-driven alignment, FX buy/sell formulas, binary64 residual KRW, negative
residual rows, integer truncation, and explicit legacy CAGR are preserved.

### 20.1 Validation executed in the available sandbox

Focused implementation tests:

```text
12 passed in 0.04s
```

Additional checks:

- new production/test files compile with `py_compile`;
- line-length scan found no new lines above the repository Ruff limit of 100;
- all five committed implementation/test blob SHAs match the locally validated
  source;
- the committed normalized Gate C inputs were independently replayed with the
  date-aware implementation semantics and matched **3,897 / 3,897** frozen
  expected states with **0 mismatches**;
- replay counts remained USD-buy 123 / USD-sell 66 / negative residual rows
  2,188, with final asset `865,489,650`, running peak `879,502,375`, and MDD
  `-6.35%`.

### 20.2 Complete-suite boundary

The complete current repository pytest suite and Ruff were **not executed in
this sandbox**.

Reason:

- the sandbox does not contain a complete checkout of the private repository;
- the installed environment has pytest but not Ruff;
- network access is disabled, and an attempted `pip install ruff` failed due to
  name-resolution/network failure.

Therefore this section establishes **Gate E implemented**, not Gate F validated.
The required Gate F commands on a complete current-main checkout remain:

```text
python -m pytest -q
python -m ruff check .
```

Gate F must remain pending until both commands pass together on the repository
including the new 3,897-row regression.


## 21. USD/quant 50:50 Gate F complete-repository validation

User-reported local validation was executed on complete current `main` after the
Gate E implementation and produced:

```text
..................................................                                                               [100%]
50 passed in 1.07s
All checks passed!
```

Interpretation:

- complete pytest suite: **PASS**;
- total tests: **50**;
- Ruff: **PASS**;
- the committed fifth-slice 3,897-row regression is included in the passing
  repository suite;
- no tolerance relaxation or production-semantic change was required.

**Gate F is validated.**

Because Gate E implementation, Gate C baseline, Gate D migration decisions, and
canonical documentation are all synchronized, the fifth slice is also complete
through **Gate G**.


## 22. KODEX semiconductor ETF volatility-breakout Gate C baseline

Gate C is captured for notebook cell 2, full-period KODEX semiconductor ETF
`k=0.2`.

### 22.1 Source identities

Legacy reference revision:

```text
7574aea6b09207b9704261338c3da10071d9cc95
```

Source notebook:

```text
실험용/변동성돌파/변동성 돌파.ipynb
Git blob: d900c1016b9b62ab6590aacf6b336b20d77db36c
selected code cell: 2 ("test ver")
```

Exact source input:

```text
실험용/변동성돌파/KODEX 반도체_20230525.xlsx
Git blob: 2ecd0b60ab282bf0f26f03d39154af32a516ec3d
```

Exact historical output:

```text
실험용/변동성돌파/KODEX 반도체_Asset_20060627-20230525_k=0.2.xlsx
Git blob: e05d0fe7c39ba17cd1e27dcc176ac51db3d9b9e7
```

Cell 1 is not used as the baseline source because its stored execution ended in
`KeyboardInterrupt`. Literal cell-2 ETF semantics reproduce every archived
full-period Asset row exactly.

### 22.2 Frozen renewal fixtures

```text
tests/fixtures/etf_volatility_breakout/input.csv
tests/fixtures/etf_volatility_breakout/expected_states.csv
tests/fixtures/etf_volatility_breakout/metadata.json
```

Stable identities:

| Fixture | Rows | Git blob SHA | SHA-256 |
|---|---:|---|---|
| `input.csv` | 4,181 | `d4a6a56c19a94a22a38f7832feccb3b0c3864ef2` | `414f70752fa8e3d52ff440998ee12ccb0f61c7552961cfdd92fcdcbdf92da16c` |
| `expected_states.csv` | 4,181 | `9fd5d36b56eb4771174a990077bd5e8149bb44f6` | `1d6e500c7e792fafe5c44c8d7e9ef2cbd776cd00daaeb915caf7abf88ccef664` |

`metadata.json` records the source identities, config, numerical semantics,
historical-output relation, event counts, and final state.

### 22.3 Frozen input contract

`input.csv` contains:

```text
Date,Open,High,Low,Close
```

Verified source integrity:

- data rows: 4,181;
- range: 2006-06-27 through 2023-05-25;
- dates strictly increasing;
- duplicate dates: 0;
- missing Date/Open/High/Low/Close/Volume in the source workbook: 0;
- zero Open/High/Low/Close rows: 0.

Volume exists in the source workbook but is not consumed by this strategy path,
so it is not copied into the normalized fixture.

### 22.4 Frozen state contract

`expected_states.csv` freezes each row's:

```text
Date
Event
Goal
EntryPriceBasis
ExitPriceBasis
TradeQty
Cash
Holdings
Asset
RunningPeak
WorstMDDPercent
```

Event counts:

```text
INIT          2
HOLD_CASH   641
ENTRY       980
EXIT_ONLY   979
EXIT_REENTRY 1579
```

Additional path totals:

- all entries: 2,559;
- actual held-position exits: 2,558;
- same-row exit/re-entry: 1,579;
- held-position `open == high` two-tick penalty exits: 493.

### 22.5 Frozen parameters and numerical semantics

```text
initial cash                  250,000 KRW
ETF mode                      true
k                             0.2
fee rate                      0.000042087
sell tax rate                 0
price step                    5 KRW
entry offset                  3 ticks
open==high exit penalty       2 ticks
period year basis             365 days
randomness                    none
```

The inspected source uses `Decimal` in fee-adjusted entry/sizing expressions,
while the liquidation fee expression passes through Python binary64 float before
integer truncation. Python `int` truncation semantics are part of the
characterized path.

Historical Python/package versions are not recorded by the legacy artifact.

### 22.6 Frozen final result

```text
final cash         25,599 KRW
final holdings     61,095 shares
final close        29,600 KRW
final Asset        1,808,437,599 KRW
running peak       1,808,437,599 KRW
legacy period      16.92054794520548 years
legacy CAGR        0.6907810985258158
legacy MDD         -19.53%
```

The archived output workbook's 4,181 Asset values match literal cell-2 replay
with **0 mismatches**. Its broadcast CAGR and MDD values also match the replayed
final metrics.

### 22.7 Post-commit fixture verification

The fixtures were reread from current `main` after creation.

Verified:

- `input.csv` SHA-256 matches metadata;
- `expected_states.csv` SHA-256 matches metadata;
- both files contain exactly 4,181 data rows;
- event counts match metadata;
- final date/cash/holdings/Asset/running-peak/MDD match metadata.

### 22.8 Gate C conclusion

**Gate C is captured and verified.**

This is a baseline/evidence claim, not a renewal implementation compatibility
claim. Gate D migration classification remains pending.


## 23. ETF volatility-breakout Gate E implementation checks

Implemented:

- `src/stockexercise/etf_volatility_breakout.py`;
- `src/stockexercise/etf_volatility_breakout_csv.py`;
- `tests/test_etf_volatility_breakout.py`;
- `tests/test_etf_volatility_breakout_csv.py`;
- `tests/test_etf_volatility_breakout_regression.py`.

Implementation commit:

```text
1ee6e1e39dd8abfdc23372556f7bdab8b47482cc
feat: implement ETF volatility breakout compatibility
```

### 23.1 Focused validation executed in the available sandbox

```text
10 passed in 0.10s
```

Additional checks:

- new production modules and regression test pass `py_compile`;
- no new Python line exceeds the repository Ruff line-length limit of 100;
- all five committed implementation/test Git blob SHAs match the locally
  validated source exactly.

Focused coverage includes:

- ETF 5-KRW grid boundaries;
- first frozen KODEX entry state;
- non-zero fee-adjusted Decimal entry-price behavior;
- strict trigger equality;
- whole-share sizing;
- ordinary exit/re-entry;
- `open == high` two-tick penalty;
- zero-open position preservation;
- final open-position behavior;
- invalid config/non-monotonic input;
- CSV required fields/parsing/date ordering/zero-open support.

### 23.2 Full regression test added

`tests/test_etf_volatility_breakout_regression.py` compares the renewed core
against every field in the 4,181-row Gate C state fixture:

```text
Date
Event
Goal
EntryPriceBasis
ExitPriceBasis
TradeQty
Cash
Holdings
Asset
RunningPeak
WorstMDDPercent
```

It also requires the frozen event counts, 493 penalty exits, final cash,
holdings, Asset, running peak, MDD, legacy CAGR, and buy-and-hold CAGR.

### 23.3 Complete-suite boundary

The complete current repository pytest suite and Ruff were **not executed in
this sandbox** because:

- the sandbox does not contain a complete checkout of the private repository;
- Ruff is not installed in the available Python environment.

Therefore this section establishes **Gate E implemented**, not Gate F validated.
The required Gate F commands on a complete current-main checkout remain:

```text
python -m pytest -q
python -m ruff check .
```


## 24. ETF volatility-breakout Gate F complete-repository validation

User-reported local validation on complete current `main` after Gate E:

```text
.............................................................                                                    [100%]
61 passed in 1.07s
All checks passed!
```

Interpretation:

- complete pytest suite: **PASS**;
- total tests: **61**;
- Ruff: **PASS**;
- the committed 4,181-row ETF full regression is included;
- no tolerance weakening was required;
- no Gate C fixture or production financial semantics changed.

**Gate F is validated.**

With implementation, regression evidence, canonical documentation, and handoff
synchronized, the sixth slice is complete through **Gate G**.

## 25. TradingView strategy-4 accounting/analytics Gate C baseline

### 25.1 Source identity and baseline boundary

Legacy reference:

- revision: `7574aea6b09207b9704261338c3da10071d9cc95`;
- workbook blob: `be5bf1eb8adee98c7631a3699bf185817196ec94`;
- CSV export blob: `e15650689d0226167b08debc5b2fd92cdc282ee4`.

The verified baseline begins at stored daily account state. It does **not** claim
to reproduce upstream signal generation, exact execution-price sourcing, or
position sizing.

### 25.2 Frozen fixtures

```text
tests/fixtures/tradingview_strategy4_accounting_analytics/state_input.csv
tests/fixtures/tradingview_strategy4_accounting_analytics/expected_analytics.csv
tests/fixtures/tradingview_strategy4_accounting_analytics/metadata.json
```

Fixture identity:

| Fixture | Rows | Git blob | SHA-256 |
|---|---:|---|---|
| `state_input.csv` | 2,237 | `c94011ea09aeea1b3c969d69f1ce3c697a43d333` | `a8ff17bda77a0a404c0095762c2be8cd7e27ecc3021d216ae2144b7e40001bd6` |
| `expected_analytics.csv` | 2,237 | `1fb7f914164d8e6b30834881a960db854b50a73c` | `ba589e950a4eb316c2ea9a6f57a11a2386403048fb0ea8f8ffb4c2071742236c` |
| `metadata.json` | n/a | `2f4af6e794ed79524c84946dfff9869d81a8ca4b` | recorded provenance/contract metadata |

The source workbook contains 2,342 consecutive calendar dates through 2023-05-31.
The baseline freezes the 2,237 active rows through 2023-02-15 and records the 105
trailing date-only rows in metadata.

### 25.3 Frozen state and event counts

```text
LONG    172
CLOSE   171
NONE  1,894
```

Final active state:

```text
Date                  2023-02-15
Event                 LONG
Cash                  294.90
BTC                   1.60
BTCPrice              24,330.81
Asset                 39,224.196
RunningPeak           48,501.04
DrawdownPercent       -19.127103254
RunningMDDPercent     -39.312488969
```

### 25.4 Formula replay validation

The frozen input state reproduces the stored analytics using:

```text
Asset                 = Cash + BTC * BTCPrice
RunningPeak           = running MAX(Asset)
DrawdownPercent       = 100 * (Asset - RunningPeak) / RunningPeak
RunningMDDPercent     = running MIN(DrawdownPercent)
```

Maximum absolute residuals across all 2,237 active rows:

| Field | Maximum residual |
|---|---:|
| Asset | `7.28e-12` |
| RunningPeak | `0` |
| DrawdownPercent | `4.98e-10` |
| RunningMDDPercent | `4.72e-10` |

The workbook and CSV export were also cross-checked over all 2,342 dates: date
mismatch 0, action-location mismatch 0, and no material numeric C-J mismatch.

### 25.5 Legacy CAGR boundary

Observed workbook CAGR:

```text
0.8417149507
```

Observed formula:

```text
(F2236 / F2)^(1 / 6.01) - 1
```

It references the 2023-02-13 Asset rather than the final active 2023-02-15 Asset
and hard-codes the annualization period. Gate C freezes this value/formula as
legacy reporting evidence only; it does not approve it as the renewal CAGR
convention.

### 25.6 Gate C conclusion

**Gate C baseline capture is complete and verified.**

No renewal implementation compatibility claim is made. Gate D must decide which
analytics semantics to preserve, fix, redesign, or defer, and must keep the
unrecovered upstream signal/execution boundary explicit.

## 26. TradingView strategy-4 Gate E implementation checks

Implemented:

- `src/stockexercise/tradingview_strategy4_analytics.py`;
- `src/stockexercise/tradingview_strategy4_analytics_csv.py`;
- `tests/test_tradingview_strategy4_analytics.py`;
- `tests/test_tradingview_strategy4_analytics_csv.py`;
- `tests/test_tradingview_strategy4_analytics_regression.py`.

### 26.1 Focused validation

Executed against the new core and CSV adapter:

```text
8 passed in 0.06s
```

Additional local checks:

- production modules and all three new test modules passed `py_compile`;
- new Python files have zero lines longer than the repository 100-character limit;
- Ruff could not be executed in the available sandbox because the module is not installed.

### 26.2 Full 2,237-row regression acceptance replay

The committed Gate C fixtures were independently replayed against the
Gate-D-approved formulas.

Result:

```text
rows                  2,237
mismatch rows             0
LONG                    172
CLOSE                   171
NONE                  1,894
```

Maximum absolute residuals:

| Field | Residual |
|---|---:|
| Asset | `7.28e-12` |
| RunningPeak | `7.28e-12` |
| DrawdownPercent | `4.97e-10` |
| RunningMDDPercent | `4.72e-10` |

All row-level values satisfy the predeclared
`pytest.approx(rel=0, abs=1e-9)` contract.

Corrected canonical CAGR:

```text
0.8203877816202603
```

Residual against the Gate D target: `0`, satisfying the `abs=1e-12` contract.

Final frozen state:

```text
Date                  2023-02-15
Event                 LONG
Asset                 39,224.196
RunningPeak           48,501.04
RunningMDDPercent     -39.3124889693087
```

The regression test committed in
`tests/test_tradingview_strategy4_analytics_regression.py` encodes the same
2,237-row acceptance contract.

### 26.3 Complete-suite boundary

Complete repository pytest and Ruff were **not** executed in this environment.

Therefore:

- Gate E implementation is complete;
- focused validation and independent full-fixture replay pass;
- Gate F complete-repository validation remains pending.

Required Gate F commands on a complete current checkout:

```text
python -m pytest -q
python -m ruff check .
```

## 27. TradingView strategy-4 Gate F complete-repository validation

User-local validation on the complete Gate E checkout:

```text
......................................................................                                           [100%]
70 passed in 1.04s
All checks passed!
```

Interpretation:

- complete pytest suite: **PASS**;
- total tests: **70**;
- Ruff: **PASS**;
- the committed 2,237-row TradingView strategy-4 regression test is included;
- no tolerance weakening was required;
- no Gate C fixture modification was required;
- no production financial-semantic change was required after Gate E.

The complete-suite result confirms the Gate D/Gate E boundary:

- row Asset / RunningPeak / DrawdownPercent / RunningMDDPercent remain compatible
  with the frozen Gate C baseline under the predeclared `abs=1e-9` tolerance;
- canonical renewal CAGR remains the intentional corrected
  `0.8203877816202603`;
- the stale legacy CAGR `0.8417149507` remains evidence only;
- upstream TradingView signal/execution/fee/sizing compatibility remains
  explicitly unclaimed and deferred.

**Gate F is validated.**

With implementation, regression evidence, canonical documentation, and handoff
synchronized, the seventh migration slice is complete through **Gate G**.


## 28. Upbit fixed-return risk-management Gate C baseline

### 28.1 Source identity and scope

Legacy reference:

- revision: `7574aea6b09207b9704261338c3da10071d9cc95`;
- notebook: `코인전략/트레이딩뷰 업비트 비트코인 전략.ipynb`;
- notebook blob: `f4512a46d810cf476b3e4f6f84a95cbecbb17926`;
- selected cells: 6, 7, 9, 13, 14, 15.

The baseline covers only the fixed-return `Kriskmanagement` transformation.
It excludes the notebook's alternate 64-return experiment, stale-variable
`MDD(B)` output, random simulations, plots, and any unsupported claim about the
historical provenance of the 65 embedded returns.

Cell 7 is part of the exact dependency chain because cell 15 calls its `var`
helper. This corrects the abbreviated Gate B chain that omitted that helper.

### 28.2 Frozen fixtures

```text
tests/fixtures/upbit_risk_management/input_returns.csv
tests/fixtures/upbit_risk_management/expected_states.csv
tests/fixtures/upbit_risk_management/metadata.json
```

| Fixture | Rows | Git blob | SHA-256 |
|---|---:|---|---|
| `input_returns.csv` | 65 | `4cf3adc683c71b4e2791aefb824e76251f291ec9` | `ac74414ec1089a0c9439f54aba2c97cbf5d86068e74fc100d0f5c6bcba1b54c9` |
| `expected_states.csv` | 66 | `61ce6378bb88a6f3337aab9284123cad668aa95b` | `54b3f9716415dd7c694a80b6a64605993fd4870306a1019cce1ea93e5d53e6f6` |
| `metadata.json` | n/a | `f24b4ce750178122d53fff9c1d923e50b0bcc1f4` | provenance and comparison contract |

The input has no date or symbol field. Sequence order is the only explicit
ordering. Historical Python/NumPy versions and the provenance of the embedded
return sequence are unknown.

### 28.3 Frozen state transition

Initial state:

```text
Cash         0.5
Invested     0.5
TotalAccount 1.0
```

The 65 observations exercise:

```text
GrossReturn >= 1 : 38 rows
GrossReturn <  1 : 27 rows
```

The fixture freezes all 66 states, including the initial state, and the 65
adjacent managed gross returns.

Final state:

```text
Step                 65
Cash                 5.772139005015864
Invested            22.378562058401503
TotalAccount        28.150701063417365
ManagedGrossReturn   1.5225692750450512
```

### 28.4 Stored-output comparison

Independent replay of the selected source semantics produced:

```text
stored cell-14 TotalAccount values       66
maximum absolute difference               0

stored cell-13 ManagedGrossReturn values 65
maximum absolute difference               0
```

Stored cell-15 population standard deviation:

```text
0.14927252104811034
```

A binary64 replay reproduced that stored value exactly. A separate check using
Python 3.13.5 / NumPy 2.3.5 produced:

```text
0.14927252104811037
absolute difference = 2.7755575615628914e-17
```

This last-bit difference is recorded as environment/math-library sensitivity.
It does not change the exact frozen state path or managed-return path.

### 28.5 Gate C conclusion

**Gate C baseline capture is complete and verified.**

The baseline establishes numerical/behavioral evidence for the selected
transformation only. It does not establish historical trade provenance, an
Upbit execution model, or a project-wide portfolio/risk-management abstraction.

Gate D must classify the state transition, embedded input boundary, helper
statistics, and excluded stale notebook behavior before implementation begins.

## 29. Upbit fixed-return risk-management Gate E implementation checks

Gate E implementation files:

```text
src/stockexercise/upbit_risk_management.py
src/stockexercise/upbit_risk_management_csv.py
tests/test_upbit_risk_management.py
tests/test_upbit_risk_management_csv.py
tests/test_upbit_risk_management_regression.py
```

### 29.1 Independent full-fixture replay

The committed Gate C input and expected-state fixtures were replayed against the
Gate-E-approved equations.

Result:

```text
inputs                         65
states                         66
non-negative branches          38
negative branches              27
state mismatch rows             0
managed-return mismatch rows    0
maximum Cash residual           0
maximum Invested residual       0
maximum TotalAccount residual   0
maximum managed-return residual 0
```

Final state:

```text
Step                 65
Cash                 5.772139005015864
Invested            22.378562058401503
TotalAccount        28.150701063417365
ManagedGrossReturn   1.5225692750450512
```

The replayed population standard deviation is within the predeclared
`abs=1e-15` Gate D contract for the stored
`0.14927252104811034` value. The known cross-environment last-bit variation
remains materially below that tolerance.

### 29.2 Static implementation checks

- all five new source/test files are committed;
- maximum observed line length across the new Python files is 88 characters,
  below the repository 100-character Ruff limit;
- the regression test encodes the fixed 65-input / 66-state / 65-managed-return
  contract, exact 38/27 branch counts, frozen final state, and the predeclared
  population-standard-deviation tolerance;
- no Gate C fixture was changed;
- no new runtime dependency was added.

### 29.3 Complete-suite boundary

Complete repository pytest and Ruff were **not run through the current connector
environment**. Therefore:

- Gate E implementation is present;
- independent fixture replay passes with mismatch 0;
- committed focused/CSV/regression tests are present;
- Gate F complete-repository validation remains pending.

Required Gate F commands on a complete checkout:

```text
python -m pytest -q
python -m ruff check .
```

## 30. Upbit fixed-return risk-management Gate F complete-repository validation

User-local validation on the complete Gate E checkout:

```text
............................................................................... [100%]
79 passed in 1.14s
All checks passed!
```

Interpretation:

- complete pytest suite: **PASS**;
- total tests: **79**;
- Ruff: **PASS**;
- the committed Upbit risk-management focused, CSV-adapter, and full fixture
  regression tests are included;
- no Gate C fixture modification was required;
- no regression-tolerance weakening was required;
- no production state-transition semantic change was required after Gate E.

The complete-suite result confirms the Gate D/Gate E compatibility boundary:

- the fixed 65-input / 66-state / 65-managed-return path remains compatible with
  the frozen Gate C evidence;
- branch counts remain 38 non-negative / 27 negative;
- final state remains
  `Cash=5.772139005015864`,
  `Invested=22.378562058401503`,
  `TotalAccount=28.150701063417365`;
- historical trade provenance, stale cell-24 MDD, and generic
  risk-management/portfolio abstractions remain explicitly outside the claim.

**Gate F is validated.**

With implementation, regression evidence, canonical documentation, and handoff
synchronized, the eighth migration slice is complete through **Gate G**.



## 31. Domestic-equity fundamental factors Gate C baseline

Reference evidence: legacy revision `7574aea6b09207b9704261338c3da10071d9cc95`; `실험용/Values.py` blob `d698d0352b13e13715ad230f1ea41cfcee2f283a`; selected naver KOSPI notebook-family evidence includes `stock program_ver_naver007KOSPI.ipynb` blob `3e7daaac24717725e0fa6f87ce2e6bbd9be5dc1b`; historical workbook `kospi20220823.xlsx` blob `a76d6e011aabecfa5adab229214ed2df0d7a789d`. Exact generating notebook version remains unresolved.

Committed fixtures are `tests/fixtures/domestic_fundamental_factors/input_fundamentals.csv`, `expected_factors.csv`, and `metadata.json`. The input fixture has 5 rows, git blob `007eba747feb56724e736b03ea8468439249d10d`, SHA-256 `2899935bc726c71aa1064c129baeb1d0e7cdb6c0f97b6bdc38490d1dd0703fad`. The expected fixture has 5 rows, git blob `6360e8040445de4c85b41bfd352b36b3f090224e`, SHA-256 `d443f163fcad72931b6abee0b28bdaf40fb752cfe745c7beccad874c01532a45`.

Each row freezes twelve legacy outputs. Maximum absolute replay residual is `2.2737367544323206e-13`; maximum scale-adjusted relative residual is `4.4368519110436454e-16`. Gate C freezes `rel_tol=1e-12`, `abs_tol=1e-12`.

## 32. Domestic-equity fundamental factors Gate E implementation checks

Production: `src/stockexercise/domestic_fundamental_factors.py`. Tests: `tests/test_domestic_fundamental_factors.py`, `tests/test_domestic_fundamental_factors_regression.py`. Gate C fixtures/tolerances were unchanged. Focused validation: `11 passed in 0.06s`; Python compile PASS. Ruff was unavailable in the isolated Gate E environment.

## 33. Domestic-equity fundamental factors Gate F complete-repository validation

```text
python -m pytest -q
90 passed in 0.98s
python -m ruff check .
All checks passed!
```

The full suite includes the five-row / twelve-output regression and focused boundary tests. Frozen fixtures and tolerance were unchanged. The ninth slice completed Gate G and was integrated into `main` via PR #4, merge commit `ef89365cf0d9d44d6a7f7446a69685889b54b268`.

## 34. Small-cap market-timing Gate C baseline

Primary source evidence: `실험용/마켓타이머ver2.ipynb` blob `44880f0b168f117833f91811144231cdba8230ba`; `실험용/마켓타이머.ipynb` blob `1c866c4470c2bf20b9363252f2677fa350dd57a3`; KOSPI Small CSV blob `6da3c27db2a871725691c1ae7eafa5f485379787`; KOSDAQ Small CSV blob `7c78ac287b8cc8dec6719483d5397dd47a3cab53`.

Committed fixtures are `tests/fixtures/small_cap_market_timing/aligned_closes.csv`, `expected_signals.csv`, and `metadata.json`. `aligned_closes.csv`: 2,107 rows, git blob `bba6bdeed5b4f8665736c9d245b329b3e414ccdb`, SHA-256 `dc86dbf81f2bd2bc87aa4728979e8a5cab772a8981749a1fe033c772dca144b0`. `expected_signals.csv`: 2,098 rows, git blob `fa9c37785350e0943b63fe2e23cf6048f5cd8ff0`, SHA-256 `0f67ea6c226c4982003898712e0eb3a76bb8634cdbb8ee6419d21494b0e02030`; 1,500 `BUY_CONDITION`, 598 `SELL_CONDITION`.

The normalized fixture is chronological while moving-average sums preserve legacy current-first binary64 accumulation. Exact parsed-float/date/state regression is required; no tolerance widening was approved. Original source-download provenance and live provider/browser semantics remain outside the claim.

## 35. Small-cap market-timing Gate E implementation checks

Production: `src/stockexercise/small_cap_market_timing.py`. Tests: `tests/test_small_cap_market_timing.py`, `tests/test_small_cap_market_timing_regression.py`.

```text
8 passed in 0.09s
Python compile: PASS
input rows: 2107
oracle/result rows: 2098
exact mismatches: 0
BUY_CONDITION: 1500
SELL_CONDITION: 598
```

Gate C fixtures were not modified; provider/browser acquisition, execution, downstream portfolio logic, and generic market-regime abstraction were not added.

## 36. Small-cap market-timing Gate F complete-repository validation

```text
python -m pytest -q
99 passed in 1.01s
python -m ruff check .
All checks passed!
```

The full suite includes focused boundary tests and the exact 2,098-row Gate C regression. Frozen fixtures remained unchanged and no Gate D/E semantic drift was found. The tenth slice completed Gate G and was integrated into `main` via PR #5, merge commit `66a5cad26acd00953c0c31083dd1ec5351ead847`.


## 37. Eleventh target Gate C baseline — dynamic quant/USD inverse volatility

Gate C freezes the literal source-derived path for code cell 8 of `실험용/달러+퀀트 백테스트_코드만.ipynb` at legacy revision `7574aea6b09207b9704261338c3da10071d9cc95`, notebook blob `f827e2fdca8529faef499d22dad306a84e586b92`.

The target reuses the already locked fifth-slice normalized inputs:

```text
FX input
path      tests/fixtures/usd_quant_50_50/fx_input.csv
rows      4117
git blob  69a6850eb89723eceac20e3656b1a2a26a4be87d
sha256    eb369d27d8024be771ebf1a4835bbb96bfddaa5ea4bb956fe5a6ab0e76c694e4

Quant input
path      tests/fixtures/usd_quant_50_50/quant_input.csv
rows      3897
git blob  89784b81f71556fa75976b5b75c0326b300d5903
sha256    9ea858ddd9cbc22cc9655244522b2b6dd398a26935d8b8c70d6a86b81b406da5
```

New frozen fixture:

```text
path      tests/fixtures/usd_quant_inverse_volatility/expected_states.csv
rows      3897
git blob  f053a610d6b8085897023827906dc33f4a4d966c
sha256    553dd3bdb18a7ee18d651cf76f207186748b1722ac2b7a4dd3eb00981928a42f

metadata  tests/fixtures/usd_quant_inverse_volatility/metadata.json
git blob  7c7b0889e9fac3cf8819a15bce9339e38a2af6d4
```

The expected-state fixture freezes all 3,897 quant-driven rows including dynamic allocation weights and previous-month population-volatility values at rebalance rows. Event counts are:

```text
INIT                1
FX_INIT_BUY         1
REBAL_BUY_USD     103
REBAL_SELL_USD     86
HOLD              3706
month transitions 189
```

Frozen summary:

```text
first rebalance      2007-02-01
first quant weight   0.2561385412065178
last rebalance       2022-10-04
last quant weight    0.46629285219245653
min quant weight     0.16874832179475482
max quant weight     0.7338360280702688
negative residual rows 3835
final Asset          696941464
running peak         703213196 on 2022-09-30
legacy MDD           -6.04%
legacy CAGR          0.18196112182709445
daily population std 0.004545056085639903
```

The separate cell-5 hard-coded `RiskParity` point records daily std `0.004544486213524228` and CAGR `0.18196112182709445`. The CAGR matches the literal cell-8 Gate C path exactly; daily std differs by `5.698721156745593e-7` (relative difference approximately `1.2539857948708045e-4`).

Gate C checked ordinary alternative summary conventions — sample standard deviation, dropping first/last returns, and coarse asset rounding — and none explained the hard-coded daily std. Cell 8 itself has no stored execution output, and package versions beyond recorded Python 3.7.11 are unavailable. The hard-coded point is therefore retained only as secondary/unverifiable evidence. **No regression tolerance is widened to force agreement with it.**

Fixture readback verified 3,897 rows, first/last dynamic rebalance fields, final state, metadata parsing, Git blob identities, and the expected-state SHA-256 above.

No production implementation changed in Gate C, so repository-wide pytest/Ruff was not rerun. The latest integrated executable evidence remains `99 passed in 1.01s` and Ruff `All checks passed!`; that evidence predates this fixture-only Gate C work.

**Gate C result: PASS. Next gate: Gate D migration classification.**


## 38. Eleventh target Gate E implementation checks

Gate E production/test files added:

- `src/stockexercise/usd_quant_inverse_volatility.py`;
- `tests/test_usd_quant_inverse_volatility.py`;
- `tests/test_usd_quant_inverse_volatility_regression.py`.

Pre-implementation user-local baseline:

```text
python -m pytest -q
99 passed in 1.50s

python -m ruff check .
All checks passed!
```

This baseline was supplied before the Gate E code changes.

Static connector-side checks after implementation:

- no Python line longer than 100 characters;
- no tab indentation;
- no trailing whitespace;
- no modification to `src/stockexercise/usd_quant_50_50.py`;
- Gate E diff from the completed Gate D head adds only the new production module and two new test modules before documentation updates;
- repository contains no CI workflow that can execute the tests remotely.

Regression comparison policy is predeclared:

```text
exact:
Date, Event, WindowCount, USDTradeQty,
SMA/DMA/Asset/RunningPeak numeric state,
USDHoldings, WorstMDDPercent

binary64 tolerance:
QuantWeight, FXWeight, QuantStd, FXStd, ResidualKRW
rel = 0
abs = 1e-9
```

Summary CAGR/daily-std checks use `abs=1e-15`. The row tolerance is not derived from or widened for the unrelated cell-5 hard-coded daily-std discrepancy.

**Execution status: NOT RUN after Gate E implementation.** User-local focused/full pytest and Ruff are required before Gate E can be marked validated and before Gate F begins.


### Gate E local failure 1 — legacy rebalance weight arithmetic

User-local focused/full target validation after the initial Gate E implementation produced:

```text
12 passed, 1 failed

failure:
2007-07-02 residual_krw
actual   -21637.722143382765
expected -21637.722143384628
abs diff 1.862645149230957e-9
```

The predeclared `abs=1e-9` tolerance was **not widened**.

Root cause: the legacy source uses `(1 - b)` inside the rebalance trade
condition and buy/sell cash-transfer expressions. The first Gate E
implementation substituted the mathematically equivalent stored
`quant_weight = a`. In binary64 arithmetic, `a` and `1 - b` need not be
bit-identical, creating the observed residual-KRW drift.

Fix: production rebalance arithmetic now explicitly recomputes
`legacy_quant_weight = 1 - fx_weight` and uses that value in the trade
condition and transfer formulas, matching the selected cell-8 source operation
order. Frozen fixture and tolerance remain unchanged.

Post-fix user-local rerun passed:

```text
focused target suite: 13 passed in 0.35s
complete repository:  112 passed in 1.25s
Ruff:                 All checks passed!
```

The fixture and predeclared tolerance remained unchanged.


## 39. Eleventh target Gate F complete-repository validation

User-local validation after the legacy-arithmetic correction:

```text
python -m pytest -q tests/test_usd_quant_inverse_volatility.py tests/test_usd_quant_inverse_volatility_regression.py
13 passed in 0.35s

python -m pytest -q
112 passed in 1.25s

python -m ruff check .
All checks passed!
```

The focused run includes both behavioral tests and the complete 3,897-row source-derived regression. The complete repository run includes all previous slices plus the eleventh slice.

Validation conclusions:

- Gate C fixture unchanged;
- binary64 row tolerance remains `rel=0, abs=1e-9`;
- summary CAGR/daily-std tolerance remains `abs=1e-15`;
- no tolerance relaxation was required;
- initial failure was fixed by correcting source operation order, not by changing acceptance criteria;
- `usd_quant_50_50.py` remains unchanged;
- complete repository suite and Ruff pass.

**Gate F result: PASS.**


## 40. Twelfth target Gate C baseline — momentum-score dynamic quant/USD allocation

`tests/fixtures/usd_quant_momentum_score/expected_states.csv`: 3,897 rows; blob `545515ad2ed99d1296e830bd678fe799a4655061`; SHA-256 `e4602e27ee68bb69aa29fe42b30acf75142abfd6ea5b6c06bf78c2080c34e2b8`. Metadata blob: `b1f7b68ead997769f5bd1073e51205266ac2e374`.

Readback validation confirms the recorded row count/SHA-256. Frozen events: INIT 1, FX_INIT_BUY 1, REBAL_BUY_USD 126, REBAL_SELL_USD 63, HOLD 3,706; 189 month transitions and 178 dynamic updates. First dynamic row: 2008-01-02, raw score 1, quant weight 11/12, 29,244-USD sell. Last dynamic rebalance: 2022-10-04, raw score 1, 27,881-USD sell. Final Asset 3,495,957,225; running peak 3,868,929,250 on 2022-01-05; MDD -10.62%; CAGR 0.3093112519046879; daily population std 0.00625807662553407. Cell-5 hard-coded `dynamic` CAGR/std match exactly. Raw score 0 is unexercised, so the source-defined 1/12 endpoint needs focused testing if preserved. No production code changed; repository-wide pytest/Ruff were not rerun for this fixture/documentation-only Gate C step.


## 41. Twelfth target Gate E implementation checks

Added target-specific production and tests:

- `src/stockexercise/usd_quant_momentum_score.py`;
- `tests/test_usd_quant_momentum_score.py`;
- `tests/test_usd_quant_momentum_score_regression.py`.

Predeclared regression tolerances:

```text
RawMomentumScore / QuantWeight / FXWeight: rel=0, abs=1e-15
DMA / ResidualKRW / Asset:                rel=0, abs=1e-9
legacy CAGR / daily population std:       rel=0, abs=1e-15
```

Discrete fields, event/date/counts, USD quantity/holdings, SMA, running peak, and worst MDD are exact.

Static/sanity evidence available in the current execution environment:

- Python compilation of the new module: PASS;
- Python compilation of both new test files: PASS;
- direct focused sanity execution: PASS for score-zero floor, score-one cap, current-first cumulative horizon order, frozen initialization, warm-up buy, sell/negative residual, and source initial-zero-return daily std;
- direct check confirmed that omitting the source's initial zero return would change daily std from the frozen `0.00625807662553407` to approximately `0.006258854443712557`.

Not yet executed here:

- `pytest` focused twelfth suite;
- complete repository `pytest`;
- Ruff.

No executable compatibility claim is made until those commands pass. No fifth/eleventh production code changed.


## 42. Twelfth target Gate E/F executable acceptance

2026-09-23 USER-VERIFIED validation:

```text
python -m pytest -q tests/test_usd_quant_momentum_score.py tests/test_usd_quant_momentum_score_regression.py
15 passed in 0.72s

python -m pytest -q
127 passed in 3.23s

python -m ruff check .
All checks passed!
```

The frozen Gate C oracle SHA-256 `e4602e27ee68bb69aa29fe42b30acf75142abfd6ea5b6c06bf78c2080c34e2b8` and predeclared tolerances (score/weight abs=1e-15, other binary64 row fields abs=1e-9, CAGR/daily std abs=1e-15) were unchanged. No tolerance relaxation, fixture change, or post-run correction was required.

**Gate F result: PASS.**


## 43. Shared quant/USD accounting-kernel refactor — validation pending

The refactor branch changes the following executable scope:

- add `src/stockexercise/usd_quant_accounting.py`;
- route monetary state transitions in `usd_quant_50_50`, `usd_quant_inverse_volatility`, and `usd_quant_momentum_score` through the shared kernel;
- add `tests/test_usd_quant_accounting.py`;
- add `tests/test_usd_quant_accounting_refactor_regression.py`.

The refactor-specific acceptance test runs all three strategies from the same locked FX/quant inputs and compares the following accounting fields against each strategy's frozen 3,897-row oracle with exact equality:

- Date;
- Event;
- USDTradeQty;
- SMA;
- DMA;
- ResidualKRW;
- USDHoldings;
- Asset.

Existing strategy-specific regressions remain unchanged and continue to cover policy-specific fields and summary metrics.

This execution environment cannot obtain a runnable checkout of the private repository because outbound network access is unavailable, so pytest/Ruff have not been run here.

Required user-local validation:

```text
python -m pytest -q tests/test_usd_quant_accounting.py tests/test_usd_quant_accounting_refactor_regression.py tests/test_usd_quant_50_50_regression.py tests/test_usd_quant_inverse_volatility_regression.py tests/test_usd_quant_momentum_score_regression.py
python -m pytest -q
python -m ruff check .
```

No behavior-preserving refactor acceptance claim is made until all three commands pass.


## 44. Shared accounting refactor initial user-local validation — test correction

First user-local validation on 2026-09-23 reported:

```text
refactor-specific selection:
3 failed, 10 passed in 1.38s

complete repository:
3 failed, 132 passed in 2.32s

Ruff:
UP035 — Callable should be imported from collections.abc
```

Failure analysis:

- all three failures came from the new synthetic unit tests in `tests/test_usd_quant_accounting.py`;
- the existing fifth/eleventh/twelfth frozen-oracle regressions did not fail in this run;
- the shared kernel's source-compatible formula uses `sma_end_of_month` as the quant-account denominator;
- the synthetic helper jumped directly from FX initialization to a next-month rebalance and omitted the intra-month mark/update that exists on the actual source path;
- therefore the helper left `sma_end_of_month=500`, producing the kernel's correct results 40/160/44 for that artificial state;
- the expected 200/800/220 values were based on an invalid synthetic precondition, not on the production rule.

Correction:

- update the unit-test helper to pass through one `mark_accounting_state(... quant_total_asset=100 ...)` before the first rebalance;
- this places `sma_end_of_month=100` as on the intended source-like test path;
- production kernel code and all three strategy runners are unchanged;
- frozen fixtures and tolerances are unchanged;
- fix Ruff UP035 by importing `Callable` from `collections.abc`.

This is a **test-setup / lint correction**, not a production-behavior correction.

Required rerun:

```text
python -m pytest -q tests/test_usd_quant_accounting.py tests/test_usd_quant_accounting_refactor_regression.py tests/test_usd_quant_50_50_regression.py tests/test_usd_quant_inverse_volatility_regression.py tests/test_usd_quant_momentum_score_regression.py
python -m pytest -q
python -m ruff check .
```


## 45. Shared quant/USD accounting-kernel refactor — executable acceptance

USER-VERIFIED retry on 2026-09-23:

```text
refactor-specific + three legacy regressions:
13 passed in 1.24s

complete repository:
135 passed in 1.96s

Ruff:
All checks passed!
```

Acceptance interpretation:

- direct kernel unit tests in `tests/test_usd_quant_accounting.py` pass;
- the all-three frozen-oracle regression in `tests/test_usd_quant_accounting_refactor_regression.py` passes;
- fifth / eleventh / twelfth existing regressions all pass in the same selected command;
- the complete repository suite passes 135 tests;
- Ruff passes;
- production kernel/strategy runner code was not changed after the initial failed validation;
- frozen fixtures/tolerances remain unchanged;
- the initial failure correction was limited to synthetic test preconditions and a lint-only import.

The narrow quant/USD accounting extraction therefore has **executable acceptance as a behavior-preserving refactor**.

Validated shared boundary:

- two-sleeve accounting state;
- second-row USD purchase;
- monthly buy/sell rebalance;
- source binary64 `b = 1 - a` / trade-side `1 - b`;
- fee, integer USD, `int`/`ceil`, residual KRW;
- intra-month quant rescaling and FX-close marking.

Validated non-shared boundary:

- fixed / inverse-volatility / momentum-score allocation policy;
- policy-specific state/statistics;
- public strategy result/report semantics;
- corrected cash accounting;
- canonical CAGR;
- generic project-wide execution semantics.


## 46. Shared accounting refactor — main integration closure

PR #8 was merged into `main` with merge commit `6ebaf4c983b4ca210b6b1fe88e2840cc8b0108a9`.

Latest executable acceptance remains the pre-merge USER-VERIFIED evidence:

```text
selected refactor + fifth/eleventh/twelfth regressions: 13 passed in 1.24s
complete repository: 135 passed in 1.96s
Ruff: All checks passed!
```

No executable code changed after merge; post-merge changes are documentation synchronization only.

## 47. Domestic-equity selection Gate F executable acceptance

USER-VERIFIED validation was run on 2026-10-02 from the renewal repository on branch
`renewal/domestic-factor-ranking-gate-b-v2`.

User-reported complete-repository results:

```text
python -m pytest -q
150 passed in 3.84s

python -m ruff check .
All checks passed!
```

The user also reported the post-validation Git state:

```text
On branch renewal/domestic-factor-ranking-gate-b-v2
Your branch is up to date with 'origin/renewal/domestic-factor-ranking-gate-b-v2'.

nothing to commit, working tree clean
```

At documentation-capture time, the corresponding GitHub remote branch HEAD is
`beb4b4cf5e2c3315962abc8001aea4799a00bf6d`
(`feat: implement domestic equity selection`), and the branch is 9 commits ahead
of `main@02d7a1f1700397aec881539861b89f9a1a8c7234` with 0 commits behind.

Acceptance interpretation:

- the complete repository suite passes 150 tests;
- Ruff passes with no reported violations;
- the working tree remains clean after validation;
- the local branch reports itself synchronized with its origin tracking branch;
- the 15 new domestic-equity selection tests are included in the complete suite;
- no tolerance relaxation, fixture change, or post-validation production change was required;
- exact legacy final-selection semantics remain DEFERRED;
- the redesigned selector remains intentionally non-compatible with the historical 35-name output.

**Gate F result: PASS.**

The branch is ready for Gate G documentation/handoff and pull-request review preparation.

## 48. Fourteenth target Gate C baseline — weighted-momentum/WMA quant/USD allocation

Gate C freezes the complete source-derived state path for legacy notebook cell 7 / `#동적자분2`.

Frozen fixture:

```text
tests/fixtures/usd_quant_wma/
    expected_states.csv
    metadata.json
```

### 48.1 Provenance

Primary source identity:

```text
legacy revision:
7574aea6b09207b9704261338c3da10071d9cc95

notebook:
실험용/달러+퀀트 백테스트_코드만.ipynb

notebook blob:
f827e2fdca8529faef499d22dad306a84e586b92

selected cell:
index 7 / #동적자분2
execution_count: null
stored outputs: 0
```

Raw inputs:

```text
실험용/원달러환율.csv
blob: 6c036dc264b5cb1f65f0885c9fffc861a2afed73
rows: 4,117
range: 2007-01-01 .. 2022-10-10

실험용/2500거래내역.csv
blob: 8688993278a5ad071c5ee1ab203653202b7ee11a
rows: 3,897
range: 2007-01-02 .. 2022-10-07
```

The target reuses the already locked fifth-slice normalized inputs by identity rather than duplicating them:

```text
tests/fixtures/usd_quant_50_50/fx_input.csv
blob:   69a6850eb89723eceac20e3656b1a2a26a4be87d
sha256: eb369d27d8024be771ebf1a4835bbb96bfddaa5ea4bb956fe5a6ab0e76c694e4

tests/fixtures/usd_quant_50_50/quant_input.csv
blob:   89784b81f71556fa75976b5b75c0326b300d5903
sha256: 9ea858ddd9cbc22cc9655244522b2b6dd398a26935d8b8c70d6a86b81b406da5
```

Notebook metadata records Python `3.7.11`. Pandas/NumPy package versions are not preserved and remain unknown.

### 48.2 Frozen full-state oracle

```text
expected_states.csv
rows:    3,897
blob:    a9e0eab0857f8ebbe8aee7d83fb5aba130072b91
sha256:  22c004177cf727c514d4467c56ed619ffbcc348ac7050b76ca529c799ac6f333
```

Columns:

```text
Date
Event
MonthlyReturnCount
PositiveHorizonCount
WeightedHorizonNumerator
RawWMA
QuantWeight
FXWeight
USDTradeQty
SMA
DMA
ResidualKRW
USDHoldings
Asset
RunningPeak
WorstMDDPercent
```

The additional `WeightedHorizonNumerator` field records the exact mathematical weighted numerator `sum(h * I_h)`. `RawWMA` separately freezes the literal source binary64 result from term-wise `h * I_h / 78` accumulation. This allows future regression to detect algebraically equivalent but binary64-different rewrites.

### 48.3 Frozen policy boundaries

The baseline freezes:

```text
warm-up:
< 12 monthly returns -> quant weight 0.5

dynamic policy:
I_h = 1 if trailing h-month cumulative gross return >= 1 else 0
raw WMA = literal term-wise sum of h * I_h / 78

endpoint:
raw WMA == 0 -> quant weight 1/12
otherwise    -> quant weight = raw WMA
```

There is no source `raw WMA == 1 -> 11/12` cap.

Observed historical path:

```text
month transitions:       189
dynamic WMA updates:     178
raw WMA == 0:              0
raw WMA == 1:             72
min applied quant weight: 35/78 ~= 0.44871794871794873
max applied quant weight: 1
```

The raw-WMA-zero branch is source-defined but unexercised and therefore remains an explicit later boundary-test item.

### 48.4 Frozen event/state summary

```text
INIT                1
FX_INIT_BUY         1
REBAL_BUY_USD     122
REBAL_SELL_USD     67
HOLD             3706
```

First dynamic row:

```text
date:                       2008-01-02
monthly return count:       12
positive horizon count:     12
weighted horizon numerator: 78
raw WMA:                    1
quant weight:               1
FX weight:                  0
event:                      REBAL_SELL_USD
USD trade qty:              35,030
```

Last dynamic row:

```text
date:                       2022-10-04
monthly return count:       189
positive horizon count:     11
weighted horizon numerator: 77
raw WMA:                    0.9871794871794872
quant weight:               0.9871794871794872
FX weight:                  0.012820512820512775
event:                      REBAL_BUY_USD
USD trade qty:              34,200
```

The residual-KRW path is negative on 3,651 rows. The first negative row is 2008-01-02 at `-52,518.77231249654` KRW. The minimum frozen residual is `-4,585,455.081132784` KRW on 2022-08-01.

Final source-derived state:

```text
date:                2022-10-07
SMA:                 3,810,401,618 KRW
DMA:                    48,665,616 KRW
ResidualKRW:            -4,583,039.06461142
USDHoldings:                     37,618
Asset:               3,859,067,234 KRW
RunningPeak:         4,388,694,093 KRW
RunningPeakDate:     2022-01-05
legacy MDD:                   -13.09%
legacy CAGR:             0.3175466814583976
daily population std:    0.006582853765726935
```

### 48.5 Secondary historical summary check

Notebook cell 5 contains the hard-coded point:

```text
dynamic3 - WMA
daily std = 0.006582853765726935
CAGR      = 0.3175466814583976
```

Both values match the frozen source-derived replay exactly.

This hard-coded point remains **secondary summary evidence**. The 3,897-row `expected_states.csv` is the canonical Gate C behavioral oracle.

### 48.6 Comparison contract and Gate C interpretation

Future Gate D/E regression must treat the following as exact state/integer fields:

```text
Date
Event
MonthlyReturnCount
PositiveHorizonCount
WeightedHorizonNumerator
USDTradeQty
SMA
USDHoldings
RunningPeak
WorstMDDPercent
```

Floating-point fields:

```text
RawWMA
QuantWeight
FXWeight
DMA
ResidualKRW
Asset
```

A tight tolerance must be justified against the literal source operation order. Gate C does not authorize algebraic replacement of the term-wise WMA accumulation or the source `1 - b` accounting expressions.

**Gate C is complete.**

This baseline freezes observed source behavior only. It does not yet:

- classify which source quirks must be preserved;
- prove row-by-row equivalence with renewal `usd_quant_accounting`;
- approve a WMA runtime implementation;
- approve a broader generic allocation abstraction.

Next gate: **Gate D — Migration classification and compatibility contract**.

## 49. Fourteenth target Gate D diagnostic — shared accounting-kernel equivalence

Frozen WMA target weights were supplied to the current `usd_quant_accounting` transition and compared against all frozen accounting states.

```text
rows compared:       3,897
month rebalances:      189
field mismatches:        0
```

Exact comparison fields:

```text
Event
USDTradeQty
SMA
DMA
ResidualKRW
USDHoldings
Asset
```

Final diagnostic state also matches the Gate C oracle exactly:

```text
SMA          3,810,401,618
DMA             48,665,616
ResidualKRW     -4,583,039.06461142
USDHoldings     37,618
```

This validates accounting-kernel reuse only; no renewal WMA policy runtime exists yet.

## 50. Fourteenth target Gate E implementation checks

Gate E implementation commit:

```text
27c490337cf2e5c585a1b494015ff25062d0e81f
feat: implement WMA quant USD compatibility
```

Changed executable/test files:

```text
src/stockexercise/usd_quant_wma.py
tests/test_usd_quant_wma.py
tests/test_usd_quant_wma_regression.py
tests/test_usd_quant_accounting_refactor_regression.py
```

Committed source review confirms:

- literal `raw_wma += horizon_weight * flag / 78` source-order accumulation;
- raw-WMA-zero mapping to `1/12`;
- uncapped raw-WMA-one behavior;
- reuse of `rebalance_accounting_state` / shared accounting helpers;
- no copied `USDQuantAccountingState` implementation;
- row output includes `WeightedHorizonNumerator`.

Focused boundary tests were executed in a checkout-equivalent isolated Python environment against the exact proposed WMA module logic:

```text
8 passed in 0.06s
```

The executed set covers:

- literal binary64-order WMA case;
- raw WMA zero -> 1/12;
- raw WMA one -> 1;
- warm-up half weight;
- December -> January transition;
- missing FX date rejection;
- non-finite quant input rejection;
- invalid initialization-date rejection.

Static compile checks for the production module and both new WMA test files passed. Maximum generated line lengths were 96 / 83 / 91 characters, below the repository's 100-character Ruff limit.

The committed regression suite additionally includes:

- exact 3,897-row Gate C oracle regression;
- exact RawWMA / QuantWeight / FXWeight comparisons;
- frozen summary comparison;
- WMA as the fourth consumer in the shared-accounting oracle regression.

Those repository-backed regression files are committed, but the complete focused/full repository pytest and Ruff commands have **not yet been executed on the user's repository environment**. That remains Gate F work.

**Gate E status: IMPLEMENTED. Gate F validation is next.**

## 51. Fourteenth target Gate F executable acceptance

The user executed the repository validation commands locally on branch `renewal/pr10-closure-target14-wma` after the WMA implementation commit.

USER-VERIFIED results:

```text
python -m pytest -q tests/test_usd_quant_wma.py tests/test_usd_quant_wma_regression.py
10 passed in 0.47s

python -m pytest -q tests/test_usd_quant_accounting_refactor_regression.py
4 passed in 0.58s

python -m pytest -q
161 passed in 2.75s

python -m ruff check .
All checks passed!
```

Acceptance interpretation:

- the target-local WMA boundary/unit tests pass;
- the exact 3,897-row Gate C oracle regression passes;
- WMA participates successfully as the fourth policy consumer of the shared quant/USD accounting kernel;
- the complete repository test suite passes;
- repository-wide Ruff passes.

No failing test, regression mismatch, or lint violation was reported.

The final `git status` output was not provided in the user report, so local working-tree cleanliness is not independently recorded here. This does not affect the executable Gate F result for the committed branch contents.

**Gate F: PASS.**

The fourteenth target is ready for Gate G documentation/handoff and pull-request integration review.



## 52. Fifteenth target Gate C baseline — SmallMT dollar market timing

Gate C freezes the source-derived full-state oracle for the selected `SmallMT.csv` dollar-market-timing path.

Frozen fixture:

```text
tests/fixtures/usd_quant_smallmt/expected_states.csv
rows: 3,897
Git blob: 784a49c56e9f5d967238b677d2aeb1346099d354
SHA-256: 99dc63929c2e7629b509e21338dae7654856c87ebc128788d0dbb6a99fe6a5a6

tests/fixtures/usd_quant_smallmt/metadata.json
```

The oracle records each quant-driven row with enough intermediate state to localize future divergence:

- event and month-transition marker;
- SmallMT remaining-count and entry marker;
- entry-DMA and running-DMA stop flags;
- liquidation and monetary-liquidation flags;
- pre-stop DMA and entry `OofDMA`;
- SMA, DMA, residual KRW, USD holdings, Asset;
- running peak and worst MDD.

Independent readback of the committed fixture confirms:

```text
rows:                              3897
SmallMT entry rows:                   83
stop-trigger rows:                  321
monetary-liquidation rows:          103
entry-DMA stop rows:                  0
running-DMA stop rows:              321
same-row entry + liquidation:        83
negative-USD-holding rows:             3
final SMA:                    300608864
final DMA:                    300247964
final residual KRW:           300247964.0343066
final USD holdings:                    0
final Asset:                  600856828
final worst MDD:                    -13.85%
```

Source-form summary values frozen in metadata:

```text
legacy CAGR:              0.17088782893922638
daily population std:     0.0037733967293719795
```

Provenance is fixed to legacy revision `7574aea6b09207b9704261338c3da10071d9cc95`, notebook blob `f827e2fdca8529faef499d22dad306a84e586b92`, SmallMT blob `342d0875998312f1e6412ae1516612486d20d177`, quant blob `8688993278a5ad071c5ee1ab203653202b7ee11a`, and FX blob `6c036dc264b5cb1f65f0885c9fffc861a2afed73`.

This Gate C baseline freezes behavior only. It does not classify same-row buy/liquidation, negative USD holdings, or stop-order semantics as behavior to preserve.

**Gate C status: COMPLETE. Next gate: Gate D — migration classification and compatibility contract.**


## 53. Fifteenth target Gate D corrected acceptance reference

The user approved corrected semantics (option B). The legacy Gate C oracle remains unchanged.

A separate corrected acceptance path is frozen at:

```text
tests/fixtures/usd_quant_smallmt/smallmt_input.csv
SHA-256 948493c608753c426cc00ae79d3181c62a8f84fa4921374eeedfb6921897dfad

tests/fixtures/usd_quant_smallmt/expected_corrected_states.csv
SHA-256 dc01ae6f5e0c788a78e2814a8aae78595b3edca92c7f3c1d72c73270d2b7d40b

tests/fixtures/usd_quant_smallmt/corrected_metadata.json
```

The corrected path intentionally differs from legacy only through the two approved fixes: new-entry stop deferral and long-only monthly sell fallback. Gate E must compare row-level state/events against this corrected fixture. Same-row entry/liquidations and negative USD holdings must both be zero.


## 54. Fifteenth target Gate E implementation checks

Production implementation:

```text
src/stockexercise/usd_quant_smallmt.py
Git blob: 66cd994998af6c55f752014162b77da634a27981

src/stockexercise/usd_quant_smallmt_csv.py
Git blob: 9551ee2c154cfec9f82db9c07c15dd14f50b4aac
```

Focused tests:

```text
tests/test_usd_quant_smallmt.py
Git blob: a143ac36be6675deec9db07da004cda2369fa43c

tests/test_usd_quant_smallmt_regression.py
Git blob: f2a16082dbfa7217371b546c4f189dbd07d8233a
```

Static review completed:
- no production/test line exceeds the repository 100-character limit;
- implementation leaves `usd_quant_accounting` unchanged;
- regression test targets the corrected 3,897-row fixture;
- test contract explicitly requires zero same-row entry/liquidation and non-negative USD holdings.

Executable pytest/Ruff have **not** yet been run in the repository environment. Gate E status is implemented; Gate F remains pending.


## 55. Fifteenth target Gate F initial user-local validation — test defect found

USER-VERIFIED initial repository execution:

```text
focused SmallMT:
1 failed, 3 passed in 1.17s

complete repository:
1 failed, 164 passed in 5.42s

Ruff:
F841 Local variable `config` is assigned to but never used
tests/test_usd_quant_smallmt.py:62
```

The single failure is a test defect, not evidence of a production-semantic mismatch. The test
constructs `USDQuantSmallMTConfig(initial_date=date(2007, 1, 3))` but did not pass that config
to `run_usd_quant_smallmt(...)`. The same omission explains Ruff F841.

Correction: pass `config` as the fourth argument in
`test_invalid_initial_dates_are_rejected`.

Gate F remains **PENDING** until focused tests, the complete repository suite, and Ruff are rerun
after this test-only correction.


## 56. Fifteenth target Gate F executable acceptance

USER-VERIFIED rerun after the test-only correction:

```text
focused SmallMT:
4 passed in 0.24s

complete repository:
165 passed in 2.59s

Ruff:
All checks passed!
```

Acceptance interpretation:

- focused corrected SmallMT tests PASS;
- the 3,897-row corrected oracle regression PASSes inside the focused suite;
- complete repository regression PASSes with 165 tests;
- repository-wide Ruff PASSes;
- no production change was needed after the initial Gate F test defect;
- the test-only config-passing correction is included in the validated branch head.

**Gate F: PASS.**

The fifteenth target is ready for Gate G documentation/handoff and final integration review.


## 57. Sixteenth target Gate B source characterization

Gate B deep trace completed for the portfolio-allocation / constrained random-search optimizer.

Verified source identity:

```text
legacy revision: 7574aea6b09207b9704261338c3da10071d9cc95
notebook blob: 63e686139055ccc3ea72d785dd07a5648029800a
primary cell: 0 / ed439de7
notebook Python metadata: 3.9.13
primary cell execution_count: null
primary cell stored outputs: 0
```

Verified upstream writer identity:

```text
실험용/변동성돌파/변동성 돌파.ipynb
blob: d900c1016b9b62ab6590aacf6b336b20d77db36c
```

The writer creates `Date, Asset, CAGR, MDD` and saves with the default pandas index. That explains the optimizer's positional `iloc[b][2]` access to Asset.

Representative archived output identities:

```text
be48ef5176e0ec712aa73c70a7508fee8ae49e37  KBSTAR 200에너지화학
2fb87774472611d67e30c5c1b313067434559800  KBSTAR 비메모리반도체액티브
8ac2cc3df3e65d883c910631127e6b069fa16dc5  TIGER 200 중공업
08a1de07a52056df8bebd6e946a321f22b2b1bbe  TIGER 2차전지테마
```

All four filenames encode 2022-01-03 through 2023-05-16 using the writer's first-date/last-date filename convention. Exact row-by-row calendar equality is not proven by the legacy optimizer because it never performs date alignment.

Characterization conclusions:

- primary cell 0 is the only consistent optimizer source;
- cell 1 is a manual fixed-weight evaluator;
- cell 2 and cell 16 are experimental/inconsistent variants and are excluded from the primary compatibility source;
- no historical final-weight oracle exists in the repository;
- no historical RNG seed/state exists;
- exact historical ordered input list is not recorded;
- source sampling is input-order biased;
- final three-decimal weight transformation is inconsistent with the metrics printed for the full-precision selected candidate.

**Gate B status: COMPLETE.**

Gate C historical-output equivalence is currently blocked. A deterministic representative baseline is technically possible only if its chosen input set/order and RNG seed are recorded as new characterization parameters, not presented as recovered historical facts.


## 58. Sixteenth target Gate C baseline design — deterministic characterization replay

Historical final-weight equivalence cannot be frozen because Gate B established that the archived
primary optimizer cell has no saved output, no RNG seed/state, and no exact historical ordered input
list.

Gate C therefore uses a two-layer baseline:

1. immutable source characterization from Gate B;
2. a deterministic **representative characterization replay**, explicitly not a recovered historical run.

Committed builder:

```text
tests/fixtures/portfolio_optimizer/build_fixture.py
```

The builder is standard-library only. It reads the exact four archived ETF strategy-equity workbooks
selected for characterization, verifies the expected upstream workbook schema, exact Date equality,
equal row counts, valid YYYYMMDD dates and numeric Asset values, then replays the inspected cell-0
formulas.

Fixed characterization parameters:

```text
input order:
1. KBSTAR 200에너지화학
2. KBSTAR 비메모리반도체액티브
3. TIGER 200 중공업
4. TIGER 2차전지테마

seed: 0
trials: 1751
CAGR floor: 0.543
initial Asset: 250000 KRW
```

The seed and input order are new characterization parameters and MUST NOT be described as historical
provenance.

Expected generated artifacts:

```text
tests/fixtures/portfolio_optimizer/input.csv
tests/fixtures/portfolio_optimizer/expected_trials.csv
tests/fixtures/portfolio_optimizer/expected_selected_equity.csv
tests/fixtures/portfolio_optimizer/metadata.json
```

**Gate C status at the baseline-design commit: IN PROGRESS.** The generated artifacts were subsequently
produced and read back. Section 59 records the completed Gate C validation.


## 59. Sixteenth target Gate C readback validation — characterization baseline frozen

The committed characterization artifacts were read back from
`renewal/target16-portfolio-optimizer-gate-b` and independently checked against both
`metadata.json` and the exact archived legacy inputs.

### 59.1 Source provenance revalidation

Reference source:

```text
legacy revision: 7574aea6b09207b9704261338c3da10071d9cc95
primary notebook blob: 63e686139055ccc3ea72d785dd07a5648029800a
primary cell: 0 / ed439de7
```

The four archived XLSX inputs were fetched from that exact legacy revision. Their Git blob identities
and raw SHA-256 digests all match the committed Gate C metadata:

| Input | Git blob | Raw SHA-256 |
|---|---|---|
| KBSTAR 200에너지화학 | `be48ef5176e0ec712aa73c70a7508fee8ae49e37` | `1d0df7c74096a59f19686619f8064c3365bae013c18ee5049a02875d549cf827` |
| KBSTAR 비메모리반도체액티브 | `2fb87774472611d67e30c5c1b313067434559800` | `b6cb0019fd7cf02404cc5b1e016ad84a84a3d4a88db6288204746c33e8ede8e3` |
| TIGER 200 중공업 | `8ac2cc3df3e65d883c910631127e6b069fa16dc5` | `cd144e1a653fd29faf476ba71021e079eea88f758dd4fb0c094b8df8ab93cd3c` |
| TIGER 2차전지테마 | `08a1de07a52056df8bebd6e946a321f22b2b1bbe` | `f5707fd46fac67875286ab28ccdec3fe49e6b3f496a2ca3a93dea0bd341a48c5` |

### 59.2 Generated-artifact readback

| Artifact | Data rows | Git blob | Bytes | SHA-256 |
|---|---:|---|---:|---|
| `input.csv` | 338 | `5a54f45398d3a9c54acedc15a605d2ecc2e31f82` | 15,322 | `13dcb783048aaa8d9e118879302f77bf65bcdbfaeb89341dd8613b754773cfff` |
| `expected_trials.csv` | 1,751 | `4d568419170e805f10c56b12268d797ca23065ed` | 270,500 | `b5020409afcf7e9a6a371b8fd4ebd69ded039f708c280940475646a09f63486d` |
| `expected_selected_equity.csv` | 338 | `ce30d91e113428f8ecd3a2b4eb4926f76daaebf7` | 21,915 | `fca50ef917a959e7f231d672c2438582b774ed1f1945672eef3771bb838b68fb` |
| `metadata.json` | — | `e9540e11c1b53ef2351c676e5b865b82ba434e54` | 3,398 | read back successfully |

All three generated CSV byte counts and SHA-256 values exactly match `metadata.json`.

The normalized input calendar contains 338 strictly increasing, unique dates from `20220103` through
`20230516`.

### 59.3 Selection and metric cross-check

The 1,751 trial rows contain 1,661 candidates satisfying the source CAGR floor. Re-selecting the
eligible candidate with minimum daily population standard deviation gives trial `339` exactly:

```text
full-precision weights:
0.4505739651762505
0.21484883886081071
0.2718084908936947
0.06276870506924413

full-precision result:
final Asset = 468575
CAGR        = 0.5847926068661335
daily std   = 0.009319908230117203
MDD         = -8.31%
```

The maximum sampled CAGR is `0.7788515474724491`, also matching metadata. Trial weights are
non-negative and sum to one within binary64 error; the maximum observed absolute weight-sum error is
`2.220446049250313e-16`.

Applying the source asymmetric three-decimal truncation gives:

```text
rounded weights:
0.45
0.214
0.271
0.06499999999999995

rounded portfolio:
final Asset = 468790
CAGR        = 0.5853255350631232
daily std   = 0.009321705134135804
MDD         = -8.29%
CAGR floor  = PASS
```

Independent readback recomputation from `expected_selected_equity.csv` reproduces final Asset,
CAGR, and MDD exactly. Daily population standard deviation differs by only
`1.734723475976807e-18` under the independent cross-runtime calculation, which is ordinary binary64
evaluation-order noise and does not change the recorded value or selected candidate.

### 59.4 Interpretation

This baseline is a deterministic **characterization baseline**, not a recovered historical optimizer
run. Historical selected weights remain unrecoverable because the archived source provides no seed,
RNG state, stored selected output, or exact historical ordered input list.

The characterization parameters remain explicitly frozen as:

```text
input order: archived four-ETF order recorded in metadata
seed: 0
trials: 1751
CAGR floor: 0.543
initial Asset: 250000 KRW
```

No production implementation changed in this Gate C closure. Repository-wide pytest/Ruff were not
rerun because this step validates committed fixture/data/documentation rather than executable renewal
production behavior.

**Gate C result: COMPLETE.**

**Next gate: Gate D — classify the observed sampler/order bias, positional-alignment contract,
asymmetric final-weight rounding, hard-coded parameters, and zero-eligible-candidate failure before
authorizing any implementation semantics.**


## 60. Sixteenth target Gate D acceptance contract

Gate D intentionally separates **source-evaluator compatibility** from **redesigned search behavior**.

### 60.1 Evaluator regression anchor

Gate E must evaluate the frozen Gate C trial-339 full-precision weights against
`tests/fixtures/portfolio_optimizer/input.csv` and reproduce the Gate C candidate summary:

```text
weights:
0.4505739651762505
0.21484883886081071
0.2718084908936947
0.06276870506924413

final Asset = 468575
CAGR        = 0.5847926068661335
daily std   = 0.009319908230117203
MDD         = -8.31%
```

This test validates the preserved portfolio-evaluation formula independently of the redesigned sampler.
Floating comparisons must use predeclared tight tolerances; the source integer equity path and MDD are
expected exactly.

### 60.2 Redesigned seeded-search acceptance

For the same frozen input matrix, Gate E must run the redesigned sampler with:

```text
seed = 0
trials = 1751
cagr_floor = 0.543
initial_asset = 250000
```

The resulting renewal-selected candidate, full-precision weights, selected-equity path, eligible count,
maximum sampled CAGR, and summary metrics must be frozen as a **new renewal acceptance reference**,
separate from the Gate C source-characterization files.

The acceptance record must state that the values are Gate-D-approved renewal behavior, not recovered
historical output.

### 60.3 Required focused tests

Gate E tests must cover:

- same seed + same ordered input -> identical candidate sequence/result;
- generated weights are finite, non-negative, and sum to one within a justified binary64 tolerance;
- the sampler uses the same exponential-transform rule for every coordinate;
- at least two curves are required;
- curve names are non-empty and unique;
- exact date-vector equality across curves;
- strict increasing / unique dates;
- positive finite asset values;
- first asset equals `config.initial_asset` for every curve;
- `trials >= 1`, finite CAGR floor, positive initial asset;
- no eligible candidate -> `NoEligiblePortfolioError` with trials/floor/max-CAGR diagnostics;
- selected result uses full-precision weights with no post-selection rounding/replay.

### 60.4 Gate F boundary

Before the sixteenth target can pass Gate F:

```text
focused constrained-portfolio-search tests: PASS
renewal seeded-search regression: PASS
complete repository pytest: PASS
Ruff: PASS
```

No Gate C characterization fixture may be rewritten to make the redesigned production code pass.


### 60.5 Prepared Gate E acceptance reference — pending executable Gate F

New independently calculated renewal acceptance fixture:
`tests/fixtures/portfolio_optimizer/renewal_acceptance_seed0.json`.

With frozen `input.csv`, `seed=0`, `trials=1751`, `cagr_floor=0.543`, `initial_asset=250000`,
provisional expected selected trial is 1270, eligible count 1634, final Asset 465933,
CAGR 0.5782384428983094, daily population std 0.009315598744769317, and MDD -8.65%.
The reference contains the complete 338-point selected integer equity path. It was independently
computed from the frozen CSV and a CPython-compatible MT19937 draw sequence; the first draws and
trial-1270 weights were separately cross-checked against Python `random.Random(0)`.

These are **Gate-D-approved renewal behavior reference values, not historical output**.
Agent-local synthetic unit tests: `28 passed` (Python 3.13); source-fixture end-to-end regression,
repository-wide pytest, and Ruff: **NOT RUN in agent runtime**. All require user-local Gate F PASS.
The source-characterization fixtures have not been modified. If acceptance differs, investigate the
first divergence; do not replace expected values solely to make a test pass.


### 60.6 Gate F reference correction — executable acceptance still pending

During user-local target-16 focused Gate F, `29 passed, 1 failed` because the
previous `renewal_acceptance_seed0.json` disagreed with Python portfolio arithmetic.
The old expectation gave second-row equity 249999 even though all four input
curves begin with the same 250000 asset and Python's ordered weighted sum
truncates to 250000. The first divergence occurs at 20220104 and
1 equity rows differ from the old reference.

The separate new Gate D acceptance reference was independently recalculated
using Python `random.Random(seed)`, the approved exponential-transform sampler,
source-ordered integer portfolio truncation, population std, calendar CAGR,
and running-peak MDD. Corrected selected daily std: `0.009315598744769317`.
Selection trial 1270, eligible count 1634, final Asset 465933, and MDD -8.65%
were preserved. No production code, tests, or frozen Gate C artifact changed.
The previous non-Python-generated acceptance values were incorrect; this is a
**reference correction**, not an intentional change in strategy semantics.

Post-correction focused/full pytest and Ruff: **NOT RUN yet**;
Gate F remains pending until verified in the user's actual checkout.

### 60.7 Gate F executable acceptance — user-verified on 2026-10-26

In the target-16 local checkout after correcting the **new renewal** reference:

```text
python -m pytest -q
195 passed in 3.70s

python -m ruff check .
All checks passed!

git diff --check
(no output; PASS)
```

The full pytest suite includes the target-16 focused and regression tests. The focused command
was also run during the user's Gate F sequence, although a separate post-correction focused count
was not supplied. This validation result is **USER-REPORTED**, not independently executed by the
agent against the private local working tree.

The renewed seeded-search acceptance in `renewal_acceptance_seed0.json` is distinct from the
immutable Gate C source characterization: `seed=0`, `trials=1751`, `cagr_floor=0.543`,
`initial_asset=250000`, selected trial `1270`, eligible count `1634`, selected final Asset `465933`,
selected daily population std approximately `0.009315598744769317`, MDD `-8.65%`.
The previously incorrect numerical acceptance path was independently corrected in section 60.6;
the correction was **not** a change to approved Gate D financial semantics.

**Gate F: PASS (user-verified).** Local uncommitted files remain to be reviewed and integrated.

### 60.8 PR #13 integration readback (no post-merge test claim)

GitHub confirmed PR #13 was merged into `main` at 2026-10-26 13:59:39 KST, with
merge commit `75b2875c07bfea5dd7eec1f095d9d3aafd68b004` and reviewed PR head `107730095f71cb96a3a98678958301d14b980761`.
The original 27-file target-16 PR was reported mergeable/clean before merge.
The acceptance evidence carried into integration is the **USER-REPORTED source-branch**
full suite `195 passed in 3.70s`, Ruff `All checks passed!`, and Git whitespace
checks passing. GitHub-hosted workflow and check-run counts at PR review were zero.
No separate post-merge `main` execution has been observed or claimed.
The fixture's status label is updated to reflect this completed integration;
its seeded-search parameters, metrics, and 338-row equity values are unchanged.
The frozen Gate C characterization artifacts remain untouched.

## 61. Post-16-slice integration audit and first synthetic factor-to-selector test — 2026-10-27

### 61.1 Audit scope and evidence level

Static audit of `main@a03363856a2b96ae4227040b41e13fca65a9e277`: 28 `src/stockexercise/*.py` files (including `__init__`), 44 `tests/test_*.py` modules, and 16 deterministic fixture families. Counts and source calls are **VERIFIED SOURCE**, not evidence that every test passed at this revision. The tree has no implemented `scripts/` experiment runner, checked-in `.ipynb`, or `.github/workflows/` workflow. Their absence does not imply the approved 16 bounded slices failed.

Existing source-connected verification includes:
- CSV loaders followed by the relevant strategy runners in individual full fixture-regression tests;
- shared `usd_quant_accounting` exercised across four 3,897-row USD/Quant policy oracles through `tests/test_usd_quant_accounting_refactor_regression.py`;
- `metrics.calendar_cagr` and `metrics.running_peak_mdd` reused by bounded strategies;
- independent factor calculation, synthetic domestic-equity selector, and seeded constrained portfolio search tests.

Pre-audit gaps:
- domestic fundamental-factor result was not passed into domestic stock selection in any identified integrated test;
- source strategy-runner equity output was not adapted and tested end to end against constrained portfolio search (which requires identical dates and initial asset);
- the legacy 2023 domestic snapshot is **not** a proven point-in-time or survivorship-safe input source;
- a general user-level research experiment runner has not been implemented.

### 61.2 Focused implementation and verification

One **test-only** integration slice was added:

```text
tests/test_domestic_factor_selection_integration.py
```

This uses the existing production APIs without changing either module:
`calculate_domestic_fundamental_factors` -> explicit synthetic security/time metadata -> `DomesticEquitySelectionCandidate` -> `select_domestic_equities`.

Four tests cover:
1. five explicitly synthetic KOSPI/KOSDAQ candidates; joint ranking, selected order `100001, 100002`, nonpositive-PER exclusion, future-availability exclusion, and input-order invariance;
2. KRW market cap vs financial amounts in 100 million KRW; independent expected PER/PCR/PSR/GP-A numeric values; a deliberately 1,000x unit error **is not automatically detected** by numeric type checks;
3. strict numeric factor input vs nullable selector-field responsibility, `MISSING_PSR` and selection shortfall;
4. rejection of timezone-naive synthetic `data_available_at`.

**VERIFIED EXECUTION (isolated local subset):** Python 3.13.5, pytest 9.0.2, the new test file and the two exact `main` production source blobs (`7b633d6e8c5e7640a673ec2fdd94239aaffc0fef` and `f52db77026e5089ef853e2d3c662987fedd797f3`). Ran `PYTHONPATH=src python -m pytest -q tests/test_domestic_factor_selection_integration.py`: **4 passed in 0.04s**. `compileall` succeeded. The deployed test file blob matches the tested local file bytes, Git SHA `e897da8f8269776c60cc0f087c492850c8f09fa5`.

**NOT RUN:** complete repository suite, Ruff (unavailable in isolated environment), and GitHub-hosted CI. Hence Gate F full-repository acceptance is **pending**. Do not reuse the pre-merge target-16 `195 passed` result as this new commit's test count.

### 61.3 Semantics, limitations, and next action

No financial formula, selector eligibility/rank rule, existing frozen fixture, acquisition logic, or public API changed. The synthetic timestamps are not real `published_at` or `available_at` provenance. The integration constructs candidates in the **test only**; it does not create a new production adapter or point-in-time dataset. The historical 32/35-stock selection remains outside renewal compatibility.

The two unresolved legacy families (Pine Script, local KOSPI/KOSDAQ archive) remain `INSPECT / DEFER`. The next unverified cross-module boundary is strategy output -> portfolio optimizer, requiring an approved normalization/alignment policy if differences arise.

**Next executable validation in user's synced `main`:**

```powershell
py -3.12 -m pytest -q tests/test_domestic_factor_selection_integration.py
py -3.12 -m pytest -q
py -3.12 -m ruff check .
git diff --check
git status --short
```

Capture the actual output and `git rev-parse HEAD` before marking this repo-wide Gate F PASS.

### 61.4 Full-repository Gate F closure — user-local validation on 2026-10-27

**User-reported validation at the exact integration-test commit:**

```text
git rev-parse HEAD
74901dbbb4dc60c93498648cffecda2df10e95b0

python -m pytest -q
199 passed in 3.32s

python -m ruff check .
All checks passed!
```

The user's pasted terminal output directly shows the commit SHA and complete pytest result; the user separately confirmed the exact Ruff success message. The reported full-suite run includes the four newly introduced synthetic domestic factor→selector integration tests under standard pytest discovery. Thus **Gate F: PASS (USER-REPORTED, full local repository)** for this limited test-only change.

Evidence boundaries: agent-run isolated focused test (`4 passed in 0.04s`) remains an independent, earlier fact; **the agent did not execute the full local repository or Ruff**, and a GitHub-hosted CI PASS has not been observed. Separate user-local post-sync outputs for `git diff --check` and `git status --short` were not captured here. No production financial semantics, public interfaces, upstream PIT provenance or existing frozen fixtures changed.

**Next boundary, not yet approved for implementation:** assess strategy backtest equity-curve outputs versus `constrained_portfolio_search.PortfolioEquityCurve` contract (same date vector, same initial asset, and explicit valuation/accounting convention), then propose the smallest test based on actual supported semantics.

## 62. Gate B–E KFAC/breakout → portfolio search test-only integration (2026-10-27)

**Baseline:** `main@6035ed0b742cbb247e42ea4c4d77cefc0db8a7cb`. Prior user-local `199 passed in 3.32s` and Ruff PASS apply **only** to the preceding domestic factor→selector commit and are not new acceptance evidence.

**Gate B / Gate C — directly compared:** all four KFAC and BTC breakout input/frozen-equity CSV files: 2,087/2,087 aligned and unique dates, 2,087/2,087 identical BTC closes, first asset 250,000 KRW each, all saved assets positive and finite. The frozen final assets are 800,356.55 and 971,838.5 KRW. The independent 50:50 static composite (existing integer truncation, no optimizer run) has rows 0–4 `[250000,250000,258887,254779,255203]`, final asset 886,097, CAGR approximately 0.2478332333234472 and MDD -50.21. The maximum long-only composition CAGR is approximately 0.2681637426495731; hence default floor 0.543 is mathematically infeasible.

**Gate D approved scope:** only an analytical combination of previously computed strategy equity curves, with existing production runners, search APIs, and default financial rules unchanged. Test-only explicit lower floor `0.20` checks an eligible search path; it is not a financial-performance requirement. No new execution engine, allocation method, or reusable adapter is introduced.

**Gate E implemented:** added `tests/test_kfac_volatility_portfolio_integration.py` (four tests):
1. load both original normalized CSV inputs, execute both existing strategy runners, and compare **every** row of resulting equity against separate frozen references and the common time grid;
2. verify an independent 50:50 full frozen-equity arithmetic anchor including final asset, CAGR and MDD;
3. check the exact default `PortfolioSearchConfig(seed=0)` raises `NoEligiblePortfolioError` with the expected threshold/trial count and the mathematically bounded maximum sampled CAGR;
4. check successful `PortfolioSearchConfig(seed=0,trials=32,cagr_floor=0.20)` produces identical results on repetition, nonnegative weights summing to one, and a selected asset/metrics path recomputed directly from frozen source rows, rather than calling a private evaluator for expected values.

**Validation evidence now:** exact test file `Git blob e0a876636c2951aa2f0b626d53fb16f120f45970` was syntax-compiled with Python 3.13.5, and all lines were checked for >100 character style violations (none). The test file's uploaded Git blob matches the locally checked file byte-for-byte. The prior Gate B whole-CSV equivalence and 50:50 arithmetic were checked through read-only GitHub fixture inspection and independent arithmetic.

**NOT VERIFIED:** executing the new focused pytest against the complete private repository, full repository pytest, Ruff (not installed in the isolated environment), or GitHub CI. **Gate F is PENDING**; no assertion of four passing tests is made at this stage.

**Next reproducible commands in the user's local checkout of the test commit:**

```powershell
python -m pytest -q tests/test_kfac_volatility_portfolio_integration.py
python -m pytest -q
python -m ruff check .
git rev-parse HEAD
git status --short
```

The user's actual outputs must be captured before this new integration test can be marked fully validated. Its result does not certify tradable funded-account portfolio performance, source PIT behavior, or out-of-sample optimization. See `docs/data-flow.md` §35 and `docs/backtest-assumptions.md` §27.

### 62.1 Gate F full-local-suite acceptance — 2026-10-27 (user-verified)

The user synced `origin/main` to the exact test-implementation commit and supplied the full PowerShell session. **USER-REPORTED EXECUTION EVIDENCE**:

```text
git rev-parse HEAD
a9d5900d420518ca7574654c78ae8680f1703c11

python -m pytest -q tests/test_kfac_volatility_portfolio_integration.py
4 passed in 4.11s

python -m pytest -q
203 passed in 7.42s

python -m ruff check .
All checks passed!
```

The initial and final `git status --short`, and `git diff --check`, generated no output in the supplied terminal transcript; the source working tree was clean and no local diff/whitespace issue was reported. `git pull --ff-only origin main` completed with a fast-forward to the tested SHA. The full suite's 203 tests include the four new integration tests. Compared with the earlier separately recorded 199-pass domestic-factor commit, this is the expected four-test increase, not an inference of extra new tests.

**Gate F: PASS — user-local validation, exact tested commit `a9d5900d420518ca7574654c78ae8680f1703c11`.** This is not an agent-run full suite, not GitHub-hosted CI, and not proof of a funded-account or out-of-sample portfolio. Financial formulas, production APIs, historical frozen fixtures, and portfolio-search defaults are unchanged. The current documentation-only closure commit is **not** a separate rerun of pytest/Ruff; it preserves the tested implementation tree.

The documentation and work log from this milestone were confirmed at `d914d20`. See §1 for subsequent checks. The example leaves the original portfolio accounting rules in place.
