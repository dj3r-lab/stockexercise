# 검증

[English version](validation.md)

## 1. 목적과 상태

이 문서는 `stockexercise` 리뉴얼 프로젝트의 재현성과 검증 근거를 기록한다.

첫 migration target의 현재 Gate C 상태:

- **Target:** `stockexercise-legacy/KFAC/백테스트.py`
- **Legacy reference revision:** `7574aea6b09207b9704261338c3da10071d9cc95`
- **Baseline 상태:** **in progress**
- **Input identity 및 구조적 무결성:** 검증됨
- **Legacy execution/reference output:** 아직 미검증
- **Renewal regression comparison:** KFAC-equivalent renewal implementation이 아직 없으므로 현재 해당 없음

따라서 현재 단계에서는 재현 가능한 금융 baseline이 완전히 capture되었다고 주장하지 않는다.

## 2. KFAC input workbook identity

첫 Gate C 입력은 legacy revision `7574aea6b09207b9704261338c3da10071d9cc95`에 저장된 다음 exact workbook이다.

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

## 6. 최초 및 마지막 관찰 row

첫 data row:

| Date | open | high | low | close | volume | value |
|---:|---:|---:|---:|---:|---:|---:|
| 20170925 | 4201000 | 4333000 | 4175000 | 4322000 | 132.48475499 | 560214613.8164 |

마지막 data row:

| Date | open | high | low | close | volume | value |
|---:|---:|---:|---:|---:|---:|---:|
| 20230612 | 34345000 | 34480000 | 33950000 | 34059000 | 2362.40456114 | 80694211076.02605 |

## 7. 남아 있는 baseline gap

다음 사항은 아직 검증되지 않았다.

- 원본 data provider 및 acquisition process;
- workbook 생성 당시 timezone convention;
- 저장된 legacy 결과 생성에 사용된 historical Python, pandas, openpyxl, matplotlib 및 관련 dependency version;
- `KFAC/KRW-BTC_20230613_Asset_20170925-20230612.xlsx`가 정확히 동일한 inspected legacy revision, input workbook, parameter, environment에서 생성되었는지 여부;
- controlled legacy execution에서의 exact reference trade event, cash/BTC state, equity path, CAGR, MDD.

기존 full-period output workbook은 여전히 **candidate reference artifact**이며, 아직 verified regression baseline이 아니다.

## 8. 다음 validation 단계

위에서 identity를 고정한 input을 사용하여 legacy revision `7574aea6b09207b9704261338c3da10071d9cc95`의 `KFAC/백테스트.py` 동작을 다음 encoded parameter로 실행하거나 정확히 재현한다.

- `DateFrom = 20170925`
- `DateTo = 20230612`
- initial cash = `250000`
- fixed trade notional = `100000`
- fee `F = 0.0005`
- SMA window = `5`

대표 intermediate state와 final output을 capture한 뒤 `KFAC/KRW-BTC_20230613_Asset_20170925-20230612.xlsx`와 비교한다. 이 비교가 재현 가능해지기 전에는 compatibility를 분류하지 않는다.
