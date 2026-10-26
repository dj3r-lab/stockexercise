# stockexercise

[English version](README.md)

정량 연구와 백테스트를 재구축하는 renewal 프로젝트다.

## 프로젝트 상태

이 repository는 private `stockexercise-legacy` archive의 clean successor다.
Legacy code, data, research note는 역사적 근거로 취급하며 behavior, assumption,
reference output을 이해한 뒤에만 migration한다.

현재 migration slice 열여섯 개가 Gate G까지 완료되었고 `main`에 통합되었다.

1. **KFAC BTC backtest**
   - 2,087-row equity full regression;
   - exact trade event 500개.
2. **BTC volatility breakout (`k=0.2`)**
   - 2,087-row equity full regression;
   - entry 1,491개 / next-row liquidation 1,490개.
3. **Inverse ETF backtest**
   - 301-row state full regression;
   - BUY 88 / SELL 44 / HOLD 169;
   - legacy PMA100/look-ahead/counter semantics를 compatibility에만 격리.
4. **Bidirectional leverage/inverse breakout**
   - 4,717-row source-derived state full regression;
   - LONG 1,782 / INVERSE 2,903 / FLAT 30 / SKIP 2;
   - simultaneous trigger 48건의 LONG priority 고정;
   - Decimal precision 28과 negative-cash 431건을 compatibility에서만 보존.
5. **USD/quant fixed 50:50 monthly rebalance**
   - 3,897-row source-derived state full regression;
   - USD-buy 123 / USD-sell 66 / HOLD 3,706;
   - negative residual-KRW 2,188 row를 compatibility에서만 보존;
   - final Asset 865,489,650 KRW, MDD -6.35%.
6. **KODEX 반도체 ETF volatility breakout (`k=0.2`)**
   - 4,181-row exact state full regression;
   - entry 2,559 / held-position exit 2,558;
   - same-row exit/re-entry 1,579;
   - `open == high` two-tick penalty exit 493;
   - final Asset 1,808,437,599 KRW, MDD -19.53%.
7. **TradingView strategy-4 account-state analytics**
   - 2,237-row analytics full regression;
   - LONG 172 / CLOSE 171 / NONE 1,894;
   - stale legacy CAGR를 shared calendar CAGR로 의도적으로 수정;
   - upstream signal/execution/fee/sizing은 명시적으로 deferred.
8. **Upbit fixed-return risk-management compatibility**
   - 65-input / 66-state / 65-managed-return full regression;
   - non-negative 38 / negative 27 branches;
   - final TotalAccount 28.150701063417365;
   - historical return provenance와 stale notebook MDD는 deferred.
9. **Domestic-equity fundamental factor calculation**
   - five-row / twelve-output frozen primary-path regression;
   - legacy total-assets-based PBR/ROE formula는 explicit compatibility name으로 격리;
   - live Selenium acquisition, exact notebook-version provenance, unsupported fallback path는 deferred.
10. **KOSPI/KOSDAQ Small composite market timing**
   - 2,107 aligned observation -> 2,098 exact signal-oracle row;
   - `BUY_CONDITION` 1,500 / `SELL_CONDITION` 598;
   - live acquisition, execution timing, downstream portfolio semantics는 deferred.
11. **Dynamic quant/USD inverse-volatility compatibility**
   - full 3,897-row source-derived state/weight regression;
   - 189 monthly rebalance = 103 USD-buy / 86 USD-sell;
   - final Asset 696,941,464 KRW; legacy MDD -6.04%; legacy CAGR 0.18196112182709445;
   - broader legacy `리스크패리티` label 대신 inverse-volatility naming 사용; corrected cash accounting은 deferred.
12. **Momentum-score quant/USD compatibility**
   - full 3,897-row source-derived score/weight/accounting regression;
   - 189 monthly rebalance = 126 USD-buy / 63 USD-sell; dynamic score update 178회;
   - final Asset 3,495,957,225 KRW; legacy MDD -10.62%; legacy CAGR 0.3093112519046879;
   - current-first 1..12개월 cumulative-horizon score와 source binary64 accounting order를 보존; corrected cash accounting과 canonical calendar CAGR는 deferred.

13. **국내 주식 factor-ranking/selection redesign**
   - 승인된 synthetic selection 계약에 대한 검증 완료. 과거 실제 선정 종목과의 동등성은
     주장하지 않으며 PR #10을 통해 통합.
14. **WMA 가중 모멘텀 quant/USD allocation**
   - 기존 shared accounting kernel을 재사용하는 target-specific source-derived 회귀 검증;
     PR #11을 통해 통합.
15. **SmallMT 달러 마켓타이밍 (오류 수정)**
   - 동일 row entry/exit 및 negative-USD 보유 문제를 target-local로 수정;
     source characterization과 corrected reference를 분리하여 검증, PR #12를 통해 통합.
16. **제약조건부 포트폴리오 random search (Gate D redesign)**
   - seed 기반 Dirichlet(1,...,1) sampler 및 엄격한 equity-curve 정합성 검사;
   - source evaluator 회귀와 분리된 renewal acceptance를 검증하고 PR #13으로 통합.

**현재 통합·검증 현황 (2026-10-26):** `main`에는 16개 target이 통합되어 있다.
16번째 target은 2026-10-26 PR #13으로 병합되었다 (merge commit
`75b2875c07bfea5dd7eec1f095d9d3aafd68b004`). 해당 병합 **이전** `main`의 마지막 사용자 검증 기록은
`165 passed in 2.59s`이며, 16번째 target의 사용자 로컬 소스 브랜치 검증은
`195 passed in 3.70s`, Ruff 통과다. 병합된 `main`에서 별도로 실행한
pytest/Ruff나 GitHub CI 통과 기록은 아직 주장하지 않는다. 상세는
`docs/validation.ko.md` 60.8절 및 `docs/migration/migration-map.ko.md` 26.9절 참조.

PR #8 shared-accounting 통합 당시의 과거 repository validation 결과:

```text
135 passed in 1.96s
All checks passed!
```

첫 열두 completed slice에서 실제 구현된 shared calculation boundary는 이제 metric
layer와 fifth/eleventh/twelfth quant/USD family의 좁은 monetary transition인
`stockexercise.usd_quant_accounting`을 포함한다. 세 allocation policy는
strategy-local로 유지하며 shared kernel은 세 frozen oracle 모두에 대해
regression-validated 상태다. Corrected/non-negative cash accounting, canonical
calendar CAGR, broader execution semantics, multi-series alignment, monetary
precision은 이 shared boundary 밖에 유지한다.

다섯 번째 migration target인
**`stockexercise-legacy/실험용/달러+퀀트 백테스트_코드만.ipynb`의 code cell 0**은
Gate G까지 완료했다. Narrow `usd_quant_50_50` compatibility core가 frozen
3,897-row source-derived path를 재현한다. 다섯 번째 slice 종료 시점 complete
repository validation은 `50 passed in 1.07s`, Ruff `All checks passed!`였다. Corrected
non-negative FX accounting과 canonical calendar CAGR는 의도적으로 deferred로
남긴다. Generic portfolio/rebalancing engine은 도입하지 않았다.

여섯 번째 migration target인
**`stockexercise-legacy/실험용/변동성돌파/변동성 돌파.ipynb` code cell 2**는
Gate G까지 완료했다. 별도 `etf_volatility_breakout` compatibility core가
frozen 4,181-row state path를 재현한다. 여섯 번째 slice 종료 시점 complete
repository validation은 `61 passed in 1.07s`, Ruff `All checks passed!`였다. Corrected
`open == high` execution과 broader volatility-breakout execution/accounting
abstraction은 의도적으로 deferred로 남긴다.

일곱 번째 selected target인 legacy TradingView strategy-4 accounting/analytics
workbook은 Gate G까지 완료했다. Narrow
`tradingview_strategy4_accounting_analytics` slice가 frozen 2,237-row
Asset/running-peak/drawdown/MDD path를 보존하고, stale legacy CAGR는 shared
`calendar_cagr`로 의도적으로 수정했으며, upstream signal/execution/fee/sizing
semantics는 명시적으로 deferred 상태로 유지한다. 일곱 번째 slice 종료 시점
complete repository validation은 `70 passed in 1.04s`, Ruff `All checks passed!`였다.

여덟 번째 selected target인 legacy Upbit/TradingView notebook의 fixed-return
`Kriskmanagement` transformation은 Gate G까지 완료했다. Target-specific
`upbit_risk_management` core는 frozen 65-input / 66-state /
65-managed-return path를 재현하며 38 / 27 branch split을 보존한다. 여덟 번째
slice 종료 시점 complete repository validation은 `79 passed in 1.14s`, Ruff
`All checks passed!`였다. Historical trade provenance, stale notebook MDD output, generic
risk-management abstraction은 compatibility claim 밖에 명시적으로 유지한다.

아홉 번째 domestic-equity fundamental-factor slice는 Gate G까지 완료되었고
PR #4를 통해 `main`에 통합되었다. Target-specific pure calculator가 frozen
five-row / twelve-output primary-path fixture를 재현하며, observed legacy
PBR/ROE의 total-assets-based formula는 explicit compatibility name으로 격리한다.
아홉 번째 slice 종료 시점 complete repository validation은 `90 passed in 0.98s`,
Ruff `All checks passed!`였다.

열 번째 KOSPI/KOSDAQ Small composite market-timing slice는 Gate G까지 완료되었고
PR #5를 통해 `main`에 통합되었다. Pure signal core는 2,107 normalized aligned
close에서 2,098-row frozen oracle을 exact 재현하며 `BUY_CONDITION` 1,500,
`SELL_CONDITION` 598을 보존한다. 열 번째 slice 종료 시점 complete repository validation은
`99 passed in 1.01s`, Ruff `All checks passed!`였다.

열한 번째 dynamic quant/USD inverse-volatility slice는 Gate G까지 완료되었고 PR #6을 통해 `main`에 통합되었다 (merge commit `0a2b0b1a78f85c64425e33c2654b5aba12aec1a1`). Target-specific compatibility core가 frozen 3,897-row state/weight oracle과 source-specific binary64 rebalance arithmetic을 재현한다. User-local validation은 focused target suite `13 passed in 0.35s`, complete repository `112 passed in 1.25s`, Ruff `All checks passed!`로 통과했다.

열두 번째 momentum-score quant/USD slice는 Gate G까지 완료되었고 PR #7을 통해 `main`에 통합되었다 (merge commit `63efd6257fc385aa57a454f1ddbdbbf0864c9d83`). Target-specific `usd_quant_momentum_score` core가 frozen 3,897-row score/weight/accounting oracle을 재현하며 source-defined 50:50 warm-up, current-first 1..12개월 cumulative-horizon score, endpoint cap, initial-zero-return daily population std, source-specific binary64 rebalance arithmetic을 보존한다. User-local validation은 focused target suite `15 passed in 0.72s`, complete repository `127 passed in 3.23s`, Ruff `All checks passed!`로 통과했다. Post-validation review는 narrow fifth/eleventh/twelfth quant/USD accounting-kernel candidate를 이후 별도 refactor 대상으로 승인했으며 이번 slice에는 extraction을 포함하지 않는다.

이후 별도 behavior-preserving refactor에서 승인된 boundary를
`stockexercise.usd_quant_accounting`으로 추출했고 PR #8을 통해 `main`에
통합했다 (merge commit `6ebaf4c983b4ca210b6b1fe88e2840cc8b0108a9`).
다섯 번째·열한 번째·열두 번째 runner는 monetary state transition을 shared
kernel에 위임하고 allocation-policy logic은 각각의 strategy module에 유지한다.
최종 user-local acceptance는 selected refactor + 세 strategy regression
`13 passed in 1.24s`, complete repository `135 passed in 1.96s`, Ruff
`All checks passed!`였다. Frozen fixture와 tolerance는 변경하지 않았다.

## 목표

- economically meaningful legacy behavior를 보존하거나 의도적으로 교체한다.
- backtest를 reproducible, testable, auditable하게 만든다.
- reusable calculation logic을 data I/O 및 presentation side effect와 분리한다.
- credential, machine-specific path, large/local raw artifact를 source code에서
  배제한다.
- 여러 concrete migration target이 필요성을 입증한 뒤에만 shared abstraction을
  도입한다.
- research notebook과 reusable library code를 분리한다.

## Repository 구조

```text
stockexercise/
├── src/stockexercise/        # reusable Python package
├── tests/                    # unit and regression tests
│   └── fixtures/             # deterministic regression fixtures
├── notebooks/                # exploratory research only
├── data/                     # local data policy/documentation
└── docs/                     # architecture, migration, assumptions, validation
```

## 현재 구현 구조

```text
normalized strategy input
    ├─ KFAC Date/close CSV ─────────────→ stockexercise.kfac
    ├─ volatility-breakout OHLC CSV ───→ stockexercise.volatility_breakout
    ├─ inverse-ETF aligned CSV ─────────→ stockexercise.inverse_etf
    ├─ bidirectional aligned OHLC CSV ──→ stockexercise.bidirectional_breakout
    ├─ USD/quant normalized CSV pair ───→ stockexercise.usd_quant_50_50
    ├─ ETF volatility-breakout OHLC CSV → stockexercise.etf_volatility_breakout
    ├─ TradingView account-state CSV ───→ stockexercise.tradingview_strategy4_analytics
    ├─ ordered return CSV ──────────────→ stockexercise.upbit_risk_management
    ├─ normalized fundamental input ────→ stockexercise.domestic_fundamental_factors
    ├─ aligned small-cap closes ────────→ stockexercise.small_cap_market_timing
    ├─ locked FX/quant rows ────────────→ stockexercise.usd_quant_inverse_volatility
    ├─ locked FX/quant rows ────────────→ stockexercise.usd_quant_momentum_score
    ├─ domestic selection candidates ──→ stockexercise.domestic_equity_selection
    ├─ WMA FX/quant rows ──────────────→ stockexercise.usd_quant_wma
    ├─ aligned SmallMT/FX/quant rows ─→ stockexercise.usd_quant_smallmt
    └─ aligned strategy equity curves → stockexercise.constrained_portfolio_search (branch)

quant/USD family runners
    ├─ usd_quant_50_50 ────────────────┐
    ├─ usd_quant_inverse_volatility ───┼─→ stockexercise.usd_quant_accounting
    ├─ usd_quant_momentum_score ───────┤
    └─ usd_quant_wma ─────────────────┘

strategy-produced equity series
    ├─ KFAC ───────────────────────────┐
    ├─ volatility breakout ────────────┤
    ├─ bidirectional breakout ─────────┤
    └─ ETF volatility breakout ─────────┤
                                      ↓
                            stockexercise.metrics
                                ├─ calendar_cagr
                                └─ running_peak_mdd
```

main에 통합된 열여섯 migration slice는 서로 다른 execution, sizing, accounting, alignment,
precision semantics를 의도적으로 보존한다. Shared abstraction은 반복 migration
evidence가 실제로 정당화한 behavior에만 제한한다.

## 개발 환경

Python 3.12 이상이 필요하다.

```bash
python -m pip install -e ".[dev]"
python -m pytest -q
python -m ruff check .
```

16번째 target의 **사용자 로컬 소스 브랜치** 검증 (PR #13 병합 전 실행, 병합 후 재실행 아님):

```text
195 passed in 3.70s
All checks passed!
```

PR #13 병합 **이전** `main` 마지막 검증 기록: `165 passed in 2.59s`, Ruff 통과.
병합 후 `main`에서 다시 실행한 검증 결과는 아직 보고되지 않았다.

## 문서

Canonical project documentation:

- `docs/architecture.md`
- `docs/data-flow.md`
- `docs/backtest-assumptions.md`
- `docs/validation.md`
- `docs/migration/legacy-inventory.md`
- `docs/migration/migration-map.md`

각 canonical English 문서는 synchronized Korean counterpart를 가진다.

## Legacy reference

Historical implementation은 별도의 private `stockexercise-legacy` repository에
보존한다. Renewal repository는 legacy tree를 통째로 복사하지 않고 inventory,
as-is tracing, baseline capture, migration decision, implementation, validation,
handoff 순으로 component를 점진적으로 migration한다.
