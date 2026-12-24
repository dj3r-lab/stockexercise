# 기존 구현에서 의도적으로 바꾼 규칙

[English](legacy-deviations.md) · [두 사례 실행 코드](../../examples/review_backtests.py)

## 1. SmallMT 달러 마켓타이밍

**15번째 이관 대상에서 승인한 오류 수정**

[기존 기준 파일](../../tests/fixtures/usd_quant_smallmt/expected_states.csv)과 [수정 후 기준 파일](../../tests/fixtures/usd_quant_smallmt/expected_corrected_states.csv)을 분리해 보관합니다. [회귀 테스트](../../tests/test_usd_quant_smallmt_regression.py)는 수정 후의 상태를 거래일별로 대조합니다.

1. **손절 판정 시점**을 바꿨습니다. 기존 기록에서는 SmallMT로 새로 진입한 83건이 모두 당일 청산됐습니다. [현재 코드](../../src/stockexercise/usd_quant_smallmt.py)는 거래일 시작 시 달러를 보유하고 있었는지 먼저 기록합니다. 기존 보유분만 직전 평가액으로 손절 여부를 판단하며, 새로 진입한 포지션은 이후 거래일부터 판정 대상에 포함합니다.
2. **매도 수량**을 제한했습니다. 기존 기록에서 달러 보유량이 음수였던 날은 3일로, 처음 발생한 2017-12-01의 잔고는 −165달러였습니다. 월별 매도량이 보유량을 초과하는 경우 남은 원화를 먼저 쓰고 실제 보유한 달러까지만 매도합니다. 실제로 이전한 금액에 맞춰 주식 배분액을 조정합니다. 별도의 원화 잔액 부족 문제는 [백테스트 가정 25절](../backtest-assumptions.ko.md)에 기록했습니다.

## 2. 제약조건이 있는 포트폴리오 무작위 탐색

**16번째 이관 대상에서 승인한 설계 변경**

### 첫 번째 입력의 평균 비중이 높았던 이유

[기존 네 입력의 표본추출 코드](../../tests/fixtures/portfolio_optimizer/build_fixture.py)는 남은 비중에 각도의 코사인 제곱을 곱해 차례로 비중을 배정합니다. 각도는 독립적으로 뽑으며 코사인 제곱의 기댓값은 각각 1/2입니다. 따라서 첫 번째 입력은 평균적으로 전체의 절반을, 두 번째 입력은 남은 절반의 절반을 받습니다. 마지막 두 입력은 평균적으로 나머지를 반씩 나눠 갖습니다.

| 입력 순서 | 1 | 2 | 3 | 4 |
|---|---:|---:|---:|---:|
| 기존 기대 비중 | 50% | 25% | 12.5% | 12.5% |
| 변경 후 기대 비중 | 25% | 25% | 25% | 25% |

입력 순서에 따라 서로 다른 선호를 부여하려 했다는 근거는 없었습니다. [현재 코드](../../src/stockexercise/constrained_portfolio_search.py)는 지수분포에서 독립적으로 뽑은 값들을 그 합으로 나눠 `Dirichlet(1, …, 1)` 분포를 따르는 비중 벡터를 만듭니다. 대칭성에 의해 네 비중의 기댓값은 각각 1/4입니다. 유한한 표본에서는 시드와 입력 순서가 여전히 결과에 영향을 줍니다.

### 그 밖의 변경 사항

- 행 번호가 같아도 날짜가 다르면 합산하지 않도록 모든 입력의 날짜 배열이 일치하는지 확인합니다.
- 선택한 비중은 계산과 결과 표시에 같은 정밀도로 사용합니다. 기존의 비대칭적인 반올림은 과거 동작을 비교할 때만 유지합니다.
- 조건을 만족하는 후보가 없으면 진단 정보와 함께 `NoEligiblePortfolioError`를 발생시킵니다.

[기존 비교 기준](../../tests/fixtures/portfolio_optimizer/metadata.json)은 과거의 표본추출 및 반올림 규칙을 재현한 기록입니다. [새 검증 기준](../../tests/fixtures/portfolio_optimizer/renewal_acceptance_seed0.json)은 변경한 탐색 방식의 결과입니다. [회귀 테스트](../../tests/test_constrained_portfolio_search_regression.py)에서는 유지한 후보 평가식과 새 표본추출 방식을 각각 검증합니다.
