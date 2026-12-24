# 데이터 출처와 외부 공유

[English](README.md) · [프로젝트 소개](../README.ko.md) · [검증 기록](../docs/validation.ko.md)

내려받은 원본은 `raw/`에, 로컬에서 가공한 자료는 `processed/`에 둡니다. 두 디렉터리는 폴더 유지를 위한 파일만 Git에 포함합니다. 대용량 원본과 가공 시세 자료는 Git 외부에 보관합니다. 데이터를 추가할 때는 출처, 수집 방법, 기간, 필드 정의와 재배포 조건을 기록합니다.

## 저장소에 포함된 자료

테스트는 [tests/fixtures](../tests/fixtures/)에 저장한 소규모 고정 입력과 기대 결과를 사용합니다. [실행 예제](../examples/review_backtests.py)는 외부 데이터 제공처에 접속하지 않고 이 파일들을 읽습니다. 원본 수집이나 비공개 보관 자료에서 기준 파일을 다시 생성하는 작업은 별도입니다.

| 구분 | 출처와 해석 |
|---|---|
| 과거 시세와 재무 자료 | [비트코인](../tests/fixtures/kfac/metadata.json), [ETF](../tests/fixtures/etf_volatility_breakout/metadata.json), [소형주 지수](../tests/fixtures/small_cap_market_timing/metadata.json), [재무제표](../tests/fixtures/domestic_fundamental_factors/metadata.json)에는 과거 파일에서 추출한 관측값이 들어 있습니다. |
| SmallMT 예제 | [환율과 자산 시계열](../tests/fixtures/usd_quant_50_50/metadata.json)을 [시점별 신호와 기존 결과](../tests/fixtures/usd_quant_smallmt/metadata.json)에 맞춰 비교합니다. 수정 후 동작은 [별도 기준](../tests/fixtures/usd_quant_smallmt/corrected_metadata.json)에 기록했습니다. |
| 포트폴리오 예제 | [네 전략의 과거 자산곡선](../tests/fixtures/portfolio_optimizer/metadata.json)을 사용합니다. 기존 방식의 비교 기준은 시드 0으로 다시 생성했고 최초 실험의 시드는 확인되지 않았습니다. |
| 합성 종목 선정 예제 | [국내 주식 후보](../tests/fixtures/domestic_equity_selection/metadata.json)는 순위와 정보 이용 가능 시점을 검사하기 위해 만든 가상 자료입니다. [통합 테스트](../tests/test_domestic_factor_selection_integration.py)도 합성 데이터를 사용합니다. |
| 그 밖의 기록 | [TradingView](../tests/fixtures/tradingview_strategy4_accounting_analytics/metadata.json)는 저장된 계좌 상태에서 시작합니다. [업비트 수익률 배열](../tests/fixtures/upbit_risk_management/metadata.json)은 노트북에 기록되기 전 출처를 확인하지 못했습니다. |

## 외부 공유

현재 저장소는 비공개입니다. 과거 입력의 출처는 기록했지만 재배포 가능 여부는 확인되지 않았습니다. 외부에 공유하기 전에는 원본과 가공 시계열의 제공처별 이용 조건, 과거 파일에 포함된 민감정보, Git 이력에 남은 작성자 연락처를 확인해야 합니다. 과거 시세를 제외한 시연이 필요하다면 위의 합성 종목 선정 테스트를 활용할 수 있습니다.
