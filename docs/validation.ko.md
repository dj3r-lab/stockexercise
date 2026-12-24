# 검증

[English version](validation.md)

## 1. 현재 검증 결과

2026-12-24 리뉴얼 작업 브랜치를 별도 환경에서 검증한 결과 **테스트 204개**와 Ruff 검사를 통과했습니다. Python 3.12.16, pytest 9.2.0, Ruff 0.17.8을 사용했습니다. 기준 커밋 `d914d20`에서 통과한 203개에 [실행 예제 테스트 1개](../tests/test_review_example.py)를 추가했습니다. 모두 로컬 실행 결과입니다. 아래의 과거 테스트 수는 각 시점에 검증한 코드에 해당합니다.

저장소 최상위 폴더에서 가상환경을 활성화한 뒤 다음 명령을 실행합니다.

```bash
python -m pip install -e ".[dev]"
python examples/review_backtests.py
python -m pytest -q
python -m ruff check .
```

### 두 사례를 재현하는 방법

[실행 예제](../examples/review_backtests.py)는 저장소에 포함된 데이터를 읽어 터미널에 결과를 표시합니다. 기준 파일은 변경하지 않습니다.

- **SmallMT**의 기존 상태 기록과 현재 구현을 동일한 3,897거래일에 걸쳐 비교합니다. 진입 당일 청산은 83건 중 83건에서 44건 중 0건으로, 달러 보유량이 음수인 날은 3일에서 0일로 줄었습니다. 원화 잔액이 음수로 남은 3일은 [백테스트 가정](backtest-assumptions.ko.md) 25절에 기록했습니다. [거래일별 회귀 테스트](../tests/test_usd_quant_smallmt_regression.py)는 별도 보관한 수정 후 기준과 현재 결과를 대조합니다.
- **포트폴리오 표본추출**에서는 동일한 네 전략의 자산곡선을 사용해 [저장된 기존 후보](../tests/fixtures/portfolio_optimizer/expected_trials.csv)와 현재 탐색 결과를 비교합니다. 두 방식 모두 시드를 0으로 고정하고 CAGR 조건을 적용하기 전의 전체 후보 1,751개씩을 평균합니다. [그래프](figures/portfolio-weights.svg)는 비중을 백분율로 표시해 소수점 둘째 자리까지 반올림합니다. [별도 테스트](../tests/test_constrained_portfolio_search_regression.py)에서 후보 평가식과 변경된 탐색 방식을 각각 검증합니다.

검증 범위는 고정한 입력에서의 계산 동작입니다. 실거래 체결 품질이나 표본 외 성과는 검증하지 않았습니다.

### 이전 검증 기록

62.1절은 10월 27일 사용자가 `a9d5900`에서 테스트 203개를 실행한 기록입니다. 그보다 앞선 PR #8(`6ebaf4c983b4ca210b6b1fe88e2840cc8b0108a9`) 당시 회계 관련 테스트 13개는 1.24초, 전체 테스트 135개는 1.96초에 통과했고 Ruff 검사도 통과했습니다.

### 첫 이관 대상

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


## 13. BTC 변동성 돌파 Gate C baseline

### 13.1 범위

두 번째 migration target:

- source: `stockexercise-legacy/실험용/변동성돌파/변동성 돌파.ipynb`;
- source cell: `BTC ver`로 표시된 code cell index 11;
- legacy revision: `7574aea6b09207b9704261338c3da10071d9cc95`;
- representative configuration:
  - `filename1 = KRW-BTC_20230613`
  - `DateFrom = 20170925`
  - `DateTo = 20230612`
  - `k = 0.2`.

Gate B behavior는 `docs/data-flow.ko.md`에 기록되어 있다.

### 13.2 검증된 input identity

변동성 돌파 target은 KFAC에서 이미 검증한 것과 동일한 BTC workbook blob을 사용한다.

`실험용/변동성돌파/KRW-BTC_20230613.xlsx`

| 항목 | 검증된 값 |
|---|---|
| Git blob SHA | `db2c9ff361f5e972e7d8b016deed028652c2a600` |
| File size | 162,265 bytes |
| SHA-256 | `17069b227d7082601fa2f060ea1f2d10a92e0c41af1f205b967a130ebf6646f8` |
| Used range | `A1:G2088` |
| Data rows | 2,087 |

Git blob이 동일하므로 schema/date-integrity evidence는 이미 검증된 KFAC input과 공유한다.

### 13.3 검증된 reference output identity

저장된 full-period output:

`실험용/변동성돌파/KRW-BTC_20230613_Asset_20170925-20230612_k=0.2.xlsx`

| 항목 | 검증된 값 |
|---|---|
| Git blob SHA | `142dd587019eea8adf40818a94a70ff7d3b554bd` |
| File size | 71,034 bytes |
| SHA-256 | `a95273c0b304d3817bfe783577fe26704fc1114a7967f9ba0fac0a37af731c6d` |
| Workbook sheet | `Sheet1` |
| Used range | `A1:E2088` |
| Data rows | 2,087 |
| Stored columns | pandas index, `Date`, `Asset`, `CAGR`, `MDD` |
| Worksheet formulas | 0 |

다섯 stored column 모두 전체 data row에서 값이 존재한다.

### 13.4 Numerical reproduction method

Source는 financially material한 위치에서 Python `Decimal(float)` 이후 `int(...)`를 사용한다.

일반 IEEE-754 multiplication으로 수행한 첫 재현은 date/index/MDD는 일치했지만 2019-02-12부터 integer cash가 1원 차이 나기 시작했다. 이를 legacy divergence로 판정하지 않았다.

최종 재현에서는 다음 truncation operation에서 Python float가 `Decimal(float)`로 전달하는 exact binary value를 명시적으로 모델링했다.

- `int((1 + Decimal(F)) * goaln)`;
- `int(Decimal(Lbudget) * Decimal(LGoal))`.

이렇게 approximation artifact를 제거한 뒤 아래 tolerance 기준으로 stored legacy output을 재현했다.

### 13.5 대표 state transition

첫 entry, 2017-09-27:

| Field | Value |
|---|---:|
| current open | 4,322,000 |
| current high | 4,677,000 |
| previous high | 4,418,000 |
| previous low | 4,311,000 |
| target | 4,343,000 |
| fee-adjusted integer `LGoal` | 4,345,171 |
| quantity step | 0.001 BTC |
| entry 전 available cash | 250,000 |
| entry 후 BTC | 0.057 |
| residual cash | 2,326 |
| close-marked equity | 267,775 |

2017-09-28에는 carry한 0.057 BTC를 current open에서 먼저 청산한 뒤 다음 entry logic을 실행한다. 이때 available cash는 267,642다.

전체 기간 observed execution count:

- entry event: **1,491**;
- next-row liquidation event: **1,490**;
- final position: **open**;
- final BTC: `0.0285`.

마지막 row인 2023-06-12에도 다시 entry가 발생하고 same-row close로 mark한다. Final forced liquidation 또는 hypothetical final sell fee는 없다.

### 13.6 최종 재현 값

| Metric | Reproduced | Stored workbook |
|---|---:|---:|
| Final cash | 1,157 | 별도 저장되지 않음 |
| Final BTC | 0.0285 | 별도 저장되지 않음 |
| Final equity / Asset | 971,838.5 | 971,838.5 |
| CAGR | 0.2681637426495731 | 0.2681637426495731 |
| MDD | -66.79% | -66.79% |

Worst drawdown은 이후 numerical-sensitivity 구간보다 앞선 2018-12-16에 처음 도달한다.

Source는 별도의 close-to-close Buy-and-Hold CAGR도 console에 출력하지만, 이 benchmark는 persisted `AssetDF` reference에 포함되지 않으므로 이번 Gate C compatibility criterion에는 포함하지 않는다.

### 13.7 Row-by-row 비교

저장된 2,087개 row 전체를 reproduced legacy behavior와 비교했다.

결과:

- pandas index mismatch: **0**
- `Date` mismatch: **0**
- absolute tolerance `1e-9` 기준 `Asset` mismatch: **0**
- maximum absolute `Asset` difference: `4.656612873077393e-10`
- absolute tolerance `1e-12` 기준 `CAGR` mismatch: **0**
- absolute tolerance `1e-12` 기준 `MDD` mismatch: **0**

Documented tolerance 기준 first divergence는 존재하지 않는다.

Sub-nanowon 수준의 `Asset` maximum difference는 original Python runtime 밖에서 Python numerical path를 재현하면서 생기는 차이다. Source의 integer cash truncation보다 여러 자릿수 작으며 stored economic state를 바꾸지 않는다.

### 13.8 Gate C 결론

**BTC volatility-breakout `k=0.2` target의 Gate C는 완료되었다.**

Stored `k=0.2` workbook은 candidate artifact에서 inspected source semantics와 exact input에 대한 verified regression reference로 승격된다.

First-two-row skip, tick/quantity rule, integer truncation, strict `high > goal`, benchmark mismatch, final open position 등을 보존할지는 Gate D에서 결정한다. 이번 validation result 자체는 migration classification을 하지 않는다.

## 14. BTC 변동성 돌파 Gate E implementation 검증

Gate E implementation은 다음 위치에 존재한다.

- `src/stockexercise/volatility_breakout.py`;
- `src/stockexercise/volatility_breakout_csv.py`;
- `src/stockexercise/metrics.py`;
- shared metric을 사용하도록 최소 refactor한 `src/stockexercise/kfac.py`.

Deterministic regression fixture는 `tests/fixtures/volatility_breakout/`에 있으며 verified Gate C input/output identity와 연결되어 있다.

### 14.1 실제 실행한 check

Shared metrics, volatility-breakout implementation, KFAC shared-metric refactor와 fixture-independent unit/adapter test를 포함한 isolated local test workspace에서 다음 결과를 확인했다.

```text
14 passed in 0.06s
```

검증 범위:

- shared calendar CAGR;
- shared running-peak MDD;
- shared metric 추출 후 KFAC warm-up/accounting/metric behavior;
- volatility-breakout AP price-step boundary;
- MinimumOrder quantity-step boundary;
- 첫 Gate C entry target 및 `LGoal=4345171` Decimal(float) behavior;
- 첫 entry BTC/cash/equity state;
- next-row liquidation state;
- two-row warm-up;
- strict `high > target` behavior;
- invalid/non-monotonic OHLC reject;
- CSV schema 및 integer-OHLC validation.

Python bytecode compile도 통과했다.

```text
python -m compileall -q src tests
PASS
```

현재 sandbox에는 `ruff` executable이 설치되어 있지 않아 lint는 실행하지 못했다.

### 14.2 Full regression 미실행

현재 repository에는 두 full regression을 포함해 총 17개 pytest test가 존재한다.

- `test_kfac_full_legacy_regression`;
- `test_volatility_breakout_full_legacy_regression`.

현재 connector boundary에서는 private repository fixture를 sandbox filesystem으로 직접 materialize할 수 없으므로 Gate E 변경 이후 repository 전체 suite는 아직 실행하지 못했다.

따라서 현재 상태:

- Gate E: **implemented**;
- Gate F: **full repository regression pending**.

Gate F에서는 shared metric 추출 후에도 KFAC frozen baseline이 유지되는지, 그리고 volatility breakout이 Gate C tolerance 내에서 2,087개 expected equity row와 entry/liquidation/final-state assertion을 모두 만족하는지 확인해야 한다.

### 14.3 사용자 local Gate F pre-validation 및 Ruff cleanup

2026-09-20 KST, Ruff-only cleanup commit 적용 전 사용자가 repository 전체 suite를 실행하고 다음 결과를 제공했다.

```text
.................                                                                                                [100%]
17 passed in 0.22s
```

이 run에는 두 full regression test가 모두 포함되므로 cleanup 이전 Gate E implementation state에 대해 KFAC와 volatility-breakout financial baseline이 검증되었다.

이후 사용자가:

```text
python -m ruff check .
```

를 실행했고 financial semantics와 무관한 style violation 5개가 발견되었다.

- `UP035` 3건: `Sequence`를 `typing`이 아니라 `collections.abc`에서 import;
- `B008` 2건: function default argument에서 config dataclass instance 생성 금지.

수정 내용:

- `Sequence` import를 `collections.abc`로 이동;
- config default를 `None`으로 바꾸고 function 내부에서 immutable default config 생성.

Strategy formula, fee, signal, execution, sizing, equity, CAGR, MDD logic은 변경하지 않았다.

이 cleanup commit은 성공한 17-test run **이후** 적용되었으므로 Gate F를 최종 종료하려면 다음을 한 번 더 local에서 실행해야 한다.

```text
python -m pytest -q
python -m ruff check .
```

Acceptance condition: 17개 test 전부 통과 및 Ruff error 0건.

### 14.4 최종 Gate F validation

Ruff cleanup 변경을 pull한 뒤 사용자가 요구된 local check를 다시 실행하고 다음 결과를 제공했다.

```text
17 passed
All checks passed!
```

따라서 현재 Gate F acceptance condition을 모두 충족했다.

- pytest 17개 전부 통과;
- KFAC 및 volatility-breakout 두 full regression 모두 통과;
- shared metric 추출 이후에도 validated KFAC baseline 유지;
- volatility-breakout implementation이 verified `k=0.2` baseline 재현;
- Ruff error 0건.

사용자가 제공한 command output에는 exact local Git commit SHA가 포함되어 있지 않으므로 tested SHA를 독립적으로 capture했다고 주장하지 않는다.

### 14.5 Gate F 결론

**BTC volatility-breakout compatibility slice와 관련 KFAC shared-metric regression의 Gate F는 완료되었다.**

현재 validation 상태:

- KFAC financial compatibility: validated;
- BTC volatility-breakout `k=0.2` compatibility: validated;
- shared CAGR/MDD extraction: 두 migrated strategy에 대해 validated;
- lint quality gate: passed.

Intentional financial deviation은 도입하지 않았다. Deferred 상태인 execution realism, venue rule, project-wide precision policy는 이번 compatibility validation 범위 밖이다.

## 15. 인버스 ETF Gate C baseline capture

### 15.1 Reference identity

Legacy reference:
- revision: `7574aea6b09207b9704261338c3da10071d9cc95`;
- source notebook: `실험용/인버스 백테스트.ipynb`;
- notebook blob: `ede8eb5254d1026054d64c94becb3d3cd715b1b1`;
- selected cell: index 1, stored execution count `13`;
- notebook에 기록된 Python version: `3.7.11`.

Exact historical pandas/numpy version은 기록되어 있지 않아 unknown으로 남긴다.

### 15.2 Input identity 및 provenance

Archived source identity:
- `인버스 가격.csv`: blob `2df2fa794bb0ee34eb86d13ed203759c4561f1dc`, data row 2,317개;
- `KOSPI Small Sized 내역.csv`: blob `6da3c27db2a871725691c1ae7eafa5f485379787`, 2,691 row;
- `KOSDAQ Small 내역.csv`: blob `7c78ac287b8cc8dec6719483d5397dd47a3cab53`, 2,107 row;
- content-match KOSPI file `코인전략/코스피지수 내역.csv`: blob `26a0e70d9711d93e17ccfc0d3229cf34a9b5fa21`, 3,894 row.

Source가 참조하는 exact root-level KOSPI path는 archive에서 사용할 수 없다. Archived candidate content는 stored daily state와 final result를 전부 재현하므로 이번 baseline input으로 인정하지만, original path/file identity까지 동일했다고 주장하지 않는다.

네 series의 첫 400 row는 date mismatch가 0개이며 2022-09-30부터 2021-02-19까지를 포함한다. 따라서 301 trading row와 선택한 cell의 가장 긴 lookback을 모두 포괄한다.

### 15.3 Frozen deterministic fixture

`tests/fixtures/inverse_etf/` 아래에 생성:
- `input.csv`: 선택한 cell에 필요한 field만 포함한 400 aligned reverse-chronological normalized row;
- `expected_states.csv`: action, inverse open/close, cash, shares, equity, source-derived `HOLDINGLENGTH`를 포함한 301 chronological legacy state;
- `metadata.json`: legacy revision, blob identity, provenance limitation, date alignment, configuration, expected summary value.

Gate C에서는 production implementation이나 regression test를 추가하지 않는다. 이 fixture는 이후 Gate E implementation이 비교할 reference를 고정한다.

### 15.4 Reproduction comparison

Archived input으로 selected cell semantics를 독립적으로 재현했다.

결과:
- compared daily states: **301**;
- date mismatch: **0**;
- action mismatch: **0**;
- inverse open/close mismatch: **0**;
- cash mismatch: **0**;
- stock mismatch: **0**;
- POCKET mismatch: **0**.

Action count:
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

Notebook stored result와 정확히 일치한다.

### 15.5 Baseline interpretation boundary

이 baseline은 향후 defect 또는 intentional redesign으로 분류될 수 있는 동작까지 포함하여 **observed behavior**를 동결한다.
- nonstandard `PMA100` arithmetic;
- BUY condition의 same-day KOSPI-close look-ahead;
- date-key join이 아닌 row-index alignment;
- nonstandard `HOLDINGLENGTH` state;
- inverse open에 +/- KRW 5 또는 10 execution adjustment;
- 선택한 cell에서 비활성인 stop loss;
- explicit transaction fee 없음;
- final open position을 inverse close로 mark.

이 동작을 유지할지는 Gate C에서 결정하지 않는다.

### 15.6 Gate C 결론

**인버스 ETF backtest cell 1의 Gate C는 완료되었다.**

문서화한 input-content provenance limitation 아래에서 notebook stored 301-row state sequence와 final `POCKET=5,501,100 / OUTPUTRATE=10.022%`를 frozen legacy baseline으로 승격한다.

다음 단계는 Gate D migration classification이다.

## 16. 인버스 ETF Gate E implementation check

Gate E implementation:

- `src/stockexercise/inverse_etf.py`: inverse-ETF-specific compatibility core;
- `src/stockexercise/inverse_etf_csv.py`: chronology validation을 포함한 normalized CSV adapter;
- `tests/test_inverse_etf.py`: execution price, PMA100, look-ahead signal, legacy counter, input-window unit check;
- `tests/test_inverse_etf_csv.py`: CSV schema 및 chronology check;
- `tests/test_inverse_etf_regression.py`: frozen Gate C state fixture에 대한 full 301-row regression.

### 16.1 Implementation 중 실행한 check

새 core/adapter를 isolated local workspace에서 실행했다.

```text
8 passed in 0.07s
```

검증 범위:

- inverse open 5,000 경계의 BUY/SELL +/- KRW 5/10 behavior;
- exact anomalous PMA100 arithmetic;
- BUY condition이 current-day KOSPI close에 의존한다는 점;
- nonstandard legacy counter transition;
- compatibility window 최소 400 row;
- core의 strictly increasing/unique date validation;
- CSV adapter의 reverse-chronology normalization;
- required-column 및 non-monotonic-date rejection.

Python bytecode compile도 통과했다.

```text
python -m compileall -q src tests
PASS
```

새 파일에 대해 repository Ruff limit인 100자를 넘는 line이 없는 것도 확인했다.

현재 sandbox에는 `ruff` module이 설치되어 있지 않아 Ruff 자체는 실행하지 못했다.

### 16.2 Frozen-state reproduction check

Repository write 전 implementation formula를 committed Gate C fixture에 대해 독립 계산했다. 다음 항목 전체에서 **301/301 mismatch 0건**이었다.

- Date;
- Action;
- InverseOpen;
- InverseClose;
- Cash;
- Stock;
- Pocket;
- HoldingLength / legacy counter.

Action count:

- BUY 88;
- SELL 44;
- HOLD 169.

Final state:

```text
CASH       = 1,650
STOCK      = 1,010
POCKET     = 5,501,100
OUTPUTRATE = 10.022%
```

이는 implementation을 지지하는 evidence이지만 committed Python full-regression test 실행을 대체하지는 않는다.

### 16.3 Gate E 결론 및 Gate F boundary

**인버스 ETF compatibility slice의 Gate E는 implemented 상태다.**

Shared execution/accounting engine이나 generic multi-series alignment abstraction은 도입하지 않았다.

Historical pre-Gate-F note: Gate E 종료 시점에는 complete repository suite를 아직 실행하지 않은 상태였다. 당시 요구된 command는:

```text
python -m pytest -q
python -m ruff check .
```

였다. 해당 acceptance condition은 이후 section 16.4-16.5에서 충족되었다.

### 16.4 최종 Gate F validation

Gate E 변경을 pull한 뒤 사용자가 current main 전체 check를 실행하고 다음 결과를 제공했다.

```text
.......................... [100%]
26 passed in 0.24s
```

그리고:

```text
All checks passed!
```

따라서 Gate F acceptance condition을 충족했다.

- pytest 26개 전부 함께 통과;
- 새 inverse ETF 301-row full regression 통과;
- 기존 KFAC full regression 계속 통과;
- 기존 BTC volatility-breakout full regression 계속 통과;
- 이전 migration slice에 regression 없음;
- Ruff error 0건.

사용자가 제공한 command output에는 exact local tested Git commit SHA가 포함되어 있지 않으므로 tested SHA를 independently captured했다고 주장하지 않는다.

### 16.5 Gate F 결론

**인버스 ETF compatibility slice의 Gate F는 완료되었다.**

현재 validated compatibility evidence:

- inverse frozen daily state 301/301 재현;
- BUY 88 / SELL 44 / HOLD 169;
- final cash `1,650`;
- final stock `1,010`;
- final POCKET `5,501,100`;
- final OUTPUTRATE `10.022%`;
- KFAC 및 BTC volatility-breakout regression green 유지;
- Ruff quality gate 통과.

Intentional financial deviation은 도입하지 않았다. Corrected PMA100, causal timing, true holding duration, canonical execution-cost policy는 계속 deferred 상태다.

## 17. 양방향 breakout Gate C source-derived baseline

### 17.1 Reference identity

이번 baseline은 **source-derived**이며 notebook-output-derived가 아니다.

- legacy revision: `7574aea6b09207b9704261338c3da10071d9cc95`;
- notebook: `실험용/양방향백테스트_코드만.ipynb`;
- notebook blob: `31774e802c08c2796470c210c789a31382d8a723`;
- selected cell: index 0;
- stored notebook output: 없음;
- exact source input: `실험용/코스피지수 내역20040102-20230125실험용.csv`;
- source input blob: `35cb1c161aa63908c57bd2bf26bb1012c649f686`.

### 17.2 Frozen fixture

`tests/fixtures/bidirectional_breakout/` 아래에 생성:

- `input.csv`: selected leverage/inverse OHLC와 date만 포함한 normalized 4,717 row;
- `expected_states.csv`: pre-state, liquidation budget, target, breakout flag, selected entry price, cash, 두 position quantity, equity를 포함한 4,717 literal source-semantic state;
- `metadata.json`: provenance, source environment, config, expected summary, ambiguity, source-derived-baseline label.

### 17.3 Expected baseline summary

Frozen branch count:

- LONG: **1,782**;
- INVERSE: **2,903**;
- FLAT: **30**;
- SKIP: **2**;
- leverage+inverse simultaneous breakout: **48**.

2023-01-25 frozen final state:

```text
Action         = INVERSE
Cash           = 604,051,285
Long shares    = 0
Inverse shares = 1,727,975,937,060,071,113,995,967,840,000,000
Equity         = 1,909,413,410,451,378,580,965,544,463,804,051,285
Legacy MDD     = -38.78%
Legacy CAGR    ≈ 2,315,563,506,357,038  (source exponent 1/2.01 사용 ratio)
```

매우 큰 값은 synthetic product series와 repeated all-in compounding의 frozen source behavior이며 경제적으로 realistic하다는 뜻이 아니다.

### 17.4 Decimal context dependency

Notebook 전체에서 Python `decimal` context를 override하지 않으므로 default precision **28**이 selected-cell runtime semantics의 일부다.

Account value가 28 significant digit를 넘으면 실제 결과에 영향을 준다. Exact integer floor와 `int(Decimal(budget)/Decimal(price))`의 최초 divergence는 **2018-05-30**이다.

```text
budget              = 263877042301381050781692592621
entry price         = 1825
exact integer floor = 144590160165140301798187721
Decimal(prec=28)    = 144590160165140301798187722
```

이 rounding-up으로 negative residual cash가 발생할 수 있으며 frozen run에는 **431건**이 존재한다. 따라서 future compatibility implementation에서 이를 exact integer division으로 조용히 교체하면 안 된다.

### 17.5 Interpretation boundary

Baseline은 다음 observed source behavior를 옳다고 승인하지 않고 그대로 동결한다.

- populated 모든 row에서 inverse high < inverse low;
- 따라서 inverse previous-day range가 항상 음수;
- exact current-day low liquidation 후 same-day re-entry 가능;
- simultaneous trigger 48건 모두 LONG priority;
- `Decimal(float)` / precision-28 arithmetic;
- 2004-2023 active input에도 source CAGR year constant `2.01`;
- final forced liquidation 없음.

### 17.6 Gate C 결론

**양방향 leverage/inverse breakout cell 0의 Gate C는 완료되었다.**

Deterministic source-derived characterization baseline을 고정했다. Stored notebook output이 없으므로 historical notebook output을 재현했다고 주장하지 않는다. 다음 단계는 Gate D migration classification이다.

## 18. 양방향 breakout Gate E implementation check

Implemented:
- `src/stockexercise/bidirectional_breakout.py`;
- `src/stockexercise/bidirectional_breakout_csv.py`;
- `tests/test_bidirectional_breakout.py`;
- `tests/test_bidirectional_breakout_csv.py`;
- `tests/test_bidirectional_breakout_regression.py`.

Focused test는 negative inverse-range arithmetic, simultaneous-trigger LONG
priority, Decimal precision-28 divergence, negative cash, entry-price semantics,
current-day-low liquidation, active-row validation, CSV schema/date handling을
검증한다.

Full regression은 committed state 4,717개 전체를
`expected_states.csv`와 비교한다.

Post-commit static inspection에서 새 파일의 maximum line length는 92였고
repository limit 100을 넘는 line은 없었다.

Gate F는 아직 pending이다. Current main에서:

```text
python -m pytest -q
python -m ruff check .
```

를 실행해야 한다. 기존 26개와 새 bidirectional test 11개가 함께 통과해야 하며,
4,717 state, LONG-priority tie 48건, negative cash 431건, final state,
MDD `-38.78%`, legacy CAGR가 exact regression boundary다.

### 18.4 첫 Gate F 실행 — focused-test fixture 수정

Gate E 이후 사용자의 첫 full pytest 결과:

```text
1 failed, 36 passed in 0.53s
```

유일한 failure는 `test_precision_rounding_can_produce_negative_cash`였다.

Diagnosis:
- production/full-regression behavior가 반박된 것은 아니다;
- 4,717-row full regression과 `negative_cash_events == 431` assertion은 통과했다;
- unit test가 **최초 Decimal quantity divergence**인 2018-05-30 row에서
  residual cash도 음수일 것이라고 잘못 가정했다;
- 해당 row의 실제 residual cash는 `+21`이다.

Frozen fixture에서 첫 실제 negative-cash event는 **2018-06-29**이다.

```text
budget      = 425291690683977096552347861009
entry price = 2006
shares      = 212009815894305631382027847
cash        = -91
```

Focused test를 이 실제 첫 negative-cash 사례로 수정했다.
Production code와 Gate C baseline은 변경하지 않았다.

수정 commit을 pull한 뒤 pytest를 다시 실행하고 Ruff까지 통과하기 전에는
Gate F를 완료로 보지 않는다.

### 18.5 최종 Gate F validation

Ruff remediation commit을 pull한 뒤 사용자가 current main 전체 quality gate를
다시 실행했다.

```text
..................................... [100%]
37 passed in 0.43s
```

```text
All checks passed!
```

따라서 네 번째 slice의 Gate F acceptance condition을 충족했다.

- pytest 37개 전부 함께 통과;
- bidirectional 4,717-row source-derived full regression 통과;
- 기존 KFAC, BTC volatility-breakout, inverse ETF, shared metric regression
  모두 green 유지;
- Decimal precision-28 compatibility, negative cash 431건,
  simultaneous-trigger priority, final state, legacy MDD, legacy CAGR assertion
  모두 suite 안에서 통과;
- Ruff finding 0건.

사용자가 제공한 command output에는 exact local tested Git SHA가 포함되어 있지
않으므로 tested revision을 independently captured했다고 주장하지 않는다.

### 18.6 Gate F 결론

**양방향 leverage/inverse breakout cell 0의 Gate F는 완료되었다.**

Gate F remediation 중 production logic이나 Gate C fixture는 변경하지 않았다.
수정된 것은 잘못 선택한 focused-test example과 Ruff import formatting뿐이다.

다음 단계는 Gate G documentation and handoff다.

### 18.7 Gate G handoff 상태

**네 번째 bidirectional compatibility slice는 Gate G까지 완료되었다.**

Gate G에서는 validated financial behavior를 변경하지 않는다. Canonical project
status, architecture, data flow, assumption, migration inventory, handoff record를
최종 Gate F 결과와 일치시켰다.

```text
37 passed in 0.43s
All checks passed!
```

다음 target은 `실험용/달러+퀀트 백테스트_코드만.ipynb` code cell 0의
deterministic fixed-50:50 quant/USD monthly-rebalancing path다. 다섯 번째
target에 대한 validation/compatibility claim은 아직 없다.


## 19. USD/quant 50:50 Gate C source-derived baseline

### 19.1 Reference identity

이번 baseline은 **source-derived**이며 notebook-output-derived가 아니다.

- legacy revision: `7574aea6b09207b9704261338c3da10071d9cc95`;
- notebook: `실험용/달러+퀀트 백테스트_코드만.ipynb`;
- notebook blob: `f827e2fdca8529faef499d22dad306a84e586b92`;
- selected cell: index 0;
- notebook에 기록된 Python version: `3.7.11`;
- stored notebook output: 없음;
- FX source: `실험용/원달러환율.csv`, blob
  `6c036dc264b5cb1f65f0885c9fffc861a2afed73`;
- quant-account source: `실험용/2500거래내역.csv`, blob
  `8688993278a5ad071c5ee1ab203653202b7ee11a`.

Historical pandas version은 기록되어 있지 않으므로 historical environment를
재구성했다고 주장하지 않는다.

### 19.2 Frozen fixture

`tests/fixtures/usd_quant_50_50/` 아래에 생성했다.

| Fixture | Rows | Git blob SHA | SHA-256 |
|---|---:|---|---|
| `fx_input.csv` | 4,117 | `69a6850eb89723eceac20e3656b1a2a26a4be87d` | `eb369d27d8024be771ebf1a4835bbb96bfddaa5ea4bb956fe5a6ab0e76c694e4` |
| `quant_input.csv` | 3,897 | `89784b81f71556fa75976b5b75c0326b300d5903` | `9ea858ddd9cbc22cc9655244522b2b6dd398a26935d8b8c70d6a86b81b406da5` |
| `expected_states.csv` | 3,897 | `6c117d911df6920e4aeb8d28df7a9fb784dde18d` | `c27f0d761aeb0be39a4c7988063881ea74d49c6c5fa379969381ea023ccee0c3` |
| `metadata.json` | — | `e9456cba430b8aca71a6b5277805a1af8789732a` | provenance/config/expected summary |

Normalized FX fixture는 selected cell 0이 실제 소비하는 `Date`, `Open`,
`Close`만 보존한다. Normalized quant fixture는 `Date`, `TotalAsset`만
보존한다. Archived `남은 현금`은 Gate B에서 `TDC`에 할당된 뒤 실제로
사용되지 않음이 확인되었으므로 포함하지 않는다.

FX fixture는 quant-account date가 아닌 220 date를 포함한 source 4,117 row
전체를 의도적으로 보존한다. State path는 source와 동일하게 quant-account
3,897 date가 drive하며 interpolation/forward-fill은 하지 않는다.

### 19.3 Frozen state contract

`expected_states.csv`는 quant-account date마다 다음 state를 한 row로 고정한다.

- `Date`;
- `Event`;
- `USDTradeQty`;
- quant sleeve `SMA`;
- FX sleeve `DMA`;
- residual KRW `ResidualKRW`;
- integer USD holding `USDHoldings`;
- total `Asset`;
- `RunningPeak`;
- `WorstMDDPercent`.

Frozen event count:

- `INIT`: **1**;
- `FX_INIT_BUY`: **1**;
- `REBAL_BUY_USD`: **123**;
- `REBAL_SELL_USD`: **66**;
- `HOLD`: **3,706**;
- total month-transition rebalance: **189**.

### 19.4 Frozen expected summary

2022-10-07 final state:

```text
SMA              = 436,851,266 KRW
DMA              = 428,638,384 KRW
Residual KRW     = -224,341.87842994693
USD holdings     = 302,974
Asset            = 865,489,650 KRW
Running peak     = 879,502,375 KRW
Running peak day = 2022-08-26
Legacy MDD       = -6.35%
Legacy CAGR      ≈ 0.19831727297872437
```

최초 negative residual-KRW state는 2008-12-01이며 약
`-1,842.1806999965484` KRW다. Frozen path에는 negative residual KRW row가
**2,188개** 있다.

Worst running-peak drawdown `-6.35%`는 2008-10-14에 처음 도달한다.

### 19.5 Reproducibility 및 comparison boundary

Exact archived blob과 literal selected-cell state transition에서 fixture를
재생성한 뒤 committed `main`에서 다시 읽었다. Re-read row count와 SHA-256은
생성 시 값과 모두 정확히 일치했다.

추가 frozen-state check로 committed normalized FX/quant fixture를 다시 읽어
selected-cell transition을 3,897 quant row 전체에 독립적으로 replay했다.
Committed `expected_states.csv` 3,897 row 전부 **mismatch 0건**으로 일치했으며
event count, negative residual-KRW 2,188 row, final state, running peak, MDD도
일치했다.

Event/integer field는 exact comparison이 가능하다. `ResidualKRW`와
2007-01-03의 pre-truncation `DMA`/total asset에는 source binary64
floating-point value가 포함된다. 따라서 future executable regression은
event/integer field를 exact 비교하고 floating field는 명시적으로 정당화한
tight tolerance를 사용해야 한다. Source path를 decimal 또는 exact-rational
accounting으로 조용히 변경해서는 안 된다.

Selected cell은 deterministic하므로 random seed는 필요하지 않다.

### 19.6 Interpretation boundary

이 baseline은 characterization evidence를 고정할 뿐 migration semantics를
승인하지 않는다.

특히:

- negative residual KRW는 observed behavior로 고정하지만 correct로 승인하지 않음;
- source integer truncation도 고정하지만 compatibility classification은 아직 없음;
- exact month-transition/rebalance timing은 Gate D 판단 대상;
- hard-coded `15.76` source CAGR reporting도 Gate D 판단 대상;
- 이 단일 portfolio 사례만으로 generic portfolio, execution, FX-accounting,
  rebalancing abstraction을 정당화하지 않음.

### 19.7 Gate C 결론

**Fixed 50:50 quant/USD monthly-rebalancing cell 0의 Gate C는 완료되었다.**

Stable source identity, normalized input, fixture Git blob identity, SHA-256,
3,897-row 전체 expected state path, expected summary metric을 포함한
deterministic source-derived characterization baseline을 고정했다.

Selected cell 0에는 stored output이 없으므로 historical notebook output을
재현했다고 주장하지 않는다. 이후 Gate D migration classification도 완료했으며
승인된 decision의 canonical owner는 `docs/migration/migration-map.ko.md`다.
현재 다음 active stage는 Gate E다.


## 20. USD/quant 50:50 Gate E implementation check

Implemented:

- `src/stockexercise/usd_quant_50_50.py`;
- `src/stockexercise/usd_quant_50_50_csv.py`;
- `tests/test_usd_quant_50_50.py`;
- `tests/test_usd_quant_50_50_csv.py`;
- `tests/test_usd_quant_50_50_regression.py`.

Implementation은 Gate D compatibility boundary를 따른다. Brittle string month
parsing은 parsed calendar month change로 교체하되 financial state arithmetic,
quant-driven alignment, FX buy/sell formula, binary64 residual KRW, negative
residual row, integer truncation, explicit legacy CAGR는 보존한다.

### 20.1 현재 sandbox에서 실행한 validation

Focused implementation test:

```text
12 passed in 0.04s
```

추가 check:

- 새 production/test file `py_compile` 통과;
- repository Ruff limit 100을 넘는 새 line 없음;
- committed implementation/test blob SHA 5개가 local validated source와 일치;
- committed Gate C normalized input을 date-aware implementation semantics로
  독립 replay하여 frozen expected state **3,897 / 3,897 mismatch 0건**;
- USD-buy 123 / USD-sell 66 / negative residual 2,188 row, final asset
  `865,489,650`, running peak `879,502,375`, MDD `-6.35%` 유지.

### 20.2 Complete-suite boundary

현재 sandbox에서는 complete current repository pytest suite와 Ruff를
**실행하지 못했다**.

이유:

- private repository의 complete checkout이 sandbox에 없음;
- pytest는 설치되어 있지만 Ruff는 없음;
- network가 차단되어 있으며 `pip install ruff` 시도도 name-resolution/network
  failure로 실패.

따라서 현재 상태는 **Gate E implemented**이며 Gate F validated가 아니다.
Complete current-main checkout에서 필요한 Gate F command:

```text
python -m pytest -q
python -m ruff check .
```

새 3,897-row regression을 포함하여 두 command가 함께 통과하기 전까지 Gate F는
pending으로 유지한다.


## 21. USD/quant 50:50 Gate F complete-repository validation

사용자가 complete current `main`에서 Gate E implementation 이후 local
validation을 실행했고 다음 결과를 제공했다.

```text
..................................................                                                               [100%]
50 passed in 1.07s
All checks passed!
```

해석:

- complete pytest suite: **PASS**;
- total test: **50**;
- Ruff: **PASS**;
- committed fifth-slice 3,897-row regression이 passing repository suite에 포함됨;
- tolerance 완화나 production semantics 변경 없이 통과.

**Gate F를 validated로 종료한다.**

Gate E implementation, Gate C baseline, Gate D migration decision, canonical
documentation이 동기화되어 있으므로 다섯 번째 slice도 **Gate G까지 완료**한다.


## 22. KODEX 반도체 ETF volatility-breakout Gate C baseline

Notebook cell 2, full-period KODEX 반도체 ETF `k=0.2`의 Gate C baseline을
capture했다.

### 22.1 Source identity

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

Cell 1 stored execution은 `KeyboardInterrupt`로 끝나므로 baseline source로
사용하지 않는다. Literal cell-2 ETF semantics가 full-period archived Asset
전체를 정확히 재현한다.

### 22.2 Frozen renewal fixture

```text
tests/fixtures/etf_volatility_breakout/input.csv
tests/fixtures/etf_volatility_breakout/expected_states.csv
tests/fixtures/etf_volatility_breakout/metadata.json
```

Stable identity:

| Fixture | Rows | Git blob SHA | SHA-256 |
|---|---:|---|---|
| `input.csv` | 4,181 | `d4a6a56c19a94a22a38f7832feccb3b0c3864ef2` | `414f70752fa8e3d52ff440998ee12ccb0f61c7552961cfdd92fcdcbdf92da16c` |
| `expected_states.csv` | 4,181 | `9fd5d36b56eb4771174a990077bd5e8149bb44f6` | `1d6e500c7e792fafe5c44c8d7e9ef2cbd776cd00daaeb915caf7abf88ccef664` |

`metadata.json`에는 source identity, config, numerical semantics,
historical-output relation, event count, final state를 기록했다.

### 22.3 Frozen input contract

`input.csv`:

```text
Date,Open,High,Low,Close
```

Verified source integrity:

- data row 4,181;
- range 2006-06-27~2023-05-25;
- strictly increasing date;
- duplicate date 0;
- source workbook Date/Open/High/Low/Close/Volume missing 0;
- zero Open/High/Low/Close row 0.

Volume은 source workbook에 존재하지만 selected strategy path가 소비하지 않으므로
normalized fixture에는 넣지 않았다.

### 22.4 Frozen state contract

`expected_states.csv`는 각 row의 다음 상태를 고정한다.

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

Event count:

```text
INIT          2
HOLD_CASH   641
ENTRY       980
EXIT_ONLY   979
EXIT_REENTRY 1579
```

추가 path total:

- 전체 entry 2,559;
- actual held-position exit 2,558;
- same-row exit/re-entry 1,579;
- held-position `open == high` two-tick penalty exit 493.

### 22.5 Frozen parameter 및 numerical semantics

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

Inspected source는 fee-adjusted entry/sizing expression에 `Decimal`을 사용하고,
liquidation fee expression은 Python binary64 float를 거친 뒤 integer
truncation한다. Python `int` truncation semantics도 characterized path에
포함한다.

Historical Python/package version은 legacy artifact에 기록되어 있지 않다.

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

Archived output workbook의 4,181 Asset 값은 literal cell-2 replay와
**mismatch 0건**이다. Broadcast CAGR/MDD도 replay final metric과 일치한다.

### 22.7 Post-commit fixture verification

Fixture 생성 후 current `main`에서 다시 읽어 검증했다.

- `input.csv` SHA-256 == metadata;
- `expected_states.csv` SHA-256 == metadata;
- 두 파일 모두 정확히 4,181 data row;
- event count == metadata;
- final date/cash/holdings/Asset/running peak/MDD == metadata.

### 22.8 Gate C 결론

**Gate C baseline capture 및 verification 완료.**

이는 baseline/evidence claim이며 renewal implementation compatibility claim이
아니다. Gate D migration classification은 pending이다.


## 23. ETF volatility-breakout Gate E implementation check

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

### 23.1 현재 sandbox focused validation

```text
10 passed in 0.10s
```

추가 check:

- 새 production module과 regression test `py_compile` 통과;
- repository Ruff line-length limit 100을 넘는 새 Python line 없음;
- committed implementation/test Git blob SHA 5개가 local validated source와
  정확히 일치.

Focused coverage:

- ETF 5-KRW grid boundary;
- first frozen KODEX entry state;
- non-zero fee-adjusted Decimal entry-price behavior;
- strict trigger equality;
- whole-share sizing;
- ordinary exit/re-entry;
- `open == high` two-tick penalty;
- zero-open position preservation;
- final open-position behavior;
- invalid config/non-monotonic input;
- CSV required field/parsing/date ordering/zero-open support.

### 23.2 Full regression test 추가

`tests/test_etf_volatility_breakout_regression.py`는 Gate C 4,181-row state
fixture의 모든 field를 renewed core와 exact 비교한다.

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

또한 frozen event count, penalty exit 493건, final cash/holdings/Asset/running
peak/MDD, legacy CAGR, buy-and-hold CAGR를 검증한다.

### 23.3 Complete-suite boundary

현재 sandbox에서는 complete current repository pytest suite와 Ruff를
**실행하지 못했다**.

이유:

- private repository 전체 checkout이 sandbox에 없음;
- 현재 Python environment에 Ruff가 설치되어 있지 않음.

따라서 현재 상태는 **Gate E implemented**이며 Gate F validated가 아니다.
Complete current-main checkout에서 필요한 Gate F command:

```text
python -m pytest -q
python -m ruff check .
```


## 24. ETF volatility-breakout Gate F complete-repository validation

Gate E 이후 complete current `main`에서 사용자가 실행한 local validation:

```text
.............................................................                                                    [100%]
61 passed in 1.07s
All checks passed!
```

해석:

- complete pytest suite: **PASS**;
- total test: **61**;
- Ruff: **PASS**;
- committed 4,181-row ETF full regression 포함;
- tolerance 완화 없음;
- Gate C fixture 또는 production financial semantics 변경 없음.

**Gate F를 validated로 종료한다.**

Implementation, regression evidence, canonical documentation, handoff가
동기화되었으므로 여섯 번째 slice를 **Gate G까지 완료**한다.

## 25. TradingView strategy-4 accounting/analytics Gate C baseline

### 25.1 Source identity 및 baseline boundary

Legacy reference:

- revision: `7574aea6b09207b9704261338c3da10071d9cc95`;
- workbook blob: `be5bf1eb8adee98c7631a3699bf185817196ec94`;
- CSV export blob: `e15650689d0226167b08debc5b2fd92cdc282ee4`.

검증된 baseline은 stored daily account state에서 시작한다. Upstream signal
generation, exact execution-price sourcing, position sizing을 재현했다는 claim은
하지 않는다.

### 25.2 Frozen fixture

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
| `metadata.json` | n/a | `2f4af6e794ed79524c84946dfff9869d81a8ca4b` | provenance/contract metadata 기록 |

Source workbook에는 2023-05-31까지 연속된 2,342개 calendar date가 있다.
Baseline은 2023-02-15까지 2,237 active row를 freeze하며, 뒤의 date-only
105 row는 metadata에 기록한다.

### 25.3 Frozen state 및 event count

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

Frozen input state는 다음 식으로 stored analytics를 재현한다.

```text
Asset                 = Cash + BTC * BTCPrice
RunningPeak           = running MAX(Asset)
DrawdownPercent       = 100 * (Asset - RunningPeak) / RunningPeak
RunningMDDPercent     = running MIN(DrawdownPercent)
```

2,237 active row 전체 최대 absolute residual:

| Field | Maximum residual |
|---|---:|
| Asset | `7.28e-12` |
| RunningPeak | `0` |
| DrawdownPercent | `4.98e-10` |
| RunningMDDPercent | `4.72e-10` |

Workbook과 CSV export도 2,342개 날짜 전체에서 대조했다. Date mismatch 0,
action 위치 mismatch 0, material numeric C-J mismatch 0이다.

### 25.5 Legacy CAGR boundary

Observed workbook CAGR:

```text
0.8417149507
```

Observed formula:

```text
(F2236 / F2)^(1 / 6.01) - 1
```

마지막 active 2023-02-15 Asset이 아니라 2023-02-13 Asset을 참조하며,
annualization 기간도 hard-code한다. Gate C는 이 값/formula를 legacy reporting
evidence로만 freeze하며 renewal CAGR convention으로 승인하지 않는다.

### 25.6 Gate C 결론

**Gate C baseline capture 및 verification 완료.**

Renewal implementation compatibility claim은 하지 않는다. Gate D에서 어떤
analytics semantics를 preserve/fix/redesign/defer할지 결정하고, 복원되지 않은
upstream signal/execution boundary를 명시적으로 유지해야 한다.

## 26. TradingView strategy-4 Gate E implementation check

Implemented:

- `src/stockexercise/tradingview_strategy4_analytics.py`;
- `src/stockexercise/tradingview_strategy4_analytics_csv.py`;
- `tests/test_tradingview_strategy4_analytics.py`;
- `tests/test_tradingview_strategy4_analytics_csv.py`;
- `tests/test_tradingview_strategy4_analytics_regression.py`.

### 26.1 Focused validation

새 core와 CSV adapter에 대해 실행:

```text
8 passed in 0.06s
```

추가 local check:

- production module 2개와 새 test module 3개 `py_compile` 통과;
- repository 100-character line limit 초과 새 Python line 0;
- 현재 sandbox에는 Ruff module이 설치되어 있지 않아 Ruff 자체는 실행하지 못함.

### 26.2 Full 2,237-row regression acceptance replay

Committed Gate C fixture를 Gate-D-approved formula로 독립 replay했다.

결과:

```text
rows                  2,237
mismatch rows             0
LONG                    172
CLOSE                   171
NONE                  1,894
```

최대 absolute residual:

| Field | Residual |
|---|---:|
| Asset | `7.28e-12` |
| RunningPeak | `7.28e-12` |
| DrawdownPercent | `4.97e-10` |
| RunningMDDPercent | `4.72e-10` |

모든 row-level 값이 사전에 고정한
`pytest.approx(rel=0, abs=1e-9)` contract를 만족한다.

Corrected canonical CAGR:

```text
0.8203877816202603
```

Gate D target 대비 residual은 `0`이며 `abs=1e-12` contract를 만족한다.

Final frozen state:

```text
Date                  2023-02-15
Event                 LONG
Asset                 39,224.196
RunningPeak           48,501.04
RunningMDDPercent     -39.3124889693087
```

Committed
`tests/test_tradingview_strategy4_analytics_regression.py`도 동일한 2,237-row
acceptance contract를 encode한다.

### 26.3 Complete-suite boundary

현재 environment에서는 complete repository pytest와 Ruff를 실행하지 못했다.

따라서:

- Gate E implementation 완료;
- focused validation 및 independent full-fixture replay 통과;
- Gate F complete-repository validation은 pending.

Complete current checkout에서 필요한 Gate F command:

```text
python -m pytest -q
python -m ruff check .
```

## 27. TradingView strategy-4 Gate F complete-repository validation

Complete Gate E checkout에서 사용자 local validation:

```text
......................................................................                                           [100%]
70 passed in 1.04s
All checks passed!
```

해석:

- complete pytest suite: **PASS**;
- total tests: **70**;
- Ruff: **PASS**;
- committed 2,237-row TradingView strategy-4 regression test 포함;
- tolerance 완화 없음;
- Gate C fixture 수정 없음;
- Gate E 이후 production financial-semantic change 필요 없음.

Complete-suite 결과는 Gate D/Gate E boundary를 확인한다.

- row Asset / RunningPeak / DrawdownPercent / RunningMDDPercent는 사전 고정한
  `abs=1e-9` tolerance 안에서 frozen Gate C baseline과 compatibility 유지;
- canonical renewal CAGR는 intentional corrected
  `0.8203877816202603` 유지;
- stale legacy CAGR `0.8417149507`은 evidence로만 유지;
- upstream TradingView signal/execution/fee/sizing compatibility는 계속
  명시적으로 미주장/deferred.

**Gate F validated.**

Implementation, regression evidence, canonical documentation, handoff를
synchronize했으므로 일곱 번째 migration slice는 **Gate G까지 완료**다.


## 28. Upbit fixed-return risk-management Gate C baseline

### 28.1 Source identity와 scope

Legacy reference:

- revision: `7574aea6b09207b9704261338c3da10071d9cc95`;
- notebook: `코인전략/트레이딩뷰 업비트 비트코인 전략.ipynb`;
- notebook blob: `f4512a46d810cf476b3e4f6f84a95cbecbb17926`;
- selected cells: 6, 7, 9, 13, 14, 15.

Baseline은 fixed-return `Kriskmanagement` transformation만 포함한다.
Notebook의 별도 64-return experiment, stale-variable `MDD(B)` output, random
simulation, plot, 65개 embedded return의 historical provenance에 대한
unsupported claim은 제외한다.

Cell 15가 cell 7의 `var` helper를 호출하므로 cell 7도 정확한 dependency
chain에 포함된다. 이는 해당 helper를 생략했던 Gate B의 축약 chain을 정정한다.

### 28.2 Frozen fixture

```text
tests/fixtures/upbit_risk_management/input_returns.csv
tests/fixtures/upbit_risk_management/expected_states.csv
tests/fixtures/upbit_risk_management/metadata.json
```

| Fixture | Rows | Git blob | SHA-256 |
|---|---:|---|---|
| `input_returns.csv` | 65 | `4cf3adc683c71b4e2791aefb824e76251f291ec9` | `ac74414ec1089a0c9439f54aba2c97cbf5d86068e74fc100d0f5c6bcba1b54c9` |
| `expected_states.csv` | 66 | `61ce6378bb88a6f3337aab9284123cad668aa95b` | `54b3f9716415dd7c694a80b6a64605993fd4870306a1019cce1ea93e5d53e6f6` |
| `metadata.json` | n/a | `f24b4ce750178122d53fff9c1d923e50b0bcc1f4` | provenance 및 comparison contract |

Input에는 date나 symbol field가 없다. Sequence order가 유일하게 명시된
ordering이다. Historical Python/NumPy version과 embedded return sequence의
provenance는 미확인이다.

### 28.3 Frozen state transition

Initial state:

```text
Cash         0.5
Invested     0.5
TotalAccount 1.0
```

65개 observation의 branch count:

```text
GrossReturn >= 1 : 38 rows
GrossReturn <  1 : 27 rows
```

Fixture는 initial state를 포함한 66 state와 인접 state에서 계산한 65 managed
gross return을 모두 freeze한다.

Final state:

```text
Step                 65
Cash                 5.772139005015864
Invested            22.378562058401503
TotalAccount        28.150701063417365
ManagedGrossReturn   1.5225692750450512
```

### 28.4 Stored-output comparison

선택한 source semantics를 independent replay한 결과:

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

Binary64 replay에서는 stored value를 exact하게 재현했다. 별도 Python 3.13.5 /
NumPy 2.3.5 check에서는 다음 값이 나왔다.

```text
0.14927252104811037
absolute difference = 2.7755575615628914e-17
```

이 last-bit 차이는 environment/math-library sensitivity로 기록한다. Frozen
state path와 managed-return path의 exact match에는 영향을 주지 않는다.

### 28.5 Gate C 결론

**Gate C baseline capture 및 verification 완료.**

이 baseline은 선택한 transformation의 numerical/behavioral evidence만
확립한다. Historical trade provenance, Upbit execution model, project-wide
portfolio/risk-management abstraction을 입증하지 않는다.

Implementation 전에 Gate D에서 state transition, embedded input boundary,
helper statistic, 제외한 stale notebook behavior를 classification해야 한다.

## 29. Upbit fixed-return risk-management Gate E implementation check

Gate E implementation file:

```text
src/stockexercise/upbit_risk_management.py
src/stockexercise/upbit_risk_management_csv.py
tests/test_upbit_risk_management.py
tests/test_upbit_risk_management_csv.py
tests/test_upbit_risk_management_regression.py
```

### 29.1 Independent full-fixture replay

Committed Gate C input/expected-state fixture를 Gate E에서 승인한 equation으로
독립 replay했다.

결과:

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

Replayed population standard deviation은 stored
`0.14927252104811034`에 대해 Gate D에서 사전 고정한 `abs=1e-15`
contract 안에 있다. 이미 확인한 cross-environment last-bit variation은 이
tolerance보다 충분히 작다.

### 29.2 Static implementation check

- 새 source/test 5개 파일 모두 commit됨;
- 새 Python file의 observed maximum line length는 88자로 repository Ruff
  100-character limit 이내;
- regression test가 fixed 65-input / 66-state / 65-managed-return contract,
  exact 38/27 branch count, frozen final state, predeclared population-standard-
  deviation tolerance를 encode함;
- Gate C fixture 변경 없음;
- 새 runtime dependency 추가 없음.

### 29.3 Complete-suite boundary

현재 connector environment에서는 complete repository pytest와 Ruff를
**실행하지 않았다**. 따라서:

- Gate E implementation은 존재함;
- independent fixture replay mismatch 0으로 통과;
- committed focused/CSV/regression test 존재;
- Gate F complete-repository validation은 pending.

Complete checkout에서 필요한 Gate F command:

```text
python -m pytest -q
python -m ruff check .
```

## 30. Upbit fixed-return risk-management Gate F complete-repository validation

Complete Gate E checkout에서 사용자가 수행한 local validation:

```text
............................................................................... [100%]
79 passed in 1.14s
All checks passed!
```

해석:

- complete pytest suite: **PASS**;
- total tests: **79**;
- Ruff: **PASS**;
- committed Upbit risk-management focused test, CSV-adapter test, full fixture
  regression test가 passing suite에 포함됨;
- Gate C fixture 변경 없음;
- regression tolerance 완화 없음;
- Gate E 이후 production state-transition semantic 변경 필요 없음.

Complete-suite 결과는 Gate D/Gate E compatibility boundary를 확인한다.

- fixed 65-input / 66-state / 65-managed-return path는 frozen Gate C evidence와
  계속 compatible함;
- branch count는 38 non-negative / 27 negative 유지;
- final state는
  `Cash=5.772139005015864`,
  `Invested=22.378562058401503`,
  `TotalAccount=28.150701063417365` 유지;
- historical trade provenance, stale cell-24 MDD, generic
  risk-management/portfolio abstraction은 명시적으로 compatibility claim 밖.

**Gate F를 validated 처리한다.**

Implementation, regression evidence, canonical documentation, handoff가
동기화되었으므로 여덟 번째 migration slice를 **Gate G까지 완료**한다.



## 31. Domestic-equity fundamental factors Gate C baseline

Reference evidence: legacy revision `7574aea6b09207b9704261338c3da10071d9cc95`; `실험용/Values.py` blob `d698d0352b13e13715ad230f1ea41cfcee2f283a`; selected naver KOSPI notebook-family evidence에는 `stock program_ver_naver007KOSPI.ipynb` blob `3e7daaac24717725e0fa6f87ce2e6bbd9be5dc1b`가 포함된다. Historical workbook은 `kospi20220823.xlsx`, blob `a76d6e011aabecfa5adab229214ed2df0d7a789d`이다. Exact generating notebook version은 unresolved다.

Committed fixture는 `tests/fixtures/domestic_fundamental_factors/input_fundamentals.csv`, `expected_factors.csv`, `metadata.json`이다. Input fixture는 5 rows, git blob `007eba747feb56724e736b03ea8468439249d10d`, SHA-256 `2899935bc726c71aa1064c129baeb1d0e7cdb6c0f97b6bdc38490d1dd0703fad`. Expected fixture는 5 rows, git blob `6360e8040445de4c85b41bfd352b36b3f090224e`, SHA-256 `d443f163fcad72931b6abee0b28bdaf40fb752cfe745c7beccad874c01532a45`이다.

각 row는 twelve legacy output을 freeze한다. Maximum absolute replay residual은 `2.2737367544323206e-13`, maximum scale-adjusted relative residual은 `4.4368519110436454e-16`이다. Gate C는 `rel_tol=1e-12`, `abs_tol=1e-12`를 고정한다.

## 32. Domestic-equity fundamental factors Gate E implementation checks

Production: `src/stockexercise/domestic_fundamental_factors.py`. Tests: `tests/test_domestic_fundamental_factors.py`, `tests/test_domestic_fundamental_factors_regression.py`. Gate C fixture/tolerance는 변경하지 않았다. Focused validation은 `11 passed in 0.06s`, Python compile PASS다. Isolated Gate E environment에는 Ruff가 없었다.

## 33. Domestic-equity fundamental factors Gate F complete-repository validation

```text
python -m pytest -q
90 passed in 0.98s
python -m ruff check .
All checks passed!
```

Full suite에는 five-row / twelve-output regression과 focused boundary test가 포함된다. Frozen fixture와 tolerance는 변경하지 않았다. 아홉 번째 slice는 Gate G까지 완료되었고 PR #4를 통해 `main`에 통합되었다. Merge commit은 `ef89365cf0d9d44d6a7f7446a69685889b54b268`이다.

## 34. Small-cap market-timing Gate C baseline

Primary source evidence: `실험용/마켓타이머ver2.ipynb` blob `44880f0b168f117833f91811144231cdba8230ba`; `실험용/마켓타이머.ipynb` blob `1c866c4470c2bf20b9363252f2677fa350dd57a3`; KOSPI Small CSV blob `6da3c27db2a871725691c1ae7eafa5f485379787`; KOSDAQ Small CSV blob `7c78ac287b8cc8dec6719483d5397dd47a3cab53`.

Committed fixture는 `tests/fixtures/small_cap_market_timing/aligned_closes.csv`, `expected_signals.csv`, `metadata.json`이다. `aligned_closes.csv`: 2,107 rows, git blob `bba6bdeed5b4f8665736c9d245b329b3e414ccdb`, SHA-256 `dc86dbf81f2bd2bc87aa4728979e8a5cab772a8981749a1fe033c772dca144b0`. `expected_signals.csv`: 2,098 rows, git blob `fa9c37785350e0943b63fe2e23cf6048f5cd8ff0`, SHA-256 `0f67ea6c226c4982003898712e0eb3a76bb8634cdbb8ee6419d21494b0e02030`; `BUY_CONDITION` 1,500, `SELL_CONDITION` 598.

Normalized fixture는 chronological이지만 moving-average sum은 legacy current-first binary64 accumulation을 보존한다. Parsed-float/date/state exact regression을 요구하며 tolerance widening은 승인하지 않았다. Original source-download provenance와 live provider/browser semantics는 claim 밖이다.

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

Gate C fixture는 수정하지 않았고 provider/browser acquisition, execution, downstream portfolio logic, generic market-regime abstraction은 추가하지 않았다.

## 36. Small-cap market-timing Gate F complete-repository validation

```text
python -m pytest -q
99 passed in 1.01s
python -m ruff check .
All checks passed!
```

Full suite에는 focused boundary test와 exact 2,098-row Gate C regression이 포함된다. Frozen fixture는 변경되지 않았고 Gate D/E semantic drift가 없음을 확인했다. 열 번째 slice는 Gate G까지 완료되었고 PR #5를 통해 `main`에 통합되었다. Merge commit은 `66a5cad26acd00953c0c31083dd1ec5351ead847`이다.


## 37. 열한 번째 target Gate C baseline — dynamic quant/USD inverse volatility

Gate C는 legacy revision `7574aea6b09207b9704261338c3da10071d9cc95`, notebook blob `f827e2fdca8529faef499d22dad306a84e586b92`의 `실험용/달러+퀀트 백테스트_코드만.ipynb` code cell 8 literal source-derived path를 freeze한다.

Target은 이미 lock된 fifth-slice normalized input을 재사용한다.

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

새 frozen fixture:

```text
path      tests/fixtures/usd_quant_inverse_volatility/expected_states.csv
rows      3897
git blob  f053a610d6b8085897023827906dc33f4a4d966c
sha256    553dd3bdb18a7ee18d651cf76f207186748b1722ac2b7a4dd3eb00981928a42f

metadata  tests/fixtures/usd_quant_inverse_volatility/metadata.json
git blob  7c7b0889e9fac3cf8819a15bce9339e38a2af6d4
```

Expected-state fixture는 dynamic allocation weight와 rebalance row의 previous-month population-volatility를 포함한 3,897개 quant-driven row 전체를 freeze한다. Event counts:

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

별도 cell-5 hard-coded `RiskParity` point는 daily std `0.004544486213524228`, CAGR `0.18196112182709445`를 기록한다. CAGR는 literal cell-8 Gate C path와 exact 일치하지만 daily std는 `5.698721156745593e-7`만큼 다르며 relative difference는 약 `1.2539857948708045e-4`다.

Gate C에서 sample standard deviation, first/last return drop, coarse asset rounding 등의 일반적인 alternative summary convention을 확인했지만 hard-coded daily std를 설명하지 못했다. Cell 8 자체에는 stored execution output이 없고 recorded Python 3.7.11 이외 package version도 복구되지 않는다. 따라서 hard-coded point는 secondary/unverifiable evidence로만 남긴다. **이를 맞추기 위해 regression tolerance를 넓히지 않는다.**

Fixture readback으로 3,897 rows, first/last dynamic rebalance field, final state, metadata parsing, Git blob identity, expected-state SHA-256을 검증했다.

Gate C에서는 production implementation이 바뀌지 않았으므로 repository-wide pytest/Ruff를 재실행하지 않았다. 최신 integrated executable evidence는 `99 passed in 1.01s`, Ruff `All checks passed!`이며 이 fixture-only Gate C 작업 이전의 evidence다.

**Gate C result: PASS. 다음 gate: Gate D migration classification.**


## 38. 열한 번째 target Gate E implementation checks

Gate E production/test 추가 파일:

- `src/stockexercise/usd_quant_inverse_volatility.py`;
- `tests/test_usd_quant_inverse_volatility.py`;
- `tests/test_usd_quant_inverse_volatility_regression.py`.

Implementation 전 user-local baseline:

```text
python -m pytest -q
99 passed in 1.50s

python -m ruff check .
All checks passed!
```

이 baseline은 Gate E code change 이전에 사용자가 제공했다.

Implementation 후 connector-side static check:

- 100자를 넘는 Python line 없음;
- tab indentation 없음;
- trailing whitespace 없음;
- `src/stockexercise/usd_quant_50_50.py` 수정 없음;
- completed Gate D head 대비 Gate E code diff는 documentation update 전 new production module + two new test modules만 추가;
- remote test execution용 CI workflow 없음.

Regression comparison policy는 실행 전에 다음으로 고정했다.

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

Summary CAGR/daily-std check는 `abs=1e-15`를 사용한다. Row tolerance는 별도 cell-5 hard-coded daily-std discrepancy를 맞추기 위해 정하거나 넓힌 값이 아니다.

**Execution status: Gate E implementation 이후 NOT RUN.** Gate E validation 완료 및 Gate F 진입 전 user-local focused/full pytest와 Ruff가 필요하다.


### Gate E local failure 1 — legacy rebalance weight arithmetic

Initial Gate E implementation 이후 user-local target validation 결과:

```text
12 passed, 1 failed

failure:
2007-07-02 residual_krw
actual   -21637.722143382765
expected -21637.722143384628
abs diff 1.862645149230957e-9
```

사전에 고정한 `abs=1e-9` tolerance는 **넓히지 않았다**.

원인은 legacy source가 rebalance trade condition과 buy/sell cash-transfer
expression에서 stored `a`가 아니라 `(1 - b)`를 다시 계산해 사용한다는 점이다.
Initial Gate E implementation은 이를 수학적으로 동치인 stored
`quant_weight = a`로 치환했다. Binary64에서는 `a`와 `1-b`가 bit-identical일
필요가 없어 residual-KRW drift가 발생했다.

Fix: production rebalance arithmetic에서
`legacy_quant_weight = 1 - fx_weight`를 source와 동일하게 다시 계산하고
trade condition/transfer formula에 사용하도록 수정했다. Frozen fixture와 tolerance는
변경하지 않았다.

Post-fix user-local rerun 결과:

```text
focused target suite: 13 passed in 0.35s
complete repository:  112 passed in 1.25s
Ruff:                 All checks passed!
```

Fixture와 사전 고정 tolerance는 변경하지 않았다.


## 39. 열한 번째 target Gate F complete-repository validation

Legacy arithmetic correction 이후 user-local validation:

```text
python -m pytest -q tests/test_usd_quant_inverse_volatility.py tests/test_usd_quant_inverse_volatility_regression.py
13 passed in 0.35s

python -m pytest -q
112 passed in 1.25s

python -m ruff check .
All checks passed!
```

Focused run은 behavioral test와 complete 3,897-row source-derived regression을 모두 포함한다. Complete repository run은 이전 모든 slice와 열한 번째 slice를 포함한다.

Validation conclusion:

- Gate C fixture 변경 없음;
- binary64 row tolerance `rel=0, abs=1e-9` 유지;
- summary CAGR/daily-std tolerance `abs=1e-15` 유지;
- tolerance relaxation 없음;
- initial failure는 acceptance criteria 변경이 아니라 source operation order correction으로 해결;
- `usd_quant_50_50.py` unchanged;
- complete repository suite와 Ruff PASS.

**Gate F result: PASS.**


## 40. 열두 번째 target Gate C baseline — momentum-score dynamic quant/USD allocation

`tests/fixtures/usd_quant_momentum_score/expected_states.csv`: 3,897 rows; blob `545515ad2ed99d1296e830bd678fe799a4655061`; SHA-256 `e4602e27ee68bb69aa29fe42b30acf75142abfd6ea5b6c06bf78c2080c34e2b8`. Metadata blob: `b1f7b68ead997769f5bd1073e51205266ac2e374`.

Readback validation에서 row count/SHA-256을 확인했다. Frozen event: INIT 1, FX_INIT_BUY 1, REBAL_BUY_USD 126, REBAL_SELL_USD 63, HOLD 3,706; month transition 189회, dynamic update 178회. First dynamic row는 2008-01-02, raw score 1, quant weight 11/12, USD sell 29,244이고 마지막 dynamic rebalance는 2022-10-04, raw score 1, USD sell 27,881이다. Final Asset 3,495,957,225; running peak 3,868,929,250 (2022-01-05); MDD -10.62%; CAGR 0.3093112519046879; daily population std 0.00625807662553407. Cell-5 hard-coded `dynamic` CAGR/std가 exact 일치한다. Raw score 0은 미실행이므로 source-defined 1/12 endpoint는 보존 시 focused test가 필요하다. Production code 변경은 없으며 fixture/documentation-only Gate C이므로 repository-wide pytest/Ruff를 재실행하지 않았다.


## 41. 열두 번째 target Gate E implementation checks

Target-specific production/test를 추가했다.

- `src/stockexercise/usd_quant_momentum_score.py`;
- `tests/test_usd_quant_momentum_score.py`;
- `tests/test_usd_quant_momentum_score_regression.py`.

사전 선언한 regression tolerance:

```text
RawMomentumScore / QuantWeight / FXWeight: rel=0, abs=1e-15
DMA / ResidualKRW / Asset:                rel=0, abs=1e-9
legacy CAGR / daily population std:       rel=0, abs=1e-15
```

Discrete field, event/date/count, USD quantity/holdings, SMA, running peak, worst MDD는 exact compare한다.

현재 실행 환경에서 확보한 static/sanity evidence:

- 새 module Python compilation: PASS;
- 새 test file 2개 Python compilation: PASS;
- direct focused sanity: score-zero floor, score-one cap, current-first cumulative horizon order, frozen initialization, warm-up buy, sell/negative residual, source initial-zero-return daily std PASS;
- source initial zero return을 제외하면 frozen `0.00625807662553407`가 아니라 약 `0.006258854443712557`가 됨을 별도 확인.

아직 실행하지 않은 항목:

- twelfth focused `pytest`;
- complete repository `pytest`;
- Ruff.

이 명령들이 통과하기 전에는 executable compatibility claim을 하지 않는다. Fifth/eleventh production code 변경은 없다.


## 42. 열두 번째 target Gate E/F executable acceptance

2026-09-23 USER-VERIFIED validation:

```text
python -m pytest -q tests/test_usd_quant_momentum_score.py tests/test_usd_quant_momentum_score_regression.py
15 passed in 0.72s

python -m pytest -q
127 passed in 3.23s

python -m ruff check .
All checks passed!
```

Frozen Gate C oracle SHA-256 `e4602e27ee68bb69aa29fe42b30acf75142abfd6ea5b6c06bf78c2080c34e2b8`와 사전 선언 tolerance(score/weight abs=1e-15, 기타 binary64 row field abs=1e-9, CAGR/daily std abs=1e-15)는 unchanged다. Tolerance relaxation, fixture change, post-run correction 없이 통과했다.

**Gate F result: PASS.**


## 43. Shared quant/USD accounting-kernel refactor — validation pending

Refactor branch는 다음 executable scope를 변경한다.

- add `src/stockexercise/usd_quant_accounting.py`;
- route `usd_quant_50_50`, `usd_quant_inverse_volatility`, `usd_quant_momentum_score`의 monetary state transition을 shared kernel로 이동;
- add `tests/test_usd_quant_accounting.py`;
- add `tests/test_usd_quant_accounting_refactor_regression.py`.

Refactor-specific acceptance test는 동일 locked FX/quant input으로 세 runner를 실행하고 각 frozen oracle의 다음 accounting field를 3,897 row 전체에서 exact compare한다.

- Date;
- Event;
- USDTradeQty;
- SMA;
- DMA;
- ResidualKRW;
- USDHoldings;
- Asset.

기존 strategy-specific regression도 그대로 유지하므로 policy-specific field와 summary metric은 기존 acceptance contract가 계속 감시한다.

현재 환경에서는 private GitHub repository를 실행 가능한 local checkout으로 가져올 network access가 없어 pytest/Ruff를 실행하지 못했다.

필수 user-local validation:

```text
python -m pytest -q tests/test_usd_quant_accounting.py tests/test_usd_quant_accounting_refactor_regression.py tests/test_usd_quant_50_50_regression.py tests/test_usd_quant_inverse_volatility_regression.py tests/test_usd_quant_momentum_score_regression.py
python -m pytest -q
python -m ruff check .
```

이 세 명령이 통과하기 전에는 behavior-preserving refactor acceptance를 주장하지 않는다.


## 44. Shared accounting refactor initial user-local validation — test correction

2026-09-23 첫 user-local validation 결과:

```text
refactor-specific selection:
3 failed, 10 passed in 1.38s

complete repository:
3 failed, 132 passed in 2.32s

Ruff:
UP035 — Callable should be imported from collections.abc
```

Failure analysis:

- 실패 3건은 모두 새 `tests/test_usd_quant_accounting.py`의 synthetic expectation에서 발생;
- 기존 fifth/eleventh/twelfth frozen-oracle regression은 이 실행에서 실패하지 않음;
- shared kernel의 source-compatible formula는 `sma_end_of_month`를 quant-account denominator로 사용;
- synthetic helper가 FX initialization 직후 바로 next-month rebalance를 호출하여, 실제 source path에서 존재하는 intra-month mark/update를 생략함;
- 그 결과 helper state의 `sma_end_of_month`가 500으로 남아 있었고 실제 kernel 결과 40/160/44가 산출됨;
- unit test expectation 200/800/220은 production rule이 아니라 잘못 구성된 synthetic precondition에 기반한 값이었음.

Correction:

- unit-test helper를 first rebalance 전에 `mark_accounting_state(... quant_total_asset=100 ...)`를 한 번 통과하도록 수정;
- 따라서 source path처럼 `sma_end_of_month=100` 상태에서 rebalance를 테스트;
- production kernel code와 세 strategy runner는 변경하지 않음;
- frozen fixture/tolerance 변경 없음;
- Ruff UP035는 `typing.Callable` -> `collections.abc.Callable`로 수정.

이 correction은 production behavior correction이 아니라 **test setup / lint correction**이다.

Required rerun:

```text
python -m pytest -q tests/test_usd_quant_accounting.py tests/test_usd_quant_accounting_refactor_regression.py tests/test_usd_quant_50_50_regression.py tests/test_usd_quant_inverse_volatility_regression.py tests/test_usd_quant_momentum_score_regression.py
python -m pytest -q
python -m ruff check .
```


## 45. Shared quant/USD accounting-kernel refactor — executable acceptance

2026-09-23 USER-VERIFIED retry:

```text
refactor-specific + three legacy regressions:
13 passed in 1.24s

complete repository:
135 passed in 1.96s

Ruff:
All checks passed!
```

Acceptance 해석:

- `tests/test_usd_quant_accounting.py` direct kernel unit tests 통과;
- `tests/test_usd_quant_accounting_refactor_regression.py` all-three frozen-oracle regression 통과;
- fifth / eleventh / twelfth 기존 regression 모두 같은 selected command에서 통과;
- complete repository suite 135 tests 통과;
- Ruff 통과;
- production kernel/strategy runner는 initial failure 이후 수정하지 않음;
- frozen fixtures/tolerances 변경 없음;
- initial failure correction은 synthetic test precondition과 lint import에만 한정.

따라서 narrow quant/USD accounting extraction은 **behavior-preserving refactor로 executable acceptance 완료**다.

Validated shared boundary:

- two-sleeve accounting state;
- second-row USD purchase;
- monthly buy/sell rebalance;
- source binary64 `b = 1 - a` / trade-side `1 - b`;
- fee, integer USD, `int`/`ceil`, residual KRW;
- intra-month quant rescaling 및 FX-close mark.

Validated non-shared boundary:

- fixed / inverse-volatility / momentum-score allocation policy;
- policy-specific state/statistics;
- public strategy result/report semantics;
- corrected cash accounting;
- canonical CAGR;
- generic project-wide execution semantics.


## 46. Shared accounting refactor — main integration closure

PR #8이 merge commit `6ebaf4c983b4ca210b6b1fe88e2840cc8b0108a9`로 `main`에 통합되었다.

최신 executable acceptance는 merge 전 USER-VERIFIED 결과를 그대로 사용한다.

```text
selected refactor + fifth/eleventh/twelfth regressions: 13 passed in 1.24s
complete repository: 135 passed in 1.96s
Ruff: All checks passed!
```

Merge 이후 executable code change는 없고, post-merge 변경은 documentation synchronization only다.

## 47. Domestic-equity selection Gate F executable acceptance

2026-10-02 USER-VERIFIED validation was run from the renewal repository on branch
`renewal/domestic-factor-ranking-gate-b-v2`.

User-reported complete repository results:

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

At documentation capture time, the corresponding GitHub remote branch HEAD is
`beb4b4cf5e2c3315962abc8001aea4799a00bf6d`
(`feat: implement domestic equity selection`), and the branch is 9 commits ahead
of `main@02d7a1f1700397aec881539861b89f9a1a8c7234` with 0 commits behind.

Acceptance interpretation:

- complete repository suite passes 150 tests;
- Ruff passes without reported violations;
- the working tree remains clean after validation;
- the local branch reports itself synchronized with its origin tracking branch;
- the 15 new domestic-equity selection tests are included in the complete suite;
- no tolerance relaxation, fixture change, or post-validation production change was required;
- legacy exact final-selection semantics remain DEFERRED;
- the redesigned selector remains intentionally non-compatible with the historical 35-name output.

**Gate F result: PASS.**

The branch is ready for Gate G documentation/handoff and pull-request review preparation.

## 48. 열네 번째 target Gate C baseline — weighted-momentum/WMA quant/USD allocation

Gate C에서 legacy notebook cell 7 / `#동적자분2`의 complete source-derived state path를 freeze한다.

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

Raw input:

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

Target은 이미 lock된 fifth-slice normalized input을 복제하지 않고 identity로 재사용한다.

```text
tests/fixtures/usd_quant_50_50/fx_input.csv
blob:   69a6850eb89723eceac20e3656b1a2a26a4be87d
sha256: eb369d27d8024be771ebf1a4835bbb96bfddaa5ea4bb956fe5a6ab0e76c694e4

tests/fixtures/usd_quant_50_50/quant_input.csv
blob:   89784b81f71556fa75976b5b75c0326b300d5903
sha256: 9ea858ddd9cbc22cc9655244522b2b6dd398a26935d8b8c70d6a86b81b406da5
```

Notebook metadata에는 Python `3.7.11`이 기록되어 있다. Pandas/NumPy package version은 보존되어 있지 않아 unknown이다.

### 48.2 Frozen full-state oracle

```text
expected_states.csv
rows:    3,897
blob:    a9e0eab0857f8ebbe8aee7d83fb5aba130072b91
sha256:  22c004177cf727c514d4467c56ed619ffbcc348ac7050b76ca529c799ac6f333
```

Column:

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

추가 `WeightedHorizonNumerator` field는 정확한 수학적 weighted numerator `sum(h * I_h)`를 기록한다. `RawWMA`는 term-wise `h * I_h / 78` accumulation의 literal source binary64 결과를 별도로 freeze한다. 따라서 향후 algebraically equivalent하지만 binary64 결과가 다른 rewrite를 regression에서 탐지할 수 있다.

### 48.3 Frozen policy boundary

Baseline은 다음을 freeze한다.

```text
warm-up:
monthly return < 12 -> quant weight 0.5

dynamic policy:
I_h = 1 if trailing h-month cumulative gross return >= 1 else 0
raw WMA = literal term-wise sum of h * I_h / 78

endpoint:
raw WMA == 0 -> quant weight 1/12
otherwise    -> quant weight = raw WMA
```

Source에는 `raw WMA == 1 -> 11/12` cap이 없다.

Historical path에서 관찰된 값:

```text
month transitions:       189
dynamic WMA updates:     178
raw WMA == 0:              0
raw WMA == 1:             72
min applied quant weight: 35/78 ~= 0.44871794871794873
max applied quant weight: 1
```

Raw-WMA-zero branch는 source-defined지만 실행되지 않았으므로 이후 explicit boundary-test 항목으로 유지한다.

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

Residual-KRW path는 3,651 row에서 음수다. 첫 negative row는 2008-01-02의 `-52,518.77231249654` KRW이며, frozen minimum residual은 2022-08-01의 `-4,585,455.081132784` KRW다.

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

Notebook cell 5에는 다음 hard-coded point가 있다.

```text
dynamic3 - WMA
daily std = 0.006582853765726935
CAGR      = 0.3175466814583976
```

두 값 모두 frozen source-derived replay와 exact 일치한다.

이 hard-coded point는 **secondary summary evidence**로 유지한다. 3,897-row `expected_states.csv`가 canonical Gate C behavioral oracle이다.

### 48.6 Comparison contract 및 Gate C 해석

향후 Gate D/E regression에서 다음 state/integer field는 exact comparison 대상으로 둔다.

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

Floating-point field:

```text
RawWMA
QuantWeight
FXWeight
DMA
ResidualKRW
Asset
```

Floating field tolerance는 literal source operation order에 근거한 tight tolerance로 Gate D/E에서 정당화해야 한다. Gate C는 term-wise WMA accumulation이나 source `1 - b` accounting expression을 대수적으로 치환하는 것을 승인하지 않는다.

**Gate C 완료.**

이 baseline은 관찰된 source behavior만 freeze한다. 아직 다음을 의미하지 않는다.

- 어떤 source quirk를 반드시 보존할지 classification;
- renewal `usd_quant_accounting`과 row-by-row equivalence 증명;
- WMA runtime implementation 승인;
- 더 넓은 generic allocation abstraction 승인.

다음 gate는 **Gate D — Migration classification and compatibility contract**다.

## 49. 14번째 target Gate D diagnostic — shared accounting-kernel equivalence

Frozen WMA target weight를 current `usd_quant_accounting` transition에 공급하고 frozen accounting state 전체와 비교했다.

```text
rows compared:       3,897
month rebalances:      189
field mismatches:        0
```

Exact comparison field:

```text
Event
USDTradeQty
SMA
DMA
ResidualKRW
USDHoldings
Asset
```

Final diagnostic state도 Gate C oracle과 exact 일치한다.

```text
SMA          3,810,401,618
DMA             48,665,616
ResidualKRW     -4,583,039.06461142
USDHoldings     37,618
```

이는 accounting-kernel reuse만 검증한다. 아직 renewal WMA policy runtime은 존재하지 않는다.

## 50. 14번째 target Gate E implementation checks

Gate E implementation commit:

```text
27c490337cf2e5c585a1b494015ff25062d0e81f
feat: implement WMA quant USD compatibility
```

변경된 executable/test file:

```text
src/stockexercise/usd_quant_wma.py
tests/test_usd_quant_wma.py
tests/test_usd_quant_wma_regression.py
tests/test_usd_quant_accounting_refactor_regression.py
```

Committed source review 결과:

- literal `raw_wma += horizon_weight * flag / 78` source-order accumulation 보존;
- raw-WMA-zero -> `1/12` mapping 보존;
- uncapped raw-WMA-one behavior 보존;
- `rebalance_accounting_state` 등 shared accounting helper 재사용;
- `USDQuantAccountingState` 구현 복사 없음;
- row output에 `WeightedHorizonNumerator` 포함.

Focused boundary test는 exact proposed WMA module logic을 사용한 checkout-equivalent isolated Python environment에서 실행했다.

```text
8 passed in 0.06s
```

실행된 항목:

- literal binary64-order WMA case;
- raw WMA zero -> 1/12;
- raw WMA one -> 1;
- warm-up half weight;
- December -> January transition;
- missing FX date rejection;
- non-finite quant input rejection;
- invalid initialization-date rejection.

Production module 및 두 WMA test file의 static compile check도 통과했다. Generated line 최대 길이는 96 / 83 / 91자로 repository Ruff 100-character limit 이하이다.

Committed regression suite에는 추가로 다음이 포함된다.

- exact 3,897-row Gate C oracle regression;
- exact RawWMA / QuantWeight / FXWeight comparison;
- frozen summary comparison;
- shared-accounting oracle regression의 네 번째 consumer로 WMA 추가.

다만 repository-backed focused/full pytest와 Ruff command는 **사용자 repository 환경에서 아직 실행하지 않았다**. 이는 Gate F 작업으로 남긴다.

**Gate E status: IMPLEMENTED. 다음 단계는 Gate F validation이다.**

## 51. 14번째 target Gate F executable acceptance

사용자가 WMA implementation commit 이후 branch `renewal/pr10-closure-target14-wma`의 repository 환경에서 validation command를 직접 실행했다.

USER-VERIFIED 결과:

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

Acceptance 해석:

- target-local WMA boundary/unit test 통과;
- exact 3,897-row Gate C oracle regression 통과;
- shared quant/USD accounting kernel의 네 번째 policy consumer로서 WMA regression 통과;
- complete repository test suite 통과;
- repository-wide Ruff 통과.

Failing test, regression mismatch, lint violation은 보고되지 않았다.

사용자 보고에는 마지막 `git status` 출력이 포함되지 않았으므로 local working-tree cleanliness는 별도 검증 사실로 기록하지 않는다. 이는 committed branch content의 executable Gate F 판정에는 영향을 주지 않는다.

**Gate F: PASS.**

14번째 target은 Gate G documentation/handoff 및 pull-request integration review 준비 상태다.



## 52. 15번째 target Gate C baseline — SmallMT 달러 마켓타이밍

Gate C에서 선정된 `SmallMT.csv` dollar-market-timing path의 source-derived full-state oracle을 freeze한다.

Frozen fixture:

```text
tests/fixtures/usd_quant_smallmt/expected_states.csv
rows: 3,897
Git blob: 784a49c56e9f5d967238b677d2aeb1346099d354
SHA-256: 99dc63929c2e7629b509e21338dae7654856c87ebc128788d0dbb6a99fe6a5a6

tests/fixtures/usd_quant_smallmt/metadata.json
```

Oracle은 future divergence를 localize할 수 있도록 각 quant-driven row에 다음 intermediate state를 기록한다.

- event 및 month-transition marker;
- SmallMT remaining-count 및 entry marker;
- entry-DMA / running-DMA stop flag;
- liquidation / monetary-liquidation flag;
- pre-stop DMA 및 entry `OofDMA`;
- SMA, DMA, residual KRW, USD holdings, Asset;
- running peak 및 worst MDD.

Committed fixture를 독립 readback한 결과:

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

Metadata에 freeze한 source-form summary:

```text
legacy CAGR:              0.17088782893922638
daily population std:     0.0037733967293719795
```

Provenance는 legacy revision `7574aea6b09207b9704261338c3da10071d9cc95`, notebook blob `f827e2fdca8529faef499d22dad306a84e586b92`, SmallMT blob `342d0875998312f1e6412ae1516612486d20d177`, quant blob `8688993278a5ad071c5ee1ab203653202b7ee11a`, FX blob `6c036dc264b5cb1f65f0885c9fffc861a2afed73`로 고정한다.

Gate C baseline은 behavior만 freeze한다. Same-row buy/liquidation, negative USD holdings, stop-order semantics를 preserve 대상으로 분류하지 않는다.

**Gate C 상태: COMPLETE. 다음 gate: Gate D — migration classification and compatibility contract.**


## 53. 15번째 target Gate D corrected acceptance reference

사용자가 corrected semantics(option B)를 승인했다. Legacy Gate C oracle은 변경하지 않는다.

별도의 corrected acceptance path를 다음에 freeze했다.

```text
tests/fixtures/usd_quant_smallmt/smallmt_input.csv
SHA-256 948493c608753c426cc00ae79d3181c62a8f84fa4921374eeedfb6921897dfad

tests/fixtures/usd_quant_smallmt/expected_corrected_states.csv
SHA-256 dc01ae6f5e0c788a78e2814a8aae78595b3edca92c7f3c1d72c73270d2b7d40b

tests/fixtures/usd_quant_smallmt/corrected_metadata.json
```

Corrected path는 승인된 두 fix(new-entry stop deferral, long-only monthly sell fallback)로만 legacy와 의도적으로 달라진다. Gate E는 corrected fixture와 row-level state/event를 비교해야 한다. Same-row entry/liquidation과 negative USD holdings는 모두 0이어야 한다.


## 54. 15번째 target Gate E implementation checks

Production implementation:

```text
src/stockexercise/usd_quant_smallmt.py
Git blob: 66cd994998af6c55f752014162b77da634a27981

src/stockexercise/usd_quant_smallmt_csv.py
Git blob: 9551ee2c154cfec9f82db9c07c15dd14f50b4aac
```

Focused test:

```text
tests/test_usd_quant_smallmt.py
Git blob: a143ac36be6675deec9db07da004cda2369fa43c

tests/test_usd_quant_smallmt_regression.py
Git blob: f2a16082dbfa7217371b546c4f189dbd07d8233a
```

Static review 결과:
- production/test 파일에서 repository 100-character limit 초과 line 없음;
- `usd_quant_accounting`은 변경하지 않음;
- regression test는 corrected 3,897-row fixture를 기준으로 함;
- test contract가 same-row entry/liquidation 0과 non-negative USD holdings를 명시적으로 요구함.

Repository environment에서 executable pytest/Ruff는 아직 실행하지 않았다. Gate E는 implemented이고 Gate F는 pending이다.


## 55. 15번째 target Gate F initial user-local validation — test defect 발견

USER-VERIFIED initial repository 실행:

```text
focused SmallMT:
1 failed, 3 passed in 1.17s

complete repository:
1 failed, 164 passed in 5.42s

Ruff:
F841 Local variable `config` is assigned to but never used
tests/test_usd_quant_smallmt.py:62
```

단일 failure는 production semantics mismatch evidence가 아니라 test defect다.
`USDQuantSmallMTConfig(initial_date=date(2007, 1, 3))`를 생성했지만
`run_usd_quant_smallmt(...)` 호출에 해당 `config`를 전달하지 않았다. 같은 누락 때문에 Ruff의
F841도 발생했다.

Correction: `test_invalid_initial_dates_are_rejected`에서 `config`를 네 번째 argument로 전달한다.

이 test-only correction 이후 focused test, complete repository suite, Ruff를 다시 실행하기 전까지
Gate F는 **PENDING**이다.


## 56. 15번째 target Gate F executable acceptance

Test-only correction 이후 USER-VERIFIED 재실행 결과:

```text
focused SmallMT:
4 passed in 0.24s

complete repository:
165 passed in 2.59s

Ruff:
All checks passed!
```

Acceptance 해석:

- focused corrected SmallMT test PASS;
- 3,897-row corrected oracle regression이 focused suite 안에서 PASS;
- complete repository regression 165 tests PASS;
- repository-wide Ruff PASS;
- initial Gate F test defect 이후 production 변경은 필요하지 않았음;
- test-only config-passing correction이 validated branch head에 포함됨.

**Gate F: PASS.**

15번째 target은 Gate G documentation/handoff 및 final integration review 준비 상태다.


## 57. 16번째 target Gate B source characterization

Portfolio-allocation / constrained random-search optimizer의 Gate B deep trace를 완료했다.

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

Writer는 `Date, Asset, CAGR, MDD`를 만들고 pandas default index와 함께 저장한다. 따라서 optimizer의 positional `iloc[b][2]`가 Asset을 가리키는 구조가 설명된다.

Representative archived output identity:

```text
be48ef5176e0ec712aa73c70a7508fee8ae49e37  KBSTAR 200에너지화학
2fb87774472611d67e30c5c1b313067434559800  KBSTAR 비메모리반도체액티브
8ac2cc3df3e65d883c910631127e6b069fa16dc5  TIGER 200 중공업
08a1de07a52056df8bebd6e946a321f22b2b1bbe  TIGER 2차전지테마
```

네 filename 모두 writer의 first-date/last-date naming convention으로 2022-01-03~2023-05-16을 encode한다. 그러나 legacy optimizer가 date alignment를 하지 않으므로 row-by-row calendar equality까지 증명하는 evidence는 아니다.

Characterization conclusion:

- primary cell 0만 consistent optimizer source;
- cell 1은 manual fixed-weight evaluator;
- cell 2 / 16은 experimental/inconsistent variant로 primary compatibility source에서 제외;
- repository에 historical final-weight oracle 없음;
- historical RNG seed/state 없음;
- exact historical ordered input list 없음;
- source sampler가 input-order biased;
- final 3-decimal weight transformation과 full-precision selected candidate의 printed metric이 서로 불일치.

**Gate B status: COMPLETE.**

Gate C에서 historical-output equivalence를 주장할 수는 없다. Deterministic representative baseline은 가능하지만, 선택한 input set/order와 RNG seed를 새 characterization parameter로 명시해야 하며 recovered historical fact로 설명해서는 안 된다.


## 58. 16번째 target Gate C baseline design — deterministic characterization replay

Gate B에서 archived primary optimizer cell에 saved output, RNG seed/state, exact historical ordered
input list가 없음을 확인했으므로 historical final-weight equivalence는 freeze할 수 없다.

따라서 Gate C baseline을 두 층으로 분리한다.

1. Gate B에서 기록한 immutable source characterization;
2. historical run 복구가 아닌 deterministic **representative characterization replay**.

Committed builder:

```text
tests/fixtures/portfolio_optimizer/build_fixture.py
```

Builder는 stdlib-only이며 characterization 대상으로 선정한 archived ETF strategy-equity workbook
4개를 정확히 읽는다. Replay 전에 upstream writer에서 예상되는 workbook schema, 네 input의 exact
Date equality, 동일 row count, valid YYYYMMDD date, numeric Asset value를 검증한 뒤 inspected
cell-0 formula를 replay한다.

고정 characterization parameter:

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

Seed와 input order는 새 characterization parameter이며 historical provenance라고 설명해서는 안 된다.

생성 예정 artifact:

```text
tests/fixtures/portfolio_optimizer/input.csv
tests/fixtures/portfolio_optimizer/expected_trials.csv
tests/fixtures/portfolio_optimizer/expected_selected_equity.csv
tests/fixtures/portfolio_optimizer/metadata.json
```

**Baseline-design commit 시점 Gate C 상태: IN PROGRESS.** 이후 generated artifact가 생성·commit되었고
readback 검증까지 완료되었다. Gate C closure는 section 59에 기록한다.


## 59. 16번째 target Gate C readback validation — characterization baseline freeze 완료

`renewal/target16-portfolio-optimizer-gate-b`에 commit된 characterization artifact를 다시 읽어
`metadata.json` 및 exact archived legacy input과 독립적으로 대조했다.

### 59.1 Source provenance 재검증

Reference source:

```text
legacy revision: 7574aea6b09207b9704261338c3da10071d9cc95
primary notebook blob: 63e686139055ccc3ea72d785dd07a5648029800a
primary cell: 0 / ed439de7
```

해당 exact legacy revision에서 archived XLSX input 4개를 다시 읽었다. Git blob identity와 raw
SHA-256은 모두 committed Gate C metadata와 일치한다.

| Input | Git blob | Raw SHA-256 |
|---|---|---|
| KBSTAR 200에너지화학 | `be48ef5176e0ec712aa73c70a7508fee8ae49e37` | `1d0df7c74096a59f19686619f8064c3365bae013c18ee5049a02875d549cf827` |
| KBSTAR 비메모리반도체액티브 | `2fb87774472611d67e30c5c1b313067434559800` | `b6cb0019fd7cf02404cc5b1e016ad84a84a3d4a88db6288204746c33e8ede8e3` |
| TIGER 200 중공업 | `8ac2cc3df3e65d883c910631127e6b069fa16dc5` | `cd144e1a653fd29faf476ba71021e079eea88f758dd4fb0c094b8df8ab93cd3c` |
| TIGER 2차전지테마 | `08a1de07a52056df8bebd6e946a321f22b2b1bbe` | `f5707fd46fac67875286ab28ccdec3fe49e6b3f496a2ca3a93dea0bd341a48c5` |

### 59.2 Generated artifact readback

| Artifact | Data rows | Git blob | Bytes | SHA-256 |
|---|---:|---|---:|---|
| `input.csv` | 338 | `5a54f45398d3a9c54acedc15a605d2ecc2e31f82` | 15,322 | `13dcb783048aaa8d9e118879302f77bf65bcdbfaeb89341dd8613b754773cfff` |
| `expected_trials.csv` | 1,751 | `4d568419170e805f10c56b12268d797ca23065ed` | 270,500 | `b5020409afcf7e9a6a371b8fd4ebd69ded039f708c280940475646a09f63486d` |
| `expected_selected_equity.csv` | 338 | `ce30d91e113428f8ecd3a2b4eb4926f76daaebf7` | 21,915 | `fca50ef917a959e7f231d672c2438582b774ed1f1945672eef3771bb838b68fb` |
| `metadata.json` | — | `e9540e11c1b53ef2351c676e5b865b82ba434e54` | 3,398 | readback 성공 |

생성된 CSV 3개의 byte count와 SHA-256은 `metadata.json` 기록과 exact match한다.

Normalized input calendar는 `20220103`부터 `20230516`까지 338 row이며 strict increasing,
unique date다.

### 59.3 Selection 및 metric 대조

1,751 trial 중 source CAGR floor를 만족하는 candidate는 1,661개다. Eligible candidate에서 daily
population std가 최소인 항목을 다시 선택하면 정확히 trial `339`가 나온다.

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

Maximum sampled CAGR `0.7788515474724491`도 metadata와 일치한다. Trial weight는 모두
non-negative이며 binary64 오차 범위에서 합이 1이다. 관측된 최대 absolute weight-sum error는
`2.220446049250313e-16`이다.

Source의 asymmetric three-decimal truncation을 적용하면 다음과 같다.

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

`expected_selected_equity.csv`에서 독립적으로 다시 계산한 final Asset, CAGR, MDD는 exact
match한다. Daily population std는 독립적인 cross-runtime 계산에서
`1.734723475976807e-18` 차이만 발생했으며, 이는 ordinary binary64 evaluation-order noise로
recorded value나 selected candidate를 바꾸지 않는다.

### 59.4 해석

이 baseline은 deterministic **characterization baseline**이며 recovered historical optimizer run이
아니다. Archived source에 seed, RNG state, stored selected output, exact historical ordered input
list가 없으므로 historical selected weight는 여전히 복구할 수 없다.

Characterization parameter는 다음과 같이 explicit freeze한다.

```text
input order: metadata에 기록된 archived four-ETF order
seed: 0
trials: 1751
CAGR floor: 0.543
initial Asset: 250000 KRW
```

이번 Gate C closure에서는 production implementation을 변경하지 않았다. 이 step은 committed
fixture/data/documentation을 검증하는 작업이므로 repository-wide pytest/Ruff는 재실행하지 않았다.

**Gate C 결과: COMPLETE.**

**다음 gate: Gate D — implementation semantics를 승인하기 전에 sampler/order bias,
positional-alignment contract, asymmetric final-weight rounding, hard-coded parameter,
zero-eligible-candidate failure를 분류한다.**


## 60. 16번째 target Gate D acceptance contract

Gate D는 **source evaluator compatibility**와 **redesigned search behavior**를 의도적으로 분리한다.

### 60.1 Evaluator regression anchor

Gate E는 frozen Gate C trial-339 full-precision weight를
`tests/fixtures/portfolio_optimizer/input.csv`에 적용해 다음 Gate C candidate summary를 재현해야
한다.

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

이 test는 redesigned sampler와 독립적으로 preserved portfolio-evaluation formula를 검증한다.
Floating comparison은 사전에 고정한 tight tolerance를 사용하고 source integer equity path와 MDD는
exact를 기대한다.

### 60.2 Redesigned seeded-search acceptance

같은 frozen input matrix에 다음 configuration으로 redesigned sampler를 실행한다.

```text
seed = 0
trials = 1751
cagr_floor = 0.543
initial_asset = 250000
```

결과 renewal-selected candidate, full-precision weight, selected-equity path, eligible count, maximum
sampled CAGR, summary metric을 Gate C source-characterization file과 분리된 **새 renewal acceptance
reference**로 freeze해야 한다.

Acceptance record에는 이 값이 recovered historical output이 아니라 Gate-D-approved renewal
behavior임을 명시한다.

### 60.3 Required focused tests

Gate E test는 다음을 포함한다.

- same seed + same ordered input -> identical candidate sequence/result;
- generated weight finite / non-negative / sum-to-one within justified binary64 tolerance;
- 모든 coordinate에 동일 exponential-transform sampler rule 적용;
- curve 최소 2개;
- curve name non-empty / unique;
- curve 간 exact date-vector equality;
- strict increasing / unique date;
- positive finite asset;
- 모든 curve의 first asset == `config.initial_asset`;
- `trials >= 1`, finite CAGR floor, positive initial asset;
- eligible candidate 0개 -> trials/floor/max-CAGR diagnostics를 가진 `NoEligiblePortfolioError`;
- selected result는 full-precision weight를 사용하며 post-selection rounding/replay 없음.

### 60.4 Gate F boundary

16번째 target Gate F 통과 전 다음을 모두 만족해야 한다.

```text
focused constrained-portfolio-search tests: PASS
renewal seeded-search regression: PASS
complete repository pytest: PASS
Ruff: PASS
```

Redesigned production code를 통과시키기 위해 Gate C characterization fixture를 수정해서는 안 된다.


### 60.5 준비된 Gate E acceptance reference — 실행 검증 대기

새로운 독립 계산 renewal acceptance fixture:
`tests/fixtures/portfolio_optimizer/renewal_acceptance_seed0.json`.

Frozen `input.csv`, `seed=0`, `trials=1751`, `cagr_floor=0.543`, `initial_asset=250000` 기준
잠정 기대 결과는 selected trial 1270, eligible count 1634, final Asset 465933,
CAGR 0.5782384428983094, daily population std 0.009315598744769317, MDD -8.65%다.
새 reference에는 selected 338-point integer equity path 전체가 포함된다. 이는 frozen CSV와
CPython 호환 MT19937 난수열로 독립 계산했다. 첫 난수들과 trial-1270 weight는 Python
`random.Random(0)`을 사용해 별도 대조했다.

이 값은 **Gate D에서 승인한 renewal behavior reference이지 과거 실행 결과가 아니다**.
Agent-local synthetic unit test: `28 passed` (Python 3.13). Source fixture를 통한 end-to-end
regression, repository 전체 pytest, Ruff는 **agent runtime에서 NOT RUN**이며 사용자
노트북의 Gate F PASS가 필요하다. Source characterization fixture는 변경하지 않았다.
불일치가 발생하면 최초 divergence를 확인하고, 단순 테스트 통과를 위해 expected 값을
덮어써서는 안 된다.


### 60.6 Gate F reference 정정 — executable acceptance 재검증 대기

사용자 노트북의 target #16 focused Gate F 결과는 `29 passed, 1 failed`였으며,
기존 `renewal_acceptance_seed0.json`의 숫자와 Python 계산이 불일치했다.
기존 reference는 두 번째 row equity를 249999로 기록했지만, 해당 row의 4개 input asset은
모두 250000이어서 Python의 승인된 source-order 가중합 정수 절삭 결과는 250000이다.
최초 divergence는 20220104이며 총 1개 equity row에 차이가 확인되었다.

별도로 분리된 Gate D renewal acceptance reference를 Python `random.Random(seed)`,
승인된 exponential-transform sampler, source-order integer truncation, population std,
calendar CAGR, running-peak MDD로 독립 재계산했다. 정정한 selected daily std는
`0.009315598744769317`이다. Selected trial 1270, eligible count 1634, final Asset 465933,
MDD -8.65%는 유지되었다. Production code, test, frozen Gate C fixture는 변경하지 않았다.
기존 비-Python 생성 acceptance 값의 오류를 정정한 것으로 전략 semantics 변경은 아니다.

정정 이후 focused/full pytest 및 Ruff는 **아직 재실행하지 않았다**.
따라서 Gate F 상태는 verification pending이다.

### 60.7 Gate F executable acceptance — 2026-10-26 사용자 검증 통과

새로운 **renewal acceptance reference** 정정 이후 사용자 노트북에서 얻은 결과:

```text
python -m pytest -q
195 passed in 3.70s

python -m ruff check .
All checks passed!

git diff --check
(출력 없음; PASS)
```

전체 pytest에는 target #16 focused/regression test가 포함된다. 사용자는 focused 명령도
Gate F 단계에서 실행했다고 보고했지만, 정정 이후 focused test의 별도 통과 개수는 제공하지 않았다.
위 결과는 개인 로컬 working tree에서 agent가 직접 재실행한 것이 아니라 **사용자가 보고한 검증**이다.

`renewal_acceptance_seed0.json`의 새 seeded-search acceptance는 불변인 Gate C source
characterization과 별개다: `seed=0`, `trials=1751`, `cagr_floor=0.543`,
`initial_asset=250000`, selected trial `1270`, eligible count `1634`, final Asset `465933`,
selected daily population std 약 `0.009315598744769317`, MDD `-8.65%`.
기존 잘못된 acceptance path의 독립 정정 근거는 60.6절에 보존하며, 승인된 Gate D 금융
semantics 자체를 변경한 것은 아니다.

**Gate F: PASS (사용자 검증).** 로컬 미커밋 변경분은 별도 review와 통합이 필요하다.

### 60.8 PR #13 통합 readback (병합 후 재검증 주장 없음)

GitHub에서 PR #13이 2026-10-26 13:59:39 KST에 `main`으로 병합되었음을 확인했다.
병합 커밋은 `75b2875c07bfea5dd7eec1f095d9d3aafd68b004`이며 PR의 최종 head는 `107730095f71cb96a3a98678958301d14b980761`이다.
병합 전 PR은 27개 변경 파일에 대해 mergeable/clean 상태였다.
통합에 사용한 검증 근거는 **사용자가 보고한 소스 브랜치 실행**이다: 전체
`195 passed in 3.70s`, Ruff `All checks passed!`, Git 공백 검사 통과.
PR 검토 당시 GitHub-hosted workflow/check-run은 0건이었다. 병합 후 `main`에서
별도 실행했다고 주장할 근거는 없다. Acceptance fixture의 status 문자열만
병합 완료에 맞춰 수정하며 seed·trial·평가 지표·338-row equity path는 변경하지 않는다.
불변 Gate C characterization artifact도 수정하지 않는다.

## 61. 16개 slice 이후 통합 감사 및 첫 번째 합성 factor→selector 테스트 — 2026-10-27

### 61.1 현황 감사 범위와 증거 수준

`main@a03363856a2b96ae4227040b41e13fca65a9e277`을 정적 감사했다: `src/stockexercise/*.py` 28개(`__init__` 포함), `tests/test_*.py` 44개, 결정적 fixture family 16개. 개수와 실제 호출 관계는 **VERIFIED SOURCE**이며 현재 revision에서 모든 테스트가 통과했다는 증거는 아니다. 트리에 `scripts/` 실험 runner, 실제 `.ipynb`, `.github/workflows/` CI가 없다. 이것이 완료된 16개 bounded migration의 실패를 의미하지는 않는다.

확인된 기존 연결 검증:
- CSV loader에서 개별 전략 runner까지 실제 호출하는 full fixture-regression tests;
- `tests/test_usd_quant_accounting_refactor_regression.py`을 통한 공통 `usd_quant_accounting`과 USD/Quant 네 정책 각각 3,897행 oracle 비교;
- 여러 bounded 전략이 공유 `metrics.calendar_cagr` 및 `metrics.running_peak_mdd` 사용;
- 별개의 domestic fundamental-factor, synthetic domestic selector 및 seeded portfolio search 검증.

감사 시작 시 미검증 연결:
- 국내주식 factor 계산 결과를 selector에 실제 전달하는 통합 테스트를 확인하지 못함;
- 개별 strategy runner 자산곡선을 constrained portfolio search에 전달하는 경로(동일한 날짜 및 초기자본 필요)를 검증하지 못함;
- 2023년 국내주식 archive는 point-in-time 및 survivorship 안전성이 증명된 역사적 데이터가 아님;
- 범용 사용자 연구 실험 runner는 아직 구현되지 않음.

### 61.2 최소 테스트 구현 및 실행 검증

**테스트 파일 하나**를 추가했다.

```text
tests/test_domestic_factor_selection_integration.py
```

기존 프로덕션 함수와 계약을 변경하지 않고
`calculate_domestic_fundamental_factors` -> 합성된 종목·시각 metadata 명시 -> `DomesticEquitySelectionCandidate` -> `select_domestic_equities` 경로를 구성했다.

테스트 4개 범위:
1. 명시적인 합성 KOSPI/KOSDAQ 종목 5개: joint ranking, `100001, 100002` 선택, 음수 PER·미공개 데이터 제외, 입력 순서 불변;
2. 시가총액 원(KRW)과 재무 금액 억 원 단위, PER/PCR/PSR/GP-A 독립 기댓값; 실수로 1,000배 확대된 금액은 **숫자형 검증만으로는 탐지되지 않음**을 명시;
3. 엄격한 재무 factor 입력과 selector의 nullable factor를 구분하고 `MISSING_PSR`, 선택 개수 부족을 확인;
4. timezone-naive 합성 `data_available_at` 거부.

**VERIFIED EXECUTION — isolated local subset:** Python 3.13.5, pytest 9.0.2 및 `main`의 두 원본 production blob (`7b633d6e8c5e7640a673ec2fdd94239aaffc0fef`, `f52db77026e5089ef853e2d3c662987fedd797f3`)을 사용했다. `PYTHONPATH=src python -m pytest -q tests/test_domestic_factor_selection_integration.py` 실행 결과 **4 passed in 0.04s**; `compileall` 성공. 커밋된 테스트의 Git blob SHA `e897da8f8269776c60cc0f087c492850c8f09fa5`는 검사한 로컬 테스트와 동일하다.

**NOT RUN:** 전체 repository suite, Ruff(격리 환경에 미설치), GitHub CI. 따라서 전체 Gate F acceptance는 **pending**이다. 과거 target-16 병합 전의 `195 passed`를 이번 변경의 통과 개수로 재사용하지 않는다.

### 61.3 Compatibility / 미해결 사항 / 다음 단계

금융 수식, 종목 선정 eligibility/rank 규칙, frozen fixture, 수집 코드, public API를 변경하지 않았다. 합성된 시각은 실제 `published_at` / `available_at` provenance를 증명하지 않는다. candidate 조립은 **테스트 내부에서만** 수행하며 새 프로덕션 adapter 또는 PIT 데이터셋을 구현하지 않았다. 과거의 실제 32/35종목 선정 결과와도 동등성을 주장하지 않는다.

Pine Script 및 local KOSPI/KOSDAQ archive는 각각 `INSPECT / DEFER`를 유지한다. 다음 미검증 연결은 strategy output -> portfolio optimizer이고, 날짜/초기자본 차이가 발생하면 정규화·정렬 정책에 별도 승인이 필요하다.

**사용자 최신 `main`에서 필요한 실행 검증:**

```powershell
py -3.12 -m pytest -q tests/test_domestic_factor_selection_integration.py
py -3.12 -m pytest -q
py -3.12 -m ruff check .
git diff --check
git status --short
```

실제 출력과 `git rev-parse HEAD`를 확인하기 전에는 full-repository Gate F PASS로 기록하지 않는다.

### 61.4 전체 저장소 Gate F 종료 — 2026-10-27 사용자 로컬 검증

**신규 통합 테스트가 포함된 정확한 커밋에서 사용자 실행·보고:**

```text
git rev-parse HEAD
74901dbbb4dc60c93498648cffecda2df10e95b0

python -m pytest -q
199 passed in 3.32s

python -m ruff check .
All checks passed!
```

사용자가 전달한 터미널 출력에서 커밋 SHA와 전체 pytest 결과를 직접 확인했다. Ruff의 `All checks passed!`는 사용자가 별도로 확인했다고 보고했다. 일반적인 pytest discovery 하에서 전체 suite에는 신규 합성 domestic factor→selector 통합 테스트 4개가 포함된다. 따라서 이 제한된 test-only 변경의 **Gate F: PASS (USER-REPORTED — 전체 로컬 저장소)** 로 기록한다.

증거 한계: 이전 agent-run 격리 환경 focused `4 passed in 0.04s`와 별개다. **agent가 사용자 로컬 전체 pytest 또는 Ruff를 직접 실행하지 않았으며**, GitHub-hosted CI PASS도 확인하지 않았다. 이번 응답에는 사용자 로컬의 `git diff --check` / `git status --short` 상세 출력이 없다. 프로덕션 금융 semantics·공개 API·기존 frozen fixture·upstream PIT provenance는 변경되지 않았다.

**다음 검토 대상 — 구현 미승인:** 실제 전략별 백테스트 자산곡선과 `constrained_portfolio_search.PortfolioEquityCurve`의 동일 날짜·초기자본·valuation/accounting convention을 비교하고, 지원되는 동작에 근거한 최소 통합 테스트 범위를 제안한다.

## 62. Gate B–E KFAC/돌파 → 포트폴리오 탐색 테스트 전용 통합 (2026-10-27)

**기준:** `main@6035ed0b742cbb247e42ea4c4d77cefc0db8a7cb`. 이전 사용자의 `199 passed in 3.32s` 및 Ruff PASS는 **앞선 국내주식 factor→selector 커밋의 검증 결과**이며 이번 테스트의 새 acceptance로 재사용하지 않는다.

**Gate B / Gate C — 실제 데이터 대조:** KFAC와 BTC 돌파의 입력·frozen 자산 CSV 총 4개에서 날짜 2,087/2,087개가 중복 없이 일치하고 BTC 종가도 2,087/2,087개 일치한다. 각 첫 자산은 250,000원이며 모든 자산은 유한 양수다. 최종 frozen 자산은 800,356.55원, 971,838.5원이다. 최적화 실행과 별도로 기존 정수 절삭 방식에 따라 계산한 고정 50:50 합성 곡선은 앞 5행 `[250000,250000,258887,254779,255203]`, 최종 886,097원, CAGR 약 0.2478332333234472, MDD -50.21이다. long-only 결합의 최대 가능한 CAGR은 약 0.2681637426495731이므로 기본 하한 0.543은 수학적으로 불가능하다.

**Gate D 승인 범위:** 이미 계산된 전략 자산곡선의 분석적 결합만 테스트한다. 프로덕션 runner/API/기본 금융 규칙을 변경하지 않는다. 성공 경로 테스트에만 하한 `0.20`을 지정하며 투자 성과 목표로 해석하지 않는다. 새 실행 엔진·자본 배분 방식·공통 프로덕션 adapter를 도입하지 않는다.

**Gate E 구현:** `tests/test_kfac_volatility_portfolio_integration.py`에 다음 4개 테스트 추가:
1. 각 normalized CSV를 기존 loader로 읽고 기존 runner를 실행해 결과 자산 **전체 행**을 별도 frozen reference 및 공통 날짜 벡터와 대조;
2. 독립적인 frozen 50:50 전 기간 산술 기준의 최종 자산·CAGR·MDD 검증;
3. 기본 `PortfolioSearchConfig(seed=0)`에서 `NoEligiblePortfolioError`, 임계값·시도 횟수·sampled CAGR 수학적 상한 확인;
4. 테스트용 `PortfolioSearchConfig(seed=0,trials=32,cagr_floor=0.20)`을 반복 실행해 완전 결정성, 음이 아닌 합 1의 비중, 별도의 frozen 원본 행 재계산을 통한 selected 자산·지표 정합성 확인. 기대값 계산에 탐색기의 내부 private evaluator를 호출하지 않는다.

**현재 검증 증거:** 테스트 파일은 `Git blob e0a876636c2951aa2f0b626d53fb16f120f45970`이고 Python 3.13.5에서 syntax compile PASS, 100자 초과 line 0개다. 업로드한 Git blob은 구문 검사한 로컬 파일과 바이트 단위로 일치한다. Gate B의 전체 CSV 동등성 및 50:50 산술값은 GitHub 원본 전체 조사와 별도 산술로 검증했다.

**아직 검증하지 않음:** 새 focused pytest의 실제 전체 저장소 실행, 전체 pytest, Ruff(격리 환경에 미설치), GitHub CI. **Gate F는 PENDING**이며 현재 신규 테스트 4개가 실제로 통과했다고 주장하지 않는다.

**사용자 로컬에서 필요한 실행 명령:**

```powershell
python -m pytest -q tests/test_kfac_volatility_portfolio_integration.py
python -m pytest -q
python -m ruff check .
git rev-parse HEAD
git status --short
```

실제 출력을 받은 후에만 이번 통합 테스트의 전체 Gate F를 validated로 변경한다. 테스트는 실제 자본으로 운용 가능한 포트폴리오, 원본의 PIT 안전성, out-of-sample 성과를 증명하지 않는다. `docs/data-flow.ko.md` §35와 `docs/backtest-assumptions.ko.md` §27 참조.

### 62.1 Gate F 사용자 로컬 전체 검증 통과 — 2026-10-27

사용자는 `origin/main`을 신규 테스트 구현 커밋으로 fast-forward한 후 PowerShell 실행 결과를 제공했다. 다음은 **USER-REPORTED EXECUTION EVIDENCE**다.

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

사용자 출력에서 최초·마지막 `git status --short`, `git diff --check`는 모두 출력이 없었고, 로컬 작업 트리는 깨끗했으며 diff/whitespace 오류도 보고되지 않았다. `git pull --ff-only origin main`은 tested SHA까지 fast-forward를 완료했다. 전체 suite 203개에는 신규 통합 테스트 4개가 포함된다. 직전 국내주식 factor 통합 커밋의 199 PASS에서 정확히 4개 증가한 결과로, 새로운 테스트가 그 외에 추가됐다고 주장하지 않는다.

**Gate F: PASS — 사용자 로컬 검증, exact tested commit `a9d5900d420518ca7574654c78ae8680f1703c11`.** Agent가 사용자 로컬 전체 pytest/Ruff를 직접 실행하거나 GitHub-hosted CI를 관찰한 결과가 아니다. 실제 자본을 나눈 통합 계좌 성과 및 out-of-sample 검증도 아니다. 기존 금융 수식, 프로덕션 API, frozen fixture, portfolio-search 기본값은 변경하지 않았다. 이번 **문서 전용 Gate F 종료 커밋**에서 pytest/Ruff를 별도로 재실행했다고 주장하지 않으며, 테스트가 통과한 구현 트리는 보존한다.

이 단계의 문서와 작업 기록은 `d914d20`에서 확인했습니다. 이후 검증 결과는 1절에 정리했습니다. 실행 예제는 기존 포트폴리오 회계 규칙을 그대로 사용합니다.
