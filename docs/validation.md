# Validation

[한국어 버전](validation.ko.md)

## 1. Purpose and status

This document records reproducibility and validation evidence for the `stockexercise` renewal project.

Current Gate C status for the first migration target:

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

The full renewal-versus-reference regression has not yet been executed, so renewal compatibility is not yet promoted to validated status.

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
