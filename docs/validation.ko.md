# 검증

[English version](validation.md)

## 1. 목적과 상태

이 문서는 `stockexercise` 리뉴얼 프로젝트의 재현성과 검증 근거를 기록한다.

첫 migration target의 현재 Gate C 상태:

- **Target:** `stockexercise-legacy/KFAC/백테스트.py`
- **Legacy reference revision:** `7574aea6b09207b9704261338c3da10071d9cc95`
- **Baseline 상태:** **inspected legacy semantics 기준 capture 및 검증 완료**
- **Input identity 및 구조적 무결성:** 검증됨
- **Legacy execution/reference output:** 저장된 full-period workbook과 비교하여 검증됨
- **Renewal implementation:** Gate E 구현 완료
- **Renewal validation:** **Gate F 검증 완료 — 2,087-row / 500-trade full regression을 포함한 전체 local pytest suite 통과**

Historical Python/package environment 자체를 재구성한 것은 아니다. 현재 검증된 주장은 더 좁다. 즉, 고정한 exact input과 inspected legacy source가 정의하는 동작을 재현했을 때 저장된 full-period reference output과 row-by-row로 일치한다.

## 2. KFAC input workbook identity

Gate C 입력은 legacy revision `7574aea6b09207b9704261338c3da10071d9cc95`에 저장된 다음 exact workbook이다.

`KFAC/KRW-BTC_20230613.xlsx`

Stable identity:

| 항목 | 검증된 값 |
|---|---|
| Git blob SHA | `db2c9ff361f5e972e7d8b016deed028652c2a600` |
| File size | 162,265 bytes |
| SHA-256 | `17069b227d7082601fa2f060ea1f2d10a92e0c41af1f205b967a130ebf6646f8` |
| Workbook sheet | `Sheet1` |
| Used range | `A1:G2088` |
| Header rows | 1 |
| Data rows | 2,087 |

Reference revision의 정확한 GitHub blob bytes를 대상으로 workbook을 검사했다. 검사 과정에서 workbook 자체는 수정하지 않았다.

## 3. 검증된 schema

Workbook에는 다음 column이 순서대로 존재한다.

| Column | Field | Missing values | 관찰된 numeric range |
|---|---|---:|---:|
| A | `Date` | 0 | 20170925 to 20230612 |
| B | `open` | 0 | 3,620,000 to 81,402,000 |
| C | `high` | 0 | 3,685,000 to 82,700,000 |
| D | `low` | 0 | 3,562,000 to 79,987,000 |
| E | `close` | 0 | 3,619,000 to 81,403,000 |
| F | `volume` | 0 | 3.35282452 to 101681.96225121 |
| G | `value` | 0 | 21667485.97149 to 2070532197879.682 |

확인한 legacy backtest가 직접 참조하는 `Date`, `open`, `high`, `low`, `close` column은 모두 존재한다.

## 4. Date 무결성

전체 2,087개 data row에 대해 다음을 검증했다.

- 첫 날짜: `20170925`;
- 마지막 날짜: `20230612`;
- 날짜는 strictly increasing;
- unique date count: 2,087;
- duplicate date: 0;
- 유효하지 않은 YYYYMMDD calendar date: 0;
- 인접 row 사이 calendar-day gap: 0.

따라서 이 input은 2017-09-25부터 2023-06-12까지 모든 calendar day에 대해 정확히 한 row를 가진다.

확인한 worksheet에는 timezone metadata 또는 exchange/trading-calendar object가 인코딩되어 있지 않다. Upstream timezone/data-provider semantics는 여전히 미확인이다.

## 5. 기본 구조적 무결성 검사

전체 data row에 대해 다음을 검증했다.

- 관찰된 7개 column의 missing cell: 0;
- `high >= max(open, low, close)` 및 `low <= min(open, high, close)` 기준 OHLC ordering violation: 0;
- 음수 `volume` row: 0;
- 음수 `value` row: 0;
- worksheet formula: 0.

이 검사는 기본적인 input integrity만 확립한다. 외부 data provider와 비교한 시장 데이터의 정확성, provenance 또는 point-in-time semantics를 확립하는 것은 아니다.

## 6. Legacy execution parameter

Inspected source에 다음 값이 encode되어 있다.

- `DateFrom = 20170925`
- `DateTo = 20230612`
- initial cash = `250000`
- fixed trade notional = `100000`
- fee `F = 0.0005`
- SMA window = `5`
- elapsed period = `2086 / 365 = 5.715068493150685` years
- signal 평가, trade execution, mark-to-market에 모두 same-row `close`를 사용
- drawdown 추적 전에 각 row의 equity를 소수점 둘째 자리로 round

처음 네 row는 5-row rolling mean이 완성되지 않아 `sma = 0`으로 바뀌며, 이 구간에서는 거래가 발생하지 않는다.

## 7. 재현된 intermediate behavior

대표 warm-up 및 최초 transition:

| Date | close | SMA | Action | Cash after row | BTC after row | Equity |
|---:|---:|---:|---|---:|---:|---:|
| 20170925 | 4,322,000 | 0 | — | 250,000 | 0 | 250,000.00 |
| 20170926 | 4,321,000 | 0 | — | 250,000 | 0 | 250,000.00 |
| 20170927 | 4,657,000 | 0 | — | 250,000 | 0 | 250,000.00 |
| 20170928 | 4,586,000 | 0 | — | 250,000 | 0 | 250,000.00 |
| 20170929 | 4,657,000 | 4,508,600 | BUY | 149,950 | 0.021473051320592657 | 249,950.00 |
| 20171004 | 4,895,000 | 4,948,200 | SELL | 255,008.03092119392 | 0 | 255,008.03 |

전체 기간 trade event 수:

- BUY: 250
- SELL: 250
- total trade events: 500
- final position: flat

마지막 매도는 `20230607`, 가격 `34,952,000`에서 발생하며, 이후 cash는 `800356.5522959797`, BTC는 0이다.

최악의 drawdown은 `20171214`에 처음 도달한다.

- equity: `406277.33`
- running peak: `475087.39`
- MDD: `-14.48%`

## 8. 검증된 reference output

저장된 full-period output workbook:

`KFAC/KRW-BTC_20230613_Asset_20170925-20230612.xlsx`

Stable identity:

| 항목 | 검증된 값 |
|---|---|
| Git blob SHA | `38857ea05f9deb6cb7857dae0acbd7276e9b3e70` |
| File size | 64,489 bytes |
| SHA-256 | `a5abea4cf9eb1fea95c43f7fb7d78f0238f24d05ba098a5c53d181aa096b4fc2` |
| Workbook sheet | `Sheet1` |
| Used range | `A1:E2088` |
| Data rows | 2,087 |
| Stored columns | pandas index, `Date`, `Asset`, `CAGR`, `MDD` |

재현된 최종 값:

| Metric | Reproduced | Stored workbook |
|---|---:|---:|
| Final cash | 800356.5522959797 | 별도 저장되지 않음 |
| Final BTC | 0 | 별도 저장되지 않음 |
| Final equity / Asset | 800356.55 | 800356.55 |
| CAGR | 0.2258095453047788 | 0.2258095453047788 |
| MDD | -14.48% | -14.48% |

## 9. Row-by-row 비교 결과

저장된 2,087개 data row 전체를 재현 결과와 비교했다.

비교 결과:

- pandas index mismatch: **0**
- `Date` mismatch: **0**
- `Asset` mismatch: **0**
- maximum absolute `Asset` difference: **0**
- absolute tolerance `1e-12` 기준 `CAGR` mismatch: **0**
- absolute tolerance `1e-12` 기준 `MDD` mismatch: **0**

모든 stored row가 일치했으므로 first divergence는 존재하지 않는다.

따라서 저장된 full-period workbook은 위에서 고정한 exact input과 inspected source semantics에 대한 **검증된 Gate C reference output**으로 사용할 수 있다.

## 10. 남아 있는 limitation

성공적인 재현만으로 다음 사항까지 확인된 것은 아니다.

- 원본 market-data provider 및 acquisition process;
- upstream timezone convention;
- historical Python, pandas, openpyxl, matplotlib 및 관련 dependency version;
- same-row close signal/execution이 의도된 trading convention이었는지 implementation shortcut이었는지;
- final forced liquidation 및 exit fee 생략이 의도된 것인지.

이 항목들은 이후 migration decision에서 해석해야 하지만, inspected legacy semantics의 regression reference로 현재 output을 사용하는 것을 더 이상 막지는 않는다.

## 11. Gate C / Gate E 현재 상태

**Gate C baseline capture와 Gate E implementation은 완료되었다.**

현재 renewal implementation은 `src/stockexercise/kfac.py`, `src/stockexercise/kfac_csv.py`에 존재한다. Gate D에서 승인한 same-row close execution, fee, fixed notional, accounting, rounding, CAGR/MDD semantics를 구현했다.

Full renewal-vs-reference regression까지 통과했으므로 renewal compatibility는 frozen Gate C baseline에 대해 validated 상태다.

## 12. Renewal implementation 및 Gate F 검증

Gate E에서 compatibility slice를 다음 위치에 구현했다.

- `src/stockexercise/kfac.py`
- `src/stockexercise/kfac_csv.py`

Deterministic fixture와 test는 `tests/fixtures/kfac/`, `tests/test_kfac*.py`에 존재한다.

Gate E 과정에서 먼저 실행한 fixture-independent check:

```text
PYTHONPATH=src python -m pytest -q tests/test_kfac.py tests/test_kfac_csv.py
6 passed in 0.04s
```

Syntax/import check:

```text
PYTHONPATH=src python -m compileall -q src tests/test_kfac.py tests/test_kfac_csv.py tests/test_kfac_regression.py
PASS
```

2026-09-20 KST에 사용자가 local environment에서 전체 pytest suite를 실행하고 다음 결과를 제공했다.

```text
........                                                                 [100%]
8 passed in 0.55s
```

현재 repository의 test inventory는 정확히 8개다.

- package smoke test 1개;
- KFAC core/unit test 4개;
- CSV adapter test 2개;
- full legacy-regression test 1개.

따라서 사용자가 제공한 전체 suite 통과 결과에는 `test_kfac_full_legacy_regression`이 포함된다. 이 regression test는 다음을 assert한다.

- input/result 2,087 row;
- 2,087개 전체 row의 date 및 equity exact equality;
- 500개 trade event의 date, side, price exact equality;
- BUY 250 / SELL 250;
- representative first BUY 및 first SELL의 cash/BTC state;
- final cash `800356.5522959797`;
- final BTC `0`;
- final equity `800356.55`;
- CAGR `0.2258095453047788`을 `1e-12` tolerance로 비교;
- MDD `-14.48`.

사용자가 제공한 command output에는 local Git commit SHA가 별도로 포함되어 있지 않았으므로, 이 문서는 tested SHA를 독립적으로 capture했다고 주장하지 않는다. 결과를 받은 시점의 repository `main`에는 위의 8-test suite가 존재했다.

### Gate F 결론

**첫 legacy-compatible KFAC migration slice의 Gate F는 완료되었다.**

Renewal implementation은 frozen Gate C compatibility baseline에 대해 validated 상태다. 이번 slice에는 intentional financial deviation이 도입되지 않았다.

이 검증은 기존 limitation을 바꾸지 않는다. Same-row close execution은 계속 compatibility-only이며, future canonical execution timing은 deferred 상태다.
