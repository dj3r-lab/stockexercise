# stockexercise

[English](README.md) · [실행 예제](examples/review_backtests.py) · [검증 기록](docs/validation.ko.md) · [백테스트 가정](docs/backtest-assumptions.ko.md)

주식·ETF·비트코인·원달러 환율을 다룬 개인 퀀트 연구 프로젝트입니다. 기존 백테스트를 Python 모듈로 옮기면서 거래일별 매매 내역, 보유 수량, 현금 잔액을 대조했습니다. 기존 결과를 재현한 경우와 계산 규칙을 바꾼 경우를 구분해 기록합니다.

**작업 기여**

원본 프로젝트(`stockexercise-legacy`)는 저([@dj3r-lab](https://github.com/dj3r-lab)) 혼자 수행했습니다. 연구 주제 선정부터 전략 설계, 코드 작성, 백테스트와 결과 분석까지 모두 제가 직접 했습니다. **이 저장소의 리뉴얼은 제가 ChatGPT와 함께 진행했습니다.** 기존 코드의 동작 분석, 모듈 재구성, 테스트 작성과 문서화 과정에서 협업했습니다.

**16개 이관 대상** · **자동화 테스트 204개 통과** · **Python 3.12 이상**

[이관 대상 16개](docs/migration/migration-map.ko.md)에는 전략과 분석 모듈, 데이터 처리 및 자산배분 로직이 포함됩니다. [테스트](tests/)와 예제는 [고정 입력 자료](tests/fixtures/)를 읽어 [Python 모듈](src/stockexercise/)을 실행합니다.

## 두 사례를 직접 확인하기

저장소 최상위 폴더에서 가상환경을 활성화한 뒤 실행합니다. 패키지를 설치하면 예제와 테스트는 저장소에 포함된 데이터만으로 실행됩니다. API 키나 원본 저장소는 필요하지 않습니다.

```bash
python -m pip install -e ".[dev]"
python examples/review_backtests.py
```

예제는 저장해 둔 기존 계산 결과와 현재 코드를 실행한 결과를 비교합니다. 원본 노트북을 다시 실행하거나 파일을 덮어쓰지 않습니다.

## 1. 달러를 사자마자 모두 팔았던 이유

SmallMT 달러 마켓타이밍 전략에서는 새로 매수한 달러가 곧바로 손절 판정 대상에 포함됐습니다. 기존 기록에서 신규 진입 83건이 모두 그날 청산됐습니다.

리뉴얼에서는 거래일 시작 시점에 이미 보유한 포지션에만 손절 규칙을 적용했습니다. 월별 리밸런싱에서 필요한 매도량이 달러 보유량을 초과하면 남은 원화를 먼저 쓰고, 보유한 달러까지만 매도하도록 수정했습니다.

| 2007-01-02부터 2022-10-07까지 3,897거래일 | 기존 기록 | 수정 후 |
|---|---:|---:|
| 신규 진입 | 83건 | 44건 |
| 진입 당일 청산 | 83건 | 0건 |
| 달러 보유량이 음수인 날 | 3일 | 0일 |

**남은 문제**도 있습니다. 수정 후에도 수수료를 반영한 원화 잔액이 3일간 음수였고, 최저 잔액은 약 −13,575원이었습니다. 달러 보유량과 원화 잔액은 각각 검증해야 합니다.

[전략 코드](src/stockexercise/usd_quant_smallmt.py) · [3,897행 회귀 테스트](tests/test_usd_quant_smallmt_regression.py) · [수정 근거](docs/migration/legacy-deviations.ko.md)

## 2. 입력 순서가 포트폴리오 후보에 미친 영향

네 전략의 자산곡선을 조합할 때 기존 방식은 각도를 균등하게 뽑아 비중으로 변환했습니다. 이때 첫 번째 입력의 기대 비중은 50%, 마지막 입력은 12.5%입니다. 수익률을 비교하기 전부터 순서에 따라 배정되는 비중이 달랐습니다.

리뉴얼에서는 `Dirichlet(1, 1, 1, 1)` 분포를 사용해 각 입력의 기대 비중을 25%로 맞췄습니다. 아래 그래프는 난수 시드를 0으로 고정하고 두 방식으로 각각 생성한 **후보 1,751개 전체의 평균 비중**을 보여줍니다.

![기존 방식의 평균 비중은 입력 순서대로 50.11%, 25.21%, 12.62%, 12.06%이고, 변경 후에는 24.93%, 25.05%, 25.09%, 24.94%입니다.](docs/figures/portfolio-weights.svg)

25%는 각 입력의 기댓값입니다. 개별 후보의 비중은 서로 다르며, 유한한 표본에서는 입력 순서에 따라 최종 선택도 달라질 수 있습니다.

[탐색 코드](src/stockexercise/constrained_portfolio_search.py) · [두 방식의 검증 기준](tests/test_constrained_portfolio_search_regression.py) · [표본추출 방식 변경 근거](docs/migration/legacy-deviations.ko.md)

## 검증 범위

```bash
python -m pytest -q
python -m ruff check .
```

기존 결과와의 일치 여부와 의도한 수정 사항을 별도로 검증합니다. KFAC는 같은 날 종가로 신호를 계산하고 체결합니다. 인버스 ETF는 당일 종가를 참조해 당일 시가에 매수하는 기존 규칙을 재현해 미래정보 참조 문제가 남아 있습니다. 자산곡선을 합성한 결과만으로는 실제 계좌의 리밸런싱 비용이나 표본 외 수익성을 판단할 수 없습니다.

| 더 살펴볼 내용 | 관련 자료 |
|---|---|
| 입력에서 계산 결과까지 | [구조](docs/architecture.ko.md) · [데이터 흐름](docs/data-flow.ko.md) |
| 국내 주식 재무 지표와 종목 선정 시점 | [합성 데이터 통합 테스트](tests/test_domestic_factor_selection_integration.py) |
| 비트코인 두 전략의 날짜와 자산곡선 대조 | [통합 테스트](tests/test_kfac_volatility_portfolio_integration.py) |
| 원본 자료와 외부 공유 범위 | [원본 조사 기록](docs/migration/legacy-inventory.ko.md) · [데이터 출처와 공유 시 유의사항](data/README.ko.md) |
