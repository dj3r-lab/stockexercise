# Current Handoff Snapshot

Last updated: 2026-12-24 11:27 KST
Active gate: Gate G — Documentation and handoff
Active target: 채용용 프로젝트 소개, 실행 가능한 비교 사례, 데이터 출처와 공유 범위
Overall status: validated — 작업 브랜치 검증 완료. 병합 상태는 GitHub의 PR과 main 이력에서 확인한다.

Last completed:
- USER DECISION: 원본 연구·전략 설계·구현·백테스트·분석 전부를 사용자가 단독 수행했고 리뉴얼은 ChatGPT와 공동 진행했음을 한영 README에 명시했다.
- VERIFIED: 두 사례를 실행하는 예제와 테스트를 추가했다. 별도 환경에서 전체 204개 테스트와 Ruff 검사를 통과했다. 전략 코드와 기존 검증 자료는 변경하지 않았다.
- VERIFIED: 데이터 출처와 외부 공유 시 확인할 사항을 양 언어로 정리했다.

Current work:
- 변경본의 검증 근거는 WL-20261224-02에 있다. 사용자가 검증 통과 후 이번 PR의 main 병합을 승인했다.

Blockers:
- 외부 공유 전 시세·파생 자료의 재배포 조건과 과거 파일, 커밋 작성자 연락처를 확인해야 한다. 저장소는 비공개 상태다.
- SmallMT의 원화 부족, 일부 기존 전략의 체결 시점, 실제 통합 계좌 비용 및 표본 외 검증은 미해결이다. Pine Script와 로컬 지수 자료 이관은 계속 보류한다.

Open questions:
- 외부에 보여줄 데이터의 범위와 무차입 원화 처리 규칙은 미결정이다.

Next action:
- 외부 공유를 준비할 때 `data/README.ko.md`의 자료별 출처를 기준으로 원본 제공처의 재배포 조건을 확인한다.

Relevant evidence:
- Code: `examples/review_backtests.py`.
- Tests: `tests/test_review_example.py`, `tests/test_usd_quant_smallmt_regression.py`, `tests/test_constrained_portfolio_search_regression.py`.
- Documentation: `README.ko.md`, `docs/validation.ko.md` §1, `docs/backtest-assumptions.ko.md` §25, `docs/migration/legacy-deviations.ko.md`, `data/README.ko.md` 및 영문판.
- Git: base `main@d914d20a3bcadfdb2d2b8e09488f709ff6884dca`, branch `renewal/portfolio-review-examples`.

---

# Chronological Work Log

## WL-20260920-01 — Renewal work log bootstrap

**Time:** 2026-09-20 12:53 KST  
**Status:** validated  
**Gate:** Gate G — Documentation and handoff

### Objective

현재 실제 repository와 canonical documentation을 기준으로 리뉴얼 진행 상태를 복구하고, 이후 세션에서 즉시 작업을 재개할 수 있도록 최초 operational work log를 구축한다.

### Starting point

- renewal `main`의 확인된 시작 revision은 `d5243a4824af0809da53e8ea7e88e9c75730e7ef`이었다.
- `docs/worklog/renewal-worklog.ko.md`는 존재하지 않았다.
- Gate A legacy inventory는 English/Korean pair로 존재했다.
- 첫 migration target인 KFAC BTC backtest의 Gate B as-is data flow는 English/Korean pair로 존재했다.
- 해당 data-flow 문서는 다음 validation boundary를 Gate C baseline capture로 명시하고 있었다.
- renewal package에는 아직 KFAC-equivalent implementation이 없고, 테스트는 package import/version smoke test만 존재했다.

### Scope inspected

- renewal repository tree on `main`
- recent renewal Git history
- `docs/migration/legacy-inventory.md`
- `docs/migration/legacy-inventory.ko.md`
- `docs/data-flow.md`
- `docs/data-flow.ko.md`
- `src/stockexercise/__init__.py`
- `tests/test_smoke.py`
- legacy revision `7574aea6b09207b9704261338c3da10071d9cc95`
- legacy `KFAC/` artifact listing, including the backtest source and candidate input/output workbooks

### Work performed

- Work Log Standard v1.0에 맞춰 `Current Handoff Snapshot`을 최초 작성했다.
- 현재 active gate를 Gate C, active target을 KFAC BTC backtest로 설정했다.
- 이미 확인된 Gate A/Gate B 결과와 아직 미검증인 Gate C 항목을 분리해 기록했다.
- 다음 작업을 KFAC input workbook inspection이라는 하나의 즉시 실행 가능한 단계로 고정했다.
- repository/canonical documentation에서 확인되지 않은 과거 세부 작업은 소급하여 추정하거나 별도 entry로 만들지 않았다.

### Result

- VERIFIED: 현재 프로젝트 상태를 복구할 수 있는 최초 handoff snapshot이 생성되었다.
- VERIFIED: 다음 작업은 Gate C baseline capture의 첫 단계인 KFAC input workbook inspection이다.
- 이 기록은 기존 기술적 사실을 재정의하지 않으며 canonical documentation을 대체하지 않는다.

### Decisions

None.  
이번 작업은 기존 repository evidence를 operational record로 bootstrap한 것이며 migration semantics, architecture, compatibility에 대한 새로운 결정을 내리지 않았다.

### Validation

- repository tree를 확인하여 bootstrap 이전에 work log 파일이 없음을 검증했다.
- Gate A 완료 범위는 `docs/migration/legacy-inventory.*`의 conclusion과 대조했다.
- KFAC Gate B 상태와 다음 Gate C boundary는 `docs/data-flow.*`와 대조했다.
- legacy reference revision과 `KFAC/백테스트.py`, candidate input/output workbook의 존재를 GitHub repository evidence로 재확인했다.
- renewal implementation/test 상태를 `src/stockexercise/__init__.py`와 `tests/test_smoke.py`로 재확인했다.
- baseline execution/regression comparison은 이번 작업의 범위가 아니므로 수행하지 않았다.

### Documentation impact

No canonical documentation change required.  
이 작업은 non-canonical operational record인 work log를 최초 생성하는 작업이며, architecture, data flow, backtest assumption, migration classification 또는 validation 결과 자체를 변경하지 않는다.

### Compatibility

- 코드 변경 없음.
- 금융/백테스트 동작 변경 없음.
- legacy compatibility claim 없음.
- 기존 canonical documentation의 의미 변경 없음.

### Risks / unknowns

- KFAC baseline은 아직 capture되지 않았다.
- candidate legacy output workbook의 생성 provenance와 exact reproducibility는 아직 검증되지 않았다.
- input workbook의 상세 data contract와 historical dependency environment는 아직 미확인이다.

### Next action

`stockexercise-legacy@7574aea6b09207b9704261338c3da10071d9cc95/KFAC/KRW-BTC_20230613.xlsx`를 검사하여 stable identity, row count, columns, date range/order, duplicate dates, missing values를 기록한다.

### References

- Code: `stockexercise-legacy/KFAC/백테스트.py`; `src/stockexercise/__init__.py`
- Tests: `tests/test_smoke.py`
- Docs: `docs/migration/legacy-inventory.md`, `docs/migration/legacy-inventory.ko.md`, `docs/data-flow.md`, `docs/data-flow.ko.md`
- Git: renewal base `d5243a4824af0809da53e8ea7e88e9c75730e7ef`; legacy reference `7574aea6b09207b9704261338c3da10071d9cc95`


## WL-20260920-02 — KFAC input workbook inspection

**Time:** 2026-09-20 13:05 KST  
**Status:** validated  
**Gate:** Gate C — Baseline capture

### Objective

첫 migration target의 baseline capture를 시작하기 전에 `KFAC/KRW-BTC_20230613.xlsx`의 exact identity, schema, date ordering, duplicate/missing data 여부 및 기본 구조적 무결성을 검증한다.

### Starting point

- KFAC as-is flow는 이미 `docs/data-flow.*`에 문서화되어 있었다.
- input workbook은 Gate C candidate였지만 row/column 구조와 stable identity가 아직 canonical validation record에 없었다.
- stored full-period output workbook은 candidate reference artifact였으며 아직 reproducible baseline으로 인정되지 않았다.

### Scope inspected

- legacy revision `7574aea6b09207b9704261338c3da10071d9cc95`
- `KFAC/KRW-BTC_20230613.xlsx`
- `KFAC/백테스트.py`
- workbook OOXML metadata, shared strings, worksheet values

### Work performed

- exact GitHub blob을 base64로 읽어 workbook bytes를 검사했다.
- file size, Git blob SHA, SHA-256을 고정했다.
- worksheet used range, row count, column order 및 missing values를 확인했다.
- 모든 `Date` 값을 calendar date로 검증하고 strict ordering, duplicate, adjacent calendar-day gap을 검사했다.
- OHLC ordering, negative volume/value, worksheet formula 존재 여부를 검사했다.
- 검증 결과를 `docs/validation.md`와 `docs/validation.ko.md`에 동기화하여 기록했다.

### Result

- VERIFIED: input Git blob SHA = `db2c9ff361f5e972e7d8b016deed028652c2a600`.
- VERIFIED: file size = 162,265 bytes.
- VERIFIED: SHA-256 = `17069b227d7082601fa2f060ea1f2d10a92e0c41af1f205b967a130ebf6646f8`.
- VERIFIED: `Sheet1`, used range `A1:G2088`, header 1 row + data 2,087 rows.
- VERIFIED: columns are `Date, open, high, low, close, volume, value`; all seven columns have zero missing values.
- VERIFIED: dates run from `20170925` to `20230612`, are strictly increasing, unique, and contain no calendar-day gaps.
- VERIFIED: OHLC ordering violations 0; negative volume rows 0; negative value rows 0; worksheet formulas 0.
- The input is structurally suitable to proceed to controlled legacy execution.

### Decisions

None.  
Input validation does not decide migration semantics or whether same-close execution, fee handling, accounting, or metrics should be preserved.

### Validation

- Workbook bytes were read from the exact legacy Git blob.
- Header/schema and all 2,087 data rows were inspected.
- 2,087 unique dates equal the complete inclusive calendar-day span from 2017-09-25 through 2023-06-12.
- Canonical EN/KO validation documents were created and synchronized.
- Legacy backtest execution and comparison with the stored output workbook were NOT RUN in this entry.

### Documentation impact

Created:
- `docs/validation.md`
- `docs/validation.ko.md`

These files now contain the canonical Gate C input validation evidence and explicitly label the overall baseline as still in progress.

### Compatibility

- No code change.
- No financial/backtest behavior change.
- No compatibility claim.
- Candidate stored output remains unverified as a regression baseline.

### Risks / unknowns

- Original data provider/acquisition provenance remains unknown.
- Timezone semantics remain unknown.
- Historical dependency environment remains unknown.
- Stored full-period output provenance and reproducibility remain unverified.

### Next action

Reproduce the legacy KFAC backtest using the validated input, capture representative intermediate and final outputs, and compare them against `KFAC/KRW-BTC_20230613_Asset_20170925-20230612.xlsx`.

### References

- Code: `stockexercise-legacy/KFAC/백테스트.py`
- Tests: no financial regression test yet
- Docs: `docs/data-flow.md`, `docs/data-flow.ko.md`, `docs/validation.md`, `docs/validation.ko.md`
- Git: input blob `db2c9ff361f5e972e7d8b016deed028652c2a600`; validation commits `36d65b086d69e30c4cb7157deaf35ae03ffba060`, `844de666e2cc588444132928c8e8fe578ef34e63`


## WL-20260920-03 — KFAC legacy baseline reproduction

**Time:** 2026-09-20 13:18 KST  
**Status:** validated  
**Gate:** Gate C — Baseline capture

### Objective

Validated KFAC input을 사용해 `KFAC/백테스트.py`의 inspected legacy semantics를 재현하고, stored full-period output workbook과 row-by-row로 비교하여 reproducible reference baseline을 확정한다.

### Starting point

- input workbook identity와 structural integrity는 이미 검증되어 있었다.
- stored full-period output workbook은 candidate reference artifact였으나 exact reproducibility는 아직 검증되지 않았다.
- renewal implementation은 아직 존재하지 않았다.

### Scope inspected

- legacy revision `7574aea6b09207b9704261338c3da10071d9cc95`
- `KFAC/백테스트.py`
- validated input `KFAC/KRW-BTC_20230613.xlsx`
- candidate output `KFAC/KRW-BTC_20230613_Asset_20170925-20230612.xlsx`

### Work performed

- inspected source의 parameter와 연산 순서를 그대로 따라 5-row SMA, buy/sell condition, fee, cash/BTC accounting, row-level rounded equity, running MDD, final CAGR을 재현했다.
- BUY/SELL event와 representative intermediate state를 capture했다.
- stored output workbook의 pandas index, Date, Asset, CAGR, MDD를 전 2,087행에 대해 비교했다.
- output workbook의 Git blob SHA, file size, SHA-256을 고정했다.
- canonical EN/KO validation 문서를 Gate C complete 상태로 갱신했다.

### Result

- VERIFIED: full-period trade event 500건 — BUY 250, SELL 250.
- VERIFIED: final position is flat.
- VERIFIED: final cash = `800356.5522959797`.
- VERIFIED: final equity = `800356.55`.
- VERIFIED: CAGR = `0.2258095453047788`.
- VERIFIED: MDD = `-14.48%`.
- VERIFIED: worst drawdown is first reached on `20171214`.
- VERIFIED: stored 2,087 rows versus reproduced output:
  - pandas index mismatch 0
  - Date mismatch 0
  - Asset mismatch 0
  - max absolute Asset difference 0
  - CAGR mismatch at abs tolerance `1e-12`: 0
  - MDD mismatch at abs tolerance `1e-12`: 0
- VERIFIED: no first divergence exists.
- VERIFIED: stored full-period workbook is now the Gate C reference output for the exact input and inspected source semantics.

### Decisions

Gate C validation decision only:
- the stored full-period workbook is accepted as a verified regression reference for the inspected legacy behavior.
- no migration semantics decision was made.

### Validation

Reference output identity:
- Git blob SHA: `38857ea05f9deb6cb7857dae0acbd7276e9b3e70`
- file size: 64,489 bytes
- SHA-256: `a5abea4cf9eb1fea95c43f7fb7d78f0238f24d05ba098a5c53d181aa096b4fc2`

All persisted output rows matched the reproduced result.

### Documentation impact

Updated:
- `docs/validation.md`
- `docs/validation.ko.md`

The documents now state that Gate C is complete for the KFAC migration target.

### Compatibility

- No renewal code exists yet.
- No renewal compatibility claim is made.
- Legacy reference behavior is now frozen sufficiently for later regression comparison.

### Risks / unknowns

- Historical package/runtime versions remain unknown.
- Original market-data provenance and upstream timezone semantics remain unknown.
- Intent behind same-row close execution, final-position handling, and other legacy conventions remains unresolved and must be decided in Gate D.

### Next action

Perform Gate D migration classification for KFAC behavior before writing renewal implementation code.

### References

- Code: `stockexercise-legacy/KFAC/백테스트.py`
- Docs: `docs/data-flow.md`, `docs/data-flow.ko.md`, `docs/validation.md`, `docs/validation.ko.md`
- Git: validation commits `81cc895ce874a3edd3e62cd85bbc40c7efa2e783`, `865f0ea844f8a92aa6f17f364714dce8008ee5d5`


## WL-20260920-04 — KFAC Gate D migration classification

**Time:** 2026-09-20 13:28 KST  
**Status:** validated  
**Gate:** Gate D — Migration decision

### Objective

Verified Gate C evidence를 바탕으로 첫 KFAC renewal slice의 financially meaningful behavior, structural redesign, dropped legacy debris, deferred policy를 분류하고 Gate E acceptance boundary를 확정한다.

### Starting point

- KFAC legacy behavior와 full 2,087-row baseline은 재현 및 검증 완료 상태였다.
- Renewal implementation은 아직 없었다.
- same-row close execution, fixed notional, fee/accounting, rounding, final-position handling, CAGR/MDD convention의 migration classification이 아직 없었다.
- `docs/migration/migration-map.*`와 `docs/backtest-assumptions.*`가 존재하지 않았다.

### Scope inspected

- `Stockexercise_Renewal_Operating_Standard_v1.3` Gate D 및 documentation requirements
- `Stockexercise Renewal Work Log Standard v1.0`
- `docs/architecture.md`
- `docs/data-flow.md`
- `docs/validation.md`
- `stockexercise-legacy/KFAC/백테스트.py`
- Gate C verified input/output evidence

### Work performed

- 첫 Gate E target을 **legacy-compatible KFAC vertical slice**로 정의했다.
- Financially meaningful legacy behavior를 item별로 `KEEP SEMANTICS / REIMPLEMENT`, `REDESIGN`, `DROP`, `DEFER`로 분류했다.
- Same-row close execution을 compatibility slice에서는 보존하되 future canonical execution policy로 승인하지 않는다고 명시했다.
- Machine-specific path, hidden global state, repeated DataFrame lookup, mandatory plotting/Excel side effect 등은 financial output과 분리해 redesign/drop 대상으로 기록했다.
- `docs/migration/migration-map.md` / `.ko.md`를 생성했다.
- `docs/backtest-assumptions.md` / `.ko.md`를 생성하여 compatibility slice의 financially material assumptions를 고정했다.
- `docs/data-flow.md` / `.ko.md`의 stale Gate C-pending 상태를 Gate C/D complete, Gate E next로 동기화했다.

### Result

- VERIFIED: Gate D classification이 canonical EN/KO migration map에 기록되었다.
- VERIFIED: first slice의 compatibility boundary는 full 2,087-row equity path, 250 BUY + 250 SELL, final cash/BTC, final equity `800356.55`, CAGR `0.2258095453047788`, MDD `-14.48%` 재현으로 정의되었다.
- VERIFIED: same-row close execution, fixed `100000` notional, `0.0005` fee, cash/BTC accounting, row-level 2-decimal equity rounding, legacy CAGR/MDD는 compatibility slice에서 preserve한다.
- VERIFIED: future canonical execution timing은 DEFER 상태다.
- VERIFIED: machine-specific path 및 demonstrably unused legacy state는 DROP, core/reporting responsibility mixing과 implicit ambiguous input handling은 REDESIGN으로 분류되었다.
- VERIFIED: Gate E acceptance evidence가 migration map에 정의되었다.

### Decisions

- First Gate E implementation is a **compatibility migration**, not a realism redesign.
- No financially meaningful intentional legacy deviation is introduced in this Gate D decision.
- Therefore `docs/migration/legacy-deviations.*` is not created yet.
- Any future change away from same-row close or other preserved financial convention requires a new migration decision and, when materially incompatible, legacy-deviation documentation.

### Validation

- Gate D classification was checked against verified Gate B/C evidence.
- EN/KO migration-map pair was created together and reviewed for the same classification/status claims.
- EN/KO backtest-assumptions pair was created together and reviewed for the same numerical and financial assumptions.
- Data-flow EN/KO pair was synchronized to the new project status.
- Final documentation review found and corrected stale Gate B/C-era statements about uninspected workbook schema, date continuity, and candidate output status; the remaining unknowns now match Gate C/D evidence.
- No renewal code or financial output was changed in this task.

### Documentation impact

Created:
- `docs/migration/migration-map.md`
- `docs/migration/migration-map.ko.md`
- `docs/backtest-assumptions.md`
- `docs/backtest-assumptions.ko.md`

Updated:
- `docs/data-flow.md`
- `docs/data-flow.ko.md`
- `docs/worklog/renewal-worklog.ko.md`

### Compatibility

- Legacy financial semantics for the first KFAC slice are planned to remain compatible.
- Structural/API/side-effect behavior may intentionally differ where classified REDESIGN or DROP.
- No implementation exists yet, so compatibility is not yet an implementation claim.

### Risks / unknowns

- Future canonical execution timing is unresolved.
- Generalized execution/accounting architecture is intentionally not designed beyond this first use case.
- Exact Gate E module paths/interfaces remain to be chosen from the smallest implementation that satisfies the acceptance evidence.
- Data provenance/timezone/historical environment unknowns remain.

### Next action

Implement the minimal Gate E KFAC vertical slice and executable tests, then run full regression against the frozen Gate C baseline.

### References

- Docs: `docs/migration/migration-map.md`, `docs/migration/migration-map.ko.md`, `docs/backtest-assumptions.md`, `docs/backtest-assumptions.ko.md`, `docs/data-flow.md`, `docs/data-flow.ko.md`, `docs/validation.md`, `docs/validation.ko.md`
- Gate D commits: `29124d76faf8d8ee900304f7d3dbf440f37b640f`, `f297c438b4ff23f51ff7d6307add1ba9f9e83f63`
- Assumption commits: `51f390f9cde2040c59e57062678be28f5090a3f7`, `42e170a47f689aaa0de09a501c3f1cdc941f0857`
- Data-flow status commits: `924ebc09581061254200816457d621a621e1a205`, `c5cbebd4ed5c6dcc5dc53e4627309aaac69496a8`
- Data-flow reconciliation commits: `5b1159c8da4fb9769db5c6df5ec658053ede7e42`, `64a136ff709107ba9b5d6375e13d62ea7633e603`


## WL-20260920-05 — KFAC Gate E implementation

**Time:** 2026-09-20 13:49 KST  
**Status:** implemented  
**Gate:** Gate E — Small implementation slice

### Objective

Gate D에서 정의한 first legacy-compatible KFAC vertical slice를 renewal code와 executable regression tests로 구현한다.

### Starting point

- Verified Gate C baseline과 Gate D migration classification은 완료되어 있었다.
- Renewal repository에는 KFAC-equivalent implementation이 존재하지 않았다.
- Runtime dependency는 비어 있었고 test tooling은 pytest/ruff dev extra만 정의되어 있었다.

### Scope inspected

- `pyproject.toml`
- `src/stockexercise/__init__.py`
- `tests/test_smoke.py`
- `docs/architecture.md`
- `docs/data-flow.*`
- `docs/backtest-assumptions.*`
- `docs/migration/migration-map.*`
- `docs/validation.*`
- verified legacy input/output at revision `7574aea6b09207b9704261338c3da10071d9cc95`

### Work performed

- Standard-library-only KFAC compatibility core를 `src/stockexercise/kfac.py`에 구현했다.
- `KFACPrice`, `KFACConfig`, row/trade/result state object를 explicit dataclass로 정의했다.
- Five-row SMA, explicit warm-up validity, long/flat signal transition, same-close execution, buy/sell fee, cash/BTC accounting, row-level equity rounding, MDD, CAGR를 구현했다.
- Duplicate/non-monotonic date와 invalid close/config input을 명시적으로 reject하도록 boundary validation을 추가했다.
- `src/stockexercise/kfac_csv.py`에 normalized `Date,close` CSV adapter를 구현했다.
- Verified legacy workbook에서 deterministic fixture를 파생해 `tests/fixtures/kfac/`에 저장하고 provenance를 `metadata.json`에 기록했다.
- Unit tests와 full 2,087-row/500-trade regression test를 작성했다.
- 실제 implementation boundary를 `docs/architecture.md` / `.ko.md`에 반영했다.
- Data flow, migration map, backtest assumptions, validation EN/KO pair를 implemented 상태로 동기화했다.

### Result

- VERIFIED: renewal KFAC implementation exists.
- VERIFIED: core has no pandas/openpyxl runtime dependency, hard-coded working directory, plotting side effect, mandatory Excel write, or global DataFrame lookup.
- VERIFIED: financial assumptions preserved by code match Gate D compatibility specification.
- VERIFIED: unit tests cover warm-up, first valid signal behavior, same-close fee/accounting behavior, duplicate/non-monotonic date rejection, CSV schema/date validation, and synthetic MDD/CAGR formula behavior.
- PLANNED/NOT YET VERIFIED: full regression test exists but has not been executed in this sandbox.

### Decisions

- Exact first-slice module boundary:
  - `stockexercise.kfac`: deterministic compatibility calculation and state objects.
  - `stockexercise.kfac_csv`: normalized CSV I/O adapter.
- No generic strategy/execution/portfolio/metrics framework was introduced.
- No new runtime dependency was added.
- Direct XLSX runtime support was not added; verified regression fixture is normalized to CSV to keep the calculation path deterministic and dependency-free.

### Validation

Executed:

```text
PYTHONPATH=src python -m pytest -q tests/test_kfac.py tests/test_kfac_csv.py
6 passed in 0.04s
```

Executed:

```text
PYTHONPATH=src python -m compileall -q src tests/test_kfac.py tests/test_kfac_csv.py tests/test_kfac_regression.py
PASS
```

Full regression:

```text
python -m pytest -q
NOT RUN
```

Reason: the current execution sandbox cannot directly materialize connector-fetched files from the connected private GitHub repository into its local filesystem. The committed regression fixture and test exist in the repository.

### Documentation impact

Created:
- `docs/architecture.ko.md`

Updated:
- `docs/architecture.md`
- `docs/data-flow.md`
- `docs/data-flow.ko.md`
- `docs/backtest-assumptions.md`
- `docs/backtest-assumptions.ko.md`
- `docs/migration/migration-map.md`
- `docs/migration/migration-map.ko.md`
- `docs/validation.md`
- `docs/validation.ko.md`
- `docs/worklog/renewal-worklog.ko.md`

### Compatibility

- PLANNED compatibility target remains unchanged from Gate D.
- Same-row close execution, fee rate, fixed notional, cash/BTC accounting, row equity rounding, CAGR, and MDD semantics are implemented as specified.
- Structural intentional differences include normalized CSV input boundary, explicit duplicate/order rejection, dataclass result objects, and removal of mandatory plotting/Excel side effects.
- Full financial compatibility is not yet claimed as validated until the committed regression test is executed.

### Risks / unknowns

- Full regression execution remains pending.
- Direct XLSX ingestion is intentionally not part of the first core slice.
- Future canonical execution timing and precision policy remain deferred.
- Provider/timezone/historical dependency unknowns remain unchanged.

### Next action

Run the complete pytest suite from a local clone. On failure, localize the first divergence. On success, complete Gate F validation documentation and update this handoff snapshot.

### References

- Code: `src/stockexercise/kfac.py`, `src/stockexercise/kfac_csv.py`
- Tests: `tests/test_kfac.py`, `tests/test_kfac_csv.py`, `tests/test_kfac_regression.py`
- Fixtures: `tests/fixtures/kfac/input.csv`, `expected_equity.csv`, `expected_trades.csv`, `metadata.json`
- Docs: `docs/architecture.*`, `docs/data-flow.*`, `docs/backtest-assumptions.*`, `docs/migration/migration-map.*`, `docs/validation.*`
- Git: base `4b98fd8f137750d8c731dc9ec5ebb16a76fbb69a`; implementation/test commits include `e7d02527cea0514eb7c8309a15d869ca0a9df81b`, `ce59ce17852b4103f9d6fd4851c6364bd35ac3f0`, `3ffbcf4f319c7cc569ac80794b579106a06410bb`, `218963545eb410914bfb198be0d21719a609d52b`; documentation state before this entry `8bb0aa0f7d5affc6ec75bb25bd971aa8863abb28`.


## WL-20260920-06 — KFAC Gate F full regression validation

**Time:** 2026-09-20 14:03 KST  
**Status:** validated  
**Gate:** Gate F — Validation and regression

### Objective

Gate E에서 구현한 first legacy-compatible KFAC vertical slice를 complete local pytest suite로 검증하고, frozen Gate C baseline에 대한 compatibility를 validated 상태로 승격한다.

### Starting point

- KFAC implementation과 regression fixture/test는 repository에 존재했다.
- Fixture-independent unit test와 compile check는 이미 통과했다.
- Full 2,087-row regression은 local fixture file이 필요한 관계로 현재 sandbox에서는 미실행 상태였다.
- Work log 상태는 `implemented — full regression not yet validated`였다.

### Scope inspected

- `tests/test_smoke.py`
- `tests/test_kfac.py`
- `tests/test_kfac_csv.py`
- `tests/test_kfac_regression.py`
- `tests/fixtures/kfac/*`
- `docs/validation.*`
- `docs/migration/migration-map.*`
- `docs/data-flow.*`
- `docs/backtest-assumptions.*`

### Work performed

- 사용자가 local clone에서 complete pytest suite를 실행했다.
- 사용자가 제공한 실제 출력:
  ```text
  ........                                                                 [100%]
  8 passed in 0.55s
  ```
- Repository의 test inventory를 다시 확인하여 총 8개 test가 존재함을 검증했다.
- 그 8개 중 `test_kfac_full_legacy_regression`이 포함됨을 확인했다.
- Full regression test가 2,087-row equity path, 500 trade event, first BUY/SELL state, final cash/BTC/equity, CAGR, MDD를 검증한다는 점을 source에서 재확인했다.
- Canonical EN/KO validation, migration map, data flow, backtest assumptions 문서를 Gate F validated 상태로 갱신했다.

### Result

- VERIFIED: complete pytest suite = `8 passed in 0.55s`.
- VERIFIED: full KFAC legacy regression test가 suite에 포함됨.
- VERIFIED: regression test는 2,087개 전체 row의 date/equity exact equality를 확인함.
- VERIFIED: regression test는 500개 trade event의 date/side/price exact equality를 확인함.
- VERIFIED: BUY 250 / SELL 250.
- VERIFIED: final cash = `800356.5522959797`.
- VERIFIED: final BTC = `0`.
- VERIFIED: final equity = `800356.55`.
- VERIFIED: CAGR = `0.2258095453047788` within `1e-12`.
- VERIFIED: MDD = `-14.48`.
- VERIFIED: first legacy-compatible KFAC renewal slice is validated against the frozen Gate C baseline.

### Decisions

- Gate F is complete for this KFAC slice.
- No intentional financial deviation is recorded.
- Same-row close execution remains preserved for compatibility only and is not promoted to the future canonical execution policy.
- KFAC compatibility semantics are now a protected validated baseline; future changes require a new migration decision and regression evidence.

### Validation

User-provided complete-suite result:

```text
........                                                                 [100%]
8 passed in 0.55s
```

Repository test inventory at review time:

- package smoke: 1
- KFAC core/unit: 4
- KFAC CSV adapter: 2
- KFAC full regression: 1
- total: 8

The exact local Git commit SHA used for the successful run was not separately provided, so no claim is made that the tested local SHA was independently captured.

### Documentation impact

Updated:
- `docs/validation.md`
- `docs/validation.ko.md`
- `docs/migration/migration-map.md`
- `docs/migration/migration-map.ko.md`
- `docs/data-flow.md`
- `docs/data-flow.ko.md`
- `docs/backtest-assumptions.md`
- `docs/backtest-assumptions.ko.md`
- `docs/worklog/renewal-worklog.ko.md`

### Compatibility

- Financial compatibility: validated for the frozen KFAC baseline.
- Structural differences approved in Gate D remain intentional:
  - normalized CSV input adapter;
  - explicit duplicate/non-monotonic date rejection;
  - dataclass result objects;
  - no mandatory Excel/plot side effects;
  - no global DataFrame lookup.
- Future canonical execution timing remains outside this validated compatibility claim.

### Risks / unknowns

- Tested local Git SHA not separately captured.
- Provider/timezone/historical environment unknowns remain.
- Validation demonstrates compatibility with frozen legacy semantics, not live-trading realism.

### Next action

Complete Gate G handoff review for KFAC, then choose the next legacy migration target.

### References

- Tests: `tests/test_smoke.py`, `tests/test_kfac.py`, `tests/test_kfac_csv.py`, `tests/test_kfac_regression.py`
- Fixtures: `tests/fixtures/kfac/*`
- Docs: `docs/validation.*`, `docs/migration/migration-map.*`, `docs/data-flow.*`, `docs/backtest-assumptions.*`
- Gate F documentation commits: `3aec8e165ef66c72a6f90398553df23b52e6b524`, `f2c964293a61c65f27262feb490756f21258c494`, `cdad1291f51c94870df21bfb4b524767b054727f`, `048ec731ddb056a17e678d83a724389860060fdc`, `e57191a0c9bcdcce250c085a19e254f17b47e1bb`, `8701e67698539836d721c8c1c1ce99b18ee802d5`, `9fc69a436bd1917b002c698987a75af51f5af152`, `f4b5da287fb774aaeefa9f44e8fe5a2bbbbc832e`


## WL-20260920-07 — KFAC Gate G handoff and next target selection

**Time:** 2026-09-20 14:12 KST  
**Status:** validated  
**Gate:** Gate G — Documentation and handoff

### Objective

첫 KFAC migration slice의 documentation/handoff를 완전히 닫고, operating standard와 실제 legacy evidence를 바탕으로 다음 Gate B migration target을 하나 선정한다.

### Starting point

- KFAC Gate F는 complete local pytest suite `8 passed in 0.55s`로 validated 상태였다.
- Work log active gate는 Gate G였다.
- Canonical documentation 대부분은 validated 상태로 갱신되어 있었지만 Gate G review가 아직 완료되지 않았다.
- 다음 migration target은 아직 formal하게 handoff되지 않았다.

### Scope inspected

- project `SKILL.md`
- `Stockexercise_Renewal_Operating_Standard_v1.3`, 특히 Gate G, Definition of Done, initial migration priority
- `Stockexercise Renewal Work Log Standard v1.0`
- renewal repository Markdown/documentation tree
- `README.md`
- `docs/architecture.*`
- `docs/data-flow.*`
- `docs/backtest-assumptions.*`
- `docs/validation.*`
- `docs/migration/legacy-inventory.*`
- `docs/migration/migration-map.*`
- current tests and KFAC validated implementation
- legacy tree candidates including volatility-breakout, inverse, market-timer, USD+quant, two-direction, crypto strategy areas
- `실험용/변동성돌파/변동성 돌파.ipynb` BTC backtest cell and stored BTC artifacts

### Work performed

- Canonical documentation에서 stale KFAC state를 검색했다.
- `docs/data-flow.*`에 남아 있던 `Gate F full regression pending` 문구와 pre-Gate-D same-close wording을 정리했다.
- `docs/validation.*`에 남아 있던 `full regression not yet executed` 문구를 validated 상태로 수정했다.
- `docs/migration/legacy-inventory.*`의 KFAC workbook 상태를 Gate C evidence에 맞춰 `baseline captured`로 갱신했다.
- Initial README를 현재 verified project status로 갱신하고 누락된 `README.ko.md`를 생성했다.
- 다음 후보군을 비교하고 BTC volatility-breakout path를 다음 Gate B target으로 선정했다.
- `docs/migration/migration-map.*`에 next selected target을 **아직 migration classification이 아님**이라고 명시해 기록했다.
- Representative inspection configuration을 `k=0.2`로 고정하고 candidate input/output blob identity를 기록했다.

### Result

- VERIFIED: KFAC slice는 Gate A-G까지 완료되었다.
- VERIFIED: KFAC canonical docs에는 더 이상 active-state 수준의 full-regression-pending contradiction이 남아 있지 않다.
- VERIFIED: `README.md` / `README.ko.md` pair가 현재 verified status와 setup command를 반영한다.
- VERIFIED: architecture EN/KO pair가 존재하며 KFAC implementation boundary를 설명한다.
- VERIFIED: 다음 target은 BTC volatility-breakout backtest path로 선정되었다.
- VERIFIED: candidate input은 KFAC에서 이미 검증한 동일 BTC blob `db2c9ff...`이다.
- VERIFIED: `k=0.2` full-period stored candidate output blob `142dd587...`가 존재한다.
- INFERRED: 이 target은 KFAC보다 복잡한 OHLC/tick/minimum-order/execution semantics를 포함하므로, 두 번째 concrete use case로서 shared accounting/metric abstraction의 실제 재사용 가능성을 검증하기에 적합하다.

### Decisions

- Next Gate B target:
  `stockexercise-legacy/실험용/변동성돌파/변동성 돌파.ipynb`의 BTC backtest path.
- Initial representative parameter:
  `k=0.2`.
- 이 선택은 parameter endorsement, performance preference, migration classification이 아니다.
- `k=0.5` stored output은 secondary evidence로 유지한다.
- 아직 KFAC code를 공통 abstraction으로 추출하지 않는다. 두 번째 target의 as-is flow와 baseline evidence가 공통성을 입증한 뒤 결정한다.

### Validation

- README/canonical documentation pair와 current repository status를 재대조했다.
- Stale status search를 수행하여 KFAC current-state contradiction을 수정했다.
- Legacy tree에서 candidate source/input/output artifact 존재와 blob identity를 확인했다.
- BTC volatility-breakout source cell을 읽어 다음 사항이 실제로 존재함을 확인했다:
  - OHLC input;
  - `k * (previous high - previous low)`;
  - tick-size adjustment via `AP()` / `Goal()`;
  - minimum-order unit via `MinimumOrder()`;
  - next-day/open-related liquidation/accounting;
  - fee `0.0005`;
  - Buy-and-Hold comparison;
  - CAGR/MDD;
  - plotting and Excel persistence.
- Gate B detailed semantics and candidate output reproducibility는 아직 완료하지 않았다.

### Documentation impact

Created earlier in this Gate G closeout:
- `README.ko.md`

Updated:
- `README.md`
- `README.ko.md`
- `docs/data-flow.md`
- `docs/data-flow.ko.md`
- `docs/validation.md`
- `docs/validation.ko.md`
- `docs/migration/legacy-inventory.md`
- `docs/migration/legacy-inventory.ko.md`
- `docs/migration/migration-map.md`
- `docs/migration/migration-map.ko.md`
- `docs/worklog/renewal-worklog.ko.md`

### Compatibility

- KFAC validated financial semantics remain unchanged.
- No KFAC code or regression fixture was modified during Gate G.
- Next-target selection does not create any compatibility claim for volatility breakout.

### Risks / unknowns

- BTC volatility-breakout detailed state transitions have not yet been fully traced.
- Candidate `k=0.2` stored output provenance/reproducibility is unverified.
- Shared abstraction decisions remain intentionally deferred until second-target evidence exists.
- Historical provider/timezone dependency unknowns remain.

### Next action

Trace the BTC volatility-breakout `BTC ver` cell end-to-end under Gate B using `k=0.2`; do not implement or refactor until that as-is flow is documented.

### References

- KFAC current docs: `README.*`, `docs/architecture.*`, `docs/data-flow.*`, `docs/backtest-assumptions.*`, `docs/validation.*`, `docs/migration/migration-map.*`
- Legacy inventory: `docs/migration/legacy-inventory.*`
- Next target source: `stockexercise-legacy/실험용/변동성돌파/변동성 돌파.ipynb`
- Legacy reference: `7574aea6b09207b9704261338c3da10071d9cc95`


## WL-20260920-08 — BTC volatility-breakout Gate B as-is trace

**Time:** 2026-09-20 14:18 KST  
**Status:** validated  
**Gate:** Gate B — As-is behavior and data flow

### Objective

`실험용/변동성돌파/변동성 돌파.ipynb`의 BTC `BTC ver` backtest path를 line-by-line으로 추적하여 migration 전에 필요한 exact legacy semantics를 문서화한다.

### Starting point

- KFAC Gate G 완료.
- BTC volatility-breakout path가 next target으로 선정되어 있었다.
- Representative inspection parameter는 `k=0.2`.
- Input/output artifact는 존재하지만 detailed state transition과 output reproducibility는 미확인 상태였다.

### Scope inspected

- legacy revision `7574aea6b09207b9704261338c3da10071d9cc95`
- notebook `실험용/변동성돌파/변동성 돌파.ipynb`
- source code cell index 11 labeled `BTC ver`
- verified BTC input identity from previous KFAC work
- candidate `k=0.2` and secondary `k=0.5` stored output artifacts

### Work performed

- Interactive parameter, inclusive date filtering, OHLC integer conversion을 추적했다.
- First-two-row skip과 row 2 benchmark initialization을 분리해 기록했다.
- `AP()` price-band/tick-grid function을 모든 branch별로 문서화했다.
- `Delta()` 및 `Goal()` target-price calculation을 추적했다.
- `MinimumOrder()` quantity-step formula를 branch별로 문서화했다.
- Start-of-day liquidation, sell-fee truncation, zero-open handling을 추적했다.
- Breakout condition의 strict `high > goal` semantics를 확인했다.
- Fee-adjusted integer `LGoal`, quantity flooring, residual cash, close mark-to-market을 추적했다.
- Buy-and-Hold plotted series와 printed close-to-close CAGR가 서로 다른 계산임을 구분했다.
- Strategy MDD/CAGR와 output Excel/presentation side effect를 문서화했다.
- Dead/non-material state와 unresolved intent를 분리했다.
- EN/KO `docs/data-flow.*`에 Gate B section을 추가했다.

### Result

- VERIFIED: ordinary state transition은 previous position을 current open에서 먼저 청산한 뒤, previous-row range 기반 target을 current high가 넘으면 same day 재진입하고 current close로 mark한다.
- VERIFIED: ordinary holding interval은 breakout entry부터 next-row open liquidation까지다.
- VERIFIED: `goal`과 `goaln`은 BTC path에서 둘 다 `n=0`이라 identical하다.
- VERIFIED: verified BTC price range에서는 `AP()` active tick step이 1000 KRW다.
- VERIFIED: `MinimumOrder()`는 `5000/current_open` magnitude에 따라 quantity step을 정한다.
- VERIFIED: strategy Asset는 KFAC와 달리 2-decimal rounding 없이 저장된다.
- VERIFIED: Gate B complete; candidate output reproducibility는 아직 Gate C pending.

### Decisions

- No migration classification was made.
- No renewal implementation was changed.
- No shared abstraction was extracted from KFAC.
- Gate C baseline capture is required before any reuse/redesign decision.

### Validation

- Source cell was fetched directly from the archived legacy repository and inspected.
- Gate B documentation distinguishes source-established behavior from inferred intent.
- Existing input blob identity matches the previously verified KFAC BTC input.
- Candidate output existence is verified; provenance/reproducibility is not yet verified.

### Documentation impact

Updated:
- `docs/data-flow.md`
- `docs/data-flow.ko.md`
- `docs/worklog/renewal-worklog.ko.md`

### Compatibility

No renewal compatibility claim exists yet for BTC volatility breakout.

### Risks / unknowns

- Candidate output may not reproduce from exact source/configuration.
- Several truncation and execution choices may be legacy accidents rather than intended economics.
- Benchmark definitions inside the source are internally different.
- External meaning of AP/MinimumOrder rules is not established by source evidence.

### Next action

Gate C: reproduce the `k=0.2` legacy flow and compare every candidate output row before migration decisions.

### References

- Source notebook: `stockexercise-legacy/실험용/변동성돌파/변동성 돌파.ipynb`
- Source notebook blob: `d900c1016b9b62ab6590aacf6b336b20d77db36c`
- Input blob: `db2c9ff361f5e972e7d8b016deed028652c2a600`
- Candidate output blob: `142dd587019eea8adf40818a94a70ff7d3b554bd`
- Data-flow commits: `e06a42e32bcd86454d4b4e63eebb606ca8236e19`, `06d955d39c7ac9a1c0f707f4fdfc6989c9465ddf`


## WL-20260920-09 — BTC volatility-breakout Gate C baseline capture

**Time:** 2026-09-20 15:00 KST  
**Status:** validated  
**Gate:** Gate C — Baseline capture

### Objective

Verified BTC input과 inspected `BTC ver` source semantics를 사용하여 representative `k=0.2` legacy behavior를 재현하고, stored full-period workbook을 verified regression baseline으로 사용할 수 있는지 판정한다.

### Starting point

- Gate B as-is flow는 완료되어 있었다.
- Input blob은 KFAC에서 이미 검증한 exact BTC workbook과 동일했다.
- `k=0.2` stored output은 candidate artifact였으며 provenance/reproducibility는 미검증이었다.

### Scope inspected

- legacy revision `7574aea6b09207b9704261338c3da10071d9cc95`
- `실험용/변동성돌파/변동성 돌파.ipynb`, cell 11
- input `실험용/변동성돌파/KRW-BTC_20230613.xlsx`
- output `실험용/변동성돌파/KRW-BTC_20230613_Asset_20170925-20230612_k=0.2.xlsx`
- exact `AP`, `Delta`, `Goal`, `MinimumOrder`, liquidation, entry-sizing, equity, MDD, CAGR paths

### Work performed

- Candidate output workbook identity/schema를 검사했다.
- Input/output Git blob SHA, file size, SHA-256을 고정했다.
- `k=0.2` source behavior를 전 2,087 row에 대해 재현했다.
- 첫 재현에서 ordinary floating-point multiplication을 사용했을 때 2019-02-12부터 1원 divergence가 발생함을 확인했다.
- 이를 legacy behavior divergence로 단정하지 않고 source의 `Decimal(float)` semantics를 재검토했다.
- Python float의 exact binary value가 `Decimal(float)`로 전달되는 것을 rational arithmetic으로 재현하여 financially material integer truncation을 정확히 맞췄다.
- 수정된 numerical reproduction으로 2,087개 stored row 전체를 다시 비교했다.
- Representative first entry, next-day liquidation, final open position, final metrics를 capture했다.
- Canonical validation/data-flow/inventory/migration-status 문서를 Gate C complete 상태로 갱신했다.

### Result

- VERIFIED: input blob = `db2c9ff361f5e972e7d8b016deed028652c2a600`.
- VERIFIED: input SHA-256 = `17069b227d7082601fa2f060ea1f2d10a92e0c41af1f205b967a130ebf6646f8`.
- VERIFIED: output blob = `142dd587019eea8adf40818a94a70ff7d3b554bd`.
- VERIFIED: output file size = 71,034 bytes.
- VERIFIED: output SHA-256 = `a95273c0b304d3817bfe783577fe26704fc1114a7967f9ba0fac0a37af731c6d`.
- VERIFIED: output range = `A1:E2088`, data rows = 2,087.
- VERIFIED: entry events = 1,491.
- VERIFIED: next-row liquidation events = 1,490.
- VERIFIED: final position is open, BTC = `0.0285`.
- VERIFIED: final cash = `1157`.
- VERIFIED: final Asset = `971838.5`.
- VERIFIED: CAGR = `0.2681637426495731`.
- VERIFIED: MDD = `-66.79`.
- VERIFIED: row-by-row comparison:
  - pandas index mismatch 0
  - Date mismatch 0
  - Asset mismatch 0 at abs tolerance `1e-9`
  - max absolute Asset difference `4.656612873077393e-10`
  - CAGR mismatch 0 at abs tolerance `1e-12`
  - MDD mismatch 0 at abs tolerance `1e-12`
- VERIFIED: stored `k=0.2` workbook is now the Gate C reference output.

### Decisions

Gate C validation decision only:
- accept the stored `k=0.2` workbook as the verified regression reference for the exact inspected source semantics and input.
- do not yet classify any legacy behavior as KEEP/FIX/REDESIGN/DROP/DEFER.

### Validation

First approximation:
- ordinary floating-point reproduction produced a 1 KRW first divergence on 2019-02-12 and 29 KRW final difference.
- this was traced to source-specific `Decimal(float)` plus integer truncation behavior.

Final reproduction:
- modeled exact float-to-Decimal value for relevant truncation operations.
- 2,087-row stored output matched within documented tolerances.
- final stored/reproduced metrics are identical.

### Documentation impact

Updated:
- `docs/validation.md`
- `docs/validation.ko.md`
- `docs/data-flow.md`
- `docs/data-flow.ko.md`
- `docs/migration/migration-map.md`
- `docs/migration/migration-map.ko.md`
- `docs/migration/legacy-inventory.md`
- `docs/migration/legacy-inventory.ko.md`
- `docs/data-flow.md`
- `docs/data-flow.ko.md`
- `docs/validation.md`
- `docs/validation.ko.md`
- `docs/worklog/renewal-worklog.ko.md`

### Compatibility

No renewal compatibility claim exists yet for volatility breakout. Gate C only freezes legacy reference behavior.

### Risks / unknowns

- Several behavior choices may be implementation artifacts rather than intended economics.
- Exact Python numerical behavior materially affects integer cash accounting.
- External semantics/version of AP/MinimumOrder rules remain unverified.
- Benchmark definitions remain internally different.
- Final open position treatment remains unresolved for migration.

### Next action

Gate D: classify each financially meaningful and structural behavior before any implementation or abstraction reuse.

### References

- Source notebook: `stockexercise-legacy/실험용/변동성돌파/변동성 돌파.ipynb`
- Input blob: `db2c9ff361f5e972e7d8b016deed028652c2a600`
- Output blob: `142dd587019eea8adf40818a94a70ff7d3b554bd`
- Validation commits: `238c148046dcf77ea874e4b12c7458594a2bc91a`, `272c711e65c07ab91d6521abfc8c014bf8f0bc4d`


## WL-20260920-10 — BTC volatility-breakout Gate D migration classification

**Time:** 2026-09-20 15:20 KST  
**Status:** validated  
**Gate:** Gate D — Migration decision

### Objective

Verified `k=0.2` baseline을 바탕으로 BTC volatility-breakout legacy behavior를 compatibility slice에서 보존할 항목, redesign/drop할 구조, future policy로 defer할 항목으로 분류하고 두 번째 use case에서 실제로 정당화되는 shared abstraction 범위를 결정한다.

### Starting point

- Gate B/C는 완료되어 있었다.
- Stored `k=0.2` output은 verified regression reference였다.
- Legacy source는 AP/Goal/MinimumOrder, next-open liquidation, same-day re-entry, Decimal(float) truncation, benchmark mismatch, final open position 등 여러 material convention을 포함했다.
- KFAC에서는 metric/execution/accounting을 아직 strategy-local하게 유지하고 있었다.

### Scope inspected

- `Stockexercise_Renewal_Operating_Standard_v1.3`
- `Stockexercise Renewal Work Log Standard v1.0`
- `docs/data-flow.*`
- `docs/validation.*`
- `docs/migration/migration-map.*`
- `docs/backtest-assumptions.*`
- `docs/architecture.*`
- KFAC validated implementation and regression evidence
- BTC volatility-breakout Gate B/C evidence

### Work performed

- Notebook prompt/Excel coupling, row-order ambiguity, OHLC coercion을 REDESIGN으로 분류했다.
- Strategy-defining range/target/signal, start-of-day liquidation, same-day re-entry, fee, quantity sizing, open final position을 compatibility slice에서 KEEP SEMANTICS / REIMPLEMENT로 분류했다.
- AP tick table과 MinimumOrder formula를 compatibility helper로 보존하되 future canonical venue rules는 DEFER했다.
- Gate C에서 baseline-sensitive함이 확인된 Decimal(float) + integer truncation을 explicit compatibility numerical helper로 보존하도록 결정했다.
- Zero-open fallback은 verified BTC baseline에 필요하지 않으므로 normalized input boundary fail-fast로 REDESIGN했다.
- Numerically identical한 `open == high` zero-tick liquidation branch, `FS=0`, dead local state는 DROP했다.
- Benchmark curve와 separately printed close-to-close benchmark CAGR는 서로 다른 개념임을 유지하되 first core slice에서는 reporting concern으로 DEFER했다.
- KFAC와 volatility breakout에서 동일한 calendar-day CAGR 및 running-peak drawdown formula를 확인하여 shared metric extraction을 승인했다.
- Execution/accounting은 두 전략의 material 차이 때문에 generic abstraction을 DEFER했다.
- EN/KO migration map, backtest assumptions, architecture 문서를 갱신했다.

### Result

- VERIFIED: Gate D complete for the volatility-breakout `k=0.2` compatibility slice.
- VERIFIED: first Gate E slice remains legacy-compatible, not a realism redesign.
- VERIFIED: shared CAGR/drawdown metrics are now evidence-backed.
- VERIFIED: shared execution/accounting engine is not evidence-backed and remains deferred.
- VERIFIED: future canonical execution/tick/minimum-order/precision policies remain deferred and do not block implementation.
- VERIFIED: optional benchmark/reporting output is not part of first core compatibility acceptance.

### Decisions

Primary compatibility classifications:
- KEEP SEMANTICS / REIMPLEMENT: `k`, two-row warm-up, previous-range target, AP/Goal, strict `high > goal`, OHLC crossing fill assumption, next-open liquidation, same-day re-entry, 0.05% fee, MinimumOrder quantity steps, Decimal(float) truncations, strategy equity precision, final open position.
- REDESIGN: config/input I/O, input validation, OHLC normalization, reporting/persistence boundary.
- DROP: numerically redundant `open==high` liquidation branch, `FS=0`, dead local state.
- DEFER: canonical execution realism, current venue tick/quantity rules, global precision policy, generic execution/accounting engine, optional benchmark/reporting.
- EXTRACT SHARED: CAGR and running-peak drawdown metrics only.

### Validation

- Every migration classification was checked against Gate B source evidence and Gate C row-by-row baseline.
- The Decimal(float) policy is retained specifically because Gate C demonstrated a measurable long-path divergence when simplified.
- Shared metrics are based on two independently verified strategy paths, not speculative architecture.
- No renewal implementation was changed during Gate D.

### Documentation impact

Updated:
- `docs/migration/migration-map.md`
- `docs/migration/migration-map.ko.md`
- `docs/backtest-assumptions.md`
- `docs/backtest-assumptions.ko.md`
- `docs/architecture.md`
- `docs/architecture.ko.md`
- `docs/worklog/renewal-worklog.ko.md`

### Compatibility

- No financial deviation is approved for the first volatility-breakout implementation slice.
- Structural input/reporting changes are allowed where classified REDESIGN and must preserve the verified `k=0.2` financial baseline.
- Shared metric extraction must keep the already validated KFAC regression unchanged.

### Risks / unknowns

- Legacy AP/MinimumOrder external venue interpretation remains unknown.
- OHLC high-crossing execution may overstate realistic fill quality.
- Future live-oriented/canonical execution policy is intentionally unresolved.
- Generic execution/accounting abstraction may or may not become justified after additional strategies.

### Next action

Gate E: implement the volatility-breakout compatibility slice, shared metric extraction, fixtures, and tests; then run both KFAC and volatility-breakout regression suites.

### References

- Migration map commits: `921d5273c05e81b7f10a258ec5425956c4e971e5`, `02a8de92519115441337ca7ac6afe98b2da1ce81`
- Assumption commits: `b866f9411a0ada6847dfdef2d89afc45c4f6603f`, `88fcad928ff4103b4f544d98a874e81c893c2ab8`
- Architecture commits: `114f461d49eea19657618a2c346cadc2c30a9894`, `4e7c4a841485a34d96e9f804c765395b31620439`

## WL-20260920-11 — BTC volatility-breakout Gate E implementation

**Time:** 2026-09-20 15:34 KST  
**Status:** implemented  
**Gate:** Gate E — Small implementation slice

### Objective

Gate D에서 승인한 BTC volatility-breakout `k=0.2` compatibility slice를 구현하고, 두 번째 concrete use case에서 evidence가 확보된 CAGR/MDD만 shared metric으로 추출하면서 기존 KFAC semantics를 보존한다.

### Starting point

- Gate B/C/D 완료.
- Verified `k=0.2` full-period baseline 확보.
- KFAC implementation은 validated 상태였으나 CAGR/MDD는 KFAC module 내부에 존재했다.
- Volatility-breakout renewal code와 fixture/test는 아직 없었다.

### Scope inspected

- `src/stockexercise/kfac.py`
- `src/stockexercise/kfac_csv.py`
- existing KFAC tests/fixtures
- `pyproject.toml`
- Gate B/C/D canonical docs
- verified volatility-breakout input/output identities

### Work performed

- `src/stockexercise/metrics.py`에 shared `calendar_cagr`, `running_peak_mdd` 구현.
- KFAC가 자체 two-decimal equity path를 만든 뒤 shared metrics를 사용하도록 최소 refactor.
- `src/stockexercise/volatility_breakout.py`에 explicit config/bar/result/trade state와 legacy-compatible core 구현.
- AP/Goal price-step, MinimumOrder quantity-step, strict high-crossing, two-row warm-up, next-open liquidation, same-day re-entry, fee, Decimal(float)-compatible integer truncation, final open position을 구현.
- `src/stockexercise/volatility_breakout_csv.py`에 normalized integer-OHLC CSV adapter 구현.
- verified legacy workbook에서 `tests/fixtures/volatility_breakout/input.csv`, `expected_equity.csv`, `metadata.json` 생성.
- shared metrics/unit/adapter/full-regression tests 추가.
- canonical architecture/data-flow/assumption/migration/validation 문서를 Gate E implemented 상태로 동기화.

### Result

- VERIFIED: volatility-breakout renewal implementation exists.
- VERIFIED: generic execution/accounting engine was not introduced.
- VERIFIED: shared metric boundary is limited to CAGR and running-peak MDD.
- VERIFIED: first Gate C entry helper returns target `4343000`, `LGoal=4345171` and preserves Decimal(float) behavior.
- VERIFIED: isolated fixture-independent unit/adapter suite passed: `14 passed in 0.06s`.
- VERIFIED: `python -m compileall -q src tests` passed in isolated workspace.
- NOT RUN: full repository 17-test suite.
- NOT RUN: ruff in current sandbox.

### Decisions

- Shared metrics are implemented as pure functions consuming strategy-produced equity; they do not impose common rounding.
- KFAC and volatility-breakout execution/accounting remain separate.
- Volatility-breakout input contract rejects non-positive integer OHLC and duplicate/non-monotonic dates.
- Benchmark/reporting remains outside first compatibility core.

### Validation

Executed in isolated local workspace:

```text
14 passed in 0.06s
python -m compileall -q src tests
PASS
```

Full repository regression:

```text
python -m pytest -q
NOT RUN
```

Reason: private GitHub fixture files are committed but cannot be directly materialized into the current sandbox through the connector boundary.

### Documentation impact

Updated:
- `docs/architecture.md` / `.ko.md`
- `docs/data-flow.md` / `.ko.md`
- `docs/backtest-assumptions.md` / `.ko.md`
- `docs/migration/migration-map.md` / `.ko.md`
- `docs/validation.md` / `.ko.md`
- `docs/worklog/renewal-worklog.ko.md`

### Compatibility

- KFAC compatibility is expected but must be reconfirmed by full regression after shared-metric extraction.
- Volatility-breakout code is intended to reproduce the frozen `k=0.2` Gate C baseline within the documented tolerance.
- No intentional financial deviation was introduced.

### Risks / unknowns

- Full regression is still pending.
- Current exchange interpretation of legacy AP/MinimumOrder remains unverified and deferred.
- Future realistic execution model remains deferred.

### Next action

Run complete repository pytest suite locally; on success, complete Gate F validation for both the new slice and KFAC shared-metric regression.

### References

- Code commits include `ccf045e5a365949623025e663f9d82b3fa9dfd0b`, `d0f24d11a472b1a24076781ac6a449b99f160de1`, `f191974a429ea3c35e561578dfe2d7052d7d68a8`, `9f072f115e9bd09f67fae69628e964c553d3f24c`, `2858c9e5f0ec20c8429b4c252727756cca91dd91`.
- Fixture commits include `6da58458b7548f479dfc0e05a89c05c25675f529`, `f0da2f5e87eecb2337aa16a0edbec090dcc6875f`, `5aa0f8011b2b9fb92040f62d844a68e5cb6491a9`.
- Test commits include `7c481e898e97629be43a47a8fd8d9f949a7f9f98`, `2a5e17cd333e7c81a40d74461fd7dd38fead1c35`, `47ba0f56e14d87e260e0650b121941c09b90ba10`, `36138a65fb6d3204fb8a36218eeab57b0f98c0e6`.

## WL-20260920-12 — Gate F pre-validation and Ruff cleanup

**Time:** 2026-09-20 15:43 KST  
**Status:** in progress  
**Gate:** Gate F — Validation and regression

### Objective

Gate E 이후 전체 repository regression을 검증하고 Ruff quality gate를 통과하도록 non-semantic style issue를 정리한다.

### Starting point

- Gate E implementation 완료.
- Full repository regression은 아직 사용자 local 환경에서 실행되지 않은 상태였다.

### Work performed

- 사용자가 `python -m pytest -q`를 실행하여 `17 passed in 0.22s` 결과를 제공했다.
- 사용자가 `python -m ruff check .`를 실행했다.
- Ruff output에서 UP035 3건, B008 2건을 확인했다.
- `Sequence` import를 `collections.abc`로 이동했다.
- KFAC 및 volatility-breakout run function의 config default를 `None`으로 변경하고 function 내부에서 default config를 생성하도록 수정했다.
- Validation EN/KO 문서에 pre-validation과 cleanup 상태를 기록했다.

### Result

- VERIFIED: cleanup 이전 전체 17-test suite 통과.
- VERIFIED: 두 full regression이 포함되어 KFAC와 volatility-breakout financial baseline 통과.
- VERIFIED: Ruff issue 5개 모두 source-level로 수정 완료.
- NOT YET VERIFIED: cleanup 이후 pytest rerun.
- NOT YET VERIFIED: cleanup 이후 Ruff zero-error result.

### Decisions

- Ruff fix는 semantics-neutral change로 제한했다.
- 금융 계산 로직, regression fixture, baseline tolerance는 변경하지 않았다.
- Gate F 최종 완료는 cleanup 이후 pytest + Ruff 재실행 결과까지 확인한 뒤에만 선언한다.

### Validation

Pre-cleanup:

```text
17 passed in 0.22s
```

Pre-cleanup Ruff:

```text
UP035 × 3
B008 × 2
```

Post-cleanup validation: pending.

### Documentation impact

Updated:
- `docs/validation.md`
- `docs/validation.ko.md`
- `docs/worklog/renewal-worklog.ko.md`

### Compatibility

- No intended financial behavior change.
- KFAC and volatility-breakout compatibility baselines remain unchanged.

### Risks / unknowns

- Very low regression risk from signature/default-construction cleanup still requires final execution proof.

### Next action

Run latest `main` locally: `python -m pytest -q` and `python -m ruff check .`.

### References

- KFAC Ruff cleanup: `e2cfb40b1422d904973b2be6ceec00e66226b672`.
- Metrics Ruff cleanup: `84f8c934e815973181b7224c362d3c8b2aba1ff3`.
- Volatility-breakout Ruff cleanup: `adcdb3f97032c3c06959beb116e9bb05efaeedd1`.

## WL-20260920-13 — Gate F final validation

**Time:** 2026-09-20 15:48 KST  
**Status:** validated  
**Gate:** Gate F — Validation and regression

### Objective

Ruff cleanup 이후 current implementation이 regression 및 lint quality gate를 모두 통과하는지 최종 확인하여 Gate F를 종료한다.

### Starting point

- Cleanup 이전 full repository pytest는 `17 passed in 0.22s`로 통과했다.
- Ruff는 UP035 ×3, B008 ×2를 발견했고 semantics-neutral cleanup을 적용했다.
- Cleanup 이후 최종 pytest/Ruff rerun만 남아 있었다.

### Work performed

- 사용자가 latest code에서 `python -m pytest -q`를 재실행했다.
- 사용자가 latest code에서 `python -m ruff check .`를 재실행했다.
- 사용자가 각각 `17 passed`, `All checks passed!` 결과를 제공했다.
- Canonical validation/data-flow/backtest-assumptions/migration-map EN/KO 문서를 Gate F complete 상태로 갱신했다.

### Result

- VERIFIED: pytest 17개 전부 통과.
- VERIFIED: KFAC full regression 통과.
- VERIFIED: volatility-breakout full regression 통과.
- VERIFIED: shared-metric extraction 이후 KFAC baseline 유지.
- VERIFIED: volatility-breakout `k=0.2` baseline 유지.
- VERIFIED: Ruff error 0건.
- VERIFIED: Gate F complete.

### Decisions

- Gate F를 validated로 종료한다.
- No intentional financial deviation.
- Deferred execution/venue/precision policy는 그대로 유지한다.
- Exact local tested commit SHA는 user output에 포함되지 않았으므로 independently captured로 기록하지 않는다.

### Validation

Final user-local results:

```text
17 passed
All checks passed!
```

### Documentation impact

Updated:
- `docs/validation.md` / `.ko.md`
- `docs/data-flow.md` / `.ko.md`
- `docs/backtest-assumptions.md` / `.ko.md`
- `docs/migration/migration-map.md` / `.ko.md`
- `docs/worklog/renewal-worklog.ko.md`

### Compatibility

- KFAC compatibility: validated.
- BTC volatility-breakout `k=0.2` compatibility: validated.
- Shared CAGR/MDD extraction: validated across both migrated strategies.

### Risks / unknowns

- Future canonical execution realism remains unresolved.
- Legacy venue-rule interpretation remains unresolved.
- Additional abstraction beyond shared metrics remains intentionally deferred.

### Next action

Gate G documentation/handoff review, then select the next legacy migration target.


## WL-20260920-14 — Volatility-breakout Gate G handoff and third-target selection

**Time:** 2026-09-20 15:57 KST  
**Status:** validated  
**Gate:** Gate G — Documentation and handoff

### Objective

두 번째 migration slice의 documentation/handoff를 닫고, KFAC + volatility-breakout에서 실제로 확인된 공통 구조만 유지한 채 다음 legacy migration target을 하나 선정한다.

### Starting point

- BTC volatility-breakout Gate F는 pytest 17개 및 Ruff 전부 통과한 validated 상태였다.
- Work log active gate는 Gate G였다.
- README와 일부 canonical 문서에는 두 번째 slice 이전 상태 문구가 남아 있었다.
- 다음 target은 아직 formal하게 선정되지 않았다.

### Scope inspected

- `README.md` / `README.ko.md`
- `docs/architecture.*`
- `docs/data-flow.*`
- `docs/validation.*`
- `docs/migration/legacy-inventory.*`
- `docs/migration/migration-map.*`
- `docs/worklog/renewal-worklog.ko.md`
- legacy candidate notebooks:
  - `실험용/인버스 백테스트.ipynb`
  - `실험용/마켓타이머*.ipynb`
  - `실험용/양방향백테스트_코드만.ipynb`
  - `실험용/달러+퀀트 백테스트_코드만.ipynb`
  - `코인전략/` candidate artifacts

### Work performed

- README EN/KO를 두 migrated slice 완료 및 최신 `17 passed / All checks passed!` 상태로 갱신했다.
- Architecture에서 KFAC-only 시점의 “metrics 공통화 근거 없음” 문구를 현재 shared metrics 구조와 일치하도록 수정했다.
- Data-flow에서 volatility-breakout Gate B 당시의 candidate/pending 문구 중 현재 상태와 충돌하는 부분을 historical note 또는 verified 상태로 정리했다.
- Migration map의 volatility-breakout Gate D table에서 core implementation 항목의 `planned` status를 `implemented / validated`로 승격했다.
- Migration map/inventory EN/KO에 세 번째 target 선정 사실과 provenance risk를 기록했다.
- Candidate notebooks를 비교했다.
- `마켓타이머`는 live web scraping 중심이라 reproducible backtest baseline 대상으로 부적합하다고 판단했다.
- `달러+퀀트`, `양방향`은 여러 sub-strategy와 다중 자산/accounting을 한 번에 포함해 다음 incremental slice로는 범위가 크다고 판단했다.
- `인버스 백테스트.ipynb` code cell 1을 세 번째 Gate B target으로 선정했다.
- 해당 cell notebook output에서 candidate final result `POCKET=5,501,100`, `OUTPUTRATE=10.022%`를 확인했다.
- Source가 참조하는 네 입력 중 세 root CSV는 archived tree에서 exact identity를 확인했다.
- Source가 참조하는 root `코스피지수 내역.csv`는 exact path에 없음을 확인했고, `코인전략/코스피지수 내역.csv`를 candidate로만 기록했다.

### Result

- VERIFIED: second migration slice is complete through Gate G.
- VERIFIED: current reusable boundary remains shared CAGR/MDD only.
- VERIFIED: strategy execution/accounting remains separate for KFAC and volatility breakout.
- VERIFIED: third target selected — inverse ETF backtest notebook cell 1.
- VERIFIED: target introduces new evidence dimensions: multi-series alignment, whole-share trading, holding-duration state, moving-average filters, and explicit execution-price adjustments.
- INFERRED: this target is a useful third case for testing whether data-alignment or portfolio abstractions deserve extraction.
- NOT YET VERIFIED: exact four-input provenance and notebook-output reproducibility.

### Decisions

- Next active gate: Gate B.
- Next target: `실험용/인버스 백테스트.ipynb` code cell 1.
- Do not accept `코인전략/코스피지수 내역.csv` as the source KOSPI input until evidence supports the match.
- Do not extract additional shared abstractions before Gate B/C evidence from the third strategy.

### Validation

- Canonical current-state docs were searched for stale second-target pending/planned wording and reconciled where it affected current status.
- Final known repository quality state remains user-verified `17 passed` and `All checks passed!`.
- Source notebook output and candidate input file identities were inspected directly from the archived legacy repository.

### Documentation impact

Updated:
- `README.md`
- `README.ko.md`
- `docs/architecture.md`
- `docs/architecture.ko.md`
- `docs/data-flow.md`
- `docs/data-flow.ko.md`
- `docs/migration/migration-map.md`
- `docs/migration/migration-map.ko.md`
- `docs/migration/legacy-inventory.md`
- `docs/migration/legacy-inventory.ko.md`
- `docs/worklog/renewal-worklog.ko.md`

### Compatibility

- No KFAC or volatility-breakout code/fixture was changed during Gate G.
- Validated financial semantics remain frozen.
- Third-target selection creates no compatibility claim for the inverse strategy.

### Risks / unknowns

- KOSPI source-file provenance is unresolved.
- Notebook cell 1 may rely on reverse-ordered CSV index assumptions and date alignment that need explicit tracing.
- Stored notebook output may not be reproducible from archived files.

### Next action

Gate B: inspect four input series and code cell 1 end-to-end, resolving exact provenance/alignment before any Gate C baseline claim.

### References

- Inverse notebook blob: `ede8eb5254d1026054d64c94becb3d3cd715b1b1`
- Inverse price blob: `2df2fa794bb0ee34eb86d13ed203759c4561f1dc`
- KOSPI Small blob: `6da3c27db2a871725691c1ae7eafa5f485379787`
- KOSDAQ Small blob: `7c78ac287b8cc8dec6719483d5397dd47a3cab53`
- Candidate KOSPI blob: `26a0e70d9711d93e17ccfc0d3229cf34a9b5fa21`

## WL-20260920-15 — Inverse ETF Gate B closure and Gate C baseline capture

**Time:** 2026-09-20 17:23 KST  
**Status:** validated  
**Gate:** Gate C — Baseline capture  

### Objective

세 번째 migration target인 inverse ETF notebook cell 1의 as-is flow를 닫고, 이후 migration decision과 implementation이 비교할 deterministic legacy baseline을 고정한다.

### Starting point

- Active target은 `실험용/인버스 백테스트.ipynb` code cell 1이었다.
- Root-level `코스피지수 내역.csv`가 archived root에 없어 KOSPI provenance가 unresolved 상태였다.
- Notebook의 candidate final output `POCKET=5,501,100`, `OUTPUTRATE=10.022%`는 아직 reproducible baseline으로 승격되지 않았다.

### Scope inspected

- legacy revision `7574aea6b09207b9704261338c3da10071d9cc95`
- selected inverse notebook cell
- four referenced/candidate CSV series
- existing KFAC/volatility-breakout fixture conventions
- canonical data-flow, validation, migration-map documents

### Work performed

- Selected cell exact source와 stored stdout을 확인했다.
- 네 CSV의 schema/order와 dependency-window date alignment를 확인했다.
- row 0..399에서 네 series date mismatch가 0개임을 확인했다.
- Archived KOSPI candidate content로 selected cell semantics를 독립 재현했다.
- Notebook stored 301 daily state와 Date/Action/InverseOpen/InverseClose/Cash/Stock/Pocket를 row-by-row 비교했다.
- 301개 row 모두 mismatch 0건임을 확인했다.
- `tests/fixtures/inverse_etf/input.csv`, `expected_states.csv`, `metadata.json`을 생성했다.
- Gate B observation과 Gate C evidence를 EN/KO canonical docs에 동기화했다.

### Result

- VERIFIED: Gate B complete for inverse ETF cell 1.
- VERIFIED: Gate C baseline captured.
- VERIFIED: 400-row dependency window date mismatches = 0.
- VERIFIED: notebook stored daily-state comparison = 301 rows, 0 mismatches.
- VERIFIED: action counts = BUY 88, SELL 44, HOLD 169.
- VERIFIED: final state = CASH 1,650; STOCK 1,010; POCKET 5,501,100; OUTPUTRATE 10.022%.
- VERIFIED: candidate KOSPI content reproduces the baseline exactly.
- UNRESOLVED: candidate file의 historical root-level physical identity는 snapshot만으로 증명할 수 없다.

### Decisions

- Gate C에서는 KOSPI candidate의 **content**를 reproducing baseline input으로 인정한다.
- Original root-path/file identity는 주장하지 않는다.
- PMA100, look-ahead, HOLDINGLENGTH, alignment, execution semantics는 Gate D 전까지 migration classification하지 않는다.
- Additional shared abstraction은 도입하지 않는다.

### Validation

- Four-series row 0..399 normalized date comparison: 400/400 aligned.
- Independently reproduced daily state vs notebook stdout: 301/301 exact matches.
- Final state exact match: `5,501,100`, `10.022%`.
- Fixture row counts: input 400, expected state 301.
- Production code change 없음; Gate C에서는 pytest/Ruff 실행 대상이 추가되지 않았다.

### Documentation impact

Updated:
- `docs/data-flow.md`
- `docs/data-flow.ko.md`
- `docs/validation.md`
- `docs/validation.ko.md`
- `docs/migration/migration-map.md`
- `docs/migration/migration-map.ko.md`
- `docs/worklog/renewal-worklog.ko.md`

Created:
- `tests/fixtures/inverse_etf/input.csv`
- `tests/fixtures/inverse_etf/expected_states.csv`
- `tests/fixtures/inverse_etf/metadata.json`

### Compatibility

- Renewal production code와 기존 KFAC/volatility-breakout fixture는 변경하지 않았다.
- Gate C baseline은 suspicious legacy behavior까지 observed behavior로 동결하지만 유지 여부를 결정하지 않는다.
- Project-wide execution/accounting/data-alignment abstraction claim은 하지 않는다.

### Risks / unknowns

- Original root KOSPI file path/identity provenance unavailable.
- pandas/numpy historical versions unknown; notebook metadata records Python 3.7.11.
- Gate D에서 suspicious semantics의 compatibility requirement 여부를 결정해야 한다.

### Next action

Gate D: PMA100 arithmetic, same-day close look-ahead, HOLDINGLENGTH, row-index alignment, +/- KRW 5/10 execution adjustment, unused small-index MA calculations을 classification하고 compatibility impact와 validation method를 기록한다.

### References

- Legacy notebook blob: `ede8eb5254d1026054d64c94becb3d3cd715b1b1`
- Inverse price blob: `2df2fa794bb0ee34eb86d13ed203759c4561f1dc`
- KOSPI Small blob: `6da3c27db2a871725691c1ae7eafa5f485379787`
- KOSDAQ Small blob: `7c78ac287b8cc8dec6719483d5397dd47a3cab53`
- KOSPI content-match blob: `26a0e70d9711d93e17ccfc0d3229cf34a9b5fa21`
- Fixtures: `tests/fixtures/inverse_etf/`

## WL-20260920-16 — Inverse ETF Gate D migration classification

**Time:** 2026-09-20 17:29 KST  
**Status:** validated  
**Gate:** Gate D — Migration decision  

### Objective

Gate B/C에서 동결한 inverse ETF legacy behavior를 financial compatibility, correctness, structure, evidence strength 기준으로 분류하고 Gate E implementation boundary를 확정한다.

### Decisions

- **REDESIGN**: hard-coded path/direct loading → normalized explicit input boundary.
- **REDESIGN**: implicit row-index alignment → explicit date alignment with validation.
- **DROP**: unused KOSPI/KOSDAQ Small MA calculations, KOSPI Small runtime dependency, inactive stop-loss, unused imports/columns.
- **KEEP SEMANTICS / REIMPLEMENT (compatibility only)**: exact legacy PMA100 arithmetic.
- **KEEP SEMANTICS / REIMPLEMENT (compatibility only)**: current-day-close-dependent BUY formula despite look-ahead.
- **KEEP SEMANTICS / REIMPLEMENT**: initial KRW 5,000,000, whole-share sizing, daily POCKET mark, final open position.
- **KEEP SEMANTICS / REIMPLEMENT (compatibility only)**: +/- KRW 5/10 inverse-open execution adjustments.
- **KEEP SEMANTICS / REIMPLEMENT (compatibility only)**: exact legacy HOLDINGLENGTH counter transitions under a non-misleading implementation name.
- **KEEP SEMANTICS: none**: no explicit transaction fee in compatibility core.
- **DEFER**: corrected conventional PMA100, causal execution timing, true holding-days model, canonical spread/slippage/tick policy.

### Compatibility boundary

Gate E/F must reproduce 301 daily states, BUY 88 / SELL 44 / HOLD 169, all row cash/stock/POCKET/counter values, and final `CASH=1,650`, `STOCK=1,010`, `POCKET=5,501,100`, `OUTPUTRATE=10.022%`.

### Architecture decision

- No generic execution/accounting engine.
- No generic multi-series alignment abstraction yet.
- Implement the smallest inverse-specific normalized/aligned boundary.
- Existing shared metrics remain unchanged.

### Validation basis

- Gate C showed 400/400 dependency dates aligned, so explicit alignment validation has zero baseline effect.
- Dead MA/stop-loss code has no active financial effect.
- Financially material suspicious behavior is not silently corrected because intent cannot be proven and the frozen baseline depends on it.

### Documentation impact

Updated:
- `docs/migration/migration-map.md`
- `docs/migration/migration-map.ko.md`
- `docs/worklog/renewal-worklog.ko.md`

### Next action

Gate E: implement inverse-specific normalized input/core/result path and tests, including full 301-row regression, then run existing strategy regressions.

### References

- Gate C fixtures: `tests/fixtures/inverse_etf/`
- Legacy source: `실험용/인버스 백테스트.ipynb`
- Legacy revision: `7574aea6b09207b9704261338c3da10071d9cc95`

## WL-20260920-17 — Inverse ETF Gate E implementation

**Time:** 2026-09-20 17:48 KST  
**Status:** implemented  
**Gate:** Gate E — Small implementation  

### Objective

Gate D에서 확정한 compatibility boundary를 넘지 않고 inverse ETF 전용 normalized input/core/result path와 deterministic tests를 구현한다.

### Work performed

- `src/stockexercise/inverse_etf.py` 추가.
- `src/stockexercise/inverse_etf_csv.py` 추가.
- Reverse-chronological normalized fixture를 strictly increasing unique-date sequence로 변환하는 adapter 구현.
- Exact legacy PMA100 arithmetic 구현.
- Current-day KOSPI close에 의존하는 legacy BUY formula 구현.
- +/- KRW 5/10 inverse-open execution adjustment 구현.
- Whole-share sizing 및 no-explicit-fee accounting 구현.
- 비표준 HOLDINGLENGTH를 misleading한 holding-days 의미로 재해석하지 않고 `legacy_counter` state로 구현.
- Final open position의 close mark-to-market 보존.
- Dead KOSPI/KOSDAQ Small MA, inactive stop-loss, notebook presentation은 구현하지 않음.
- `tests/test_inverse_etf.py`, `tests/test_inverse_etf_csv.py`, `tests/test_inverse_etf_regression.py` 추가.
- Data-flow, validation, migration-map EN/KO를 Gate E implemented 상태로 갱신.

### Result

- IMPLEMENTED: inverse ETF compatibility core and adapter.
- IMPLEMENTED: unit/adapter/full-regression tests.
- VERIFIED: isolated new unit suite `8 passed in 0.07s`.
- VERIFIED: compileall PASS.
- VERIFIED: independent frozen-state comparison 301/301 exact match.
- VERIFIED: action counts BUY 88 / SELL 44 / HOLD 169.
- VERIFIED: final state `CASH=1,650`, `STOCK=1,010`, `POCKET=5,501,100`, `OUTPUTRATE=10.022%`.
- NOT YET VERIFIED: committed full repository pytest suite.
- NOT YET VERIFIED: committed Ruff zero-error result.

### Architecture / compatibility

- No generic execution/accounting engine introduced.
- No generic multi-series alignment abstraction introduced.
- Existing KFAC and volatility-breakout source code was not modified.
- Suspicious financial behavior remains isolated to an explicitly legacy-compatible implementation.
- Corrected PMA100, causal timing, true holding-days semantics, canonical spread/slippage/tick rules remain deferred.

### Validation performed

```text
8 passed in 0.07s
python -m compileall -q src tests
PASS
```

Independent Gate C fixture comparison:
- 301 expected rows;
- 301 actual rows;
- 0 state mismatches;
- exact final output match.

Ruff could not be executed in the current sandbox because the module is unavailable.

### Documentation impact

Updated:
- `docs/data-flow.md`
- `docs/data-flow.ko.md`
- `docs/validation.md`
- `docs/validation.ko.md`
- `docs/migration/migration-map.md`
- `docs/migration/migration-map.ko.md`
- `docs/worklog/renewal-worklog.ko.md`

Created:
- `src/stockexercise/inverse_etf.py`
- `src/stockexercise/inverse_etf_csv.py`
- `tests/test_inverse_etf.py`
- `tests/test_inverse_etf_csv.py`
- `tests/test_inverse_etf_regression.py`

### Next action

Gate F: run current main locally with:

```text
python -m pytest -q
python -m ruff check .
```

Then record the complete regression/lint result and close or remediate Gate F.

### References

- Core: `2a19a1fb0d7809ddebc789c3704452570ad376b7`
- Adapter: `53ce749c7060504d20274e2b1e751615496e4d71`
- Unit tests: `3ab438409cb19a52d1013f8c9c43d50a4694f797`
- CSV tests: `f68dfbf77d0c65047cd13c3c4ca7c851c09f63f1`
- Regression test: `b08c506876824f60680187839ee8e0816d593b22`

## WL-20260920-18 — Inverse ETF Gate F final validation

**Time:** 2026-09-20 17:54 KST  
**Status:** validated  
**Gate:** Gate F — Validation and regression  

### Objective

Gate E 이후 current main 전체 regression과 Ruff quality gate를 실행하여 inverse ETF compatibility slice를 기존 KFAC/volatility-breakout migration과 함께 최종 검증한다.

### Starting point

- Gate E implementation 및 inverse unit/adapter/regression test가 committed 상태였다.
- Isolated new-unit suite는 `8 passed in 0.07s`, independent fixture comparison은 301/301 exact match였다.
- Full repository pytest/Ruff만 pending이었다.

### Validation

사용자가 current main에서 다음을 실행했다.

```text
python -m pytest -q
.......................... [100%]
26 passed in 0.24s
```

```text
python -m ruff check .
All checks passed!
```

### Result

- VERIFIED: pytest 26개 전부 통과.
- VERIFIED: inverse ETF 301-row full regression 통과.
- VERIFIED: 기존 KFAC full regression 계속 통과.
- VERIFIED: 기존 BTC volatility-breakout full regression 계속 통과.
- VERIFIED: Ruff error 0건.
- VERIFIED: Gate F complete.
- VERIFIED: no intentional financial deviation.
- VERIFIED: third slice did not introduce a generic execution/accounting or generic multi-series alignment abstraction.

### Compatibility

Validated inverse ETF compatibility boundary:
- 301 daily states;
- BUY 88 / SELL 44 / HOLD 169;
- final cash `1,650`;
- final stock `1,010`;
- final POCKET `5,501,100`;
- final OUTPUTRATE `10.022%`.

### Caveat

사용자가 제공한 command output에는 exact local tested Git commit SHA가 포함되어 있지 않으므로 tested SHA를 independently captured했다고 기록하지 않는다.

### Documentation impact

Updated:
- `docs/data-flow.md`
- `docs/data-flow.ko.md`
- `docs/validation.md`
- `docs/validation.ko.md`
- `docs/migration/migration-map.md`
- `docs/migration/migration-map.ko.md`
- `docs/worklog/renewal-worklog.ko.md`

### Next action

Gate G: completed inverse ETF slice의 canonical documentation/handoff를 정리하고 다음 incremental legacy target을 선정한다.

## WL-20260920-19 — Inverse ETF Gate G handoff and fourth-target selection

**Time:** 2026-09-20 18:07 KST  
**Status:** validated  
**Gate:** Gate G — Documentation and handoff  

### Objective

세 번째 inverse ETF migration slice의 canonical documentation/handoff를 닫고, 현재까지 확보된 reusable evidence를 재검토한 뒤 다음 incremental legacy target을 선정한다.

### Starting point

- Inverse ETF Gate F는 user-local `26 passed in 0.24s`, Ruff `All checks passed!`로 validated 상태였다.
- README, architecture, backtest assumptions, inventory 일부에는 inverse ETF 이전의 two-slice/current-target wording이 남아 있었다.
- 다음 legacy target은 아직 formal하게 선정되지 않았다.

### Scope reviewed

Canonical:
- `README.md` / `.ko.md`
- `docs/architecture.md` / `.ko.md`
- `docs/data-flow.md` / `.ko.md`
- `docs/backtest-assumptions.md` / `.ko.md`
- `docs/validation.md` / `.ko.md`
- `docs/migration/legacy-inventory.md` / `.ko.md`
- `docs/migration/migration-map.md` / `.ko.md`
- `docs/worklog/renewal-worklog.ko.md`

Legacy candidates:
- `실험용/양방향백테스트_코드만.ipynb`
- `실험용/달러+퀀트 백테스트_코드만.ipynb`
- `실험용/목표가 계산기.ipynb`
- `실험용/마켓타이머ver2.ipynb`

### Documentation work

- README EN/KO를 three-slice Gate G complete 및 `26 passed / All checks passed!` 상태로 갱신.
- Current implemented structure에 inverse ETF compatibility core를 추가.
- Architecture EN/KO에 third slice boundary와 abstraction decision을 기록.
- Backtest assumptions EN/KO에 inverse ETF financially material compatibility semantics를 기록.
- Data-flow EN/KO에서 inverse target의 stale Gate-B-current wording을 historical wording으로 정리.
- Validation EN/KO에서 Gate-E 당시 pending 문구를 historical pre-Gate-F note로 정리.
- Migration map EN/KO에서 inverse ETF 상태를 Gate G complete로 승격하고 stale pending note를 historical note로 변경.
- Legacy inventory EN/KO에서 inverse ETF를 `migrated / validated`로 승격하고 후보들의 preliminary inspection 상태를 기록.

### Fourth-target selection

선정 target:
- notebook: `실험용/양방향백테스트_코드만.ipynb`;
- code cell: 0;
- notebook blob: `31774e802c08c2796470c210c789a31382d8a723`;
- referenced archived input: `실험용/코스피지수 내역20040102-20230125실험용.csv`;
- input blob: `35cb1c161aa63908c57bd2bf26bb1012c649f686`.

선정 이유:
- 전체 notebook은 exploratory하지만 cell 0은 bounded/self-contained backtest path다.
- leverage/inverse 두 상품, branch priority, 두 position state, liquidation/accounting이라는 새로운 migration evidence를 추가한다.
- USD+quant family보다 훨씬 작은 incremental scope다.
- market timer/target calculator는 live Selenium/web scraping에 의존해 deterministic baseline 대상으로 우선순위가 낮다.

### Preliminary observations — not Gate B conclusions

- initial cash `250000`;
- fee `F = 0.00153`;
- 첫 두 날짜 이후 carried positions를 current-day low × (1-fee)로 liquidate;
- leverage/inverse 각각 current open + 0.5 × previous-day range goal;
- leverage branch가 `if`, inverse branch가 `elif`이므로 branch priority 존재;
- Decimal/int truncation으로 quantity와 residual cash 계산;
- selected cell stored notebook output 없음.

### Architecture conclusion

- Three completed strategies still do not justify a generic execution/accounting engine.
- Inverse ETF is currently the only migrated multi-series strategy, so generic multi-series alignment extraction remains deferred.
- Shared CAGR/MDD remains the only repeatedly evidenced project-wide calculation boundary.

### Result

- VERIFIED: inverse ETF Gate G complete.
- VERIFIED: three migration slices complete through Gate G.
- VERIFIED: fourth target selected and source/input identities recorded.
- VERIFIED: no compatibility or baseline claim has been made for the fourth target.
- BLOCKER/constraint: selected input is CP949/non-UTF-8 and requires a byte-preserving decode path for exact Gate B inspection.

### Next action

Gate B: decode/inspect the exact selected CP949 input, establish schema/date integrity, and trace bidirectional cell 0 end-to-end before any baseline capture or migration classification.

### References

- Fourth-target notebook blob: `31774e802c08c2796470c210c789a31382d8a723`
- Fourth-target input blob: `35cb1c161aa63908c57bd2bf26bb1012c649f686`
- Inverse validation: `26 passed in 0.24s`, `All checks passed!`

## WL-20260920-20 — Bidirectional breakout Gate B trace

**Time:** 2026-09-20 18:19 KST  
**Status:** validated  
**Gate:** Gate B — As-is behavior and data flow  

### Objective

네 번째 target인 bidirectional leverage/inverse breakout cell 0의 exact archived input과 selected-cell financial state transition을 end-to-end로 검증한다.

### Result

- input: 4,717 rows, 28 columns, 2004-01-02~2023-01-25, unique/increasing dates.
- inverse `high < low`: 4,716/4,716 populated rows.
- LONG 1,782 / INVERSE 2,903 / FLAT 30 / SKIP 2.
- simultaneous triggers: 48, all LONG by branch priority.
- first active 2004-01-06: INVERSE, 2 shares, equity 255,576.
- first LONG 2004-01-08: 2 shares, equity 252,255.
- final 2023-01-25: INVERSE, cash 219, inverse shares `1,727,975,937,060,071,383,046,018,140,714,253`, equity `1,909,413,410,451,378,878,265,850,045,489,249,784`.
- selected cell stored output 없음: baseline은 source-derived여야 함.
- current-day-low liquidation + same-day re-entry는 daily-bar intraday ordering ambiguity를 가진다.
- `2.01` CAGR exponent는 active 2004-2023 input과 불일치하나 intent는 unverified.

### Decision boundary

Gate B에서는 suspicious behavior를 수정하거나 migration classification하지 않았다.

### Next action

Gate C: exact input/source semantics에서 normalized input 및 expected-state fixture를 동결하고 source-derived baseline으로 기록한다.

## WL-20260920-21 — Bidirectional breakout Gate C baseline capture

**Time:** 2026-09-20 18:33 KST  
**Status:** validated  
**Gate:** Gate C — Baseline capture  

### Objective

Stored notebook output이 없는 bidirectional cell 0에 대해 exact archived input과 literal source semantics에서 deterministic source-derived characterization baseline을 고정한다.

### Created fixtures

- `tests/fixtures/bidirectional_breakout/input.csv`
- `tests/fixtures/bidirectional_breakout/expected_states.csv`
- `tests/fixtures/bidirectional_breakout/metadata.json`

### Baseline

- rows: 4,717 input / 4,717 expected states
- LONG 1,782
- INVERSE 2,903
- FLAT 30
- SKIP 2
- simultaneous triggers 48
- final cash 604,051,285
- final inverse shares `1,727,975,937,060,071,113,995,967,840,000,000`
- final equity `1,909,413,410,451,378,580,965,544,463,804,051,285`
- legacy MDD -38.78%
- source CAGR frozen with `1/2.01`

### Decimal precision finding

Notebook에 decimal context override가 없으므로 default precision 28을 baseline semantics로 기록했다.

2018-05-30 최초 divergence:
- exact integer floor: `144590160165140301798187721`
- Decimal precision-28 quantity: `144590160165140301798187722`

Frozen run에서 negative residual cash event는 431건이다. 따라서 future compatibility implementation은 exact integer arithmetic으로 바꾸면 안 된다.

### Interpretation

- Baseline kind: source-derived.
- Historical stored notebook output reproduction claim: 없음.
- Suspicious semantics는 Gate C에서 수정하지 않음.

### Next action

Gate D migration classification.

## WL-20260920-22 — Bidirectional breakout Gate D classification

**Time:** 2026-09-20 18:38 KST  
**Status:** validated  
**Gate:** Gate D — Migration decision  

### Objective

Gate C source-derived baseline에 대해 suspicious financially material behavior와 structural cleanup을 분리하고 Gate E implementation boundary를 확정한다.

### Decisions

- **REDESIGN**: hard-coded CP949 path/direct pandas loading and repeated date lookup.
- **KEEP INPUT DATA**: exact frozen synthetic leverage/inverse OHLC.
- **KEEP SEMANTICS / REIMPLEMENT**: exact skip dates, k=0.5, integer truncation, fee, targets, close mark, final open position.
- **KEEP SEMANTICS / REIMPLEMENT (compatibility only)**: always-negative inverse range, current-day-low liquidation, same-day re-entry, LONG-first simultaneous-trigger priority.
- **KEEP SEMANTICS / REIMPLEMENT EXPLICITLY**: Decimal precision 28 / ROUND_HALF_EVEN.
- **KEEP SEMANTICS**: precision-induced negative residual cash; 431 events are regression requirements.
- **KEEP SEMANTICS / REUSE SHARED METRIC conditionally**: running-peak MDD, only if `-38.78%` matches exactly.
- **KEEP SEMANTICS / LEGACY REPORTING ONLY**: hard-coded CAGR exponent `1/2.01`.
- **DEFER**: corrected inverse semantics, causal liquidation, intraday tie ordering, non-negative accounting, correct calendar CAGR, upstream synthetic-series generator reconstruction.
- **DEFER / DO NOT INTRODUCE**: generic execution/accounting, multi-series alignment, and monetary-precision engines.

### Compatibility boundary

Gate E/F must reproduce the full 4,717-row fixture, including:
- LONG 1,782 / INVERSE 2,903 / FLAT 30 / SKIP 2;
- simultaneous LONG-priority rows 48;
- Decimal divergence from 2018-05-30;
- negative residual cash events 431;
- final cash 604,051,285;
- final inverse shares `1,727,975,937,060,071,113,995,967,840,000,000`;
- final equity `1,909,413,410,451,378,580,965,544,463,804,051,285`;
- legacy MDD -38.78%;
- legacy CAGR using `1/2.01`.

### Architecture

- Strategy-specific typed input/adapter/core.
- No generic execution/accounting engine.
- No generic multi-series alignment engine.
- No generic Decimal/monetary precision engine.
- Shared `running_peak_mdd` reuse is allowed only after exact regression.

### Documentation impact

Updated:
- `docs/migration/migration-map.md`
- `docs/migration/migration-map.ko.md`
- `docs/backtest-assumptions.md`
- `docs/backtest-assumptions.ko.md`
- `docs/architecture.md`
- `docs/architecture.ko.md`
- `docs/worklog/renewal-worklog.ko.md`

### Next action

Gate E: implement bidirectional-specific compatibility core/adapter/result and focused + full 4,717-row regression tests.

## WL-20260920-23 — Bidirectional breakout Gate E implementation

**Time:** 2026-09-20 18:55 KST  
**Status:** implemented  
**Gate:** Gate E — Small implementation slice  

### Objective

Gate D compatibility boundary를 넘지 않고 bidirectional-specific typed
input/core/result path와 focused/full regression tests를 구현한다.

### Implemented

- `src/stockexercise/bidirectional_breakout.py`
- `src/stockexercise/bidirectional_breakout_csv.py`
- `tests/test_bidirectional_breakout.py`
- `tests/test_bidirectional_breakout_csv.py`
- `tests/test_bidirectional_breakout_regression.py`

### Compatibility semantics

- exact skip dates and k=0.5;
- integer-truncated OHLC target/trigger/mark;
- negative inverse range preserved;
- current-day-low liquidation and same-day re-entry;
- LONG-first simultaneous-trigger priority;
- fee F=0.00153;
- explicit local Decimal precision 28 / ROUND_HALF_EVEN;
- precision-induced quantity rounding and negative cash allowed;
- final open position retained;
- shared running_peak_mdd called on strategy-produced equity;
- hard-coded 2.01-year CAGR exposed only as legacy reporting.

### Validation status

Post-commit static inspection:
- max new-file line length 92;
- no line above Ruff line-length setting 100.

Full pytest/Ruff has not yet been executed on the committed current main.

### Architecture

No generic execution/accounting, multi-series alignment, or monetary-precision
engine introduced.

### Next action

Gate F: user-local pull and full `python -m pytest -q`,
`python -m ruff check .`.

## WL-20260920-24 — Bidirectional Gate F focused-test correction

**Time:** 2026-09-20 19:05 KST  
**Status:** implemented  
**Gate:** Gate F — Validation and regression  

### Trigger

User-local full pytest:

```text
1 failed, 36 passed in 0.53s
```

Failure:
`test_precision_rounding_can_produce_negative_cash`.

### Diagnosis

The failing unit test used the 2018-05-30 first Decimal quantity-divergence row and assumed its residual cash must be negative.

Actual:
- quantity divergence exists;
- residual cash on that row is `+21`;
- therefore the test premise was wrong.

The full regression had already passed its `negative_cash_events == 431` assertion, so the production state path remained consistent with the Gate C fixture.

First actual negative-cash row in the frozen fixture:
- date: 2018-06-29;
- budget: `425291690683977096552347861009`;
- entry price: `2006`;
- shares: `212009815894305631382027847`;
- cash: `-91`.

### Change

Updated only:
- `tests/test_bidirectional_breakout.py`

No production code or Gate C fixture changed.

### Next action

Pull latest main and rerun full pytest, then Ruff.

## WL-20260920-25 — Bidirectional Gate F Ruff import remediation

**Time:** 2026-09-20 19:09 KST  
**Status:** implemented  
**Gate:** Gate F — Validation and regression  

### Trigger

User-local validation:

```text
37 passed in 0.44s
```

Ruff reported exactly two I001 import-formatting findings.

### Diagnosis

Both findings are style-only:
- Decimal import ordering;
- one extra blank line after the CSV-test import block.

No financial logic, fixture, or regression behavior is implicated.

### Change

- sorted Decimal imports in `src/stockexercise/bidirectional_breakout.py`;
- removed extra post-import blank line in `tests/test_bidirectional_breakout_csv.py`.

### Compatibility impact

None. Production semantics and Gate C baseline remain unchanged.

### Next action

Pull latest main and rerun full pytest + Ruff.

## WL-20260920-26 — Bidirectional Gate F final validation

**Time:** 2026-09-20 19:12 KST  
**Status:** validated  
**Gate:** Gate F — Validation and regression  

### Objective

Ruff remediation 이후 current main 전체 pytest와 Ruff를 다시 실행하여 네 번째
bidirectional compatibility slice를 최종 검증한다.

### Validation

사용자 local 실행 결과:

```text
python -m pytest -q
..................................... [100%]
37 passed in 0.43s
```

```text
python -m ruff check .
All checks passed!
```

### Result

- VERIFIED: pytest 37개 전부 통과.
- VERIFIED: bidirectional 4,717-row full regression 통과.
- VERIFIED: 기존 KFAC / BTC volatility-breakout / inverse ETF / shared metric
  regression green 유지.
- VERIFIED: Ruff finding 0건.
- VERIFIED: Gate F complete.

### Compatibility

Gate F remediation 중 production financial logic과 Gate C fixture는 변경하지 않았다.
Focused negative-cash example과 import formatting만 수정했다.

### Caveat

사용자 output에는 exact local tested Git commit SHA가 포함되어 있지 않으므로
tested SHA를 independently captured했다고 기록하지 않는다.

### Documentation impact

Updated:
- `docs/validation.md`
- `docs/validation.ko.md`
- `docs/migration/migration-map.md`
- `docs/migration/migration-map.ko.md`
- `docs/worklog/renewal-worklog.ko.md`

### Next action

Gate G: completed bidirectional slice의 canonical documentation/handoff를 정리하고
다음 incremental legacy target을 선정한다.

## WL-20260920-27 — Bidirectional Gate G handoff and fifth-target selection

**Time:** 2026-09-20 19:23 KST  
**Status:** validated  
**Gate:** Gate G — Documentation and handoff  

### Objective

네 번째 bidirectional compatibility slice의 canonical documentation/handoff를
닫고, 다음 incremental legacy target을 선정한다.

### Work performed

- README EN/KO를 four-slice Gate G complete 및 latest `37 passed / Ruff clean`
  상태로 갱신.
- Current implemented structure에 bidirectional core를 추가.
- Architecture EN/KO에 fourth-slice final validation 및 Gate G 완료를 기록.
- Backtest assumptions EN/KO에 fourth-slice validation status를 기록.
- Data-flow EN/KO의 fourth-target current-state wording을 Gate G complete로 정리.
- Validation EN/KO에 Gate G handoff status를 추가.
- Migration map EN/KO에서 fourth target을 Gate G complete로 승격하고 fifth target을 추가.
- Legacy inventory EN/KO에서 bidirectional을 `migrated / validated`로 승격.
- Fifth target으로 `달러+퀀트 백테스트_코드만.ipynb` cell 0 선정.

### Fifth-target evidence

- notebook blob: `f827e2fdca8529faef499d22dad306a84e586b92`
- FX input blob: `6c036dc264b5cb1f65f0885c9fffc861a2afed73`
- quant input blob: `8688993278a5ad071c5ee1ab203653202b7ee11a`
- quant dates: 3,897 unique, 2007-01-02~2022-10-07
- FX dates: 4,117 unique, 2007-01-01~2022-10-10
- quant dates missing from FX: 0
- cell stored output: none

### Selection rationale

Cell 0 is the smallest deterministic member of the USD+quant family. It adds a
new portfolio/rebalancing evidence class — quant sleeve, FX/USD sleeve, integer
USD holdings, residual KRW cash, monthly rebalance, and FX fee — without the
later notebook cells' random sweep, momentum weighting, risk parity, or
market-timing overlay.

### Architecture conclusion

Fourth-slice evidence still does not justify generic execution/accounting,
multi-series alignment, or monetary-precision engines. Shared
`running_peak_mdd` is validated. The fifth target is intended to provide the
first concrete evidence for or against a reusable portfolio-rebalancing
boundary.

### Result

- VERIFIED: fourth slice complete through Gate G.
- VERIFIED: four migration slices complete through Gate G.
- VERIFIED: fifth target selected with exact source/input identities.
- VERIFIED: no baseline or compatibility claim made for the fifth target.

### Next action

Gate B: trace both fifth-target inputs and the fixed-50:50 monthly
quant/USD state transition end-to-end.


## WL-20260920-28 — USD quant Gate B completion

**Time:** 2026-09-20 19:45 KST  
**Status:** validated  
**Gate:** Gate B — As-is behavior and data flow  

### Objective

다섯 번째 migration target인 fixed 50:50 quant/USD monthly-rebalancing cell 0의
두 archived input과 전체 3,897-row state transition을 추적하여 Gate B를 닫고
Gate C source-derived baseline capture에 필요한 근거를 확정한다.

### Starting point

- Fifth target과 exact notebook/input blob identity는 이미 선정되어 있었다.
- Quant date 3,897개가 FX input에 모두 존재한다는 preliminary evidence가 있었다.
- Exact missing-value contract, month-transition rule, FX buy/sell accounting,
  quant-sleeve rescaling, source MDD/CAGR, residual-cash behavior는 미확정이었다.
- Selected notebook cell에는 stored output이 없었다.

### Scope inspected

- legacy revision `7574aea6b09207b9704261338c3da10071d9cc95`
- `실험용/달러+퀀트 백테스트_코드만.ipynb` code cell 0
- `실험용/원달러환율.csv`
- `실험용/2500거래내역.csv`
- renewal README / architecture / data-flow / assumptions / migration inventory/map
  EN/KO documentation

### Work performed

- Exact cell 0 source를 추출하여 initialization, month detection, USD buy/sell,
  quant-sleeve scaling, intra-month marking, MDD, CAGR flow를 추적했다.
- 두 CSV를 full-row inspection하여 schema, row count, date order/uniqueness,
  missing-value 특성, date alignment를 확인했다.
- Literal source semantics를 독립적으로 3,897행 전체 replay했다.
- 189 month-transition rebalances와 USD buy/sell branch count를 확인했다.
- Negative residual KRW의 최초 발생일과 row count를 확인했다.
- Final state, running-peak MDD, source CAGR를 계산했다.
- 관련 canonical EN/KO 문서와 inventory/map을 Gate B complete 상태로 갱신했다.
- Gate D classification이나 Gate C baseline claim은 선반영하지 않았다.

### Result

- VERIFIED: FX input 4,117 rows, dates unique/strictly increasing,
  2007-01-01~2022-10-10.
- VERIFIED: quant input 3,897 rows, dates unique/strictly increasing,
  2007-01-02~2022-10-07, named-field missing 0.
- VERIFIED: quant-date missing in FX = 0; FX-only date = 220.
- VERIFIED: `TDC = TD["남은 현금"]`은 selected cell에서 dead.
- VERIFIED: initial USD purchase on 2007-01-03 produces `D=26,975`.
- VERIFIED: month-transition rebalance 189회 — USD buy 123 / sell 66.
- VERIFIED: residual KRW `W`는 2008-12-01 처음 음수, 2,188 row에서 음수.
- VERIFIED: final 2022-10-07 state:
  - `SMA=436,851,266`
  - `DMA=428,638,384`
  - `D=302,974 USD`
  - `W≈-224,341.878429 KRW`
  - `Asset=865,489,650 KRW`
- VERIFIED: MDD `-6.35%`, first reached 2008-10-14.
- VERIFIED: source CAGR ≈ `0.19831727297872437`.
- VERIFIED: hard-coded `15.76`은 active span과 365.25 days/year 기준 약
  0.66일 차이로 수치상 일치.
- VERIFIED: stored notebook output 없음.
- VERIFIED: Gate B complete; Gate C source-derived baseline capture가 다음 단계.

### Decisions

None.

특히 negative residual KRW, integer truncation, exact rebalance semantics,
source CAGR reporting을 preserve/fix/redesign할지는 결정하지 않았다.
이는 Gate C 이후 Gate D에서 분류한다.

Architecture 측면에서도 이 target은 첫 번째 deep-inspected
portfolio-rebalancing 사례 하나뿐이므로 generic portfolio/execution/
FX-accounting/rebalancing abstraction을 승인하지 않았다.

### Validation

- Exact archived source/input blob을 대상으로 inspection 수행.
- 두 input 전체 row를 검사.
- Literal cell 0 semantics를 3,897-row 전체 replay.
- Observed final state, rebalance count, negative-cash count, MDD, CAGR을
  independently 계산.
- EN/KO canonical document pair를 같은 사실/상태로 갱신.
- Production code/fixture 변경이 없으므로 repository pytest/Ruff는 이번
  documentation-only Gate B close에서 새로 실행하지 않았다.
- Latest previously validated code-quality result는 `37 passed in 0.43s`,
  Ruff `All checks passed!`이며 이번 작업에서 production code는 변경하지 않았다.

### Documentation impact

Updated:

- `README.md`
- `README.ko.md`
- `docs/data-flow.md`
- `docs/data-flow.ko.md`
- `docs/backtest-assumptions.md`
- `docs/backtest-assumptions.ko.md`
- `docs/architecture.md`
- `docs/architecture.ko.md`
- `docs/migration/migration-map.md`
- `docs/migration/migration-map.ko.md`
- `docs/migration/legacy-inventory.md`
- `docs/migration/legacy-inventory.ko.md`
- `docs/worklog/renewal-worklog.ko.md`

### Compatibility

- Production code 변경 없음.
- Fixture 변경 없음.
- Financial behavior 변경 없음.
- Gate C baseline claim 없음.
- Gate D compatibility decision 없음.
- Historical notebook output reproduction claim 없음.

### Risks / unknowns

- Gate C fixture schema/checksum은 아직 미정.
- Negative residual KRW의 migration classification은 미정.
- Source float/int behavior를 future implementation에서 어떻게 explicit하게
  모델링할지는 Gate D/E 이전에 baseline evidence와 함께 검토해야 함.
- Generic portfolio abstraction은 evidence 부족.

### Next action

Gate C에서 exact archived source path를 기준으로 deterministic normalized
input/reference fixture를 만들고 stable identity/checksum과 3,897-row expected
state path를 동결한다.

### References

- Code: legacy `실험용/달러+퀀트 백테스트_코드만.ipynb` cell 0
- Tests: no new executable tests in this Gate B documentation close
- Docs: `docs/data-flow.*` section 20, `docs/backtest-assumptions.*` section 17,
  `docs/migration/migration-map.*` section 14, `docs/migration/legacy-inventory.*`
- Git: renewal base before Gate B documentation close
  `61dbd3bae5859e3a8b86f0db3f103c4a98c9fb0e`; documentation updates committed
  on `main` after that base.


## WL-20260920-29 — USD quant Gate C source-derived baseline capture

**Time:** 2026-09-20 20:14 KST  
**Status:** validated  
**Gate:** Gate C — Baseline capture  

### Objective

다섯 번째 target의 exact archived source/input을 기준으로 deterministic normalized
input fixture와 3,897-row expected state path를 고정하고 provenance/checksum을
기록하여 Gate C를 완료한다.

### Starting point

- Gate B end-to-end source trace는 완료되어 있었다.
- Exact legacy revision, notebook blob, FX input blob, quant input blob이 확인되어 있었다.
- Selected cell에는 stored notebook output이 없으므로 baseline은 source-derived여야 했다.
- Gate C fixture schema/checksum과 stable renewal identity는 아직 없었다.

### Work performed

- Existing Gate C fixture conventions를 확인했다.
- `tests/fixtures/usd_quant_50_50/` directory에 normalized fixture를 생성했다.
- FX source에서 selected cell이 소비하는 `Date/Open/Close`만 추출해
  `fx_input.csv`로 고정했다.
- Quant source에서 selected cell이 소비하는 `Date/TotalAsset`만 추출해
  `quant_input.csv`로 고정했다.
- Literal selected-cell state transition을 3,897 row 전체 replay하여
  `expected_states.csv`를 생성했다.
- Event, USD trade quantity, SMA, DMA, residual KRW, USD holdings, Asset,
  RunningPeak, WorstMDDPercent를 row-by-row 고정했다.
- `metadata.json`에 source provenance, notebook environment evidence, config,
  fixture blob identity, SHA-256, expected summary, comparison contract,
  interpretation boundary를 기록했다.
- Commit 이후 fixture를 다시 fetch하여 row count와 SHA-256을 재계산했다.
- README, validation, migration map, legacy inventory EN/KO pair를 Gate C complete
  상태로 갱신했다.

### Result

Created:

- `tests/fixtures/usd_quant_50_50/fx_input.csv`
  - 4,117 rows
  - Git blob `69a6850eb89723eceac20e3656b1a2a26a4be87d`
  - SHA-256 `eb369d27d8024be771ebf1a4835bbb96bfddaa5ea4bb956fe5a6ab0e76c694e4`
- `tests/fixtures/usd_quant_50_50/quant_input.csv`
  - 3,897 rows
  - Git blob `89784b81f71556fa75976b5b75c0326b300d5903`
  - SHA-256 `9ea858ddd9cbc22cc9655244522b2b6dd398a26935d8b8c70d6a86b81b406da5`
- `tests/fixtures/usd_quant_50_50/expected_states.csv`
  - 3,897 rows
  - Git blob `6c117d911df6920e4aeb8d28df7a9fb784dde18d`
  - SHA-256 `c27f0d761aeb0be39a4c7988063881ea74d49c6c5fa379969381ea023ccee0c3`
- `tests/fixtures/usd_quant_50_50/metadata.json`
  - Git blob `e9456cba430b8aca71a6b5277805a1af8789732a`

Frozen event count:

- INIT 1
- FX_INIT_BUY 1
- REBAL_BUY_USD 123
- REBAL_SELL_USD 66
- HOLD 3,706
- rebalance total 189

Frozen path:

- negative residual KRW row 2,188
- first negative residual: 2008-12-01, approximately `-1,842.1806999965484`
- final `SMA=436,851,266`
- final `DMA=428,638,384`
- final `D=302,974 USD`
- final `W=-224,341.87842994693 KRW`
- final `Asset=865,489,650 KRW`
- running peak `879,502,375 KRW` on 2022-08-26
- legacy MDD `-6.35%`, first reached 2008-10-14
- legacy CAGR ratio approximately `0.19831727297872437`

### Decisions

- Baseline kind은 `source-derived`로 명시했다.
- Historical notebook-output reproduction claim은 하지 않는다.
- Raw legacy CSV 전체 column을 복사하지 않고 selected cell이 실제 소비하는
  field만 normalized fixture에 보존했다.
- FX-only 220 date는 source alignment evidence를 보존하기 위해 FX fixture에
  남겼다.
- Negative residual KRW나 source truncation을 옳다고 승인하지 않았다.
- Migration classification은 Gate D로 남겼다.
- 이 사례 하나만으로 generic portfolio/execution/FX-accounting/rebalancing
  abstraction을 승인하지 않았다.

### Validation

- Exact archived legacy blobs에서 fixture를 생성했다.
- Generated row count:
  - FX 4,117
  - quant 3,897
  - expected state 3,897
- Commit 후 current `main`에서 fixture를 다시 fetch했다.
- Re-read row count가 generation count와 모두 일치했다.
- Re-read SHA-256이 generation SHA-256과 모두 exact match했다.
- Re-read expected final state와 metadata expected summary가 일치했다.
- Committed normalized input을 다시 읽어 3,897-row state transition을 재계산했으며 `expected_states.csv`와 mismatch 0건이었다.
- Fixture/data/documentation만 변경했으며 production implementation은 변경하지 않았다.
- 따라서 새 production regression pytest/Ruff 실행은 Gate C acceptance의
  필수 검증으로 사용하지 않았다. Existing latest code-quality result는
  `37 passed in 0.43s`, Ruff `All checks passed!`다.

### Documentation impact

Updated:

- `README.md`
- `README.ko.md`
- `docs/validation.md`
- `docs/validation.ko.md`
- `docs/migration/migration-map.md`
- `docs/migration/migration-map.ko.md`
- `docs/migration/legacy-inventory.md`
- `docs/migration/legacy-inventory.ko.md`
- `docs/worklog/renewal-worklog.ko.md`

### Compatibility

- Production code 변경 없음.
- Legacy repository 변경 없음.
- Source behavior correction 없음.
- Gate D migration classification 없음.
- Historical stored-output reproduction claim 없음.
- Baseline은 source behavior characterization만 고정한다.

### Risks / unknowns

- Floating comparison tolerance는 future executable regression 전에 explicit하게
  정해야 한다.
- Negative residual KRW, integer truncation, month-transition semantics,
  hard-coded source CAGR는 Gate D decision 대상이다.
- Historical pandas version은 unknown이다.
- Generic portfolio abstraction evidence는 여전히 부족하다.

### Next action

Gate D에서 fifth-target behavior를 component별로 KEEP SEMANTICS / REIMPLEMENT,
KEEP WITH FIX, REDESIGN, DROP, DEFER 중 하나로 분류하고, 가장 작은 Gate E
compatibility implementation slice 및 acceptance evidence를 정의한다.

### References

- Fixtures: `tests/fixtures/usd_quant_50_50/`
- Validation: `docs/validation.md` / `docs/validation.ko.md`, section 19
- Migration: `docs/migration/migration-map.md` / `.ko.md`, Gate C result
- Inventory: `docs/migration/legacy-inventory.md` / `.ko.md`
- Legacy revision: `7574aea6b09207b9704261338c3da10071d9cc95`


## WL-20260920-30 — USD quant Gate D migration classification

**Time:** 2026-09-20 20:25 KST  
**Status:** validated  
**Gate:** Gate D — Migration decision  

### Objective

Frozen Gate C evidence를 기준으로 다섯 번째 target의 financially meaningful legacy
behavior를 component별로 분류하고, premature generic abstraction 없이 가장 작은
Gate E compatibility implementation boundary와 acceptance evidence를 확정한다.

### Starting point

- Gate B/C 완료.
- `tests/fixtures/usd_quant_50_50/`에 normalized input과 3,897-row expected
  state path가 source-derived baseline으로 고정되어 있었다.
- Negative residual KRW, source float/int behavior, month transition,
  hard-coded CAGR, future portfolio abstraction scope가 Gate D open question이었다.

### Work performed

- Operating Standard Gate D/E와 architecture/quant-integrity rule을 재확인했다.
- 기존 strategy-specific compatibility core 및 CSV adapter/test convention을
  확인했다.
- Fifth-target behavior를 KEEP SEMANTICS / REIMPLEMENT, REDESIGN, DROP, DEFER로
  분류했다.
- No KEEP WITH FIX decision을 명시했다.
- Gate E module/file boundary와 focused/full-regression acceptance contract를
  정의했다.
- Floating regression tolerance를 `pytest.approx(rel=0, abs=1e-8)`로
  사전 정의했다.
- Migration map, backtest assumptions, architecture, README, legacy inventory
  EN/KO pair를 Gate D complete 상태로 동기화했다.

### Result

KEEP SEMANTICS / REIMPLEMENT:

- initial KRW 50,000,000 / nominal 50:50 split;
- 2007-01-02 / 2007-01-03 compatibility initialization;
- quant-driven exact-date FX alignment, no interpolation/forward-fill;
- first available quant row of a new calendar month rebalance semantics;
- archived TotalAsset-driven quant sleeve rescaling + source integer truncation;
- FX initial buy and buy/sell rebalance formulas;
- integer USD holding, residual KRW, current-close FX marking;
- Python binary64 `float`, `int`, `math.ceil` operation ordering;
- negative residual KRW in named compatibility path;
- source `15.76` CAGR as explicit legacy reporting.

KEEP SEMANTICS / REUSE SHARED:

- final running-peak MDD via `running_peak_mdd`, conditional on exact full
  regression of frozen `-6.35%`.

REDESIGN:

- machine-specific path / raw pandas notebook loading / CP949 handling → narrow
  normalized UTF-8 adapters;
- `str(date)[4:-2]` / MonthList / sum==13 month detection → parsed date
  year-month transition preserving the same 189 events.

DROP:

- dead `TDC`;
- per-row/month-transition print and notebook presentation side effects;
- transient implementation-only bookkeeping not needed by structured result.

DEFER:

- corrected/non-negative FX accounting;
- canonical calendar-span CAGR for this portfolio;
- generic portfolio/rebalancing/execution/FX-accounting/monetary-precision engine;
- any reinterpretation beyond frozen 50:50 source semantics.

### Gate E boundary

Planned production modules:

- `src/stockexercise/usd_quant_50_50.py`
- `src/stockexercise/usd_quant_50_50_csv.py`

Planned tests:

- focused core tests;
- separate FX/quant CSV adapter tests;
- full 3,897-row regression against frozen expected states.

Acceptance requires:

- all 3,897 dates/events reproduced;
- 123 USD-buy + 66 USD-sell rebalances;
- 2,188 negative residual-KRW rows;
- frozen final state;
- running peak and MDD `-6.35%`;
- legacy CAGR within tight relative tolerance;
- exact comparison for event/integer fields;
- floating state `pytest.approx(rel=0, abs=1e-8)`;
- full existing repository regression suite and Ruff green.

### Decisions

- Explicit legacy-compatibility slice chosen; suspicious behavior is isolated,
  not generalized.
- Negative residual KRW is not classified as verified defect because intended
  corrected semantics are not established.
- No KEEP WITH FIX classification.
- No generic portfolio/rebalancing abstraction.
- Corrected accounting and canonical reporting require separate evidence and
  baseline if pursued later.

### Validation

- Gate D is a classification/design stage; no production code or fixture bytes
  changed.
- Decision record was checked against frozen Gate C row/event/final-state
  evidence.
- Proposed shared MDD reuse was checked against existing shared metric semantics.
- EN/KO canonical pairs were updated consistently.
- Gate D close 후 data-flow/validation의 stale Gate-C-next wording을 재검토하여 Gate E active 상태로 정리했다.
- No new pytest/Ruff execution was required for documentation-only Gate D.
  Latest previously executed quality gate remains `37 passed in 0.43s`,
  Ruff `All checks passed!`.

### Documentation impact

Updated:

- `README.md`
- `README.ko.md`
- `docs/architecture.md`
- `docs/architecture.ko.md`
- `docs/backtest-assumptions.md`
- `docs/backtest-assumptions.ko.md`
- `docs/migration/migration-map.md`
- `docs/migration/migration-map.ko.md`
- `docs/migration/legacy-inventory.md`
- `docs/migration/legacy-inventory.ko.md`
- `docs/worklog/renewal-worklog.ko.md`

### Compatibility

- Gate C fixture unchanged.
- Legacy repository unchanged.
- No production financial behavior changed.
- Gate D defines the compatibility contract for future Gate E implementation.
- Intentional corrected behavior remains out of scope.

### Risks / unknowns

- Floating tolerance must be confirmed rather than relaxed if a Gate E regression
  exposes divergence.
- Corrected accounting semantics remain undefined.
- Historical pandas version remains unknown but is not required by the normalized
  fixture contract.
- Generic portfolio abstraction remains unsupported by evidence.

### Next action

Gate E에서 narrow `usd_quant_50_50` compatibility core와 CSV adapters를 구현하고
focused/full-regression tests를 추가한 뒤 complete pytest suite와 Ruff를 실행한다.

### References

- Baseline: `tests/fixtures/usd_quant_50_50/`
- Migration decision: `docs/migration/migration-map.*`
- Assumptions: `docs/backtest-assumptions.*`, section 18
- Architecture: `docs/architecture.*`
- Legacy revision: `7574aea6b09207b9704261338c3da10071d9cc95`


## WL-20260920-31 — USD quant Gate E implementation

**Time:** 2026-09-20 20:45 KST  
**Status:** implemented  
**Gate:** Gate E — Small implementation slice  

### Objective

Gate D에서 승인한 narrow `usd_quant_50_50` compatibility boundary를 production
module, normalized CSV adapter, focused test, full 3,897-row regression test로
구현하고 가능한 범위에서 validation을 수행한다.

### Starting point

- Gates B/C/D 완료.
- Gate C fixture에 4,117 FX rows, 3,897 quant rows, 3,897 expected states가
  고정되어 있었다.
- Gate D에서 financial compatibility semantics, date-aware month redesign,
  negative residual KRW 보존, legacy CAGR, MDD reuse 조건, regression tolerance를
  승인했다.
- Production implementation은 아직 없었다.

### Scope inspected

- existing strategy-specific cores/adapters/tests;
- `src/stockexercise/metrics.py`;
- `pyproject.toml`;
- `tests/fixtures/usd_quant_50_50/*`;
- Gate D architecture/migration/assumption records;
- repository tree at base commit `f0a3c5bc014bb3ec20bc2a90b4b6f8102119ab03`.

### Work performed

Implemented:

- `src/stockexercise/usd_quant_50_50.py`
  - typed FX/quant rows;
  - compatibility config;
  - structured row/result state;
  - input/order/date/numeric validation;
  - quant-driven exact-date FX alignment;
  - parsed calendar month transition;
  - source-compatible initial FX buy and monthly buy/sell formulas;
  - binary64 residual KRW and negative residual compatibility;
  - source integer truncation / `ceil`;
  - explicit `legacy_cagr`;
  - shared `running_peak_mdd` final metric.
- `src/stockexercise/usd_quant_50_50_csv.py`
  - UTF-8 normalized FX loader;
  - UTF-8 normalized quant-equity loader;
  - required-column and date-order validation.
- `tests/test_usd_quant_50_50.py`
  - frozen initialization;
  - buy/sell month-transition branches;
  - December→January date-aware transition;
  - missing FX rejection;
  - invalid initialization config;
  - negative residual compatibility;
  - non-finite quant value rejection.
- `tests/test_usd_quant_50_50_csv.py`
  - normalized loader checks;
  - required-column rejection;
  - duplicate-date rejection.
- `tests/test_usd_quant_50_50_regression.py`
  - full 3,897-row frozen-state comparison;
  - event counts / rebalance count / negative residual count;
  - final state / running peak / MDD / legacy CAGR.

Implementation was committed atomically as:
`a6f87549d47f94ca2186a27c08c20b8a95e33848`
(`feat: implement USD quant compatibility slice`).

### Result

VERIFIED:

- committed production/test file blob SHAs exactly match the locally validated
  content;
- no Gate C fixture bytes changed;
- no legacy repository content changed;
- no generic portfolio/rebalancing/accounting engine added;
- structure/I/O changes remain within the Gate D-approved intentional difference.

### Validation

Executed locally in the available sandbox:

```text
PYTHONPATH=/mnt/data/stockexercise_gate_e/src python -m pytest -q \
  /mnt/data/stockexercise_gate_e/tests/test_usd_quant_50_50.py \
  /mnt/data/stockexercise_gate_e/tests/test_usd_quant_50_50_csv.py

12 passed in 0.04s
```

Also executed:

- `py_compile` on new production modules and regression test: PASS;
- line-length scan against Ruff limit 100: PASS;
- independent replay of committed normalized Gate C inputs using date-aware
  month transitions: 3,897/3,897 expected state mismatch 0;
- event/rebalance/negative-residual/final-state/MDD summary all matched frozen
  Gate C evidence.

Complete repository pytest/Ruff:

```text
NOT RUN
```

Reason:

- complete private repository checkout is not mounted in the execution sandbox;
- Ruff is not installed;
- network is blocked;
- attempted `python -m pip install ruff -q` failed due to package-index
  name-resolution/network failure.

Therefore Gate E is **implemented**, but Gate F is **not validated**.

### Documentation impact

Updated canonical records:

- `README.md`
- `README.ko.md`
- `docs/architecture.md`
- `docs/architecture.ko.md`
- `docs/data-flow.md`
- `docs/data-flow.ko.md`
- `docs/validation.md`
- `docs/validation.ko.md`
- `docs/migration/migration-map.md`
- `docs/migration/migration-map.ko.md`
- `docs/migration/legacy-inventory.md`
- `docs/migration/legacy-inventory.ko.md`
- `docs/worklog/renewal-worklog.ko.md`

### Compatibility

Preserved:

- frozen initial state and first FX purchase;
- quant-driven alignment;
- first-quant-row month transition;
- all source buy/sell formulas;
- integer USD holdings;
- binary64 residual KRW including negative values;
- source truncation/order;
- hard-coded-period legacy CAGR;
- frozen running-peak MDD semantics.

Intentional structural differences:

- parsed `date` month detection instead of string slicing/MonthList;
- normalized UTF-8 adapters instead of pandas/raw-path loading;
- dead `TDC` omitted;
- notebook print/presentation side effects omitted;
- explicit validation added.

### Risks / unknowns

- Complete repository integration remains unverified until full pytest runs.
- Ruff remains unverified in this environment.
- Corrected FX cash accounting and canonical CAGR remain deferred.
- No tolerance change is authorized without localized evidence.

### Next action

Complete current-main checkout에서:

```text
python -m pytest -q
python -m ruff check .
```

를 실행한다. 두 command가 모두 통과하면 exact output을 canonical validation과
work log에 기록하고 Gate F를 종료한다.

### References

- Code: `src/stockexercise/usd_quant_50_50.py`,
  `src/stockexercise/usd_quant_50_50_csv.py`
- Tests: `tests/test_usd_quant_50_50*.py`
- Fixture: `tests/fixtures/usd_quant_50_50/`
- Docs: `docs/validation.*` section 20, `docs/migration/migration-map.*`
- Git base: `f0a3c5bc014bb3ec20bc2a90b4b6f8102119ab03`
- Git implementation: `a6f87549d47f94ca2186a27c08c20b8a95e33848`


## WL-20260920-32 — USD quant Gate F/G validation and handoff closure

**Time:** 2026-09-20 20:51 KST  
**Status:** validated  
**Gate:** Gate F — Validation and regression / Gate G — Documentation and handoff  

### Objective

Gate E implementation이 complete current-main repository 환경에서 기존 regression과
함께 통과하는지 확인하고, exact validation output을 canonical records에 반영하여
다섯 번째 migration slice를 Gate G까지 종료한다.

### Starting point

- Gate E implementation commit `a6f87549d47f94ca2186a27c08c20b8a95e33848`가
  `main`에 존재했다.
- Sandbox focused tests는 `12 passed in 0.04s`, independent 3,897-row replay는
  mismatch 0이었다.
- Complete repository pytest/Ruff는 sandbox 환경 제약으로 pending이었다.

### User-local validation evidence

사용자가 complete current-main checkout에서 제공한 exact output:

```text
..................................................                                                               [100%]
50 passed in 1.07s
All checks passed!
```

### Result

- VERIFIED: complete pytest suite PASS.
- VERIFIED: total tests = 50.
- VERIFIED: Ruff PASS.
- VERIFIED: fifth-slice full 3,897-row regression is part of the passing suite.
- VERIFIED: no tolerance relaxation was required.
- VERIFIED: no Gate C fixture or production financial semantics changed.
- VERIFIED: Gate F complete.
- VERIFIED: Gate G documentation/handoff complete.
- VERIFIED: five migration slices are now complete through Gate G.

### Documentation impact

Updated:

- `README.md`
- `README.ko.md`
- `docs/architecture.md`
- `docs/architecture.ko.md`
- `docs/data-flow.md`
- `docs/data-flow.ko.md`
- `docs/validation.md`
- `docs/validation.ko.md`
- `docs/migration/migration-map.md`
- `docs/migration/migration-map.ko.md`
- `docs/migration/legacy-inventory.md`
- `docs/migration/legacy-inventory.ko.md`
- `docs/worklog/renewal-worklog.ko.md`

### Compatibility

No compatibility change.

The validated fifth slice continues to preserve:

- frozen source-derived 3,897-row state path;
- integer USD / binary64 residual KRW;
- negative residual KRW compatibility behavior;
- source `int`/`ceil` ordering;
- explicit legacy `15.76` CAGR;
- running-peak MDD `-6.35%`.

Deferred items remain deferred:

- corrected/non-negative FX accounting;
- canonical calendar CAGR;
- generic portfolio/rebalancing/accounting abstraction.

### Next action

현재 active migration target을 비우고, Gate A inventory에서 다음 target을
선정한 뒤 새 Gate B as-is trace를 시작한다.

### References

- Implementation: `a6f87549d47f94ca2186a27c08c20b8a95e33848`
- Validation: user local `50 passed in 1.07s`, Ruff `All checks passed!`
- Fixtures: `tests/fixtures/usd_quant_50_50/`
- Validation docs: `docs/validation.*`, section 21


## WL-20260920-33 — Sixth migration target selection

**Time:** 2026-09-20 20:59 KST  
**Status:** in progress  
**Gate:** Gate B — As-is behavior and data flow  

### Objective

다섯 번째 slice 완료 후 남은 legacy 후보를 재현성, 금융적 중요도, baseline
가능성, architecture evidence value 기준으로 비교하여 여섯 번째 migration
target을 선정한다.

### Candidates reviewed

- domestic-stock scraping/fundamental pipeline:
  `DownloadingKOSPIList.py`, `Values.py`, `stock program_ver_naver*`;
- portfolio research:
  `실험용/변동성돌파/포트폴리오 이론.ipynb`;
- crypto/TradingView artifacts:
  Pine Script, strategy notes, archived TradingView CSV/cell files;
- remaining ETF volatility-breakout path:
  `실험용/변동성돌파/변동성 돌파.ipynb` cell 1 plus ETF input/output workbooks.

### Selection

Selected:

```text
실험용/변동성돌파/변동성 돌파.ipynb
code cell 1
representative case: KODEX 반도체 ETF
full-period
k = 0.2
```

Stable candidate evidence:

- notebook blob: `d900c1016b9b62ab6590aacf6b336b20d77db36c`;
- input blob: `2ecd0b60ab282bf0f26f03d39154af32a516ec3d`;
- output blob: `e05d0fe7c39ba17cd1e27dcc176ac51db3d9b9e7`.

### Rationale

- archived deterministic market input exists;
- archived candidate full-period output exists;
- existing BTC volatility-breakout migration gives a comparison point;
- ETF path adds materially different execution semantics:
  - KRX price-step logic;
  - target rounding;
  - whole-share sizing;
  - ETF-specific fee;
  - open-based liquidation;
- therefore this target provides stronger architecture evidence than simply
  migrating another unrelated notebook and is much more reproducible than live
  Selenium/web-scraping workflows.

### Non-selection observations

- domestic-stock scraping/fundamental workflows are important but strongly depend
  on historical external website/browser state and local-only archives;
- portfolio-theory notebook is architecturally interesting but selected cells
  include random sampling and interactive file inputs, so a deterministic
  baseline requires more preparatory work;
- crypto/TradingView artifacts contain useful strategy/output evidence but their
  exact execution-source relationship is less immediately clear than the ETF
  input/output pair.

### Compatibility

No compatibility decision made.
No baseline captured.
No implementation authorized by selection alone.

### Next action

Gate B에서 selected ETF path의 exact input/output contract와 execution/accounting
state transition을 end-to-end로 trace한다.

### References

- `docs/migration/migration-map.*`, section 15
- `docs/migration/legacy-inventory.*`
- `docs/data-flow.*`
- legacy revision `7574aea6b09207b9704261338c3da10071d9cc95`


## WL-20260920-34 — Correction to WL-20260920-33 and ETF Gate B completion

**Time:** 2026-09-20 21:22 KST  
**Status:** validated  
**Gate:** Gate B — As-is behavior and data flow  

### Objective

WL-20260920-33의 initial cell-1 selection을 executable evidence에 맞게 수정하고,
KODEX 반도체 ETF full-period `k=0.2` path를 end-to-end replay하여 Gate B를
완료한다.

### Correction

VERIFIED:

- WL-20260920-33에서 cell 1을 selected target으로 기록했으나 추가 inspection
  결과 exact archived output의 executable source는 **cell 2 ("test ver")**임이
  확인되었다.
- Cell 1은 stored `KeyboardInterrupt` execution을 가진다.
- Cell 2의 ETF-mode semantics는 archived full-period output을 4,181/4,181
  Asset row mismatch 0으로 재현한다.

Historical WL-20260920-33 entry는 correction provenance를 위해 그대로 유지한다.

### Scope inspected

- legacy notebook cell 1 / cell 2 source and stored outputs;
- exact KODEX 반도체 input workbook;
- exact full-period `k=0.2` output workbook;
- input schema/order/missingness/zero-value characteristics;
- entry target/tick rounding, sizing, liquidation, fee, equity, MDD, CAGR,
  persistence behavior.

### Result

- Input/output rows: 4,181 / 4,181.
- Date range exact match: 2006-06-27~2023-05-25.
- Asset row mismatch: 0.
- Entry count: 2,559.
- Held-position next-row exit: 2,558.
- Same-row exit/re-entry: 1,579.
- Held-position open==high penalty exit: 493.
- Final position: 61,095 shares.
- Final cash: 25,599 KRW.
- Final Asset: 1,808,437,599 KRW.
- CAGR: 0.6907810985258158.
- MDD: -19.53%.

### Decisions

None.

Gate B characterization only. No KEEP/REDESIGN/DROP or abstraction decision has
been made.

### Validation

- Parsed exact archived XLSX blobs directly.
- Checked full input integrity.
- Replayed literal cell-2 ETF semantics across all 4,181 rows.
- Compared every replayed Asset against archived output: mismatch 0.
- Confirmed stored output scalar CAGR/MDD equal replayed values.

### Documentation impact

Updated:

- `README.md` / `README.ko.md`;
- `docs/data-flow.md` / `.ko.md`;
- `docs/backtest-assumptions.md` / `.ko.md`;
- `docs/migration/migration-map.md` / `.ko.md`;
- `docs/migration/legacy-inventory.md` / `.ko.md`;
- `docs/worklog/renewal-worklog.ko.md`.

### Compatibility

No renewal compatibility claim yet.

### Risks / unknowns

- Row-state baseline schema must be frozen in Gate C.
- Reuse vs separate ETF volatility-breakout core remains a Gate D question.

### Next action

Gate C normalized input + full row-state baseline capture.

### References

- Legacy notebook blob: `d900c1016b9b62ab6590aacf6b336b20d77db36c`
- Input blob: `2ecd0b60ab282bf0f26f03d39154af32a516ec3d`
- Output blob: `e05d0fe7c39ba17cd1e27dcc176ac51db3d9b9e7`
- Follow-up/correction to: WL-20260920-33


## WL-20260920-35 — ETF volatility breakout Gate C baseline capture

**Time:** 2026-09-20 22:11 KST  
**Status:** validated  
**Gate:** Gate C — Baseline capture  

### Objective

KODEX 반도체 ETF full-period `k=0.2` cell-2 path의 deterministic normalized
input과 full row-level state를 renewal repository에 고정하고, stable
checksum/provenance와 post-commit verification을 남긴다.

### Starting point

- Gate B 완료.
- Exact source input/output workbook 관계는 4,181/4,181 Asset mismatch 0으로
  검증되어 있었다.
- Renewal repository에는 아직 ETF-specific Gate C fixture가 없었다.

### Work performed

Created:

```text
tests/fixtures/etf_volatility_breakout/input.csv
tests/fixtures/etf_volatility_breakout/expected_states.csv
tests/fixtures/etf_volatility_breakout/metadata.json
```

`input.csv`:

- exact source workbook에서 consumed Date/Open/High/Low/Close만 normalized;
- 4,181 rows;
- source Volume은 unused이므로 제외.

`expected_states.csv`:

- Date;
- Event;
- Goal;
- EntryPriceBasis;
- ExitPriceBasis;
- TradeQty;
- Cash;
- Holdings;
- Asset;
- RunningPeak;
- WorstMDDPercent.

`metadata.json`:

- legacy revision/notebook/cell;
- source input/output Git blob identity;
- fixture blob/SHA-256;
- config;
- numerical semantics;
- event counts;
- final state;
- baseline claim boundary.

### Stable fixture identity

```text
input.csv
blob    d4a6a56c19a94a22a38f7832feccb3b0c3864ef2
sha256  414f70752fa8e3d52ff440998ee12ccb0f61c7552961cfdd92fcdcbdf92da16c

expected_states.csv
blob    9fd5d36b56eb4771174a990077bd5e8149bb44f6
sha256  1d6e500c7e792fafe5c44c8d7e9ef2cbd776cd00daaeb915caf7abf88ccef664
```

### Result

Frozen event counts:

```text
INIT           2
HOLD_CASH    641
ENTRY        980
EXIT_ONLY    979
EXIT_REENTRY 1579
```

Additional totals:

- entries 2,559;
- actual held-position exits 2,558;
- same-row exit/re-entry 1,579;
- open==high penalty exits 493.

Frozen final state:

```text
cash          25,599 KRW
holdings      61,095 shares
Asset         1,808,437,599 KRW
running peak  1,808,437,599 KRW
MDD           -19.53%
CAGR          0.6907810985258158
```

### Validation

After committing all fixture files, current `main` was reread.

VERIFIED:

- input SHA-256 equals metadata;
- expected-state SHA-256 equals metadata;
- both fixture row counts equal 4,181;
- event counts equal metadata;
- final date/cash/holdings/Asset/running peak/MDD equal metadata;
- historical archived Asset relation remains mismatch 0.

No renewal strategy implementation changed in Gate C, so repository pytest/Ruff
was not rerun solely for fixture/document capture. Latest completed implementation
quality gate remains `50 passed in 1.07s`, Ruff `All checks passed!`.

### Documentation impact

Updated:

- `README.md` / `README.ko.md`;
- `docs/data-flow.md` / `.ko.md`;
- `docs/validation.md` / `.ko.md`;
- `docs/migration/migration-map.md` / `.ko.md`;
- `docs/migration/legacy-inventory.md` / `.ko.md`;
- `docs/worklog/renewal-worklog.ko.md`.

### Compatibility

No renewal implementation compatibility decision made.
Gate C freezes evidence only.

### Risks / unknowns

- Historical Python/package versions remain unknown.
- ETF open==high penalty semantics have not been classified as intended or defect.
- Shared-vs-separate volatility-breakout implementation boundary remains Gate D work.

### Next action

Gate D component-by-component migration classification and Gate E acceptance
contract definition.

### References

- Fixtures: `tests/fixtures/etf_volatility_breakout/`
- Validation: `docs/validation.*`, section 22
- Data flow: `docs/data-flow.*`, section 22
- Legacy revision: `7574aea6b09207b9704261338c3da10071d9cc95`


## WL-20260920-36 — ETF volatility breakout Gate D migration classification

**Time:** 2026-09-20 22:28 KST  
**Status:** validated  
**Gate:** Gate D — Migration decision  

### Objective

Gate C frozen evidence를 기준으로 ETF volatility-breakout의 financially
meaningful semantics를 component별로 분류하고, BTC compatibility core와의
공유 범위를 제한하면서 가장 작은 Gate E implementation/acceptance boundary를
확정한다.

### Starting point

- Gate B/C 완료.
- `tests/fixtures/etf_volatility_breakout/`에 exact 4,181-row state baseline 고정.
- Existing BTC volatility-breakout core와 shared metrics가 이미 존재.
- ETF-specific price grid, whole-share sizing, mixed precision, liquidation
  penalty, zero-open guard의 migration classification이 pending이었다.

### Work performed

- Existing BTC `volatility_breakout` core/CSV/tests를 검토했다.
- Shared `metrics.py` semantics와 ETF Gate C baseline을 대조했다.
- ETF source behavior를 KEEP SEMANTICS / REDESIGN / DROP / DEFER로 분류했다.
- Gate E file boundary와 focused/full-regression acceptance contract를 정의했다.
- Architecture, migration map, approved assumptions, README/data-flow/inventory
  EN/KO pair를 Gate D 상태로 갱신했다.

### Result

KEEP SEMANTICS / REIMPLEMENT:

- initial cash / fee / sell tax;
- two-row warm-up;
- previous-row range and k target;
- 5-KRW target grid;
- +3-tick entry basis;
- strict trigger and zero-open guards;
- whole-share sizing;
- mixed Decimal/float/int operation ordering;
- next-open liquidation;
- same-row exit/re-entry;
- open==high two-tick penalty for compatibility;
- current-close mark;
- final open position.

KEEP SEMANTICS / REUSE SHARED:

- `calendar_cagr`;
- `running_peak_mdd`.

REDESIGN / DROP:

- machine-specific path, pandas/Excel notebook I/O, prompt execution;
- plotting/persistence side effects from core;
- unused Volume/unnamed index;
- per-row broadcast CAGR/MDD output columns.

DEFER:

- corrected open==high liquidation model;
- generic OHLC runtime model;
- generic volatility-breakout signal framework;
- generic benchmark engine;
- generic execution/accounting engine;
- reuse of the BTC execution/accounting state machine.

### Architecture decision

Separate named ETF compatibility core:

```text
src/stockexercise/etf_volatility_breakout.py
src/stockexercise/etf_volatility_breakout_csv.py
```

Only shared metrics are reused.

Rationale:

- BTC fractional quantity stepping vs ETF whole shares;
- different price ladder/grid;
- different fee/precision path;
- ETF-only open==high liquidation penalty;
- source zero-open guards incompatible with the current BTC positive-price
  runtime contract.

A trivial shared raw breakout formula is not extracted because it would add
indirection without establishing an independent shared responsibility.

### Gate E acceptance

- exact 4,181 row-state comparison;
- row fields exact, no tolerance weakening;
- entries 2,559;
- held-position exits 2,558;
- same-row exit/re-entry 1,579;
- open==high penalty exits 493;
- final cash 25,599;
- final holdings 61,095;
- final Asset 1,808,437,599;
- MDD -19.53%;
- CAGR tight floating comparison;
- archived historical Asset 4,181/4,181 match;
- complete repository pytest + Ruff.

### Validation

Gate D is classification/design only.

- No production code changed.
- No Gate C fixture bytes changed.
- Decisions were checked against the frozen 4,181-row state baseline and current
  BTC/core/shared-metric implementation.
- No new pytest/Ruff run was required for documentation-only Gate D.
- Latest complete quality gate remains `50 passed in 1.07s`, Ruff
  `All checks passed!`.

### Documentation impact

Updated:

- `README.md` / `README.ko.md`;
- `docs/architecture.md` / `.ko.md`;
- `docs/backtest-assumptions.md` / `.ko.md`;
- `docs/migration/migration-map.md` / `.ko.md`;
- `docs/data-flow.md` / `.ko.md`;
- `docs/migration/legacy-inventory.md` / `.ko.md`;
- `docs/worklog/renewal-worklog.ko.md`.

### Compatibility

No financial behavior changed.
Gate D defines the future compatibility implementation contract.

### Risks / unknowns

- Mixed Decimal/float ordering must be tested exactly in Gate E.
- Zero-open source guards require focused synthetic coverage because the frozen
  representative fixture has no zero OHLC values.
- Corrected open==high execution semantics remain undefined.

### Next action

Implement the separate ETF compatibility core and full regression in Gate E.

### References

- Fixtures: `tests/fixtures/etf_volatility_breakout/`
- Migration decision: `docs/migration/migration-map.*`
- Assumptions: `docs/backtest-assumptions.*`, section 20
- Architecture: `docs/architecture.*`


## WL-20260920-37 — ETF volatility breakout Gate E implementation

**Time:** 2026-09-20 22:43 KST  
**Status:** implemented  
**Gate:** Gate E — Small implementation slice  

### Objective

Gate D에서 승인한 별도 ETF compatibility boundary를 production core, normalized
CSV adapter, focused test, full 4,181-row regression test로 구현한다.

### Starting point

- Gate B/C/D 완료.
- `tests/fixtures/etf_volatility_breakout/`에 exact 4,181-row input/state baseline
  고정.
- Gate D에서 shared reuse는 `calendar_cagr` / `running_peak_mdd`로 제한.
- ETF production core는 아직 없었다.

### Work performed

Implemented:

- `src/stockexercise/etf_volatility_breakout.py`
  - ETF-specific bar/config/row/result model;
  - 5-KRW legacy ETF grid;
  - previous-row range + strict breakout trigger;
  - +3-tick entry basis;
  - Decimal-based entry fee/sizing and whole-share position;
  - source float liquidation fee path;
  - next-open liquidation;
  - same-row exit/re-entry;
  - open==high two-tick penalty;
  - zero-open guard;
  - final open-position mark;
  - shared CAGR/MDD;
  - buy-and-hold CAGR summary.
- `src/stockexercise/etf_volatility_breakout_csv.py`
  - normalized CSV adapter;
  - required-column/date parsing;
  - duplicate/non-monotonic date rejection;
  - zero Open support.
- `tests/test_etf_volatility_breakout.py`
  - price-grid boundary;
  - frozen first entry;
  - non-zero fee-adjusted Decimal behavior;
  - strict trigger equality;
  - whole-share sizing;
  - exit/re-entry;
  - open==high penalty;
  - zero-open position preservation;
  - final open position;
  - invalid config/date/value validation.
- `tests/test_etf_volatility_breakout_csv.py`
  - load/zero-open;
  - missing column;
  - non-integer OHLC;
  - duplicate/non-monotonic date.
- `tests/test_etf_volatility_breakout_regression.py`
  - exact 4,181-row state comparison;
  - event/penalty counts;
  - final cash/holdings/Asset/peak/MDD;
  - legacy CAGR and buy-and-hold CAGR.

Implementation commit:

```text
1ee6e1e39dd8abfdc23372556f7bdab8b47482cc
feat: implement ETF volatility breakout compatibility
```

### Result

VERIFIED:

- implementation/test files committed to `main`;
- all five committed Git blob SHAs match local validated source;
- Gate C fixture bytes unchanged;
- no generic execution/accounting abstraction introduced.

### Validation

Executed in available sandbox:

```text
PYTHONPATH=/mnt/data/etf_gate_e/src python -m pytest -q \
  /mnt/data/etf_gate_e/tests/test_etf_volatility_breakout.py \
  /mnt/data/etf_gate_e/tests/test_etf_volatility_breakout_csv.py

10 passed in 0.10s
```

Also:

- `py_compile` on production modules and full regression test: PASS;
- new-file line-length scan (>100): 0;
- committed Git blob identity check: PASS.

Complete repository pytest/Ruff:

```text
NOT RUN
```

Reason:

- complete private repository checkout is not mounted in the sandbox;
- Ruff is not installed.

Therefore Gate E is **implemented**, but Gate F is **not validated**.

### Documentation impact

Updated canonical records:

- `README.md` / `README.ko.md`;
- `docs/architecture.md` / `.ko.md`;
- `docs/data-flow.md` / `.ko.md`;
- `docs/validation.md` / `.ko.md`;
- `docs/migration/migration-map.md` / `.ko.md`;
- `docs/migration/legacy-inventory.md` / `.ko.md`;
- `docs/worklog/renewal-worklog.ko.md`.

### Compatibility

Preserved the Gate-D-approved financial contract. No corrected execution model
was substituted.

### Risks / unknowns

- Complete repository integration remains unverified until full pytest runs.
- Ruff remains unverified in this environment.
- Corrected open==high liquidation semantics remain deferred.

### Next action

Complete current-main checkout에서:

```text
python -m pytest -q
python -m ruff check .
```

를 실행한다.

### References

- Implementation: `1ee6e1e39dd8abfdc23372556f7bdab8b47482cc`
- Fixture: `tests/fixtures/etf_volatility_breakout/`
- Validation: `docs/validation.*`, section 23
- Migration decision: `docs/migration/migration-map.*`


## WL-20260920-38 — ETF Gate F/G validation and handoff closure

**Time:** 2026-09-20 22:50 KST  
**Status:** validated  
**Gate:** Gate F — Validation and regression / Gate G — Documentation and handoff  

### Objective

Gate E implementation을 complete current-main repository에서 전체 regression과
함께 검증하고, exact validation output을 canonical records에 반영하여 여섯
번째 migration slice를 Gate G까지 종료한다.

### User-local validation evidence

```text
.............................................................                                                    [100%]
61 passed in 1.07s
All checks passed!
```

### Result

- VERIFIED: complete pytest suite PASS.
- VERIFIED: total tests = 61.
- VERIFIED: Ruff PASS.
- VERIFIED: committed 4,181-row ETF full regression is included.
- VERIFIED: no tolerance weakening.
- VERIFIED: no Gate C fixture modification.
- VERIFIED: no production financial-semantic change required for validation.
- VERIFIED: Gate F complete.
- VERIFIED: Gate G documentation/handoff complete.
- VERIFIED: six migration slices are now complete through Gate G.

### Compatibility

No compatibility change.

The validated sixth slice continues to preserve:

- ETF 5-KRW target grid;
- +3-tick entry basis;
- whole-share sizing;
- mixed Decimal/float/int operation order;
- next-open liquidation;
- same-row re-entry;
- `open == high` two-tick penalty;
- final open-position mark.

Deferred:

- corrected `open == high` execution;
- generic OHLC/signal/execution/accounting abstraction.

### Next action

Active migration target을 비우고 Gate A inventory에서 다음 representative
target을 선정한 뒤 새 Gate B trace를 시작한다.

### References

- Implementation: `1ee6e1e39dd8abfdc23372556f7bdab8b47482cc`
- Validation: `61 passed in 1.07s`, Ruff `All checks passed!`
- Fixtures: `tests/fixtures/etf_volatility_breakout/`
- Validation docs: `docs/validation.*`, section 24

## WL-20260921-01 — TradingView strategy-4 Gate B/C baseline capture

**Time:** 2026-09-21 09:36 KST  
**Status:** validated  
**Gate:** Gate C — Baseline capture  

### Objective

일곱 번째 migration target의 Gate B evidence boundary를 확정하고, 재현 가능한
Gate C fixture와 provenance/validation record를 renewal repository에 고정한다.

### Starting point

- 여섯 번째 ETF slice는 Gate G까지 완료된 상태였다.
- 다음 target 후보로 crypto/TradingView family가 선정되었으나 .cell semantics,
  CSV 관계, reproducible baseline suitability는 미검증 상태였다.
- Renewal main 기준점은 32581cd14fe5694bce9bb8e13cead84162e70c98이었다.

### Scope inspected

- legacy revision 7574aea6b09207b9704261338c3da10071d9cc95;
- 코인전략/트레이딩뷰 모의투자전략 4_170101-.cell;
- matching CSV export;
- OLE/BIFF workbook stream, Shared String Table, worksheet record/formula structure;
- all 2,342 workbook/CSV date rows;
- 2,237 active account-state/analytics rows;
- current renewal canonical documentation and fixture conventions.

### Work performed

- VERIFIED: workbook header를 복원하여 날짜 / 포지션 / cash / BTC / 1BTC / asset / CAGR / max / min / MDD(%) schema를 확인했다.
- VERIFIED: A-E는 stored state이고 F-J는 downstream analytics이며, selected artifact가 upstream signal generator가 아님을 확정했다.
- VERIFIED: workbook/CSV를 전체 2,342 date row에서 대조했다.
- VERIFIED: CSV의 깨진 action token 氛 / 没魂을 workbook SST의 롱 / 청산과 연결하고 fixture에서는 LONG / CLOSE로 normalize했다.
- VERIFIED: 2,237 active row를 state input + expected analytics fixture로 freeze했다.
- VERIFIED: trailing date-only 105 row는 metadata로 보존했다.
- VERIFIED: formula replay와 legacy reporting CAGR boundary를 기록했다.
- Canonical EN/KO documentation을 Gate B/C 상태로 동기화했다.

### Result

Created:

tests/fixtures/tradingview_strategy4_accounting_analytics/
  state_input.csv
  expected_analytics.csv
  metadata.json

Fixture identity:

state_input.csv
blob    c94011ea09aeea1b3c969d69f1ce3c697a43d333
sha256  a8ff17bda77a0a404c0095762c2be8cd7e27ecc3021d216ae2144b7e40001bd6

expected_analytics.csv
blob    1fb7f914164d8e6b30834881a960db854b50a73c
sha256  ba589e950a4eb316c2ea9a6f57a11a2386403048fb0ea8f8ffb4c2071742236c

metadata.json
blob    2f4af6e794ed79524c84946dfff9869d81a8ca4b

Frozen event counts:

LONG    172
CLOSE   171
NONE  1,894

Final active state:

2023-02-15
Cash              294.90
BTC               1.60
BTCPrice          24,330.81
Asset             39,224.196
RunningPeak       48,501.04
DrawdownPercent   -19.127103254
RunningMDDPercent -39.312488969

### Decisions

None.

Gate C freezes evidence only. No KEEP/FIX/REDESIGN/DROP classification or renewal compatibility claim was made.

### Validation

VERIFIED:

- workbook/CSV date mismatch across 2,342 rows: 0;
- action-location mismatch: 0;
- material numeric C-J mismatch: 0;
- Asset max replay residual: 7.28e-12;
- RunningPeak max replay residual: 0;
- DrawdownPercent max replay residual: 4.98e-10;
- RunningMDDPercent max replay residual: 4.72e-10;
- fixture row counts: 2,237 / 2,237;
- fixture source blobs and SHA-256 values recorded.

Legacy CAGR: (F2236/F2)^(1/6.01)-1 = 0.8417149507
is preserved as reporting evidence only because it references 2023-02-13 rather than the final active row and hard-codes the period.

### Documentation impact

Updated and synchronized:

- README.md / README.ko.md;
- docs/data-flow.md / .ko.md;
- docs/validation.md / .ko.md;
- docs/backtest-assumptions.md / .ko.md;
- docs/migration/migration-map.md / .ko.md;
- docs/migration/legacy-inventory.md / .ko.md;
- docs/worklog/renewal-worklog.ko.md.

### Compatibility

No renewal compatibility claim yet.

Baseline scope is intentionally limited to precomputed account state plus downstream analytics. Upstream signal generation, exact execution-price sourcing, and exact sizing semantics remain unresolved.

### Risks / unknowns

- Exact upstream TradingView symbol/timeframe/provider contract is unknown.
- Exact signal logic is not established by the selected workbook.
- Most trade-state transitions suggest 0.05% fee and 0.05-BTC sizing, but exceptions prevent promoting that inference to a verified contract.
- Gate D must explicitly classify the stale/hard-coded CAGR reporting behavior.

### Next action

Gate D에서 Asset, running peak/drawdown/MDD, legacy CAGR reporting, account-state adapter boundary, unrecovered upstream semantics를 component별로 classification한다.

### References

- Code: no production code yet.
- Tests: tests/fixtures/tradingview_strategy4_accounting_analytics/
- Docs: docs/data-flow.*, docs/validation.*, docs/backtest-assumptions.*, docs/migration/migration-map.*, docs/migration/legacy-inventory.*
- Git: branch renewal/tradingview-strategy4-gate-c; base 32581cd14fe5694bce9bb8e13cead84162e70c98; legacy source revision 7574aea6b09207b9704261338c3da10071d9cc95.

## WL-20260921-02 — TradingView strategy-4 Gate D migration classification

**Time:** 2026-09-21 09:42 KST  
**Status:** validated  
**Gate:** Gate D — Migration decision  

### Objective

Gate C frozen baseline을 기준으로 일곱 번째 target의 accounting/analytics, reporting, input boundary, upstream unknown을 component별로 classification하고 Gate E acceptance contract를 implementation 전에 고정한다.

### Starting point

- Gate B/C 완료.
- 2,237-row state/analytics baseline과 source provenance가 frozen.
- Existing shared metrics는 calendar_cagr와 summary-only running_peak_mdd.
- Legacy CAGR는 stale endpoint 및 hard-coded period를 사용하는 것으로 확인됨.

### Scope inspected

- Gate C fixtures and metadata;
- src/stockexercise/metrics.py and tests/test_metrics.py;
- existing six-slice architecture and shared-metric evidence;
- docs/architecture.*, docs/migration/migration-map.*, docs/backtest-assumptions.*, docs/data-flow.*;
- Operating Standard Gate D/shared-abstraction rules.

### Work performed

- Asset calculation: KEEP SEMANTICS / REIMPLEMENT.
- Row-level running peak/drawdown/MDD: KEEP SEMANTICS / REIMPLEMENT.
- Legacy CAGR reporting: KEEP WITH FIX.
- Account-state input boundary: REDESIGN.
- Unrecovered upstream signal/execution logic: DEFER.
- Shared-abstraction review completed.
- Gate E file boundary, input contract, expected row formulas, corrected CAGR, and regression tolerances fixed before implementation.

### Result

Approved Gate E boundary:

normalized Date,Event,Cash,BTC,BTCPrice CSV
  -> strategy4 analytics adapter
  -> typed account-state sequence
  -> row Asset / RunningPeak / DrawdownPercent / RunningMDDPercent
  -> shared calendar_cagr summary

Corrected canonical CAGR:

0.8203877816202603

Legacy 0.8417149507 remains evidence only.

Regression contract:

- exactly 2,237 rows;
- dates exact;
- input state preserved;
- row analytics pytest.approx(rel=0, abs=1e-9);
- corrected CAGR abs=1e-12;
- no fixture/tolerance weakening authorized.

### Decisions

1. KEEP SEMANTICS / REIMPLEMENT — Asset.
2. KEEP SEMANTICS / REIMPLEMENT — row RunningPeak/Drawdown/MDD.
3. KEEP WITH FIX — stale legacy CAGR -> calendar_cagr(first/last active rows).
4. REDESIGN — legacy OLE/CSV encoding ingestion -> normalized narrow CSV adapter.
5. DEFER — upstream signal/execution/fee/sizing reconstruction.

Shared running_peak_mdd is not expanded because it returns a rounded final summary and the seventh target requires an unrounded row path. No generic analytics/account-state/execution framework is introduced.

### Validation

- Corrected CAGR independently recomputed from frozen first/last active state: 0.8203877816202603.
- Gate C maximum row replay residual remains below 5e-10, supporting predeclared abs=1e-9 row tolerance.
- EN/KO canonical decision records synchronized.
- No production code or Gate C fixture changed in Gate D.

### Documentation impact

Updated:
- README.md / README.ko.md;
- docs/architecture.md / .ko.md;
- docs/data-flow.md / .ko.md;
- docs/backtest-assumptions.md / .ko.md;
- docs/migration/migration-map.md / .ko.md;
- docs/worklog/renewal-worklog.ko.md.

### Compatibility

Behavioral compatibility is required only for the frozen row analytics path. Legacy CAGR is an intentional corrected difference. Upstream signal/execution compatibility remains explicitly unclaimed.

### Risks / unknowns

- Upstream TradingView strategy/execution provenance remains unknown and deferred.
- Gate E must not accidentally treat event labels as signal-generation instructions; they are preserved account-state metadata.
- Existing summary-only shared MDD helper must not impose two-decimal row rounding on this path.

### Next action

Gate E에서 named analytics core + normalized CSV adapter + focused tests + full 2,237-row regression을 구현한다.

### References

- Gate C fixtures: tests/fixtures/tradingview_strategy4_accounting_analytics/
- Migration decision: docs/migration/migration-map.*, section 16.6-16.7
- Approved assumptions: docs/backtest-assumptions.*, section 22
- Architecture: docs/architecture.*
- Existing shared metric: src/stockexercise/metrics.py

## WL-20260921-03 — TradingView strategy-4 Gate E implementation

**Time:** 2026-09-21 09:59 KST  
**Status:** implemented  
**Gate:** Gate E — Small implementation slice  

### Objective

Gate D에서 승인한 narrow account-state-to-analytics boundary를 production core, normalized CSV adapter, focused tests, full 2,237-row regression test로 구현한다.

### Starting point

- Gate B/C/D 완료.
- Gate C fixture 2,237 active rows frozen.
- Gate D row regression tolerance abs=1e-9, corrected CAGR tolerance abs=1e-12 사전 고정.
- Shared reuse는 calendar_cagr로 제한.

### Scope inspected

- pyproject.toml;
- existing metrics.py;
- ETF compatibility core/CSV/test conventions;
- Gate C fixtures;
- Gate D migration-map/assumptions/architecture decisions.

### Work performed

Implemented:
- src/stockexercise/tradingview_strategy4_analytics.py;
- src/stockexercise/tradingview_strategy4_analytics_csv.py;
- tests/test_tradingview_strategy4_analytics.py;
- tests/test_tradingview_strategy4_analytics_csv.py;
- tests/test_tradingview_strategy4_analytics_regression.py.

Core behavior:
- preserves normalized account-state fields;
- computes Asset = Cash + BTC * BTCPrice;
- computes full unrounded RunningPeak / DrawdownPercent / RunningMDDPercent path;
- returns corrected shared calendar_cagr summary;
- does not reconstruct upstream signal/execution/fee/sizing.

Adapter behavior:
- requires Date, Event, Cash, BTC, BTCPrice;
- accepts only LONG/CLOSE/NONE;
- rejects non-finite numeric values, negative BTC, non-positive BTCPrice;
- rejects duplicate/non-monotonic dates;
- rejects corrupted legacy event tokens.

### Result

Focused validation:

8 passed in 0.06s

Independent committed-fixture replay:

rows                  2237
mismatch rows            0
LONG                    172
CLOSE                   171
NONE                   1894

Maximum residuals:
- Asset: 7.28e-12;
- RunningPeak: 7.28e-12;
- DrawdownPercent: 4.97e-10;
- RunningMDDPercent: 4.72e-10.

Corrected CAGR:
0.8203877816202603
residual vs Gate D target: 0.

### Decisions

None beyond the approved Gate D contract.

No generic analytics/account-state abstraction was introduced. Existing running_peak_mdd was not widened; calendar_cagr alone was reused.

### Validation

- Focused pytest: PASS, 8 tests.
- Full 2,237-row acceptance replay against committed Gate C fixtures: PASS, mismatch 0.
- py_compile: PASS for all five new Python modules/tests.
- line-length scan >100: 0 violations.
- Ruff: NOT RUN; module unavailable in current sandbox.
- Complete repository pytest: NOT RUN; complete private checkout unavailable in current sandbox.

Therefore Gate E is implemented, but Gate F is not yet validated.

### Documentation impact

Updated:
- README.md / README.ko.md;
- docs/architecture.md / .ko.md;
- docs/data-flow.md / .ko.md;
- docs/validation.md / .ko.md;
- docs/migration/migration-map.md / .ko.md;
- docs/migration/legacy-inventory.md / .ko.md;
- docs/worklog/renewal-worklog.ko.md.

### Compatibility

- Row Asset/peak/drawdown/MDD compatibility: required and replayed within fixed tolerance.
- Legacy stale CAGR: intentionally not preserved as canonical output.
- Corrected calendar CAGR: 0.8203877816202603.
- Upstream signal/execution compatibility: explicitly unclaimed/deferred.

### Risks / unknowns

- Complete-repository integration and Ruff still require Gate F validation.
- Upstream TradingView strategy semantics remain intentionally outside this slice.

### Next action

Complete checkout에서 python -m pytest -q 및 python -m ruff check . 실행 후 exact output을 Gate F/G documentation과 work log에 반영한다.

### References

- Production: src/stockexercise/tradingview_strategy4_analytics.py; src/stockexercise/tradingview_strategy4_analytics_csv.py
- Tests: tests/test_tradingview_strategy4_analytics.py; tests/test_tradingview_strategy4_analytics_csv.py; tests/test_tradingview_strategy4_analytics_regression.py
- Fixture: tests/fixtures/tradingview_strategy4_accounting_analytics/
- Validation: docs/validation.*, section 26
- Migration decision/status: docs/migration/migration-map.*, section 16.6-16.8

## WL-20260921-04 — TradingView strategy-4 Gate F/G validation and handoff closure

**Time:** 2026-09-21 10:09 KST  
**Status:** validated  
**Gate:** Gate F — Validation and regression / Gate G — Documentation and handoff  

### Objective

Gate E implementation을 complete local checkout에서 전체 regression과 Ruff로 검증하고, 결과를 canonical records와 handoff에 반영하여 일곱 번째 migration slice를 종료한다.

### Starting point

- Gate E implementation 완료.
- Focused tests 8 passed in 0.06s.
- Independent 2,237-row fixture replay mismatch 0.
- Complete repository pytest/Ruff만 Gate F로 남아 있었다.

### Scope inspected

- User-local pytest output;
- User-local Ruff output;
- Gate E implementation and regression test;
- docs/validation.*;
- docs/migration/migration-map.*;
- README.*;
- docs/migration/legacy-inventory.*;
- docs/worklog/renewal-worklog.ko.md.

### Work performed

User-local complete validation evidence:

70 passed in 1.04s
All checks passed!

- Gate F complete-suite result를 validation docs에 기록.
- Migration map에서 Gate F/G closure를 기록.
- README를 seven completed slices / latest 70-test validation 상태로 갱신.
- Legacy inventory에서 selected strategy-4 target을 migrated / validated로 전환.
- Current Handoff Snapshot을 active target 없음 / 다음 Gate A target 선정 상태로 전환.

### Result

- VERIFIED: complete pytest suite PASS.
- VERIFIED: total tests = 70.
- VERIFIED: Ruff PASS.
- VERIFIED: committed 2,237-row full analytics regression included.
- VERIFIED: no tolerance weakening.
- VERIFIED: no Gate C fixture modification.
- VERIFIED: no post-Gate-E production financial-semantic change required.
- VERIFIED: Gate F complete.
- VERIFIED: Gate G documentation/handoff complete.
- VERIFIED: seven migration slices are now complete through Gate G.

### Decisions

None.

Gate D decisions remain unchanged:
- preserve row Asset / RunningPeak / DrawdownPercent / RunningMDDPercent;
- corrected shared calendar_cagr is canonical renewal reporting;
- stale legacy CAGR remains evidence only;
- upstream TradingView signal/execution/fee/sizing remains deferred.

### Validation

Complete local checkout:

python -m pytest -q
...................................................................... [100%]
70 passed in 1.04s

python -m ruff check .
All checks passed!

### Documentation impact

Updated and synchronized:
- README.md / README.ko.md;
- docs/validation.md / docs/validation.ko.md;
- docs/migration/migration-map.md / docs/migration/migration-map.ko.md;
- docs/migration/legacy-inventory.md / docs/migration/legacy-inventory.ko.md;
- docs/worklog/renewal-worklog.ko.md.

### Compatibility

No compatibility change after Gate E.

The seventh slice closes with row-level behavioral compatibility under the fixed Gate D tolerance, intentional corrected CAGR reporting, and no upstream signal/execution compatibility claim.

### Risks / unknowns

- Remaining crypto/TradingView artifacts are still only partially inspected.
- Domestic-equity/fundamental entry-point and provenance questions remain unresolved.
- Earlier deferred corrected/live-oriented execution/accounting semantics remain separate future work.

### Next action

Gate A inventory에서 eighth migration target을 선정하고 새 Gate B as-is trace를 시작한다.

### References

- Production: src/stockexercise/tradingview_strategy4_analytics.py; src/stockexercise/tradingview_strategy4_analytics_csv.py
- Tests: 70 passed in 1.04s; Ruff All checks passed!
- Fixture: tests/fixtures/tradingview_strategy4_accounting_analytics/
- Validation: docs/validation.*, section 27
- Migration closure: docs/migration/migration-map.*, section 16.9
- Git: branch renewal/tradingview-strategy4-gate-fg; parent renewal/tradingview-strategy4-gate-e



## WL-20260921-05 — Eighth target selection and Upbit risk-management Gate B trace

**Time:** 2026-09-21 10:42 KST  
**Status:** validated  
**Gate:** Gate B — As-is behavior and data flow  

### Objective

남아 있는 Gate A 후보를 비교해 여덟 번째 migration target을 선정하고, 선택 target의 실제 input/state/output 흐름을 Gate B 수준으로 추적한다.

### Starting point

- 일곱 번째 TradingView strategy-4 slice는 Gate G까지 완료되어 있었다.
- 다음 migration target은 미선정 상태였다.
- 국내주식/fundamental family와 remaining crypto/TradingView family가 주요 후보였다.
- 국내주식 대표 notebook은 live KRX/Selenium/web scraping 의존성이 있어 deterministic Gate C baseline 확보가 상대적으로 불리했다.

### Scope inspected

- legacy repository tree와 remaining candidate family;
- `stock program_ver003KOSPI.ipynb`;
- 여러 `stock program_ver*` / `stock program_ver_naver*` notebook;
- `실험용/마켓타이머*.ipynb`;
- `코인전략/파인스크립트 코드.txt`;
- `코인전략/트레이딩뷰 업비트 비트코인 전략.ipynb`;
- 현재 renewal `docs/data-flow.*`, `docs/migration/legacy-inventory.*`, work log.

### Work performed

- 후보를 determinism, baseline availability, 금융/연구적 의미, 기존 7개 slice와 다른 architecture evidence 기준으로 비교했다.
- 여덟 번째 target을 `트레이딩뷰 업비트 비트코인 전략.ipynb`의 fixed-return `Kriskmanagement` transformation으로 선정했다.
- selected dependency chain을 cell 6 -> cell 9 -> cell 13 -> cell 14/15로 제한했다.
- 65 percentage return을 gross return으로 변환한 뒤 `C`, `I`, `B=C+I`를 갱신하는 branch별 state transition을 추적했다.
- Independent replay로 stored cell-14의 66 total-account values를 exact match했다.
- Notebook execution count와 동일 변수명 재사용을 점검해 cell-24 `MDD(B)`가 stale cell-5 `B`를 참조한다는 notebook-state hazard를 확인했다.
- Gate B 내용을 `docs/data-flow.md` / `.ko.md` section 24에 기록했다.
- Legacy inventory pair에 eighth target selection / Gate B complete 상태를 반영했다.

### Result

- VERIFIED: eighth target selected.
- VERIFIED: selected Gate B flow complete.
- VERIFIED: input count 65, state-path length 66, managed-return count 65.
- VERIFIED: stored cell-14 total-account path replay maximum absolute difference = 0.
- VERIFIED: final total-account state = `28.150701063417365`.
- VERIFIED: managed-return population standard deviation = `0.14927252104811034`.
- VERIFIED: whole-notebook top-to-bottom execution is not a valid compatibility baseline because stored interactive state is inconsistent.

### Decisions

- Target scope is the deterministic `Kriskmanagement` transformation only, not the whole notebook.
- Random simulations, plotting, stale-variable MDD outputs, and unsupported historical-trade provenance claims are excluded.
- Return provenance remains unresolved; embedded values are treated as source data for the experiment, not as a verified historical record.

### Validation

- Legacy source revision: `7574aea6b09207b9704261338c3da10071d9cc95`.
- Legacy notebook blob: `f4512a46d810cf476b3e4f6f84a95cbecbb17926`.
- Independent replay:
  - 65 input returns;
  - 66 `B` states;
  - maximum absolute difference vs stored cell-14 output: `0`;
  - final `B`: `28.150701063417365`;
  - reproduced cell-15 std: `0.14927252104811034`.
- No renewal production code was changed in this Gate B task.

### Documentation impact

Updated and synchronized:
- `docs/data-flow.md` / `docs/data-flow.ko.md`;
- `docs/migration/legacy-inventory.md` / `docs/migration/legacy-inventory.ko.md`;
- `docs/worklog/renewal-worklog.ko.md`.

No architecture or migration-decision update is required yet because Gate D has not started and no shared/public abstraction was introduced.

### Compatibility

No compatibility implementation claim yet.

Gate B defines the future compatibility boundary as the selected fixed-return transformation and its deterministic state path. Notebook-wide stale outputs are explicitly outside that boundary.

### Risks / unknowns

- Embedded return provenance is unknown.
- Exact historical dependency versions remain unknown but are not required for pure-Python replay of this selected path.
- Gate C fixture/checksum is not yet committed.
- No migration classification has been made yet.

### Next action

Cell 6의 exact 65 percentage return과 독립 replay한 66-row `C`/`I`/`B` path를 deterministic fixture로 freeze하고 source identity/checksum과 함께 Gate C validation record를 작성한다.

### References

- Legacy: `코인전략/트레이딩뷰 업비트 비트코인 전략.ipynb`
- Data flow: `docs/data-flow.*`, section 24
- Inventory: `docs/migration/legacy-inventory.*`
- Git: `renewal/upbit-risk-management-gate-b`


## WL-20260921-06 — Upbit risk-management Gate C baseline capture and Gate B dependency correction

**Time:** 2026-09-21 11:03 KST  
**Status:** validated  
**Gate:** Gate C — Baseline capture  

### Objective

여덟 번째 target의 fixed-return `Kriskmanagement` transformation에 대해 reproducible fixture와 stable identity를 만들고, stored notebook output과 독립 비교하여 Gate C baseline을 확정한다.

### Starting point

- Gate B에서 65 return -> gross return -> `C`/`I`/`B` -> managed-return flow를 추적했다.
- Stored cell-14 total-account path는 독립 replay로 exact match된 상태였다.
- Gate C fixture/checksum은 아직 존재하지 않았다.
- WL-20260921-05의 dependency chain 표기는 cell 6 -> 9 -> 13 -> 14/15로 축약되어 있었다.

### Scope inspected

- `코인전략/트레이딩뷰 업비트 비트코인 전략.ipynb` cells 6, 7, 9, 13, 14, 15;
- stored execution counts와 outputs;
- current Python 3.13.5 / NumPy 2.3.5 numerical replay;
- existing renewal fixture/metadata conventions;
- `docs/data-flow.*`;
- `docs/validation.*`;
- `docs/migration/legacy-inventory.*`;
- `docs/worklog/renewal-worklog.ko.md`.

### Work performed

- Cell 6의 exact 65 percentage return을 `input_returns.csv`로 freeze했다.
- Cell 9 literal semantics로 66-row `Cash`/`Invested`/`TotalAccount` path를 source-derived replay하고, 인접 state에서 65 managed gross return을 계산해 `expected_states.csv`로 freeze했다.
- Input/state fixture의 SHA-256와 Git blob identity를 기록했다.
- Source revision, notebook blob, selected cell execution count, branch count, final state, exclusions, environment uncertainty를 `metadata.json`에 기록했다.
- Stored cell-14 TotalAccount 66개와 source replay를 비교해 max absolute difference 0을 확인했다.
- Stored cell-13 managed gross return 65개와 source replay를 비교해 max absolute difference 0을 확인했다.
- Cell 15가 cell 7의 `var` helper에 의존한다는 점을 확인해 WL-20260921-05의 축약 dependency chain을 정정했다.
- Stored cell-15 std `0.14927252104811034`를 binary64 replay로 재현했다.
- 별도 Python 3.13.5 / NumPy 2.3.5 계산에서는 `0.14927252104811037`이 나와 `2.7755575615628914e-17` last-bit 차이를 environment/math-library sensitivity로 기록했다.
- Canonical EN/KO data-flow, validation, inventory를 Gate C 상태로 동기화했다.

### Result

- VERIFIED: Gate C baseline captured.
- VERIFIED: `input_returns.csv` 65 rows.
- VERIFIED: `expected_states.csv` 66 rows including initial state.
- VERIFIED: input SHA-256 = `ac74414ec1089a0c9439f54aba2c97cbf5d86068e74fc100d0f5c6bcba1b54c9`.
- VERIFIED: expected-state SHA-256 = `54b3f9716415dd7c694a80b6a64605993fd4870306a1019cce1ea93e5d53e6f6`.
- VERIFIED: TotalAccount path mismatch 0.
- VERIFIED: ManagedGrossReturn path mismatch 0.
- VERIFIED: branch counts = 38 non-negative / 27 negative.
- VERIFIED: final TotalAccount = `28.150701063417365`.
- VERIFIED: Gate C complete; next active gate is Gate D.

### Decisions

- Baseline scope remains the selected deterministic transformation, not the whole notebook.
- `C` and `I` are source-derived states because the notebook stores only the total-account path, not separate full `C`/`I` outputs.
- Embedded return provenance remains unknown and is explicitly excluded from historical-trade claims.
- Cell-15 summary last-bit variation is documented rather than forcing exact cross-environment equality.
- No migration classification is made in Gate C.

### Validation

Fixture identity:

```text
tests/fixtures/upbit_risk_management/input_returns.csv
rows: 65
git blob: 4cf3adc683c71b4e2791aefb824e76251f291ec9
sha256: ac74414ec1089a0c9439f54aba2c97cbf5d86068e74fc100d0f5c6bcba1b54c9

tests/fixtures/upbit_risk_management/expected_states.csv
rows: 66
git blob: 61ce6378bb88a6f3337aab9284123cad668aa95b
sha256: 54b3f9716415dd7c694a80b6a64605993fd4870306a1019cce1ea93e5d53e6f6
```

Stored-output comparison:

```text
cell-14 TotalAccount count: 66
max abs diff: 0

cell-13 ManagedGrossReturn count: 65
max abs diff: 0
```

Summary numerical check:

```text
stored cell-15 std:                  0.14927252104811034
binary64 replay:                     0.14927252104811034
Python 3.13.5 / NumPy 2.3.5 check:  0.14927252104811037
absolute Python residual:            2.7755575615628914e-17
```

No production code was changed and no Gate F suite is applicable at this stage.

### Documentation impact

Updated and synchronized:
- `docs/data-flow.md` / `docs/data-flow.ko.md`, section 24.7;
- `docs/validation.md` / `docs/validation.ko.md`, section 28;
- `docs/migration/legacy-inventory.md` / `docs/migration/legacy-inventory.ko.md`;
- `docs/worklog/renewal-worklog.ko.md`.

No architecture/backtest-assumption update is required because no implementation or new canonical trading assumption was introduced.

### Compatibility

No implementation compatibility claim yet.

Gate C now provides the locked regression evidence against which a future Gate E implementation can be compared after Gate D defines the compatibility boundary.

### Risks / unknowns

- 65 embedded return provenance unknown.
- Historical Python/NumPy versions unknown.
- Cell-15 exact last bit is environment-sensitive at approximately `2.78e-17`.
- The function name `Kriskmanagement` does not by itself establish the intended economic rationale.
- No generic risk-management abstraction is justified yet.

### Next action

`docs/migration/migration-map.md` / `.ko.md`에서 eighth-target input boundary, state transition, managed-return calculation, helper statistic, stale notebook behavior를 Gate D classification한다.

### References

- Fixtures: `tests/fixtures/upbit_risk_management/`
- Validation: `docs/validation.*`, section 28
- Data flow: `docs/data-flow.*`, section 24
- Inventory: `docs/migration/legacy-inventory.*`
- Git: `renewal/upbit-risk-management-gate-c`

## WL-20260921-07 — Upbit risk-management Gate D migration classification

**Time:** 2026-09-21 12:07 KST  
**Status:** validated  
**Gate:** Gate D — Migration decision  

### Objective

Gate C에서 freeze한 여덟 번째 target evidence를 기준으로 input boundary, `Kriskmanagement` state transition, managed-return calculation, helper statistic, stale notebook output을 migration classification하고 Gate E acceptance boundary를 확정한다.

### Starting point

- Gate B/C 완료.
- Exact 65-return input, 66-row state path, 65 managed gross return이 fixture로 고정되어 있었다.
- Stored cell-14 / cell-13 output은 source replay와 exact match였다.
- Cell-15 population standard deviation은 binary64 replay에서 exact match하며 current Python/NumPy에서 약 `2.78e-17` last-bit 차이가 있었다.
- Cell-24 `MDD(B)`는 selected managed path가 아니라 stale cell-5 `B`를 참조한다고 확인되어 있었다.
- Migration classification과 Gate E acceptance rule은 아직 없었다.

### Scope inspected

- `docs/data-flow.md` / `.ko.md`, section 24;
- `docs/validation.md` / `.ko.md`, section 28;
- `tests/fixtures/upbit_risk_management/metadata.json`;
- `docs/migration/migration-map.md` / `.ko.md`;
- Operating Standard Gate D / architecture / testing requirements;
- Work Log Standard status/update requirements.

### Work performed

- Cell-6 embedded input 구조를 **REDESIGN**하여 explicit ordered return-input boundary로 정의했다.
- Percentage-to-gross normalization, initial state, `Kriskmanagement` branch condition/equation, total-account identity, adjacent managed-return calculation을 **KEEP SEMANTICS / REIMPLEMENT**로 분류했다.
- Cell-7 helper의 population-standard-deviation 역할은 semantics만 local하게 **KEEP SEMANTICS / REIMPLEMENT**하고 project-wide utility로 승격하지 않기로 했다.
- Cell-14 notebook print/display side effect를 runtime behavior에서 **DROP**했다.
- Stale cell-24 `MDD(B)`를 selected coherent path와 다른 state를 참조하는 output으로 확인하여 이 slice에서 **DROP**했다.
- Selected managed path의 corrected MDD, embedded-return historical provenance, alternate 64-return/random/plot path, generic portfolio/risk-management abstraction을 **DEFER**했다.
- `KEEP WITH FIX`는 사용하지 않았다. 비대칭 state transition이 unusual하다는 사실만으로 verified defect를 주장할 evidence가 없기 때문이다.
- Gate E regression boundary와 population standard deviation `abs=1e-15` tolerance를 implementation 이전에 고정했다.
- Canonical EN/KO migration-map pair에 section 17을 동기화하여 기록했다.

### Result

- VERIFIED: Gate D complete.
- VERIFIED: Gate E는 named narrow compatibility core로 제한된다.
- VERIFIED: 65 input / 66 state / 65 managed-return path가 compatibility target이다.
- VERIFIED: final state `Cash=5.772139005015864`, `Invested=22.378562058401503`, `TotalAccount=28.150701063417365`를 보존해야 한다.
- VERIFIED: branch count 38 non-negative / 27 negative를 보존해야 한다.
- VERIFIED: historical-trade provenance, execution semantics, stale MDD, generic risk-management abstraction은 compatibility claim 밖이다.
- VERIFIED: next active gate is Gate E.

### Decisions

- **REDESIGN:** embedded notebook input -> explicit ordered return-input boundary.
- **KEEP SEMANTICS / REIMPLEMENT:** normalization, initial state, exact branch/state equations, total identity, managed returns, local population-standard-deviation semantics.
- **DROP:** notebook display side effects; stale cell-24 `MDD(B)`.
- **DEFER:** return provenance; corrected managed-path MDD; unrelated exploratory cells; generic portfolio/risk-management abstraction.
- **KEEP WITH FIX:** None.

### Validation

- Gate D classification을 Gate B/C verified evidence와 item-by-item 대조했다.
- EN/KO migration-map section 17의 classification, compatibility boundary, shared-abstraction review, Gate E acceptance direction을 의미상 동기화했다.
- Gate C fixture 또는 tolerance를 변경하지 않았다.
- Production code는 변경하지 않았다.
- Pytest/Ruff는 이번 documentation-only Gate D task에서 실행 대상이 아니다.

### Documentation impact

Updated and synchronized:
- `docs/migration/migration-map.md`;
- `docs/migration/migration-map.ko.md`.

Updated operational record:
- `docs/worklog/renewal-worklog.ko.md`.

No architecture, data-flow, validation, backtest-assumption update is required because this task does not change observed flow, baseline evidence, implemented architecture, or trading/execution assumptions. The new durable migration classification is canonically owned by the migration map.

### Compatibility

No implementation compatibility claim yet.

Gate D now defines the future Gate E compatibility target as the frozen deterministic transformation only. It explicitly excludes historical provenance claims, market execution semantics, stale notebook outputs, and generic framework claims.

### Risks / unknowns

- Embedded-return historical provenance unknown.
- Historical Python/NumPy versions unknown.
- Population standard deviation has documented last-bit environment sensitivity.
- Corrected managed-path MDD remains undefined by the selected source baseline.
- No evidence yet justifies a shared portfolio/risk-management abstraction.

### Next action

Gate E에서 explicit ordered return-input boundary와 pure `Kriskmanagement` compatibility core를 구현하고 focused tests 및 full fixture regression을 추가한다.

### References

- Fixtures: `tests/fixtures/upbit_risk_management/`
- Validation: `docs/validation.*`, section 28
- Data flow: `docs/data-flow.*`, section 24
- Migration decision: `docs/migration/migration-map.*`, section 17
- Git: `6bd53a26647b380955c77771f754db7e3b131a4d`, `1ee57687c015772b42d07fae04f46c4f316e026b`

## WL-20260921-08 — Upbit risk-management Gate E implementation

**Time:** 2026-09-21 12:16 KST  
**Status:** implemented  
**Gate:** Gate E — Small implementation slice  

### Objective

Gate D에서 승인한 fixed-return `Kriskmanagement` compatibility boundary를 target-specific production core, explicit ordered CSV adapter, focused tests, full fixture regression test로 구현한다.

### Starting point

- Gate B/C/D 완료.
- Gate C fixture: 65 ordered returns, 66 states, 65 managed gross returns.
- Gate D에서 embedded input REDESIGN, state-transition/managed-return/std semantics KEEP SEMANTICS / REIMPLEMENT, stale MDD/display DROP, generic abstraction DEFER를 확정했다.
- Population standard deviation acceptance tolerance는 구현 전에 `abs=1e-15`로 고정되어 있었다.
- Renewal production implementation은 아직 없었다.

### Scope inspected

- `pyproject.toml`;
- 기존 TradingView strategy-4 / ETF compatibility core, CSV adapter, test conventions;
- `tests/fixtures/upbit_risk_management/input_returns.csv`;
- `tests/fixtures/upbit_risk_management/expected_states.csv`;
- legacy notebook의 `Kriskmanagement`, `avg/var` semantics;
- Gate D migration-map section 17.

### Work performed

Production:
- `src/stockexercise/upbit_risk_management.py` 추가;
- `src/stockexercise/upbit_risk_management_csv.py` 추가.

Tests:
- `tests/test_upbit_risk_management.py` 추가;
- `tests/test_upbit_risk_management_csv.py` 추가;
- `tests/test_upbit_risk_management_regression.py` 추가.

Core behavior:
- explicit `UpbitRiskManagementInput(index, return_percent)`;
- initial Cash/Invested = 0.5 / 0.5;
- exact `GrossReturn >= 1` / `< 1` branch semantics;
- structured Cash/Invested/TotalAccount state rows;
- adjacent managed gross return calculation;
- local population-standard-deviation summary;
- branch counts and final-state access.

Adapter behavior:
- requires `Index,ReturnPercent`;
- indices must start at 1 and be contiguous;
- non-finite return rejected;
- no date/symbol/OHLCV/execution/provenance fields invented.

### Result

Independent committed-fixture replay:

```text
inputs                         65
states                         66
non-negative branches          38
negative branches              27
state mismatch rows             0
managed-return mismatch rows    0
max Cash residual               0
max Invested residual           0
max TotalAccount residual       0
max managed-return residual     0
```

Final state:
- Cash = `5.772139005015864`
- Invested = `22.378562058401503`
- TotalAccount = `28.150701063417365`
- ManagedGrossReturn = `1.5225692750450512`

Population standard deviation satisfies the predeclared `abs=1e-15` contract.

### Decisions

None beyond Gate D.

No generic risk-management, portfolio, statistics, execution, or TradingView abstraction was introduced.

### Validation

- Independent full fixture replay: PASS, mismatch 0.
- Branch-count/final-state contract: PASS.
- New Python source/test maximum observed line length: 88 <= Ruff limit 100.
- Gate C fixture unchanged.
- New runtime dependencies: none.
- Complete repository pytest: NOT RUN in current connector environment.
- Ruff: NOT RUN in current connector environment.

Therefore Gate E is **implemented**, not yet Gate-F validated.

### Documentation impact

Updated and synchronized:
- `README.md` / `README.ko.md`;
- `docs/architecture.md` / `.ko.md`;
- `docs/data-flow.md` / `.ko.md`;
- `docs/validation.md` / `.ko.md`;
- `docs/migration/migration-map.md` / `.ko.md`;
- `docs/worklog/renewal-worklog.ko.md`.

No backtest-assumptions update required: the selected transformation has no date, price, order, fee, fill, or market-execution assumption, and Gate E did not introduce one.

### Compatibility

- Frozen 65-input / 66-state / 65-managed-return transformation: implemented and independently replayed.
- Historical trade provenance: unclaimed.
- Upbit/TradingView market execution semantics: unclaimed.
- Stale cell-24 MDD: intentionally absent.
- Generic framework compatibility: unclaimed.

### Risks / unknowns

- Complete-repository integration and Ruff remain unverified until Gate F.
- Embedded-return provenance remains unknown.
- Corrected managed-path MDD remains deferred.
- Historical dependency versions remain unknown.

### Next action

Complete checkout에서 `python -m pytest -q`와 `python -m ruff check .`를 실행하여 Gate F를 검증한다.

### References

- Production: `src/stockexercise/upbit_risk_management.py`; `src/stockexercise/upbit_risk_management_csv.py`
- Tests: `tests/test_upbit_risk_management.py`; `tests/test_upbit_risk_management_csv.py`; `tests/test_upbit_risk_management_regression.py`
- Fixtures: `tests/fixtures/upbit_risk_management/`
- Validation: `docs/validation.*`, section 29
- Migration status: `docs/migration/migration-map.*`, section 17.7

## WL-20260921-09 — Upbit risk-management Gate F/G validation and handoff closure

**Time:** 2026-09-21 12:21 KST  
**Status:** validated  
**Gate:** Gate F — Validation and regression / Gate G — Documentation and handoff  

### Objective

Gate E implementation을 사용자 local complete checkout에서 전체 pytest와 Ruff로 검증하고, 결과를 canonical documentation 및 handoff에 반영하여 여덟 번째 migration slice를 종료한다.

### Starting point

- Gate E implementation committed.
- Independent Gate C fixture replay mismatch 0.
- Focused/CSV/full-regression test modules committed.
- Complete repository pytest/Ruff만 Gate F로 남아 있었다.

### Work performed

User-local validation evidence:

```text
python -m pytest -q
............................................................................... [100%]
79 passed in 1.14s

python -m ruff check .
All checks passed!
```

- Gate F complete-suite 결과를 validation docs에 기록했다.
- Migration map에 Gate F/G closure를 기록했다.
- Data-flow에 validation closure를 기록했다.
- README를 eight completed slices / latest 79-test validation으로 갱신했다.
- Legacy inventory에서 eighth target을 `migrated / validated` 상태로 전환했다.
- Current Handoff Snapshot을 active target 없음 / ninth target selection 상태로 전환했다.

### Result

- VERIFIED: complete pytest suite PASS.
- VERIFIED: total tests = 79.
- VERIFIED: Ruff PASS.
- VERIFIED: eighth-slice focused, CSV-adapter, full fixture regression tests included.
- VERIFIED: no Gate C fixture modification.
- VERIFIED: no regression tolerance weakening.
- VERIFIED: no post-Gate-E state-transition semantic change required.
- VERIFIED: Gate F complete.
- VERIFIED: Gate G documentation/handoff complete.
- VERIFIED: eight migration slices are now complete through Gate G.

### Decisions

None.

Gate D classification remains unchanged:
- REDESIGN embedded return input into explicit ordered boundary;
- KEEP SEMANTICS / REIMPLEMENT normalization, initial state, state transition, managed returns, population-standard-deviation semantics;
- DROP notebook display side effects and stale cell-24 MDD;
- DEFER historical return provenance, corrected managed-path MDD, unrelated exploratory paths, and generic risk-management/portfolio abstractions.

### Validation

Complete local checkout:

```text
python -m pytest -q
79 passed in 1.14s

python -m ruff check .
All checks passed!
```

### Documentation impact

Updated and synchronized:
- `README.md` / `README.ko.md`;
- `docs/data-flow.md` / `docs/data-flow.ko.md`;
- `docs/validation.md` / `docs/validation.ko.md`;
- `docs/migration/migration-map.md` / `docs/migration/migration-map.ko.md`;
- `docs/migration/legacy-inventory.md` / `docs/migration/legacy-inventory.ko.md`;
- `docs/worklog/renewal-worklog.ko.md`.

### Compatibility

No compatibility change after Gate E.

The eighth slice closes with frozen state-path compatibility, no historical-trade provenance claim, no stale MDD migration, and no generic portfolio/risk-management abstraction.

### Risks / unknowns

- Embedded return provenance remains unknown.
- Corrected managed-path MDD remains deferred.
- Historical dependency versions remain unknown.
- Remaining legacy families require target-specific inspection.

### Next action

Gate A inventory에서 ninth migration target을 선정하고 Gate B as-is trace를 시작한다.

### References

- Production: `src/stockexercise/upbit_risk_management.py`; `src/stockexercise/upbit_risk_management_csv.py`
- Tests: `79 passed in 1.14s`; Ruff `All checks passed!`
- Fixtures: `tests/fixtures/upbit_risk_management/`
- Validation: `docs/validation.*`, section 30
- Migration closure: `docs/migration/migration-map.*`, section 17.8

## WL-20260921-10 — Eighth-slice PR merge and main integration closure

**Time:** 2026-09-21 12:41 KST  
**Status:** validated  
**Gate:** Gate G — Documentation and handoff / repository integration  

### Objective

Gate F/G까지 검증 완료된 여덟 번째 migration slice의 PR #3을 `main`에 merge하고, repository integration 결과를 canonical handoff에 기록한다.

### Starting point

- PR #3 ready for review.
- PR head: `707ae441bb04d1307621de0f28bf7df4c8f97d49`.
- Base `main`: `08cbc0bb772228de78d75e705dcc90dc68e727cb`.
- Branch synchronization: behind 0.
- GitHub mergeability: true.
- Complete local validation: `79 passed in 1.14s`.
- Ruff: `All checks passed!`.

### Work performed

- PR #3을 merge method `merge`로 `main`에 병합했다.
- Expected head SHA를 고정하여 head movement가 없는 상태에서 merge했다.
- Merge result를 다시 조회했다.
- Feature head 대비 merged `main`을 비교하여 merge commit 외 추가 file delta가 없는지 확인했다.
- Current Handoff Snapshot을 merged-to-main 상태로 갱신했다.

### Result

- VERIFIED: PR #3 merged successfully.
- VERIFIED: PR state = closed / merged.
- VERIFIED: merge commit = `4156774afc81b550e36a5eb07d90538b013faf36`.
- VERIFIED: `main` is one commit ahead of the feature head and zero files differ.
- VERIFIED: validated Gate E/F code and documentation tree is unchanged by the merge commit.
- VERIFIED: eighth migration slice is now integrated into `main`.

### Validation

Pre-merge complete checkout validation remains the applicable code validation because the merge commit introduces no file delta relative to the validated feature head:

```text
python -m pytest -q
79 passed in 1.14s

python -m ruff check .
All checks passed!
```

Post-merge graph verification:

```text
feature -> main
ahead_by: 1
behind_by: 0
changed files: 0
```

### Documentation impact

Updated:
- `docs/worklog/renewal-worklog.ko.md`.

No other canonical documentation change is required because README, architecture, data-flow, validation, migration map, and inventory already describe the merged Gate G state and the merge itself does not change runtime or financial semantics.

### Compatibility

No compatibility change.

The merge integrates the already validated eighth-slice tree into `main` without modifying its production or regression behavior.

### Risks / unknowns

Unchanged:
- provenance of the 65 embedded returns remains unknown;
- corrected managed-path MDD remains deferred;
- historical dependency versions remain unknown;
- no generic portfolio/risk-management abstraction is approved.

### Next action

Inspect remaining Gate A candidates, select the ninth migration target, and start Gate B as-is tracing.

### References

- PR #3: `Renewal: Upbit risk-management compatibility through Gate G`
- Feature head: `707ae441bb04d1307621de0f28bf7df4c8f97d49`
- Main merge commit: `4156774afc81b550e36a5eb07d90538b013faf36`

## WL-20260921-11 — Ninth-target Gate B trace and Gate C candidate selection

**Time:** 2026-09-21 21:35 KST  
**Status:** in progress  
**Gate:** Gate C — Baseline capture  

### Objective

국내주식 fundamental/factor calculation을 ninth migration target으로 확정하고, legacy 계산 flow와 historical workbook provenance를 대조하여 재현 가능한 Gate C baseline candidate를 선정한다.

### Starting point

- Eight migration slices complete through Gate G and merged to `main`.
- Desktop checkout synchronized and validated with `79 passed in 1.82s`; Ruff `All checks passed!`.
- Ninth target candidate was the domestic-equity fundamental/factor calculation boundary.
- Candidate historical workbooks had not yet been schema/provenance checked.

### Scope inspected

- Legacy revision `7574aea6b09207b9704261338c3da10071d9cc95`.
- `실험용/Values.py`.
- `실험용/stock program_ver_naver007KOSPI.ipynb` plus adjacent `stock program_ver_naver*` and root `stock program_ver*` KOSPI variants.
- Binary XLSX structure of `kospi20220823.xlsx`, `kospi211005.xlsx`, and `kospi_finance7.xlsx`.
- Current `docs/data-flow.*` and work-log handoff state.

### Work performed

- Traced annual/quarterly WiseReport positional arrays, Naver market-cap construction, factor helpers, output-field mapping, and persistence flow.
- Compared helper definitions between `Values.py` and the selected notebook.
- Detected the missing `return A` in standalone `Values.py::EPSGrowthYOY`.
- Detected that legacy PBR/ROE labels use the positional total-assets denominator.
- Compared historical workbook sheet names, dimensions, and column schemas against source families.
- Independently replayed twelve primary-path calculations from `kospi20220823.xlsx` exported raw fields over all applicable rows.

### Result

- VERIFIED: `kospi20220823.xlsx` is attributable to the naver KOSPI source family at family-level provenance.
- VERIFIED: exact generating naver notebook version remains unresolved because multiple versions share the persistence/schema pattern and original history is absent.
- VERIFIED: `kospi211005.xlsx` matches the older broad quarterly schema rather than the selected naver factor boundary.
- VERIFIED: `kospi_finance7.xlsx` uses an annual `-5yr ... -1yr` schema and is outside this target.
- VERIFIED: all reconstructable formula comparisons matched: PER 756/756, PBR 767/767, PCR 754/754, PSR 755/755, ROE 756/756, GP/A 755/755, sales QoQ 760/760, sales YoY 752/752, net-income QoQ 760/760, net-income YoY 753/753, trailing OCF 754/754, trailing net income 756/756.
- SELECTED: `kospi20220823.xlsx` as the Gate C baseline candidate.

### Decisions

- Initial Gate C fixture will cover only the twelve calculations independently reconstructable from exported raw fields.
- EPS growth, share-count changes, annual fallback paths, live acquisition, and point-in-time filing semantics are deferred rather than inferred.
- PBR/ROE label/formula conflicts are preserved as observed evidence until Gate D.

### Validation

Exploratory full-sheet replay used a scale-aware `1e-9` comparison threshold solely to check workbook/source consistency; zero mismatches were observed in every applicable calculation set. The eventual committed Gate C fixture must encode its own justified comparison policy.

### Documentation impact

Updated canonical data-flow documentation:

- `docs/data-flow.ko.md`, section 25;
- `docs/data-flow.md`, section 25.

Updated operational handoff:

- `docs/worklog/renewal-worklog.ko.md`.

### Compatibility

No production behavior changed. No fixture or implementation has been created yet. The work establishes the observed legacy boundary and candidate baseline only.

### Risks / unknowns

- Exact notebook version provenance remains unresolved.
- Historical dependency versions remain unknown.
- EPS/share-count and annual fallback inputs are not fully persisted in the selected workbook.
- Fundamental availability/publication timing cannot be reconstructed from the workbook alone.
- Conventional financial meaning of legacy PBR/ROE labels conflicts with observed formulas and requires Gate D classification.

### Next action

`kospi20220823.xlsx`에서 twelve primary-path calculations용 작은 deterministic input/output fixture를 추출하고 source revision/blob identity와 field contract를 동결한다.

### References

- Code: legacy `실험용/Values.py`; `실험용/stock program_ver_naver007KOSPI.ipynb`
- Tests: exploratory historical-workbook replay described in `docs/data-flow.*` section 25.4
- Docs: `docs/data-flow.*`, section 25
- Git: `renewal/domestic-fundamental-gate-c`

## WL-20260921-12 — Ninth-target Gate C deterministic factor baseline freeze

**Time:** 2026-09-21 21:49 KST  
**Status:** validated  
**Gate:** Gate C — Baseline capture  

### Objective

`kospi20220823.xlsx`에서 source-formula로 독립 재현 가능한 primary-path factor subset을 작은 deterministic fixture로 추출하고, exact source identity, input/output contract, replay tolerance를 동결한다.

### Starting point

- Gate B tracing complete.
- `kospi20220823.xlsx` selected as Gate C candidate.
- Full-sheet exploratory replay showed zero formula mismatches for every reconstructable primary-path observation.
- No committed fixture yet existed for the ninth target.

### Work performed

- Five rows where all twelve selected calculations are numeric and independently reconstructable were selected.
- Workbook values were normalized into `input_fundamentals.csv`.
- Historical factor outputs were frozen into `expected_factors.csv`.
- `metadata.json` records legacy revision, workbook/blob identity, source-family provenance, exact columns/units, formulas, comparison policy, and exclusions.
- Independent binary64 replay was run against all five cases and all twelve frozen outputs.
- Canonical data-flow and migration-map documentation was updated.

### Result

Committed files:

```text
tests/fixtures/domestic_fundamental_factors/input_fundamentals.csv
tests/fixtures/domestic_fundamental_factors/expected_factors.csv
tests/fixtures/domestic_fundamental_factors/metadata.json
```

Selected rows:

- 6 — LG에너지솔루션 / 373220;
- 13 — 현대중공업 / 329180;
- 15 — 일진하이솔루스 / 271940;
- 18 — 롯데렌탈 / 089860;
- 20 — 크래프톤 / 259960.

Frozen calculations:

- legacy PER/PBR/PCR/PSR;
- legacy ROE/GP/A;
- sales QoQ/YoY;
- net-income QoQ/YoY;
- trailing operating cash flow;
- trailing net income.

### Validation

Fixture SHA-256:

```text
input    2899935bc726c71aa1064c129baeb1d0e7cdb6c0f97b6bdc38490d1dd0703fad
expected d443f163fcad72931b6abee0b28bdaf40fb752cfe745c7beccad874c01532a45
```

Independent replay:

```text
cases                                  5
frozen outputs per case               12
max absolute residual   2.2737367544323206e-13
max scaled relative     4.4368519110436454e-16
frozen rel_tol                          1e-12
frozen abs_tol                          1e-12
```

Residuals are binary64/workbook-serialization level only.

### Compatibility

No production behavior changed. Gate C freezes observed legacy semantics, including the legacy PBR/ROE formula labels, without endorsing those labels as conventional financial definitions.

### Excluded / deferred

- EPS growth;
- labeled share-count changes;
- annual fallback paths;
- live acquisition;
- filing availability/restatement timing;
- correction of legacy PBR/ROE semantics.

### Documentation impact

Updated:

- `docs/data-flow.ko.md` / `docs/data-flow.md`;
- `docs/migration/migration-map.ko.md` / `docs/migration/migration-map.md`;
- `docs/worklog/renewal-worklog.ko.md`.

### Next action

Gate D에서 frozen twelve-factor path와 source discrepancies를 classification하고, 특히 legacy PBR/ROE behavior의 migration policy를 확정한다.

### References

- Legacy workbook: `kospi20220823.xlsx` blob `a76d6e011aabecfa5adab229214ed2df0d7a789d`
- Fixtures: `tests/fixtures/domestic_fundamental_factors/`
- Data flow: section 25.6
- Migration map: section 18
- Git: `renewal/domestic-fundamental-gate-c`

## WL-20260921-13 — Ninth-target Gate D migration classification

**Time:** 2026-09-21 21:54 KST  
**Status:** validated  
**Gate:** Gate D — Migration decision  

### Objective

Gate C에서 동결한 domestic-equity fundamental primary path와 observed legacy discrepancies를 구현 전에 명시적으로 classification하고 Gate E acceptance boundary를 확정한다.

### Evidence considered

- Gate C five-row / twelve-output fixture;
- `kospi20220823.xlsx` historical workbook replay;
- `실험용/Values.py`와 `stock program_ver_naver007KOSPI.ipynb` helper comparison;
- Operating Standard Gate D requirement to record classification, evidence, compatibility impact, dependencies, and validation method.

### Decisions

**KEEP SEMANTICS / REIMPLEMENT**

- sales QoQ / YoY;
- net-income QoQ / YoY;
- trailing operating cash flow;
- trailing net income;
- PER / PCR / PSR / GP-A;
- numerical formula behind legacy PBR;
- numerical formula behind legacy ROE.

**REDESIGN**

- positional/global raw input -> explicit target-specific named numeric input with units;
- mixed float/`"NA"` boundary -> supported finite numeric domain with explicit validation;
- legacy PBR compatibility name -> `LegacyMarketCapToAssetsRatio`;
- legacy ROE compatibility name -> `LegacyTrailingNetIncomeToAssetsPercent`.

**DEFER**

- conventional PBR/ROE;
- EPS QoQ/YoY growth;
- share-count changes;
- annual fallback;
- standalone `Values.py::EPSGrowthYOY` missing-return fix;
- live acquisition;
- point-in-time filing policy;
- exact notebook-version provenance;
- generic/shared factor abstraction.

**DROP**

- none at project-wide scope.

### Compatibility impact

Frozen numerical semantics do not change. The intentional difference is interface/naming: renewal will not present the total-assets-based legacy formulas as conventional PBR/ROE. Gate C fixture column names remain immutable historical-oracle identities and will be mapped in regression tests.

The Gate E supported domain is explicitly narrower than all historical notebook behavior: complete finite numeric inputs with non-zero required denominators. Missing/undefined/fallback semantics not covered by Gate C are outside the compatibility claim.

### Gate E acceptance boundary

- target-specific pure calculation module;
- explicit input/result types and units;
- five fixture cases x twelve outputs;
- unchanged `rel_tol=1e-12`, `abs_tol=1e-12`;
- focused formula tests;
- explicit reject for non-finite and required zero denominator;
- no Selenium/network/global state in calculation core;
- no generic/shared factor framework.

### Documentation impact

Updated:

- `docs/data-flow.ko.md` / `docs/data-flow.md`;
- `docs/migration/migration-map.ko.md` / `docs/migration/migration-map.md`;
- `docs/worklog/renewal-worklog.ko.md`.

### Result

Gate D classification is complete and the next active gate is Gate E.

### Next action

Implement the target-specific pure calculator and its focused/fixture regression tests without modifying the frozen Gate C fixture or tolerance.

### References

- Fixtures: `tests/fixtures/domestic_fundamental_factors/`
- Data flow: sections 25.7-25.8
- Migration map: section 18.4
- Git: `renewal/domestic-fundamental-gate-c`

## WL-20260921-14 — Ninth-target Gate E implementation

**Time:** 2026-09-21 22:04 KST  
**Status:** implemented  
**Gate:** Gate E — Small implementation slice  

### Objective

Gate D에서 승인한 domestic fundamental primary-path compatibility semantics를 target-specific pure Python module로 구현하고 focused/fixture regression tests를 추가한다.

### Work performed

- `DomesticFundamentalFactorInput` dataclass 추가.
- `DomesticFundamentalFactorResult` dataclass 추가.
- `calculate_domestic_fundamental_factors` 구현.
- Legacy PBR/ROE numerical behavior를 explicit compatibility names로 분리.
- finite/non-numeric input validation 및 required zero-denominator validation 추가.
- formula-level focused tests 추가.
- five-row x twelve-output Gate C regression test 추가.
- Gate C fixture 및 tolerance는 수정하지 않음.

### Result

Production:

```text
src/stockexercise/domestic_fundamental_factors.py
```

Tests:

```text
tests/test_domestic_fundamental_factors.py
tests/test_domestic_fundamental_factors_regression.py
```

No CSV production adapter, network integration, Selenium path, generic factor framework, conventional PBR/ROE implementation was added.

### Validation

Isolated targeted checkout using branch-identical new module/tests and frozen fixture:

```text
python -m pytest -q tests/test_domestic_fundamental_factors.py tests/test_domestic_fundamental_factors_regression.py
11 passed in 0.06s
```

Python compile check: PASS.

Ruff: **not run** because Ruff is not installed in the current execution environment.

Complete repository pytest: **not run in this environment** because a complete executable branch checkout is not available through the current GitHub connector workflow.

### Compatibility

Five-row Gate C fixture and comparison policy remain unchanged.

Intentional interface differences remain exactly those approved in Gate D:

- positional/global inputs -> explicit named inputs;
- legacy PBR label -> explicit market-cap-to-assets compatibility name;
- legacy ROE label -> explicit trailing-net-income-to-assets compatibility name;
- legacy mixed `"NA"` output -> explicit validation for unsupported input domain.

Frozen numerical formulas are unchanged.

### Documentation impact

Updated:

- `docs/data-flow.ko.md` / `docs/data-flow.md`;
- `docs/migration/migration-map.ko.md` / `docs/migration/migration-map.md`;
- `docs/worklog/renewal-worklog.ko.md`.

### Next action

Gate F에서 complete checkout 기준 `python -m pytest -q` 및 `python -m ruff check .`를 실행하고, 통과 시 validation/documentation을 reconcile하여 Gate G로 종료한다.

### References

- Code: `src/stockexercise/domestic_fundamental_factors.py`
- Tests: `tests/test_domestic_fundamental_factors*.py`
- Fixtures: `tests/fixtures/domestic_fundamental_factors/`
- Data flow: section 25.9
- Migration map: section 18.5
- Git: `renewal/domestic-fundamental-gate-c`

## WL-20260921-15 — Ninth-target Gate F/G validation closure

**Time:** 2026-09-21 22:11 KST  
**Status:** validated  
**Gate:** Gate F / Gate G — Validation, regression, documentation closure  

### Objective

User complete local checkout에서 ninth-target implementation을 full-suite와 Ruff로 검증하고, acceptance evidence를 canonical docs/worklog에 기록하여 slice를 Gate G까지 종료한다.

### User validation evidence

```text
python -m pytest -q
90 passed in 0.98s

python -m ruff check .
All checks passed!
```

### Result

- VERIFIED: complete repository pytest PASS.
- VERIFIED: Ruff PASS.
- VERIFIED: prior 79-test baseline + 11 newly added targeted/regression tests = 90 passing tests.
- VERIFIED: Gate C five-row / twelve-output regression passes as part of the full suite.
- VERIFIED: fixture and comparison tolerance unchanged.
- VERIFIED: no Gate-D-deferred semantics were introduced.
- VERIFIED: production core remains pure and independent of network/Selenium/global state.

### Gate G reconciliation

- Gate D classification and Gate E implementation reconciled with no semantic drift.
- Data-flow EN/KO documentation synchronized.
- Migration-map EN/KO documentation synchronized.
- Work-log handoff updated to slice-complete state.
- Deferred boundaries retained.

### Final status

Ninth domestic-equity fundamental factor calculation migration slice: **complete through Gate G**.

### Next action

Feature branch is ready for pull-request review/integration. Do not merge or delete the branch without explicit user authorization.

### References

- Validation: `90 passed in 0.98s`; Ruff `All checks passed!`
- Code: `src/stockexercise/domestic_fundamental_factors.py`
- Tests: `tests/test_domestic_fundamental_factors*.py`
- Fixtures: `tests/fixtures/domestic_fundamental_factors/`
- Data flow: section 25.10
- Migration map: section 18.6
- Git: `renewal/domestic-fundamental-gate-c`

## WL-20260921-16 — Ninth-slice PR merge and main integration closure

**Time:** 2026-09-21 22:19 KST  
**Status:** validated  
**Gate:** post-Gate-G integration closure  

### Objective

Gate A-G까지 완료된 ninth domestic-equity fundamental factor slice를 PR #4를 통해 `main`에 통합하고, merge identity와 validation evidence를 canonical handoff에 반영한다.

### Pre-merge evidence

- PR: #4
- Base: `main`
- Head: `renewal/domestic-fundamental-gate-c`
- Reviewed head SHA: `75ab20f23a6f35899d9822a8e5828792eda39c1a`
- GitHub mergeable: true
- Changed files: 11
- User validation:
  - `90 passed in 0.98s`
  - Ruff `All checks passed!`

### Merge performed

PR #4 was merged with expected-head protection against the reviewed head SHA.

GitHub merge result:

```text
merged: true
merge commit: ef89365cf0d9d44d6a7f7446a69685889b54b268
message: Pull Request successfully merged
```

### Result

- VERIFIED: `main` HEAD became `ef89365cf0d9d44d6a7f7446a69685889b54b268`.
- VERIFIED: ninth-slice production code, tests, fixtures, and canonical docs are now on `main`.
- VERIFIED: no post-review semantic modification was introduced before merge.
- VERIFIED: Gate C frozen baseline and Gate D classification remain unchanged.
- COMPLETE: ninth migration slice integrated to `main`.

### Validation

No new executable behavior was introduced after the already validated PR head. The acceptance evidence remains:

```text
python -m pytest -q
90 passed in 0.98s

python -m ruff check .
All checks passed!
```

A fresh post-merge local full-suite rerun has not yet been performed; the merge commit contains the reviewed and validated PR head plus the merge commit itself.

### Next action

Inspect remaining Gate A candidates and select the tenth migration target.

### References

- PR: #4
- Merge commit: `ef89365cf0d9d44d6a7f7446a69685889b54b268`
- Code: `src/stockexercise/domestic_fundamental_factors.py`
- Tests: `tests/test_domestic_fundamental_factors*.py`
- Fixtures: `tests/fixtures/domestic_fundamental_factors/`
- Git: `main@ef89365cf0d9d44d6a7f7446a69685889b54b268`

## WL-20260921-17 — Tenth-target market-timing Gate B trace

**Time:** 2026-09-21 22:30 KST  
**Status:** in progress  
**Gate:** Gate B — As-is behavior and data flow  

### Objective

KOSPI/KOSDAQ Small composite market-timing family의 두 legacy notebook을 대조하여 live acquisition과 deterministic signal calculation을 분리하고, archived historical input candidate가 Gate C로 이어질 수 있는지 검증한다.

### Starting point

- Nine migration slices were complete through Gate G and integrated to `main`.
- Market-timer family had previously been only preliminarily inspected and inventory stated that no deterministic archived input baseline was available.
- Tenth target had been selected conceptually but no canonical Gate B trace existed.

### Scope inspected

- Legacy revision `7574aea6b09207b9704261338c3da10071d9cc95`.
- `실험용/마켓타이머.ipynb`.
- `실험용/마켓타이머ver2.ipynb`.
- Stored notebook execution outputs/metadata.
- `KOSPI Small Sized 내역.csv`.
- `KOSDAQ Small 내역.csv`.
- Git path history for the two notebooks and two CSVs.
- Existing legacy inventory and data-flow documentation.

### Work performed

- Traced both live acquisition implementations and their positional parsing.
- Proved the two notebook variants share the same downstream composite-close MA3/MA5/MA10 and BUY/SELL logic.
- Recorded that current observation participates in each moving average.
- Separated browser/provider behavior from the deterministic calculation boundary.
- Inspected archived CSV schema, row counts, date ranges, descending ordering, duplicates, and cross-series date alignment.
- Replayed the source rule across the full archived overlap as an exploratory Gate B consistency check.
- Corrected the legacy inventory statement that deterministic archived input was absent.

### Result

VERIFIED:

- older notebook: SamsungPOP / positional `#grid_data div` parsing;
- ver2 notebook: Investing.com / `tr.datatable_row__qHMpQ` parsing;
- downstream signal formulas are equivalent;
- archived KOSPI Small rows = 2,691;
- archived KOSDAQ Small rows = 2,107;
- duplicate dates = 0 in both;
- all 2,107 KOSDAQ dates align with KOSPI dates;
- full ten-observation windows = 2,098;
- exploratory replay = 1,500 BUY / 598 SELL.

Latest archived current-first example:

```text
2022-09-30
Current 4484.24
MA3     4482.073333333333
MA5     4543.022
MA10    4785.206
BUY     BUY
SELL    DON'T SELL
```

### Decisions

Gate B boundary decision only:

- trace and future baseline work will treat close-series alignment and signal calculation separately from Selenium/provider acquisition.
- No KEEP/REDESIGN/DROP/DEFER migration classification is made yet.
- No decision is made yet on whether renewal should expose two labels or one regime state.

### Validation

- Direct source-to-source comparison of both notebooks.
- Stored notebook stdout inspected to confirm live execution/current-first interpretation.
- Full CSV structural scan and same-date alignment check.
- Exploratory 2,098-window replay of inspected formula.
- No production pytest/Ruff run because no executable renewal code changed.

### Documentation impact

Updated canonical documentation:

- `docs/data-flow.ko.md` / `docs/data-flow.md`, section 26;
- `docs/migration/legacy-inventory.ko.md` / `docs/migration/legacy-inventory.md`.

Updated operational handoff:

- `docs/worklog/renewal-worklog.ko.md`.

### Compatibility

No renewal behavior was implemented and no compatibility baseline was frozen. The 2,098-row exploratory replay is evidence that the archived pair can support Gate C, not yet a locked regression oracle.

### Risks / unknowns

- Original CSV generation/download provenance is unavailable from sanitized Git history.
- Exact relationship between archived CSVs and historical live decisions is unresolved.
- Timezone/session-close meaning is unresolved.
- Missing/non-finite behavior and execution timing remain unresolved.
- Signal representation design remains Gate D work.

### Next action

Freeze exact CSV identities/parsing contract and produce a deterministic full 2,098-row expected signal baseline for Gate C.

### References

- Code: legacy `실험용/마켓타이머.ipynb`; `실험용/마켓타이머ver2.ipynb`
- Data: legacy `KOSPI Small Sized 내역.csv`; `KOSDAQ Small 내역.csv`
- Docs: `docs/data-flow.*` section 26; `docs/migration/legacy-inventory.*`
- Tests: NOT RUN — docs/source-trace only
- Git: `renewal/small-cap-market-timing-gate-b`

## WL-20260921-18 — Tenth-target Gate C full signal baseline freeze

**Time:** 2026-09-21 22:47 KST  
**Status:** validated  
**Gate:** Gate C — Baseline capture  

### Objective

Archived KOSPI/KOSDAQ Small source CSV identity와 parsing/alignment contract를 동결하고, inspected legacy source rule로 계산한 full 2,098-row market-timing signal oracle을 재현 가능한 regression fixture로 보존한다.

### Starting point

- Gate B as-is tracing complete.
- Two archived source CSVs identified as viable historical input candidates.
- Exploratory replay had produced 2,098 windows and 1,500 BUY / 598 SELL observations.
- No frozen fixture or canonical parsing contract existed.

### Work performed

- Fetched source CSVs as raw bytes from legacy revision.
- Recorded Git blob SHA, SHA-256, byte size, BOM/line-ending identity.
- Defined strict seven-field quoted-row parsing contract.
- Normalized date and close fields only.
- Required strict newest-first source ordering, no duplicates, and same-date KOSDAQ-to-KOSPI alignment.
- Reordered normalized input oldest-first for renewal fixture use.
- Generated full source-rule oracle preserving current-first binary64 moving-average summation order.
- Added metadata recording source identity, provenance limit, parsing contract, signal contract, counts, fixture hashes, and exclusions.
- Read all three committed fixture files back from the branch and verified row counts and boundary rows.

### Frozen artifacts

```text
tests/fixtures/small_cap_market_timing/aligned_closes.csv
tests/fixtures/small_cap_market_timing/expected_signals.csv
tests/fixtures/small_cap_market_timing/metadata.json
```

Source SHA-256:

```text
KOSPI  a23178d39e2dd8993e49a7b2d657ace75d13fde248ca4b503c6cf048fb1b0153
KOSDAQ 246e9c57c055c628528465a904c0cc6a835dfdb133b202c8ae67bce92310b8bb
```

Fixture SHA-256:

```text
aligned_closes.csv
dc86dbf81f2bd2bc87aa4728979e8a5cab772a8981749a1fe033c772dca144b0

expected_signals.csv
0f67ea6c226c4982003898712e0eb3a76bb8634cdbb8ee6419d21494b0e02030
```

### Baseline result

```text
aligned input rows      2107
expected signal rows    2098
first signal date       2014-03-21
last signal date        2022-09-30
BUY                     1500
DON'T BUY                598
SELL                     598
DON'T SELL              1500
```

Latest frozen row:

```text
2022-09-30
CombinedClose 4484.24
MA3           4482.073333333333
MA5           4543.022
MA10          4785.206
BUY           BUY
SELL          DON'T SELL
```

### Validation

- Source byte identity captured before normalization.
- Strict parser rejected any shape/date/numeric/ordering/alignment violation during fixture construction.
- Committed fixtures were fetched back and verified:
  - aligned rows = 2,107;
  - expected rows = 2,098;
  - expected first/last rows match metadata;
  - metadata parses successfully.
- No production pytest/Ruff run because no production code or executable test was changed.

### Compatibility boundary

Frozen compatibility evidence covers:

- finite archived close values;
- same-date aligned pair;
- combined close;
- current-inclusive MA3/MA5/MA10;
- current-first binary64 summation order;
- legacy BUY and SELL labels.

Explicitly not frozen:

- live browser/provider behavior;
- missing/non-finite behavior;
- signal execution timing;
- downstream portfolio/selection behavior;
- one-state API redesign.

### Documentation impact

Updated:

- `docs/data-flow.ko.md` / `docs/data-flow.md`;
- `docs/migration/migration-map.ko.md` / `docs/migration/migration-map.md`;
- `docs/migration/legacy-inventory.ko.md` / `docs/migration/legacy-inventory.md`;
- `docs/worklog/renewal-worklog.ko.md`.

### Result

Tenth-target Gate C is complete. Gate D is active.

### Next action

Classify the frozen signal semantics, input/parsing boundary, label representation, live acquisition, and unresolved edge behavior before Gate E implementation.

### References

- Legacy data: `KOSPI Small Sized 내역.csv`; `KOSDAQ Small 내역.csv`
- Legacy notebooks: `실험용/마켓타이머*.ipynb`
- Fixtures: `tests/fixtures/small_cap_market_timing/`
- Data flow: section 26.8
- Migration map: section 19
- Git: `renewal/small-cap-market-timing-gate-b`

## WL-20260921-19 — Tenth-target Gate D migration classification

**Time:** 2026-09-21 22:52 KST  
**Status:** validated  
**Gate:** Gate D — Migration decision  

### Objective

Gate C에서 동결한 full market-timing baseline을 구현 전에 signal arithmetic, representation, input boundary,
archived parsing, live acquisition, and unresolved behavior별로 분류하고 Gate E acceptance를 확정한다.

### Evidence considered

- Full 2,107-row normalized input fixture.
- Full 2,098-row expected signal oracle.
- Both legacy market-timer notebook variants.
- Gate C source/parsing/signal metadata.
- Verified 1,500 BUY / 598 SELL finite-domain distribution.

### Classification

**KEEP SEMANTICS / REIMPLEMENT**

- same-date combined close;
- current-inclusive MA3/MA5/MA10;
- current-first binary64 summation;
- nine-observation warm-up;
- BUY >= any moving average;
- SELL < all moving averages;
- equality on BUY side.

**REDESIGN**

- positional arrays -> explicit chronological observation records;
- two redundant legacy label columns -> one `BUY_CONDITION` / `SELL_CONDITION` state;
- missing/non-finite implicit behavior -> explicit validation;
- supported production input = >=10 observations, strictly increasing unique dates, finite numeric closes.

The one-state redesign is justified only for the supported finite domain where Gate C proves the two legacy
conditions are complementary. It does not define order execution semantics.

**DEFER**

- production raw archived CSV parser;
- production join/alignment of independent KOSPI/KOSDAQ series;
- live provider/browser acquisition;
- provider DOM parsing;
- timezone/session-close/freshness policy;
- original source-download provenance;
- execution timing/fill semantics;
- downstream selection/portfolio logic;
- generic market-regime/time-series abstraction.

**DROP**

- wall-clock diagnostic printing;
- ad-hoc stdout/debug result formatting.

### Compatibility impact

Frozen numerical/decision semantics are preserved. Intentional interface differences are normalized named
inputs, explicit validation, and collapsing a complementary two-column legacy label pair into one compatibility
state.

The frozen `LegacyBuyLabel` / `LegacySellLabel` oracle columns remain immutable. Regression maps them to
the renewal state rather than rewriting the fixture.

### Gate E acceptance

- target-specific pure module;
- 2,107 frozen observations -> 2,098 outputs;
- exact date + parsed-float numeric regression against all frozen rows;
- deterministic mapping of legacy pairs to one state;
- state counts 1,500 BUY_CONDITION / 598 SELL_CONDITION;
- focused tests for equality boundary, warm-up/length validation, ordering/duplicate validation, non-finite input;
- no raw provider parser/network/browser/global state;
- no shared framework;
- Gate C fixtures unchanged.

If exact numeric regression fails because of runtime/platform arithmetic, Gate C evidence must be revisited
rather than silently widening tolerance.

### Documentation impact

Updated:

- `docs/data-flow.ko.md` / `docs/data-flow.md`;
- `docs/migration/migration-map.ko.md` / `docs/migration/migration-map.md`;
- `docs/worklog/renewal-worklog.ko.md`.

### Result

Gate D complete. Gate E active.

### Next action

Implement the target-specific pure calculator and focused/full-oracle regression tests.

### References

- Fixtures: `tests/fixtures/small_cap_market_timing/`
- Data flow: sections 26.9-26.10
- Migration map: section 19.4
- Git: `renewal/small-cap-market-timing-gate-b`

## WL-20260921-20 — Tenth-target Gate E implementation

**Time:** 2026-09-21 23:01 KST  
**Status:** implemented  
**Gate:** Gate E — Small implementation slice  

### Objective

Gate D에서 승인한 normalized finite-input market-timing semantics를 target-specific pure Python module로 구현하고 focused/full-oracle tests를 추가한다.

### Work performed

- `SmallCapMarketTimingObservation` dataclass 추가.
- `SmallCapMarketTimingResult` dataclass 추가.
- `SmallCapMarketTimingState` compatibility state 추가.
- `calculate_small_cap_market_timing` 구현.
- Primary legacy notebook `마켓타이머ver2.ipynb`의 current-first MA accumulation order 구현.
- 최소 길이/date ordering/date type/finite numeric validation 구현.
- Focused boundary tests 추가.
- Full 2,098-row Gate C oracle regression test 추가.
- Frozen Gate C fixtures는 수정하지 않음.

### Result

Production:

```text
src/stockexercise/small_cap_market_timing.py
```

Tests:

```text
tests/test_small_cap_market_timing.py
tests/test_small_cap_market_timing_regression.py
```

No raw legacy CSV production parser, independent-series alignment adapter, Selenium/network integration,
wall-clock behavior, trade execution logic, portfolio logic, or shared market-regime framework was added.

### Validation

Isolated focused Python validation using branch-identical module/test contents:

```text
8 passed in 0.09s
```

Python compile check: PASS.

Direct replay using the committed Gate C branch fixtures:

```text
input rows         2107
oracle rows        2098
result rows        2098
exact mismatches      0
BUY_CONDITION       1500
SELL_CONDITION       598
```

Static line-length check:

```text
module max line      88
focused test max     92
regression max       76
repository limit    100
```

Ruff: **not run** because unavailable in the isolated execution environment.

Complete repository pytest: **not run** because the current environment does not provide a complete private repository checkout.

### Compatibility

Preserved:

- same-date combined close;
- current-inclusive MA3/5/10;
- primary legacy current-first accumulation;
- BUY/SELL threshold semantics;
- equality on BUY side;
- full Gate C finite historical output.

Intentional Gate-D-approved interface differences:

- named chronological observations instead of positional page arrays;
- one compatibility state instead of two redundant strings;
- explicit validation for unsupported input domain;
- no stdout/wall-clock side effects.

### Documentation impact

Updated:

- `docs/data-flow.ko.md` / `docs/data-flow.md`;
- `docs/migration/migration-map.ko.md` / `docs/migration/migration-map.md`;
- `docs/migration/legacy-inventory.ko.md` / `docs/migration/legacy-inventory.md`;
- `docs/worklog/renewal-worklog.ko.md`.

### Next action

Gate F에서 complete checkout 기준 `python -m pytest -q`와 `python -m ruff check .`를 실행하고 PASS 시 Gate F/G closure를 기록한다.

### References

- Code: `src/stockexercise/small_cap_market_timing.py`
- Tests: `tests/test_small_cap_market_timing*.py`
- Fixtures: `tests/fixtures/small_cap_market_timing/`
- Data flow: section 26.11
- Migration map: section 19.5
- Git: `renewal/small-cap-market-timing-gate-b`

## WL-20260921-21 — Tenth-target Gate F/G validation closure

**Time:** 2026-09-21 23:10 KST  
**Status:** validated  
**Gate:** Gate F / Gate G — Validation, regression, documentation closure  

### Objective

User complete local checkout에서 tenth-target implementation을 full-suite와 Ruff로 검증하고,
canonical evidence를 기록하여 slice를 Gate G까지 종료한다.

### User validation evidence

```text
python -m pytest -q
99 passed in 1.01s

python -m ruff check .
All checks passed!
```

### Result

- VERIFIED: complete repository pytest PASS.
- VERIFIED: Ruff PASS.
- VERIFIED: prior 90-test baseline + 9 tenth-slice tests = 99 passing tests.
- VERIFIED: full 2,098-row Gate C regression and focused boundary tests are included.
- VERIFIED: frozen Gate C fixture files unchanged.
- VERIFIED: no deferred live/provider/execution/portfolio/shared-framework semantics were introduced.
- VERIFIED: one-state compatibility representation and explicit validation match Gate D.

### Gate G reconciliation

- Gate B source trace -> Gate C oracle -> Gate D classification -> Gate E implementation -> Gate F validation
  reconciled with no semantic drift.
- EN/KO data-flow synchronized.
- EN/KO migration-map synchronized.
- EN/KO inventory synchronized.
- Work-log handoff updated to slice-complete state.
- Deferred and dropped boundaries retained.

### Final status

Tenth KOSPI/KOSDAQ Small composite market-timing migration slice: **complete through Gate G**.

### Next action

Feature branch is ready for pull-request review/integration. Do not merge or delete the branch without explicit
user authorization.

### References

- Validation: `99 passed in 1.01s`; Ruff `All checks passed!`
- Code: `src/stockexercise/small_cap_market_timing.py`
- Tests: `tests/test_small_cap_market_timing*.py`
- Fixtures: `tests/fixtures/small_cap_market_timing/`
- Data flow: section 26.12
- Migration map: section 19.6
- Git: `renewal/small-cap-market-timing-gate-b`

## WL-20260921-22 — Tenth-slice PR merge and main integration closure

**Time:** 2026-09-21 23:16 KST  
**Status:** validated  
**Gate:** post-Gate-G integration closure  

### Objective

Gate A-G까지 완료된 tenth KOSPI/KOSDAQ Small composite market-timing slice를 PR #5를 통해 `main`에 통합하고, merge identity와 validation evidence를 canonical handoff에 반영한다.

### Pre-merge evidence

- PR: #5
- Base: `main`
- Head: `renewal/small-cap-market-timing-gate-b`
- Reviewed head SHA: `d9092745eab9b135f76a9c3fbadea2a523b277b0`
- GitHub mergeable: true
- Changed files: 13
- User validation:
  - `99 passed in 1.01s`
  - Ruff `All checks passed!`

### Merge performed

PR #5 was merged with expected-head protection against the reviewed head SHA.

GitHub merge result:

```text
merged: true
merge commit: 66a5cad26acd00953c0c31083dd1ec5351ead847
message: Pull Request successfully merged
```

### Result

- VERIFIED: `main` HEAD became `66a5cad26acd00953c0c31083dd1ec5351ead847`.
- VERIFIED: tenth-slice production code, tests, fixtures, and canonical docs are now on `main`.
- VERIFIED: no post-review semantic modification was introduced before merge.
- VERIFIED: Gate C frozen baseline and Gate D classification remain unchanged.
- COMPLETE: tenth migration slice integrated to `main`.

### Validation

No new executable behavior was introduced after the already validated PR head. Acceptance evidence remains:

```text
python -m pytest -q
99 passed in 1.01s

python -m ruff check .
All checks passed!
```

A fresh post-merge local full-suite rerun has not yet been performed; the merge commit contains the reviewed and validated PR head plus the merge commit itself.

### Next action

Inspect remaining Gate A candidates and select the eleventh migration target.

### References

- PR: #5
- Merge commit: `66a5cad26acd00953c0c31083dd1ec5351ead847`
- Code: `src/stockexercise/small_cap_market_timing.py`
- Tests: `tests/test_small_cap_market_timing*.py`
- Fixtures: `tests/fixtures/small_cap_market_timing/`
- Git: `main@66a5cad26acd00953c0c31083dd1ec5351ead847`



## WL-20260922-01 — Ten-slice documentation reconciliation

**Time:** 2026-09-22 20:42 KST  
**Status:** validated  
**Gate:** Gate G — Documentation and handoff  

### Objective
현재 ten-slice integrated `main`과 canonical documentation 사이의 stale/missing status를 reconcile한다.

### Starting point
- VERIFIED: current `main` == `f9d1ceae2adca0779d800182f95b2a030d5074c2`.
- VERIFIED: ten migration slices complete through Gate G and integrated to `main`.
- VERIFIED: latest complete validation `99 passed in 1.01s`; Ruff `All checks passed!`.

### Scope inspected
- `README.*`, `docs/architecture.*`, `docs/data-flow.*`, `docs/validation.*`;
- `docs/migration/legacy-inventory.*`, `docs/migration/migration-map.*`;
- ninth/tenth Gate C-F evidence and PR #4/#5 merge records.

### Work performed
- Current status/validation/integration claims were reconciled to repository evidence.
- Validation EN/KO gained ninth/tenth Gate C/E/F sections.
- Historical stage-local “next gate” statements were preserved when they correctly describe the state at that time.

### Result
- VERIFIED: canonical current-state docs represent ten completed/integrated slices.
- VERIFIED: ninth/tenth canonical validation evidence is present.
- VERIFIED: affected EN/KO pairs updated together.

### Decisions
- `docs/backtest-assumptions.*` unchanged: no new financial/execution assumption was introduced.

### Validation
```text
main base: f9d1ceae2adca0779d800182f95b2a030d5074c2
latest pytest: 99 passed in 1.01s
latest Ruff: All checks passed!
PR #4 merge: ef89365cf0d9d44d6a7f7446a69685889b54b268
PR #5 merge: 66a5cad26acd00953c0c31083dd1ec5351ead847
```
No production Python behavior changed.

### Documentation impact
Updated canonical pairs listed in Scope inspected; operational record updated here.

### Compatibility
No executable semantics changed.

### Risks / unknowns
Existing deferred provenance/live-acquisition/execution/portfolio questions remain deferred.

### Next action
Select the eleventh migration target and perform Gate B as-is tracing.

### References
- Git base: `f9d1ceae2adca0779d800182f95b2a030d5074c2`.
- Branch: `renewal/docs-reconciliation-risk-parity-gate-b`.


## WL-20260922-02 — Eleventh target selection and Gate B trace

**Time:** 2026-09-22 20:59 KST  
**Status:** validated  
**Gate:** Gate B — As-is behavior and data flow  

### Objective

Ten-slice documentation reconciliation을 종료한 뒤 남은 legacy 후보를 비교해 열한 번째 migration target을 선정하고, migration decision이나 implementation 이전에 selected source의 실제 input/state/allocation/accounting flow를 Gate B 수준으로 추적한다.

### Starting point

- VERIFIED: ten migration slices were complete through Gate G and integrated into `main`.
- VERIFIED: working branch에서 stale canonical status/validation record reconciliation을 완료했다.
- PLANNED: 다음 target은 smallest coherent, deterministic, reproducible slice를 우선해야 했다.
- `달러+퀀트 백테스트_코드만.ipynb` cell 8은 fifth target과 같은 archived inputs를 사용하지만 dynamic weight rule을 추가하는 후보였다.

### Scope inspected

- Legacy revision `7574aea6b09207b9704261338c3da10071d9cc95`.
- `실험용/달러+퀀트 백테스트_코드만.ipynb`, cells 5 and 8.
- Archived FX input blob `6c036dc264b5cb1f65f0885c9fffc861a2afed73`.
- Archived quant-account input blob `8688993278a5ad071c5ee1ab203653202b7ee11a`.
- Existing normalized fifth-slice inputs:
  - `tests/fixtures/usd_quant_50_50/fx_input.csv`;
  - `tests/fixtures/usd_quant_50_50/quant_input.csv`.
- Existing fifth-slice implementation `src/stockexercise/usd_quant_50_50.py`.
- Existing fifth-target data-flow and validation evidence.
- Remaining legacy candidates considered during target selection included domestic stock-program acquisition/factor notebooks, portfolio-theory notebook, live target-price calculators, and Pine Script material.

### Work performed

- Cell 8의 exact source, notebook blob, Python metadata, execution/output state를 확인했다.
- Cell 8이 imported `random`을 실제 state path에서 사용하지 않아 deterministic임을 확인했다.
- Previous-month adjacent quant-date return window를 추적했다.
- Quant-account와 FX-close simple return 각각에 population standard deviation을 사용하는 것을 확인했다.
- Literal allocation rule을 확인했다:

```text
a_quant = std_fx / (std_quant + std_fx)
b_fx    = 1 - a_quant
```

- Source label `리스크패리티`와 실제 formula를 구분했다. Selected cell에는 covariance/correlation 또는 general risk-contribution solver가 없다.
- Dynamic weight 계산 후 pre-rebalance sleeve value로 USD trade를 먼저 결정하고, 그 뒤 current quant-account return과 새 weight로 SMA를 rescale하는 ordering을 추적했다.
- Existing normalized fifth-slice inputs로 literal source-rule full path를 독립 replay했다.
- Cell 5의 hard-coded `RiskParity` scatter point와 replay summary를 비교했다.
- Canonical EN/KO data-flow에 section 27, migration-map에 section 20을 추가하고 legacy inventory에 eleventh target row를 추가했다.

### Result

VERIFIED Gate B replay:

```text
quant-driven rows       3897
month transitions        189
USD-buy transitions      103
USD-sell transitions      86
zero-length vol windows    0

first dynamic rebalance  2007-02-01
first quant weight       0.2561385412065178
last dynamic rebalance   2022-10-04
last quant weight        0.46629285219245653

min quant weight         0.16874832179475482
max quant weight         0.7338360280702688

final date               2022-10-07
final SMA                328350228
final DMA                368591236
final residual KRW       -4305056.2768207975
final USD holdings       263436
final Asset              696941464
observed running MDD     -6.04%
source-form CAGR         0.18196112182709445
```

- VERIFIED: negative residual-KRW rows = 3,835.
- VERIFIED: minimum observed residual KRW = approximately `-4305056.2768207975`.
- VERIFIED: cell-5 hard-coded `RiskParity` CAGR `0.18196112182709445` equals replay CAGR exactly.
- VERIFIED: cell-5 hard-coded daily std `0.004544486213524228` differs from replay `0.004545056085639903`.
- COMPLETE: Gate B as-is trace for the eleventh target.

### Decisions

- Selected eleventh target: code cell 8 of `실험용/달러+퀀트 백테스트_코드만.ipynb`.
- Durable observed-behavior name: **risk-parity-labeled two-sleeve inverse-volatility allocation**.
- The source comment/name does not justify claiming a general risk-parity implementation.
- Existing fifth-slice normalized inputs MAY be reused as source-derived Gate B evidence because they preserve exactly the fields consumed by cell 8.
- No eleventh-target Gate C baseline is claimed yet.
- No Gate D KEEP/REDESIGN/DROP/DEFER classification is made in Gate B.

### Validation

Gate B validation consisted of source inspection plus an independent binary64 source-rule replay over all 3,897 quant-driven rows.

No production Python code was changed. A fresh repository-wide pytest/Ruff run was therefore not performed for this documentation/source-trace task. The most recent integrated-suite evidence remains:

```text
python -m pytest -q
99 passed in 1.01s

python -m ruff check .
All checks passed!
```

Those commands were previously executed on the tenth-slice complete checkout; they were not rerun in this Gate B task.

### Documentation impact

Updated and synchronized:
- `docs/data-flow.md` / `docs/data-flow.ko.md`, section 27;
- `docs/migration/migration-map.md` / `docs/migration/migration-map.ko.md`, section 20;
- `docs/migration/legacy-inventory.md` / `docs/migration/legacy-inventory.ko.md`.

Operational record updated:
- `docs/worklog/renewal-worklog.ko.md`.

No architecture or backtest-assumption update is required at Gate B because no new renewal implementation, shared abstraction, approved financial assumption, or migration classification has been introduced.

### Compatibility

No implementation compatibility claim yet.

Gate B establishes only the observed source behavior and deterministic replayability needed to construct a Gate C baseline.

### Risks / unknowns

- Cell 8 has no stored execution output.
- Cell 5's hard-coded daily standard deviation differs slightly from the direct source-rule replay despite exact CAGR agreement.
- Historical pandas/NumPy package versions beyond notebook Python `3.7.11` are not reconstructed.
- The economic intent behind the `리스크패리티` label is undocumented beyond the observed formula.
- Negative residual KRW and other accounting peculiarities remain unclassified until Gate D.

### Next action

Gate C에서 exact cell-8 Python replay를 수행하고, stable source/fixture identity를 가진 expected state/weight path와 summary를 freeze한다. 그 과정에서 cell-5 daily-standard-deviation discrepancy를 재현·해소하거나 명시적으로 tolerance/boundary로 문서화한 뒤 Gate D로 진행한다.

### References

- Legacy notebook: `실험용/달러+퀀트 백테스트_코드만.ipynb`, blob `f827e2fdca8529faef499d22dad306a84e586b92`.
- Data-flow: `docs/data-flow.*`, section 27.
- Migration map: `docs/migration/migration-map.*`, section 20.
- Inventory: `docs/migration/legacy-inventory.*`.
- Git base: `f9d1ceae2adca0779d800182f95b2a030d5074c2`.
- Branch: `renewal/docs-reconciliation-risk-parity-gate-b`.


## WL-20260922-03 — Eleventh target Gate C baseline capture

**Time:** 2026-09-22 21:26 KST  
**Status:** validated  
**Gate:** Gate C — Baseline capture  

### Objective

Gate B에서 traced한 code cell 8 dynamic quant/USD allocation path를 deterministic source-derived oracle로 freeze하고, 별도 cell-5 hard-coded `RiskParity` summary와의 daily-standard-deviation discrepancy를 baseline을 왜곡하지 않는 방식으로 처리한다.

### Starting point

- Gate B complete.
- Exact source revision/notebook/cell/input identities known.
- Full 3,897-row literal source-rule replay available.
- Cell 8 has no stored execution output.
- Cell 5 stores only a hard-coded scatter point:
  - daily std `0.004544486213524228`;
  - CAGR `0.18196112182709445`.

### Work performed

- Existing fifth-slice locked normalized inputs were reused by exact identity rather than duplicated.
- Full 3,897-row expected state/weight path was frozen in:
  - `tests/fixtures/usd_quant_inverse_volatility/expected_states.csv`.
- Gate C metadata was created in:
  - `tests/fixtures/usd_quant_inverse_volatility/metadata.json`.
- Expected-state oracle includes:
  - date/event;
  - previous-month volatility window count;
  - quant/FX weights;
  - quant/FX population standard deviation on rebalance rows;
  - USD trade quantity;
  - SMA/DMA;
  - residual KRW;
  - USD holdings;
  - total asset;
  - running peak;
  - worst MDD.
- Fixture content SHA-256 was computed and recorded.
- Committed fixture and metadata were read back from the branch.
- First/last rebalance and final state were rechecked against metadata.
- Hard-coded daily-std discrepancy was investigated with ordinary alternative summary conventions:
  - population vs sample standard deviation;
  - dropping first return;
  - dropping last return;
  - dropping both endpoints;
  - coarse asset rounding.
- None reproduced the hard-coded cell-5 value more closely than the literal population-standard-deviation replay.
- Canonical data-flow, validation, migration map, inventory, and work log were updated.

### Frozen identities

Reused inputs:

```text
tests/fixtures/usd_quant_50_50/fx_input.csv
rows      4117
blob      69a6850eb89723eceac20e3656b1a2a26a4be87d
sha256    eb369d27d8024be771ebf1a4835bbb96bfddaa5ea4bb956fe5a6ab0e76c694e4

tests/fixtures/usd_quant_50_50/quant_input.csv
rows      3897
blob      89784b81f71556fa75976b5b75c0326b300d5903
sha256    9ea858ddd9cbc22cc9655244522b2b6dd398a26935d8b8c70d6a86b81b406da5
```

New Gate C fixture:

```text
tests/fixtures/usd_quant_inverse_volatility/expected_states.csv
rows      3897
blob      f053a610d6b8085897023827906dc33f4a4d966c
sha256    553dd3bdb18a7ee18d651cf76f207186748b1722ac2b7a4dd3eb00981928a42f

tests/fixtures/usd_quant_inverse_volatility/metadata.json
blob      7c7b0889e9fac3cf8819a15bce9339e38a2af6d4
```

### Frozen result

```text
rows                         3897
month transitions             189
REBAL_BUY_USD                  103
REBAL_SELL_USD                  86
HOLD                          3706
zero-length vol windows          0
negative residual rows        3835

first dynamic rebalance  2007-02-01
first quant weight       0.2561385412065178
last dynamic rebalance   2022-10-04
last quant weight        0.46629285219245653
min quant weight         0.16874832179475482
max quant weight         0.7338360280702688

final SMA                328350228
final DMA                368591236
final residual KRW       -4305056.2768207975
final USD holdings       263436
final Asset              696941464
running peak             703213196 on 2022-09-30
legacy MDD               -6.04%
legacy CAGR              0.18196112182709445
daily population std     0.004545056085639903
```

### Secondary summary discrepancy

```text
cell-5 hard-coded daily std  0.004544486213524228
Gate C baseline daily std   0.004545056085639903
absolute difference         5.698721156745593e-7
relative difference         0.00012539857948708045

cell-5 hard-coded CAGR      0.18196112182709445
Gate C baseline CAGR        0.18196112182709445
```

Repository evidence does not recover the execution state/package environment that produced the hard-coded daily std. The baseline therefore does not widen tolerance or mutate literal semantics to force agreement. The hard-coded point remains secondary/unverifiable evidence.

### Result

- PASS: Gate C baseline captured.
- PASS: exact source/input/fixture identities recorded.
- PASS: full source-derived state/weight oracle frozen.
- PASS: discrepancy explicitly separated from compatibility oracle.
- COMPLETE: eleventh target Gate C.

### Validation

Gate C readback and consistency validation passed for:
- fixture row count;
- first/last rebalance state;
- final state;
- metadata JSON parsing;
- Git blob identities;
- expected-state SHA-256.

No production implementation changed. Repository-wide pytest/Ruff was not rerun. Latest integrated executable evidence remains:

```text
99 passed in 1.01s
All checks passed!
```

This evidence predates the fixture-only Gate C work and is not presented as a fresh current-branch run.

### Documentation impact

Updated canonical pairs:
- `docs/data-flow.*`, section 27.10;
- `docs/validation.*`, section 37;
- `docs/migration/migration-map.*`, section 20.2-20.3;
- `docs/migration/legacy-inventory.*`.

Operational record:
- `docs/worklog/renewal-worklog.ko.md`.

### Compatibility

Gate C freezes observed behavior only. It does not yet approve the frozen behavior for renewal implementation.

### Risks / unknowns

- Cell-5 daily-std provenance remains unresolved.
- Negative residual KRW is frozen as observed behavior but not classified.
- Hard-coded 15.76-year CAGR remains frozen as source behavior but not classified.
- The second concrete portfolio path creates evidence for possible narrow reuse, but shared abstraction is not introduced before Gate D classification.

### Next action

Gate D에서 frozen semantics를 KEEP / REDESIGN / DROP / DEFER로 분류하고, fifth-slice와의 공통 accounting/rebalance 구조가 실제 shared abstraction을 정당화하는지 범위를 좁혀 판단한다.

### References

- Fixture: `tests/fixtures/usd_quant_inverse_volatility/expected_states.csv`.
- Metadata: `tests/fixtures/usd_quant_inverse_volatility/metadata.json`.
- Data flow: `docs/data-flow.*`, section 27.
- Validation: `docs/validation.*`, section 37.
- Migration map: `docs/migration/migration-map.*`, section 20.
- Git branch: `renewal/docs-reconciliation-risk-parity-gate-b`.


## WL-20260922-04 — Eleventh target Gate D migration classification

**Time:** 2026-09-22 21:54 KST  
**Status:** validated  
**Gate:** Gate D — Migration decision  

### Objective

Frozen Gate C evidence를 바탕으로 eleventh dynamic quant/USD allocation path의 financially material semantics를 KEEP / REDESIGN / DROP / DEFER로 분류하고, fifth-slice와 반복되는 accounting/rebalance structure의 shared-abstraction 범위를 결정한다.

### Evidence reviewed

- Legacy notebook code cell 8 and Gate B trace.
- Gate C 3,897-row expected state/weight oracle and metadata.
- Existing fifth-target Gate D classification and validated `usd_quant_50_50` implementation.
- Fifth-slice tests and normalized input/alignment contract.
- Legacy notebook breadth survey over cells 0, 6, 7, 8, and 10.

### Breadth survey result

- Cells 0/6/7/8 share a strong quant-driven monthly accounting skeleton:
  - monthly rebalance;
  - FX buy/sell arithmetic;
  - quant-sleeve rescaling;
  - current-close FX marking;
  - integer/truncation behavior.
- Cells 6/7 vary the monthly allocation policy with momentum-style weights.
- Cell 8 varies it with inverse volatility.
- Cell 10 adds materially different dollar market-timing state and therefore prevents claiming a universal accounting engine from this notebook family.

### Decisions

#### KEEP SEMANTICS / REIMPLEMENT

- previous-month adjacent return window on quant dates;
- same-date FX-close return sampling;
- reverse/current-first binary64 accumulation;
- population standard deviation;
- inverse-volatility weight formula;
- first-quant-row monthly rebalance;
- weight-before-trade ordering;
- pre-rebalance sleeve-value trade sizing;
- current-return + new-weight quant rescaling;
- exogenous archived TotalAsset quant sleeve;
- integer USD, fee 0.00175, int/ceil operation order;
- current-close FX marking;
- negative residual KRW for compatibility;
- explicit legacy 15.76-year CAGR reporting;
- source-derived daily population std;
- row state needed for regression localization.

#### REDESIGN

- notebook label `리스크패리티` -> explicit two-sleeve inverse-volatility naming;
- DateList/string/month slicing -> parsed date/window helpers;
- implicit empty/invalid volatility window failure -> explicit validation;
- `std_quant + std_fx == 0` -> explicit error;
- notebook/pandas source-loading boundary -> existing normalized typed input contract.

#### DROP

- cell-5 hard-coded daily std from the executable compatibility contract; retain only as metadata/docs evidence;
- unused random/NumPy/Matplotlib imports;
- dead TDC and reporting-only list state;
- print/plot/notebook side effects.

#### DEFER

- corrected/non-negative FX cash-transfer accounting;
- canonical calendar CAGR;
- generic portfolio/execution/rebalancing/FX-accounting engine;
- fifth/eleventh shared accounting-kernel extraction until the eleventh implementation passes Gate F.

### Shared-abstraction decision

Approved immediate reuse:
- fifth-slice normalized FX/quant input types/contracts;
- exact-date alignment semantics;
- shared final `running_peak_mdd`.

Not approved during initial Gate E:
- refactoring fifth-slice production core;
- generic/shared accounting kernel.

Rationale: a second concrete use is now present, but it is not yet a validated renewal implementation. Extracting the kernel before independent Gate E/F validation would make regression localization harder and risks encoding the fifth implementation's structure rather than only proven common semantics.

### Gate E acceptance direction

The next implementation should be target-specific:
- `src/stockexercise/usd_quant_inverse_volatility.py`;
- reuse existing normalized input contract;
- no generic `risk_parity` naming;
- focused tests for volatility/window/degenerate cases plus accounting branches;
- full 3,897-row regression against the frozen Gate C oracle;
- no fifth-slice refactor in the same change;
- abstraction review only after regression validation.

### Result

- PASS: Gate D complete.
- Migration boundary is explicit.
- Financial compatibility vs intentional structural redesign is separated.
- Shared abstraction is deliberately bounded and deferred to post-Gate-F review.
- Next active gate: Gate E.

### Validation

This Gate D task changed documentation/decisions only. No production executable code or test behavior was changed, so repository-wide pytest/Ruff was not rerun.

Latest integrated executable evidence remains:

```text
99 passed in 1.01s
All checks passed!
```

This is prior evidence and is not presented as a fresh Gate D run.

### Documentation impact

Updated:
- `docs/migration/migration-map.md` / `.ko.md`, section 20.4-20.6;
- `docs/backtest-assumptions.md` / `.ko.md`, section 23;
- `docs/data-flow.md` / `.ko.md`, section 27.11;
- `docs/worklog/renewal-worklog.ko.md`.

### Next action

Implement the target-specific inverse-volatility compatibility slice and regression tests under the approved Gate D boundary.

### References

- Branch: `renewal/docs-reconciliation-risk-parity-gate-b`.
- Gate C fixture: `tests/fixtures/usd_quant_inverse_volatility/expected_states.csv`.
- Gate C metadata: `tests/fixtures/usd_quant_inverse_volatility/metadata.json`.


## WL-20260922-05 — Eleventh target Gate E implementation

**Time:** 2026-09-22 22:08 KST  
**Status:** in progress — implementation complete / executable validation pending  
**Gate:** Gate E — Small implementation slice  

### Objective

Gate D에서 승인한 boundary 안에서 code cell 8의 dynamic quant/USD inverse-volatility compatibility path를 smallest coherent target-specific module로 구현하고, focused test와 full 3,897-row regression을 추가한다. Fifth-slice validated core는 같은 change에서 refactor하지 않는다.

### Starting point

User-local pre-Gate-E baseline:

```text
99 passed in 1.50s
All checks passed!
```

Gate D approved:
- inverse-volatility naming/policy;
- previous-month reverse/current-first binary64 window semantics;
- population std;
- legacy monthly accounting order;
- negative residual KRW compatibility;
- existing normalized input/alignment contract reuse;
- shared final running-peak MDD reuse;
- no shared accounting-kernel extraction before Gate F.

### Work performed

Added production module:
- `src/stockexercise/usd_quant_inverse_volatility.py`.

Implementation includes:
- explicit config and input validation;
- `FXRateRow` / `QuantEquityRow` reuse from fifth slice;
- exact-date FX alignment;
- previous-calendar-month adjacent quant-date return collection in source reverse order;
- same-date FX close return sampling;
- legacy-order population standard deviation;
- explicit all-zero-volatility rejection and one-zero-volatility allowance;
- inverse-volatility quant/FX weight calculation;
- source-order monthly USD buy/sell/rebalance accounting;
- integer USD holdings and source `int`/`ceil` semantics;
- negative residual KRW preservation;
- row state / running peak / worst MDD;
- explicit legacy CAGR;
- source-derived daily return population std;
- shared final `running_peak_mdd`.

Added focused tests:
- `tests/test_usd_quant_inverse_volatility.py`.

Focused coverage:
- population denominator and legacy accumulation helper;
- one-zero-volatility boundary;
- all-zero-volatility rejection;
- previous-month adjacent return membership/order;
- buy branch;
- sell branch;
- December→January month transition;
- missing FX date;
- non-finite quant input;
- negative residual compatibility;
- invalid initialization dates.

Added full regression:
- `tests/test_usd_quant_inverse_volatility_regression.py`.

Regression contract:
- all 3,897 frozen rows;
- exact Date/Event/WindowCount/USDTradeQty/integer and discrete state;
- binary64 QuantWeight/FXWeight/QuantStd/FXStd/ResidualKRW: `rel=0, abs=1e-9`;
- legacy CAGR and daily population std: `abs=1e-15`;
- cell-5 hard-coded daily std explicitly asserted not to be the acceptance target.

### Review / corrections during implementation

- Initial December→January focused test was redesigned to use contiguous December initialization dates so an unrelated earlier month gap could not become an extra rebalance.
- Initial style wrap accidentally inserted literal `\n` characters; connector-side inspection caught this before execution and the file was corrected.
- Regression comparison for initialization-row DMA/Asset was corrected to support the frozen float state on 2007-01-03.
- Final static inspection found:
  - no >100-char Python lines;
  - no literal `\n` artifacts;
  - no tabs;
  - no trailing whitespace.

### Diff isolation

Gate D head 대비 executable Gate E change before documentation updates:

```text
added:
src/stockexercise/usd_quant_inverse_volatility.py
tests/test_usd_quant_inverse_volatility.py
tests/test_usd_quant_inverse_volatility_regression.py

modified existing production core:
none
```

In particular, `src/stockexercise/usd_quant_50_50.py` was not changed.

### Validation

User-local pre-change baseline:

```text
99 passed in 1.50s
All checks passed!
```

Post-change connector-side static review: PASS.

Post-change executable status:

```text
focused pytest: NOT RUN
full pytest:    NOT RUN
Ruff:           NOT RUN
```

Reason: GitHub repository has no CI workflow exposed for remote execution. User-local validation is required before Gate E can be marked validated.

### Documentation impact

Updated:
- `docs/migration/migration-map.*`, section 20.7;
- `docs/data-flow.*`, section 27.12;
- `docs/validation.*`, section 38;
- this work log snapshot/entry.

### Compatibility

Intended compatibility boundary follows Gate D exactly. Final compatibility claim remains pending executable regression.

### Risks / unknowns

- Any user-local failure may reveal a narrow Python-vs-frozen-oracle mismatch.
- Binary64 tolerance is intentionally tight and predeclared; it must not be widened merely to pass.
- Shared accounting-kernel extraction remains deferred.

### Next action

User-local working branch에서 다음을 실행한다:

```bash
python -m pytest -q tests/test_usd_quant_inverse_volatility.py tests/test_usd_quant_inverse_volatility_regression.py
python -m pytest -q
python -m ruff check .
```

Exact output을 work log evidence로 받아 Gate E validation 및 Gate F로 진행한다.

### References

- Branch: `renewal/docs-reconciliation-risk-parity-gate-b`.
- Production: `src/stockexercise/usd_quant_inverse_volatility.py`.
- Focused test: `tests/test_usd_quant_inverse_volatility.py`.
- Regression: `tests/test_usd_quant_inverse_volatility_regression.py`.


## WL-20260922-06 — Eleventh target Gate E/F/G closure

**Time:** 2026-09-22 22:19 KST  
**Status:** validated  
**Gate:** Gate E / Gate F / Gate G closure  

### Objective

Initial Gate E implementation의 regression failure를 source arithmetic correction으로 해결하고, focused/full validation을 통과한 결과를 바탕으로 Gate F abstraction review와 Gate G documentation/handoff를 완료한다.

### Validation evidence

User-local post-fix focused target suite:

```text
13 passed in 0.35s
```

User-local complete repository validation:

```text
112 passed in 1.25s
```

Ruff:

```text
All checks passed!
```

### Failure/fix evidence

Initial focused regression:

```text
12 passed, 1 failed
2007-07-02 residual_krw
actual   -21637.722143382765
expected -21637.722143384628
```

Root cause:
- source trade arithmetic recomputes `1 - b`;
- initial renewal implementation reused stored `a`;
- mathematically equivalent expressions were not binary64-identical.

Fix:
- recompute `legacy_quant_weight = 1 - fx_weight` in rebalance trade arithmetic;
- frozen Gate C fixture unchanged;
- predeclared row tolerance `rel=0, abs=1e-9` unchanged.

### Gate F abstraction review

Validated fifth and eleventh renewal implementations were compared.

Shared evidence:
- row/input contracts;
- exact-date FX alignment;
- initialization and monthly-transition structure;
- integer USD / fee / current-close marking;
- quant-sleeve rescaling;
- shared final running-peak MDD.

Decision:
- KEEP shared row/input contracts;
- KEEP shared final MDD;
- KEEP LOCAL fifth/eleventh accounting loops;
- DEFER shared accounting/rebalancing kernel extraction.

Reason:
the observed `1 - b` binary64 dependency demonstrates that apparently common arithmetic can contain policy/source-specific operation-order semantics. A generic kernel now would reduce regression locality or require policy-specific hooks.

### Gate G documentation

Synchronized:
- README EN/KO;
- architecture EN/KO;
- data-flow EN/KO;
- validation EN/KO;
- backtest-assumptions EN/KO;
- legacy inventory EN/KO;
- migration map EN/KO;
- this operational work log.

### Result

- Gate E: PASS.
- Gate F: PASS.
- Gate G: COMPLETE.
- Eleventh slice: migrated / validated on working branch.
- Integration status: awaiting PR/review.
- No merge performed.

### Compatibility

Full 3,897-row source-derived state/weight regression passes under the frozen Gate C acceptance contract.

### Risks / unknowns

- corrected/non-negative FX cash accounting remains intentionally deferred;
- canonical calendar CAGR remains deferred;
- cell-5 hard-coded daily std remains secondary/unverifiable evidence;
- shared accounting-kernel extraction remains deferred.

### Next action

Review the branch diff. If the user approves PR creation, open a PR from `renewal/docs-reconciliation-risk-parity-gate-b` to `main`. Do not merge without explicit user approval.

### References

- Production: `src/stockexercise/usd_quant_inverse_volatility.py`.
- Full regression: `tests/test_usd_quant_inverse_volatility_regression.py`.
- Branch: `renewal/docs-reconciliation-risk-parity-gate-b`.


## WL-20260922-07 — PR #6 creation and review

**Time:** 2026-09-22 22:29 KST  
**Status:** validated  
**Gate:** post-Gate-G integration review  

### Objective

Eleventh-slice working branch를 `main` 대상으로 PR로 제출하고, merge 전에 PR 범위와 current-state documentation을 review한다.

### Work performed

- PR #6 created:
  - title: `renewal: migrate dynamic quant/USD inverse-volatility allocation`;
  - head: `renewal/docs-reconciliation-risk-parity-gate-b`;
  - base: `main`;
  - draft: false.
- PR creation-time diff:
  - 20 changed files;
  - executable/test/fixture area contains the new inverse-volatility module, two test modules, and two Gate C fixture files;
  - no open duplicate PR existed.
- GitHub reported the PR as mergeable.
- PR head exposes no automated check runs or commit statuses.
- Review found one stale current-state documentation issue:
  - README EN/KO lower validation summary still showed the tenth-slice `99 passed in 1.01s` as latest;
  - tenth-slice historical statement was reframed as historical;
  - current latest-validation block was corrected to `112 passed in 1.25s`.
- Canonical document scan found no remaining current-state `Gate G next`, Gate E pending, or current 99-pass markers.

### Review result

- Blocking code findings: none identified.
- Documentation finding: one stale current-summary issue, fixed.
- Mergeability: verified true at review time.
- Automated CI/check evidence: none available from GitHub.
- User-local validation remains the acceptance evidence:
  - focused `13 passed in 0.35s`;
  - complete repository `112 passed in 1.25s`;
  - Ruff `All checks passed!`.

### Result

PR #6 is open and reviewed. No merge performed.

### Next action

Merge only after explicit user approval, then verify `main` and record integration closure.


## WL-20260922-08 — PR #6 merge and main integration closure

**Time:** 2026-09-22 22:31 KST  
**Status:** validated  
**Gate:** post-Gate-G integration closure  

### Objective

PR #6을 `main`에 merge하고 actual merge commit / PR state / main integration을 검증한 뒤 current-state canonical documentation과 work log를 integration-complete 상태로 닫는다.

### Starting point

- PR #6 open and reviewed.
- Head: `f6bb746638fcb963ca057174bf50fbff164f2f36`.
- Base: `main@f9d1ceae2adca0779d800182f95b2a030d5074c2`.
- GitHub mergeability: clean / mergeable.
- User-local executable validation:
  - focused `13 passed in 0.35s`;
  - complete repository `112 passed in 1.25s`;
  - Ruff `All checks passed!`.

### Work performed

- Merged PR #6 with merge method `merge` and expected head SHA guard.
- GitHub returned merge commit:
  - `0a2b0b1a78f85c64425e33c2654b5aba12aec1a1`.
- Verified:
  - `refs/heads/main` moved to the merge commit immediately after merge;
  - PR #6 state became closed / merged;
  - PR #6 records the same merge commit.
- Audited current-state docs for pre-merge wording.
- Updated on `main`:
  - README EN/KO;
  - data-flow EN/KO;
  - legacy inventory EN/KO;
  - migration map EN/KO;
  - work log.
- Also corrected one pre-existing Korean tenth-target current-status line in data-flow from awaiting integration to integrated via PR #5.

### Result

- PASS: PR #6 merged.
- PASS: eleventh slice integrated into `main`.
- PASS: eleven migration slices are now complete through Gate G and integrated into `main`.
- PASS: current-state EN/KO documentation reflects integration.
- No branch deletion, force-push, or additional executable refactor performed.

### Validation

Merge/integration verification:

```text
PR #6 merged: true
merge commit: 0a2b0b1a78f85c64425e33c2654b5aba12aec1a1
```

Latest executable evidence:

```text
focused target suite: 13 passed in 0.35s
complete repository:  112 passed in 1.25s
Ruff:                 All checks passed!
```

No fresh executable run was performed after merge. The executable content merged is the same content covered by the user-local validation; subsequent `main` commits are documentation-only integration-closure updates.

### Documentation impact

Current-state integration updates applied to:
- `README.md` / `README.ko.md`;
- `docs/data-flow.md` / `docs/data-flow.ko.md`;
- `docs/migration/legacy-inventory.md` / `.ko.md`;
- `docs/migration/migration-map.md` / `.ko.md`;
- `docs/worklog/renewal-worklog.ko.md`.

### Compatibility

No executable semantics changed during post-merge documentation closure.

### Risks / unknowns

- corrected/non-negative FX accounting remains deferred;
- canonical calendar CAGR remains deferred;
- cell-5 hard-coded daily std remains secondary/unverifiable evidence;
- shared accounting/rebalancing kernel extraction remains deferred.

### Next action

Inspect remaining Gate A candidates and select the twelfth migration target.

### References

- PR #6.
- Merge commit: `0a2b0b1a78f85c64425e33c2654b5aba12aec1a1`.
- Eleventh production module: `src/stockexercise/usd_quant_inverse_volatility.py`.


## WL-20260922-09 — Twelfth target selection and Gate B trace

**Time:** 2026-09-22 22:38 KST  
**Status:** in progress — Gate B complete, Gate C pending  
**Gate:** Gate B — As-is behavior and data flow  

### Objective

열두 번째 migration target을 evidence에 기반해 확정하고 implementation 또는 abstraction 변경 전에 exact legacy input-to-output flow를 추적한다.

### Starting point

Eleven migration slices were complete through Gate G and integrated into `main`. No active target was selected. Fifth and eleventh targets already covered fixed 50:50 and inverse-volatility policies in the same USD/quant family, while shared accounting/rebalancing-kernel extraction remained deferred.

### Scope inspected

- legacy revision `7574aea6b09207b9704261338c3da10071d9cc95`
- `실험용/달러+퀀트 백테스트_코드만.ipynb` code cell 6 and cell-5 hard-coded summary
- source FX / quant-account input blobs
- locked fifth-slice normalized input fixtures
- current fifth/eleventh renewal modules and canonical migration/data-flow documentation

### Work performed

- Cell 6 `#동적자분`을 열두 번째 migration target으로 확정.
- Exact source/input identity와 initialization, monthly return, 1~12개월 cumulative-horizon score, endpoint cap, FX rebalance, quant rescaling, close marking, MDD/CAGR/std flow를 추적.
- Locked fifth-slice normalized input을 수정하지 않고 full source-derived replay 수행.
- Cell-5 hard-coded `dynamic` summary와 replay 결과 비교.
- EN/KO canonical data-flow, migration inventory, migration map과 work-log handoff 동기화.

### Result

VERIFIED:
- MomentumScore는 개별 월수익 부호 비율이 아니라 1~12개월 trailing cumulative gross-return horizon 12개의 `>= 1` flag 평균.
- First dynamic update: 2008-01-02.
- Replay: 3,897 rows; 189 month transitions; 178 dynamic updates; USD buy 126 / sell 63.
- Observed applied quant-weight range: 0.25 through 11/12.
- Raw score 0은 관찰되지 않아 `a = 1/12` endpoint는 historical path에서 미실행.
- Negative residual KRW first occurs on 2008-01-02 and occurs on 3,651 rows.
- Final Asset = `3,495,957,225`; legacy MDD = `-10.62%`.
- CAGR = `0.3093112519046879`; daily population std = `0.00625807662553407`.
- Both summary values exactly match the notebook cell-5 `dynamic` point.

Gate B is complete. Gate C has not started.

### Decisions

- USER-REQUESTED / EXECUTED: cell 6 `#동적자분`을 twelfth migration target으로 선정.
- No Gate D classification.
- No shared accounting/rebalancing kernel introduced or approved.
- Fifth-slice normalized inputs may be reused by stable identity for Gate C because cell 6 consumes the same exact source fields.

### Validation

- Exact legacy source/input Git blob identities verified.
- Full 3,897-row source-derived replay completed from locked normalized values.
- Hard-coded `dynamic` CAGR and daily population std both matched exactly.
- No repository code changed.
- Repository-wide pytest/Ruff NOT rerun because this Gate B step is documentation-only; latest executable evidence remains `112 passed in 1.25s` and Ruff PASS.

### Documentation impact

Updated:
- `docs/data-flow.md` / `docs/data-flow.ko.md`
- `docs/migration/legacy-inventory.md` / `.ko.md`
- `docs/migration/migration-map.md` / `.ko.md`
- `docs/worklog/renewal-worklog.ko.md`

No architecture change required yet: Gate B adds a third allocation-policy candidate but does not establish a validated shared accounting abstraction. No backtest-assumption or validation document change required yet because no renewal behavior or Gate C oracle has been approved/frozen.

### Compatibility

No production implementation change, regression-compatibility claim, fixture change, or tolerance change. Source-derived replay is Gate B evidence, not yet a locked Gate C oracle.

### Risks / unknowns

- Cell 6 has no stored row-level notebook output.
- Raw MomentumScore 0 / applied `a = 1/12` is unexercised by the observed historical path.
- Literal `1 - b` arithmetic may be binary64-sensitive; classification belongs to Gate D after Gate C.
- Shared accounting-kernel extraction remains premature until the twelfth path is frozen and validated.

### Next action

Create and verify `tests/fixtures/usd_quant_momentum_score/` Gate C metadata and source-derived expected-state oracle, reusing the locked fifth-slice normalized FX/quant inputs by stable identity.

### References

- Code: legacy notebook cell 6; `src/stockexercise/usd_quant_50_50.py`; `src/stockexercise/usd_quant_inverse_volatility.py`
- Tests: no twelfth-target test yet; reused input fixtures under `tests/fixtures/usd_quant_50_50/`
- Docs: `docs/data-flow.*`, `docs/migration/legacy-inventory.*`, `docs/migration/migration-map.*`, `docs/worklog/renewal-worklog.ko.md`
- Git: base `ee590587a8a7ccd33ae1bf6b755bd3ab67bf52f0`; legacy reference `7574aea6b09207b9704261338c3da10071d9cc95`


## WL-20260922-10 — Twelfth target Gate C baseline capture

**Time:** 2026-09-22 22:54 KST  
**Status:** validated  
**Gate:** Gate C — Baseline capture  

### Objective

Gate B의 cell 6 momentum-score quant/USD path를 deterministic source-derived row-level oracle로 freeze한다.

### Work performed

- Fifth-slice locked normalized FX/quant inputs를 identity로 재사용.
- 3,897-row oracle을 `tests/fixtures/usd_quant_momentum_score/expected_states.csv`에 freeze.
- `metadata.json`에 source/input/config/allocation contract/expected summary/comparison contract를 기록.
- Fixture SHA-256 helper를 standard `abc` vector로 검증한 뒤 unreferenced Git blob을 readback하여 row count, SHA-256, first/last dynamic row, final row를 재확인.
- Data-flow, validation, migration map, inventory EN/KO와 work log 동기화.

### Frozen identities

```text
expected_states.csv
rows    3897
blob    545515ad2ed99d1296e830bd678fe799a4655061
sha256  e4602e27ee68bb69aa29fe42b30acf75142abfd6ea5b6c06bf78c2080c34e2b8

metadata.json
blob    b1f7b68ead997769f5bd1073e51205266ac2e374
```

### Frozen result

189 rebalances, 178 dynamic updates, USD buy 126 / sell 63. First dynamic 2008-01-02; raw score 1 -> quant weight 11/12. Raw score 0 count 0. Final SMA 3,209,794,250; DMA 286,162,975; residual KRW -1,206,787.3002100151; USD holdings 203,015; Asset 3,495,957,225; running peak 3,868,929,250 on 2022-01-05; MDD -10.62%; CAGR 0.3093112519046879; daily population std 0.00625807662553407.

Cell-5 hard-coded `dynamic` CAGR/std가 모두 exact 일치한다.

### Result

- PASS: Gate C baseline captured and readback verified.
- COMPLETE: twelfth target Gate C.
- No production implementation change.
- Repository-wide pytest/Ruff not rerun; latest executable evidence remains prior eleven-slice `112 passed in 1.25s` / Ruff PASS.

### Risks / unknowns

Raw score 0 / applied 1/12 is source-defined but unexercised. Negative residual KRW, hard-coded 15.76-year CAGR, literal binary64 `1 - b` arithmetic remain classification items. Shared accounting kernel remains deferred.

### Next action

Gate D에서 frozen semantics를 KEEP SEMANTICS / KEEP WITH FIX / REDESIGN / DROP / DEFER로 분류하고 narrow shared-accounting boundary를 검토한다.


## WL-20260923-01 — Twelfth target Gate D migration classification

**Time:** 2026-09-23 20:11 KST  
**Status:** validated  
**Gate:** Gate D — Migration decision  

### Objective

Frozen Gate C evidence를 기반으로 cell 6 momentum-score quant/USD path의 financially material semantics를 KEEP / REDESIGN / DROP / DEFER로 분류하고, fifth/eleventh/twelfth 세 allocation-policy case가 shared accounting/rebalancing abstraction을 정당화하는지 검증한다.

### Evidence reviewed

- Legacy notebook cells 0, 6, 7, 8, 10.
- Twelfth Gate B trace and Gate C 3,897-row oracle/metadata.
- Existing fifth and eleventh Gate D classifications and validated production cores.
- Existing architecture decision that deferred accounting extraction until preferably a third validated allocation-policy implementation.

### Classification result

KEEP SEMANTICS / REIMPLEMENT:
- monthly quant gross-return construction;
- <12-observation 50:50 warm-up;
- current-first 1..12 cumulative-horizon products;
- cumulative >= 1 flags;
- raw MomentumScore average;
- raw-score endpoint mappings including source-defined 0 -> 1/12 and exercised 1 -> 11/12;
- monthly rebalance timing and order;
- source binary64 arithmetic including trade-side `1 - b`;
- integer USD / fee / int / ceil / current-close mark;
- archived TotalAsset quant rescaling;
- negative residual KRW compatibility behavior;
- explicit legacy CAGR and daily population std;
- shared final running-peak MDD after regression.

REDESIGN:
- machine-specific paths / pandas notebook I/O;
- generic `동적자분` naming;
- string-sliced month mechanics.

DROP:
- dead `TDC`;
- unused random/NumPy/Matplotlib imports;
- print/plot side effects;
- unused annual earning-rate mean/std bookkeeping.

DEFER:
- corrected/non-negative FX accounting;
- canonical calendar CAGR;
- generic project-wide portfolio/execution engine.

No KEEP WITH FIX financial classification is made.

### Shared-abstraction experiment

A diagnostic common accounting transition was evaluated against all three frozen paths.

Method:
- treat monthly target quant weight as allocation-policy output;
- use common dynamic-form accounting arithmetic with `b = 1 - a` and trade-side `legacy_quant_weight = 1 - b`;
- for fifth, supply constant 0.5;
- for eleventh/twelfth, supply each frozen row's quant weight.

Result:

```text
fifth:    3897 rows, 0 mismatches
eleventh: 3897 rows, 0 mismatches
twelfth:  3897 rows, 0 mismatches
```

Compared fields: Event, USDTradeQty, SMA, DMA, ResidualKRW, USDHoldings, Asset.

The fifth source-specialized half-difference formula is empirically binary64-identical to the common dynamic form over the complete frozen fifth oracle.

### Architecture decision

Evidence is sufficient to approve a narrow quant/USD-family accounting transition as a refactor candidate. Allocation-policy generation remains outside the boundary. Extraction is postponed until the twelfth target passes Gate E/F regression, then must be a separate change with all three frozen oracles as simultaneous acceptance evidence.

### Gate E acceptance direction

- Add a named target-specific `usd_quant_momentum_score` module.
- Reuse existing typed input/alignment contracts.
- Do not refactor fifth/eleventh production loops in initial Gate E.
- Add focused raw-score 0/1, mixed-score, warm-up, horizon-order, buy/sell, negative-residual, invalid-input, and month-transition tests.
- Add full 3,897-row regression against the frozen twelfth oracle.
- Declare tight binary64 tolerance before executable regression and do not widen merely to pass.
- Run focused tests, complete pytest, and Ruff before Gate F.

### Result

- PASS: Gate D classification complete.
- PASS: shared abstraction evidence review complete.
- APPROVED: narrow quant/USD accounting-kernel candidate.
- DEFERRED: actual extraction until post-twelfth Gate F.
- No production code or frozen fixture changed.

### Next action

Implement the smallest target-specific Gate E momentum-score compatibility slice.


## WL-20260923-02 — Twelfth target Gate E implementation

**Time:** 2026-09-23 21:17 KST  
**Status:** in progress — implementation complete, executable validation pending  
**Gate:** Gate E — Smallest coherent implementation  

### Objective

Gate D에서 승인한 momentum-score compatibility boundary를 target-specific module로 구현하고 focused/full regression tests를 추가하되 fifth/eleventh accounting loop와 shared-kernel refactor는 분리한다.

### Work performed

- Added `src/stockexercise/usd_quant_momentum_score.py`.
- Added `tests/test_usd_quant_momentum_score.py`.
- Added `tests/test_usd_quant_momentum_score_regression.py`.
- Reused existing typed FX/quant/event contracts and shared final MDD.
- Implemented monthly gross-return history, current-first 1..12 cumulative horizon flags, raw score, endpoint mappings, warm-up, and legacy monthly accounting.
- Preserved trade-side `1 - b` recomputation and binary64 order.
- Implemented source-form daily population std including the initial zero return.
- Left fifth/eleventh production modules unchanged.
- Did not extract shared accounting kernel.

### Test contract

Focused tests cover:
- raw score 0 -> 1/12;
- raw score 1 -> 11/12;
- current-first horizon accumulation;
- <12 rejection helper boundary;
- source initial-zero-return daily std;
- frozen initialization;
- warm-up behavior;
- buy and sell branches;
- negative residual KRW;
- December->January;
- missing FX;
- non-finite input;
- invalid initialization dates.

Full regression covers all 3,897 Gate C rows and final metadata summary.

Predeclared tolerances:

```text
score/weight: abs=1e-15
DMA/residual/Asset: abs=1e-9
CAGR/daily std: abs=1e-15
```

### Validation performed

PASS:
- Python syntax compilation of module;
- Python syntax compilation of focused/regression tests;
- direct focused Python sanity for key policy/accounting boundaries.

NOT RUN:
- focused pytest command;
- complete repository pytest;
- Ruff.

The sandbox does not have Ruff installed, and this environment does not expose repository CI execution. Therefore Gate E executable acceptance remains pending rather than inferred from static checks.

### Result

- Gate E code/test implementation: COMPLETE.
- Executable validation: PENDING.
- Frozen fixture: unchanged.
- Fifth/eleventh production code: unchanged.
- Shared-kernel extraction: deferred per Gate D.

### Next action

Run the focused twelfth pytest modules, then complete repository pytest and Ruff locally; provide exact outputs for Gate E acceptance/Gate F.


## WL-20260923-03 — Twelfth target Gate E acceptance and Gate F validation

**Time:** 2026-09-23 21:26 KST  
**Status:** validated  
**Gate:** Gate E acceptance / Gate F validation  

### Validation evidence

USER-VERIFIED:

```text
python -m pytest -q tests/test_usd_quant_momentum_score.py tests/test_usd_quant_momentum_score_regression.py
15 passed in 0.72s

python -m pytest -q
127 passed in 3.23s

python -m ruff check .
All checks passed!
```

### Acceptance result

- PASS: focused policy/accounting tests.
- PASS: full 3,897-row Gate C regression.
- PASS: complete repository regression.
- PASS: Ruff.
- Gate C fixture unchanged.
- Predeclared tolerances unchanged:
  - score/weight abs=1e-15;
  - other binary64 row fields abs=1e-9;
  - CAGR/daily std abs=1e-15.
- No post-run production correction required.

### Gate F abstraction review

The Gate D sequencing condition is satisfied: the third allocation-policy implementation is regression-validated.

Decision:
- KEEP momentum policy target-local.
- KEEP existing typed input/alignment contracts and shared final MDD.
- KEEP narrow quant/USD accounting-kernel candidate approved.
- DO NOT extract it inside twelfth migration closure.
- Schedule extraction as a separate behavior-preserving refactor using fifth/eleventh/twelfth frozen oracles simultaneously.
- DO NOT broaden to a generic project-wide portfolio/rebalancing engine.

### Result

- Gate E: PASS / complete.
- Gate F: PASS / complete.
- Gate G: next.
- Twelfth implementation is executable-compatible with the frozen source-derived baseline.
- Fifth/eleventh production modules remain unchanged.

### Next action

Complete Gate G documentation/handoff and prepare integration review. No merge without explicit user approval.


## WL-20260923-04 — Twelfth target Gate G documentation and handoff closure

**Time:** 2026-09-23 21:26 KST  
**Status:** validated  
**Gate:** Gate G — Documentation and handoff  

### Objective

Twelfth momentum-score quant/USD slice의 canonical documentation과 handoff를 executable state에 맞게 동기화하고 integration review-ready 상태로 닫는다.

### Documentation synchronized

- `README.md` / `README.ko.md`
- `docs/architecture.md` / `docs/architecture.ko.md`
- `docs/data-flow.md` / `docs/data-flow.ko.md`
- `docs/backtest-assumptions.md` / `docs/backtest-assumptions.ko.md`
- `docs/validation.md` / `docs/validation.ko.md`
- `docs/migration/legacy-inventory.md` / `docs/migration/legacy-inventory.ko.md`
- `docs/migration/migration-map.md` / `docs/migration/migration-map.ko.md`
- `docs/worklog/renewal-worklog.ko.md`

### Gate G decisions

- README current state: eleven slices integrated to `main`; twelfth complete through Gate G on working branch and pending integration.
- Current validation: focused `15 passed in 0.72s`, full `127 passed in 3.23s`, Ruff PASS.
- Twelfth approved compatibility assumptions are recorded in backtest-assumptions EN/KO.
- No new intentional incompatibility or verified legacy-defect correction was introduced; no new `legacy-deviations` document is required.
- Corrected/non-negative FX accounting and canonical calendar CAGR remain deferred.
- Narrow shared quant/USD accounting extraction remains a separate post-twelfth behavior-preserving refactor.

### Result

- PASS: Gate G documentation/handoff complete.
- PASS: twelfth migration slice complete through Gates A-G.
- Integration review remains before merge.
- Merge not performed.

### Next action

Review branch diff against `main`; if clean, open PR and leave merge pending explicit user approval.


## WL-20260923-05 — Twelfth integration review and PR #7

**Time:** 2026-09-23 21:26 KST  
**Status:** validated — PR open, merge pending  
**Gate:** post-Gate-G integration review  

### Work performed

- Opened PR #7 against `main`.
- Reviewed PR changed-file scope.
- Confirmed fifth/eleventh production accounting modules are unchanged.
- Confirmed GitHub reports `mergeable=true`.
- Checked commit status endpoint: `total_count=0`, so no automated CI evidence is exposed.
- Added PR review summary comment.

### Validation evidence

- USER-VERIFIED focused: `15 passed in 0.72s`.
- USER-VERIFIED full repository: `127 passed in 3.23s`.
- USER-VERIFIED Ruff: `All checks passed!`.

### Result

- No blocking integration findings.
- PR #7 is review-ready.
- Merge not performed.

### Next action

Await explicit user approval before merging PR #7.


## WL-20260923-06 — PR #7 merge and twelfth main integration closure

**Time:** 2026-09-23 21:26 KST  
**Status:** validated / integrated  
**Gate:** post-Gate-G integration closure  

### User authorization

USER-REQUESTED: merge PR #7.

### Merge result

- PR #7: `renewal: migrate momentum-score quant/USD allocation`.
- Expected head before merge: `727a508f52ca90e5c4d06ad537b891d7c80400fa`.
- GitHub pre-merge state: open, non-draft, mergeable, base `main`.
- Merge method: merge commit.
- Result: merged successfully.
- Merge commit: `63efd6257fc385aa57a454f1ddbdbbf0864c9d83`.

### Post-merge synchronization

Current-state documentation on `main` updated to reflect:
- twelve slices complete through Gate G and integrated;
- twelfth slice integrated via PR #7;
- current validation `127 passed in 3.23s`, Ruff PASS;
- migration inventory status `migrated / validated`;
- migration map Gate G integrated state;
- no active migration target.

Updated current-state files:
- `README.md` / `README.ko.md`;
- `docs/data-flow.md` / `docs/data-flow.ko.md`;
- `docs/migration/legacy-inventory.md` / `.ko.md`;
- `docs/migration/migration-map.md` / `.ko.md`;
- `docs/worklog/renewal-worklog.ko.md`.

### Validation interpretation

No fresh executable test run was performed after merge because executable content is the exact PR content already covered by USER-VERIFIED focused/full pytest and Ruff evidence. Post-merge changes are documentation-only.

Latest executable acceptance remains:

```text
focused target: 15 passed in 0.72s
full repository: 127 passed in 3.23s
Ruff: All checks passed!
```

### Result

- COMPLETE: twelfth migration slice integrated into `main`.
- COMPLETE: post-merge current-state docs synchronized.
- No executable semantics changed after acceptance.

### Next action

Inspect remaining Gate A candidates and select the thirteenth migration target, unless the separately approved narrow quant/USD accounting-kernel refactor is prioritized first.


## WL-20260923-07 — Shared quant/USD accounting-kernel refactor implementation

**Time:** 2026-09-23 22:03 KST  
**Status:** implemented — executable validation pending  
**Gate:** separate behavior-preserving refactor  

### Objective

Gate D/F에서 승인된 fifth/eleventh/twelfth narrow quant/USD accounting transition을 실제 shared module로 추출하되 세 frozen behavior를 동시에 보존한다.

### Scope

Changed executable scope:
- new `src/stockexercise/usd_quant_accounting.py`;
- refactor `src/stockexercise/usd_quant_50_50.py`;
- refactor `src/stockexercise/usd_quant_inverse_volatility.py`;
- refactor `src/stockexercise/usd_quant_momentum_score.py`;
- new `tests/test_usd_quant_accounting.py`;
- new `tests/test_usd_quant_accounting_refactor_regression.py`.

### Boundary implemented

Shared:
- initial two-sleeve accounting state;
- second-row USD purchase/close mark;
- monthly buy/sell rebalance;
- literal `b = 1 - a` and trade-side `1 - b`;
- fee, integer USD, `int`/`ceil`, residual KRW;
- intra-month quant rescaling and FX-close marking.

Kept target-specific:
- fixed / inverse-volatility / momentum-score allocation policy;
- inverse-volatility history/statistics;
- momentum monthly-return/horizon state;
- public row/result types and result metrics;
- corrected accounting / canonical CAGR decisions.

### Compatibility safeguards

- Fifth caller supplies second-row quant SMA as archived `TotalAsset`.
- Eleventh/twelfth callers supply `2 * TotalAsset * quant_weight`.
- Shared rebalance recomputes `legacy_quant_weight = 1 - fx_weight` rather than substituting the caller's target weight.
- Existing frozen fixtures are unchanged.

### Test additions

Direct kernel unit tests cover:
- initial state;
- buy rebalance;
- sell rebalance;
- intra-month marking;
- uninitialized mark failure.

All-three refactor regression:
- same locked FX/quant input;
- fifth, eleventh, twelfth runner;
- each full 3,897-row frozen oracle;
- exact comparison of Date, Event, USDTradeQty, SMA, DMA, ResidualKRW, USDHoldings, Asset.

### Validation status

NOT RUN in this environment:
- refactor-specific pytest;
- complete repository pytest;
- Ruff.

Reason: private GitHub repository cannot be checked out because outbound network access is unavailable.

### Required next validation

```text
python -m pytest -q tests/test_usd_quant_accounting.py tests/test_usd_quant_accounting_refactor_regression.py tests/test_usd_quant_50_50_regression.py tests/test_usd_quant_inverse_volatility_regression.py tests/test_usd_quant_momentum_score_regression.py
python -m pytest -q
python -m ruff check .
```

### Result

- IMPLEMENTED: narrow shared accounting kernel.
- IMPLEMENTED: simultaneous three-oracle acceptance test.
- PENDING: executable validation.
- No PR opened yet.

### Next action

Run the three validation commands locally and report exact outputs.


## WL-20260923-08 — Shared accounting refactor initial validation failure analysis

**Time:** 2026-09-23 22:11 KST  
**Status:** corrected — executable retry pending  
**Gate:** separate behavior-preserving refactor validation  

### User-local evidence

```text
refactor-specific selection:
3 failed, 10 passed in 1.38s

complete repository:
3 failed, 132 passed in 2.32s

Ruff:
UP035 typing.Callable -> collections.abc.Callable
```

### Failure localization

All three pytest failures were in the newly added synthetic kernel unit tests.

Observed kernel values:
- buy branch SMA: 40;
- sell branch SMA: 160;
- post-mark SMA: 44.

These values are correct for the synthetic state that the test had actually built because:
- FX initialization set `sma=500`;
- helper did not run an intra-month mark;
- therefore `sma_end_of_month` remained 500;
- rebalance formula correctly used `quant_total_asset / sma_end_of_month`.

The intended expectation 200/800/220 assumed `sma_end_of_month=100`, which requires the source-like intra-month update that the helper had omitted.

### Correction

- Added one `mark_accounting_state(... quant_total_asset=100 ...)` in the helper before first rebalance.
- Changed `Callable` import to `collections.abc`.
- Did not change production kernel code.
- Did not change any strategy runner.
- Did not change frozen fixture or tolerance.

### Interpretation

This is a test-precondition/lint defect, not evidence of frozen-oracle behavior drift. The reported run did not show failures in the existing fifth/eleventh/twelfth regression tests.

### Next action

Pull latest branch and rerun:

```text
python -m pytest -q tests/test_usd_quant_accounting.py tests/test_usd_quant_accounting_refactor_regression.py tests/test_usd_quant_50_50_regression.py tests/test_usd_quant_inverse_volatility_regression.py tests/test_usd_quant_momentum_score_regression.py
python -m pytest -q
python -m ruff check .
```


## WL-20260923-09 — Shared accounting refactor executable acceptance

**Time:** 2026-09-23 22:18 KST  
**Status:** validated  
**Gate:** separate behavior-preserving refactor validation  

### User-local evidence

```text
refactor-specific + fifth/eleventh/twelfth regression selection:
13 passed in 1.24s

complete repository:
135 passed in 1.96s

Ruff:
All checks passed!
```

### Acceptance interpretation

- Direct shared-kernel unit tests PASS.
- All-three frozen-oracle accounting regression PASS.
- Existing fifth / eleventh / twelfth strategy regressions PASS.
- Complete repository suite PASS.
- Ruff PASS.
- Frozen fixtures unchanged.
- Existing acceptance tolerances unchanged.
- No production code correction after initial failed validation.
- Initial failure correction was limited to synthetic test setup and lint import.

### Architecture result

The narrow quant/USD accounting candidate is now implemented and executable-validated as `stockexercise.usd_quant_accounting`.

Shared:
- initial two-sleeve monetary state;
- second-row USD purchase;
- monthly buy/sell transition;
- source binary64 `b = 1 - a` / trade-side `1 - b`;
- fee / integer USD / int / ceil / residual KRW;
- intra-month quant rescaling and FX-close mark.

Not shared:
- allocation policy;
- policy-specific history/statistics;
- corrected cash accounting;
- canonical CAGR;
- generic project-wide execution semantics.

### Result

- PASS: behavior-preserving refactor acceptance.
- Ready for PR/integration review.
- Merge not authorized yet.

### Next action

Review diff against `main`; if clean, open PR and leave merge pending explicit user approval.


## WL-20260923-10 — Shared accounting refactor PR #8 integration review

**Time:** 2026-09-23 22:18 KST  
**Status:** validated — PR open, merge pending  
**Gate:** post-validation integration review  

### Work performed

- Opened PR #8 against `main`.
- Reviewed PR changed-file scope.
- Confirmed shared-accounting extraction remains narrow.
- Confirmed allocation-policy logic remains strategy-local.
- Confirmed corrected accounting/canonical CAGR/generic execution remain excluded.
- Confirmed GitHub reports `mergeable=true`.
- Checked commit status endpoint: `total_count=0`.
- Added PR integration-review summary comment.

### Validation evidence

USER-VERIFIED:

```text
selected refactor + fifth/eleventh/twelfth regressions:
13 passed in 1.24s

complete repository:
135 passed in 1.96s

Ruff:
All checks passed!
```

### Result

- No blocking code/regression/documentation findings.
- PR #8 is review-ready.
- Merge not performed.

### Next action

Await explicit user approval before merging PR #8.


## WL-20260923-11 — PR #8 merge and shared-accounting main integration closure

**Time:** 2026-09-23 22:18 KST  
**Status:** validated / integrated  
**Gate:** post-validation integration closure  

### User authorization

USER-REQUESTED: merge PR #8.

### Merge result

- PR #8: `refactor: extract shared quant/USD accounting kernel`.
- Expected head before merge: `329f8302510dc4f019f81b03ca7698db5a159036`.
- Pre-merge state: open, non-draft, mergeable, base `main`.
- Merge method: merge commit.
- Result: merged successfully.
- Merge commit: `6ebaf4c983b4ca210b6b1fe88e2840cc8b0108a9`.

### Post-merge state

- Shared `usd_quant_accounting` kernel is integrated into `main`.
- Fifth/eleventh/twelfth monetary transitions now use the validated shared boundary.
- Allocation policies remain target-specific.
- Frozen fixtures and tolerances remain unchanged.
- No executable code changes after merge.
- Post-merge changes are documentation synchronization only.

### Latest executable evidence

```text
selected refactor + fifth/eleventh/twelfth regressions:
13 passed in 1.24s

complete repository:
135 passed in 1.96s

Ruff:
All checks passed!
```

### Result

- COMPLETE: behavior-preserving shared-accounting refactor integrated into `main`.
- No active refactor or migration target.

### Next action

Inspect remaining Gate A candidates and select the thirteenth migration target.

## WL-20260923-12 — Post-PR #8 canonical documentation reconciliation

**Time:** 2026-09-23 22:33 KST  
**Status:** validated  
**Gate:** Gate G — Documentation and handoff

### Objective

PR #8 merge 이후 executable repository state와 canonical current-state 문서 사이에 남아 있던 stale summary를 제거하고 README, validation, migration-map EN/KO와 handoff snapshot을 실제 `main` 상태에 맞춰 동기화한다.

### Starting point

- VERIFIED: PR #8 shared quant/USD accounting-kernel refactor는 merge commit `6ebaf4c983b4ca210b6b1fe88e2840cc8b0108a9`로 `main`에 이미 통합되어 있었다.
- VERIFIED: latest executable acceptance는 selected regression `13 passed in 1.24s`, complete repository `135 passed in 1.96s`, Ruff `All checks passed!`였다.
- STALE: README EN/KO current summary는 complete repository `127 passed in 3.23s`와 accounting kernel 미추출 상태를 아직 표시하고 있었다.
- STALE: validation EN/KO 상단 current summary는 eleventh-slice 시점 `112 passed in 1.25s`를 latest validation으로 표시하고 있었다.
- STALE: migration-map EN/KO는 PR #7 main integration에서 끝나 PR #8 refactor validation/integration closure가 canonical status map에 없었다.
- VERIFIED: architecture EN/KO와 validation 후반부는 이미 PR #8 shared-kernel state와 `135 passed` evidence를 포함하고 있었다.

### Scope inspected

- `README.md`
- `README.ko.md`
- `docs/validation.md`
- `docs/validation.ko.md`
- `docs/migration/migration-map.md`
- `docs/migration/migration-map.ko.md`
- `docs/architecture.md`
- `docs/architecture.ko.md`
- `docs/worklog/renewal-worklog.ko.md`
- PR #8 / merge commit `6ebaf4c983b4ca210b6b1fe88e2840cc8b0108a9`

### Work performed

- README EN/KO current validation을 `135 passed in 1.96s` / Ruff PASS로 갱신했다.
- README EN/KO에 `stockexercise.usd_quant_accounting`이 fifth/eleventh/twelfth runner의 validated shared monetary transition으로 integrated되었음을 반영했다.
- README current architecture diagram에 quant/USD family runner -> shared accounting kernel boundary를 추가했다.
- Validation EN/KO 상단 latest validation summary를 PR #8 acceptance 기준으로 갱신했다.
- Migration-map EN/KO에 section 22를 추가하여 shared-kernel implementation scope, non-shared/deferred boundary, initial test-precondition correction, final acceptance, PR #8 merge 및 current status를 기록했다.
- Current Handoff Snapshot을 canonical documentation reconciliation 완료 상태로 갱신했다.

### Result

- VERIFIED: working branch에서 PR #8 이후 current-state documentation gap이 제거되었다.
- VERIFIED: working branch의 README / validation / migration-map EN/KO가 shared accounting kernel의 implemented / validated / integrated 상태와 동일한 latest validation evidence를 가리킨다.
- PENDING: 이 reconciliation branch의 `main` integration.
- VERIFIED: historical PR #7 / Gate E/F 기록은 당시 시점 기록으로 보존하고, PR #8 결과는 후속 current-state/refactor section으로 추가했다.
- 코드, test, fixture, tolerance는 변경하지 않았다.

### Decisions

None.  
이번 작업은 이미 승인·통합된 PR #8 상태를 canonical documentation과 handoff에 반영한 reconciliation이며 새로운 migration semantics 또는 architecture decision을 도입하지 않는다.

### Validation

Documentation consistency review:

- README EN/KO current validation: `135 passed in 1.96s`, Ruff PASS.
- Validation EN/KO current summary: same evidence.
- Migration-map EN/KO section 22: PR #8 merge commit 및 shared/non-shared boundary semantic alignment 확인.
- README EN/KO shared-kernel architecture wording semantic alignment 확인.
- Historical twelfth-slice `127 passed in 3.23s` 기록은 historical evidence로 유지.
- Executable tests: NOT RUN — documentation-only reconciliation이며 executable code 변경 없음.

### Documentation impact

Updated canonical pairs:

- `README.md` / `README.ko.md`
- `docs/validation.md` / `docs/validation.ko.md`
- `docs/migration/migration-map.md` / `docs/migration/migration-map.ko.md`

Updated operational record:

- `docs/worklog/renewal-worklog.ko.md`

No architecture/data-flow/backtest-assumption fact changed beyond state already recorded there, so no additional canonical document change was required.

### Compatibility

- Executable code change: none.
- Financial/backtest behavior change: none.
- Frozen fixture/tolerance change: none.
- Existing PR #8 regression compatibility claim unchanged.

### Risks / unknowns

- No thirteenth migration target has been selected.
- Corrected/non-negative FX accounting and canonical calendar CAGR remain deferred.
- Historical `renewal/domestic-factor-ranking-gate-b` work remains a separate candidate workstream and is not resumed by this documentation task.

### Next action

Inspect remaining Gate A candidates and select the thirteenth migration target.

### References

- Code: `src/stockexercise/usd_quant_accounting.py`; fifth/eleventh/twelfth quant/USD runners
- Tests: `tests/test_usd_quant_accounting.py`; `tests/test_usd_quant_accounting_refactor_regression.py`; existing fifth/eleventh/twelfth regressions
- Docs: README EN/KO; validation EN/KO; migration-map EN/KO; architecture EN/KO
- Git: PR #8; merge commit `6ebaf4c983b4ca210b6b1fe88e2840cc8b0108a9`; reconciliation branch `renewal/docs-pr8-reconciliation`

## WL-20260923-13 — PR #9 documentation reconciliation integration closure

**Time:** 2026-09-23 22:55 KST  
**Status:** validated / integrated  
**Gate:** post-Gate-G integration closure

### User authorization

USER-REQUESTED: perform integration review and merge the documentation reconciliation branch into `main`.

### Integration review

Reviewed PR #9 `docs: reconcile canonical state after PR 8`.

Verified before merge:

- branch `renewal/docs-pr8-reconciliation` was 0 commits behind `main`;
- changed-file scope was exactly 7 documentation/work-log files;
- no executable code, tests, fixtures, or tolerances changed;
- README EN/KO current-state wording agreed on PR #8 shared-kernel integration and `135 passed in 1.96s`;
- validation EN/KO top summary agreed on the same latest executable evidence;
- migration-map EN/KO both contained section 22 with aligned shared/non-shared/deferred boundaries;
- historical PR #8 work-log next action was preserved after correcting an integration-review finding;
- GitHub reported the PR mergeable.

No blocking integration finding remained.

### Merge result

- PR #9: `docs: reconcile canonical state after PR 8`.
- Head before merge: `078033bf18f1540bf6804c114f50d1e37b7edb4f`.
- Base: `main`.
- Merge method: merge commit.
- Result: merged successfully.
- Merge commit: `ed63ea5d3de1f92f333e46a8bf32d6382eb3a51b`.

### Validation interpretation

No executable test run was performed for PR #9 because the change was documentation/work-log only.

Latest executable evidence remains:

```text
selected refactor + fifth/eleventh/twelfth regressions: 13 passed in 1.24s
complete repository: 135 passed in 1.96s
Ruff: All checks passed!
```

### Result

- COMPLETE: post-PR #8 canonical documentation reconciliation integrated into `main`.
- COMPLETE: Current Handoff Snapshot synchronized to the integrated state.
- No active migration/refactor/documentation task remains.

### Next action

Inspect remaining Gate A candidates and select the thirteenth migration target.

### References

- Git: PR #9; merge commit `ed63ea5d3de1f92f333e46a8bf32d6382eb3a51b`
- Prior implementation merge: PR #8; `6ebaf4c983b4ca210b6b1fe88e2840cc8b0108a9`
- Docs: README EN/KO; validation EN/KO; migration-map EN/KO

## WL-20260928-01 — Remaining legacy reclassification and thirteenth-target selection

**Time:** 2026-09-28 21:34 KST  
**Status:** in progress  
**Gate:** Gate A — Inventory / target selection  

### Objective

Twelve integrated migration slices 이후 remaining legacy backlog를 file-by-file queue가 아니라 semantic family 단위로 다시 분류하고, 현재 canonical `main`을 기준으로 13번째 migration target과 다음 Gate B handoff를 확정한다.

### Scope inspected

- archived legacy Git tree 전체 267 blobs
- source-bearing candidate 125 artifacts
- data/result/output candidate 141 artifacts
- 기존 inventory에 기록된 local-only `코스피 코스닥 정보/` 약 428.76 MB archive
- latest domestic acquisition representatives
- quant/USD remaining policy cells
- volatility-breakout helper family
- crypto/TradingView/Pine family
- portfolio optimizer
- exact duplicate Git blobs
- historical/tooling/generated/scratch groups

### Evidence

- exact duplicate Git blobs가 여러 pair에서 확인됨.
- domestic factor-ranking family는 composite/simple-factor/backtest/direct-investment/factor-analysis artifact가 고정 blob identity로 연결됨.
- quant/USD notebook에는 기존 5/11/12번째 slice 외에 weighted-momentum/WMA와 dollar-market-timing semantics가 남아 있음.
- portfolio optimizer는 source가 존재하지만 unseeded random search를 사용함.
- Pine v5 strategy는 명시적 source가 있으나 lower-timeframe archived baseline이 미확인임.
- 최신 domestic acquisition 대표본은 point-in-time/data-lineage 검토 가치가 남아 있음.

### Decision

Gate A candidate labels:

```text
MIGRATE / INSPECT / ARCHIVE / DROP-CANDIDATE
```

이 label들은 Gate D의 formal migration classification과 분리한다.

13번째 migration target:

```text
domestic-equity cross-sectional factor ranking / stock selection
```

Working branch:

```text
renewal/domestic-factor-ranking-gate-b-v2
```

기존 `renewal/domestic-factor-ranking-gate-b`는 현재 main과 크게 diverge되어 있어 historical evidence로만 사용한다.

### Validation

- documentation-only change
- production code: unchanged
- fixtures/tests: unchanged
- legacy repository: unchanged
- no deletion or formal Gate D DROP decision performed

### Next action

Historical branch의 verified artifact evidence를 current canonical state와 reconcile하고, fixed legacy artifacts에서 factor-input -> filtering/ranking -> selected-stock identifier의 첫 reproducible path를 Gate B로 추적한다.

### References

- renewal base: `main@02d7a1f1700397aec881539861b89f9a1a8c7234`
- legacy: `7574aea6b09207b9704261338c3da10071d9cc95`
- canonical inventory: section 11
- migration map: section 23
- historical evidence branch: `renewal/domestic-factor-ranking-gate-b`

## WL-20260928-02 — Thirteenth-target Gate B textual source trace

**Time:** 2026-09-28 21:34 KST  
**Status:** in progress  
**Gate:** Gate B — As-is behavior and data flow  

### Objective

Binary workbook을 임의 해석하기 전에 surrounding textual evidence와 current renewal factor contract를 연결하여 ranking variant를 분리하고 verified/unresolved boundary를 고정한다.

### Verified findings

- 13번째 target은 factor calculation downstream에서 시작한다.
- GP/A composite strategy의 factor direction/filter evidence가 존재한다.
- 별도 weighted-rank formula가 존재한다: `PSR*5 + PCR*4 + PER*3 + PBR*2 + ROE` rank-direction 조합.
- Simple PER path에는 top-20 membership과 annual January refresh가 명시되어 있다.
- 세 variant는 materially 다르므로 하나의 rule로 병합하지 않는다.
- Market timing은 selection core에 자동 포함하지 않는다.

### Validation / Git integrity

문서 작업 중 intermediate tree construction이 renewal root 전체가 아닌 일부 subtree를 base로 사용한 commit을 만들었으나 `main`은 변경되지 않았다. Follow-up repair commit으로 current-main root tree를 복구했고 final compare에서 production code/tests/fixtures가 모두 유지되고 intended documentation만 변경됨을 확인했다.

### Unresolved

- primary GPA composite `.cell` exact formula
- primary composite top-N/ties/output range
- weighted formula와 primary workbook의 관계
- deterministic historical selection oracle
- point-in-time/universe/survivorship semantics

### Next action

Primary OLE `.cell` workbook stream/formula와 linked XLSX schema를 decode/inspect하여 authoritative ranking rule과 selected-stock output을 확정한다. 그 전에는 Gate C oracle을 만들지 않는다.

## WL-20260928-03 — Thirteenth-target original binary/result inspection

**Time:** 2026-09-28 21:34 KST  
**Status:** in progress  
**Gate:** Gate B — As-is behavior and data flow  

### Objective

업로드된 legacy spreadsheet 원본을 raw-byte 수준에서 검사하여 primary `.cell`의 formula/schema와 linked XLSX가 ranking -> selected-stock 경로를 실제로 포함하는지 검증한다.

### Validation of source identity

업로드된 핵심 artifact의 Git blob SHA를 직접 계산해 archived legacy revision과 대조했다. Primary composite, simple trailing-PER, GenPort v1, simple PER/PBR/PSR XLSX, 15-stock result workbook 등이 기존 canonical identity와 exact match했다.

### Binary findings

- `.cell`은 OLE Compound File이며 `Workbook` stream은 BIFF-style record로 구성됨.
- Primary composite workbook sheet:
  - CAGR
  - 월표준편차
  - 손익비
  - 평균손익비
  - CPC INDEX
  - Sharpe Ratio
- Primary composite FORMULA record: 0.
- Simple trailing-PER FORMULA record: 0.
- GenPort v1 / annual-record variant / v2 / capture-file backtest의 ranking FORMULA record: 0.
- 일부 "좋은지표" workbook의 소수 formula는 performance sheet의 literal numeric formula이며 selection logic가 아님.
- Primary/composite shared strings에는 score bin과 strategy/backtest title은 존재하지만 stock IDs/names/rank table은 없음.
- GenPort v1의 external reference `1시총2단순PER.xlsx`는 확인됐으나, referenced XLSX도 result workbook이며 formula와 selected-stock identifier가 없음.
- Simple PER/PBR/PSR 및 15-stock XLSX는 요약/자산변동/MDD/연도별수익률 result schema만 가짐.

### Decision

이 artifact family를 executable ranking source로 취급하지 않는다. Performance/result evidence로 보존한다.

Primary binary formula extraction으로 Gate B를 완료한다는 working hypothesis를 기각한다.

### Compatibility / repository impact

- production code 변경 없음
- tests/fixtures 변경 없음
- legacy repository 변경 없음
- Gate C oracle 없음
- Gate D classification 없음

### Next action

Local-only `코스피 코스닥 정보/`에서 같은 날짜의 KOSPI/KOSDAQ stock snapshot과 대응 추천종목 output을 확보하여 textual candidate rule을 replay하고 selected identifier를 exact 비교한다.

## WL-20260928-04 — 2022-01-06 dated snapshot and recommendation-name validation

**Time:** 2026-09-28 22:36 KST  
**Status:** in progress  
**Gate:** Gate B — As-is behavior and data flow  

### Objective

Local-only domestic archive의 동일 날짜 KOSPI/KOSDAQ snapshot과 `추천종목.xlsx`를 직접 비교하여 해당 파일이 실제 selected-stock ground truth인지 검증하고 candidate ranking rule replay 가능성을 평가한다.

### Scope inspected

- `kosdaq20220106.xlsx`
- `kospi20220106.xlsx`
- `20220106추천종목.xlsx`
- legacy stock-program source family
- existing textual ranking evidence

### Result

VERIFIED:

- KOSDAQ 1,455 rows + KOSPI 770 rows = combined workbook 2,225 rows.
- Company/code sequence는 KOSDAQ 전체 뒤 KOSPI 전체와 exact match.
- Non-numeric field mismatch 0.
- Numeric differences are serialization-level only.
- Hidden rows/filter/conditional formatting/formula/selection flag 없음.
- 따라서 `20220106추천종목.xlsx`는 selected-only recommendation oracle이 아님.
- Plausible candidate ranking interpretations의 top-20이 크게 불일치하므로 selected ground truth 없이 authoritative rule을 선택할 수 없음.

### Decisions

None.

Filename만으로 `추천종목.xlsx`를 selection oracle로 취급하지 않기로 evidence boundary를 강화했다.

### Validation

- raw XLSX XML/schema inspection
- exact company/code sequence comparison
- numeric tolerance comparison
- candidate-rule diagnostic replay
- historical strict-filter replay

### Documentation impact

Updated:

- `docs/data-flow.md/.ko.md`
- `docs/migration/legacy-inventory.md/.ko.md`
- `docs/migration/migration-map.md/.ko.md`
- `docs/worklog/renewal-worklog.ko.md`

### Compatibility

- production code unchanged
- tests/fixtures unchanged
- legacy repository unchanged
- no Gate C oracle
- no Gate D classification

### Risks / unknowns

- 실제 selected-only recommendation output 필요
- ranking universe joint/separate 여부 미확정
- top-N/tie/exclusion semantics 미확정

### Next action

Local archive에서 `kospi20221004.xlsx`와 `kosdaq20221004.xlsx`를 확보하고 archived `20221004추천종목.txt`와 candidate-rule output을 exact 비교한다.

### References

- Docs: data-flow 29.9–29.11, migration-map 23.7, inventory 11.6
- Git: working branch `renewal/domestic-factor-ranking-gate-b-v2`

## WL-20260928-05 — 2022-10 exact KOSPI partial replay and KOSDAQ date mismatch

**Time:** 2026-09-28 22:40 KST  
**Status:** blocked on same-date KOSDAQ evidence  
**Gate:** Gate B — As-is behavior and data flow  

### Objective

2022-10-04 recommendation ground truth와 same-date factor snapshots를 결합하여 authoritative ranking rule을 재생하려 했다.

### Evidence inspected

- uploaded `kospi20221004.xlsx`
- uploaded `kosdaq20221014.xlsx`
- archived `20221004추천종목.txt`

### Verified findings

- KOSPI workbook은 실제 2022-10-04 snapshot.
- KOSDAQ workbook은 실제 2022-10-14 snapshot이며 filename typo가 아님.
- Recommendation 35개 중 11개를 exact KOSPI snapshot에서 확인.
- Exact KOSPI selected subset은 negative PER/PCR 및 low ROE를 포함하므로 strict positive-PER/PCR/high-ROE filter를 배제.
- Selected KOSPI names는 시가총액 하위권에 강하게 집중.

### Blocker

Exact joint/separate-market replay에는 `kosdaq20221004.xlsx`가 필요하다. 2022-10-14 KOSDAQ을 섞으면 point-in-time baseline이 깨지므로 Gate C evidence로 사용할 수 없다.

### Validation

- raw XLSX core metadata/schema inspection
- exact recommendation-name matching
- exact-date KOSPI factor comparison
- market-cap rank diagnostics

### Next action

`kosdaq20221004.xlsx`를 확보한 뒤 35-name exact replay를 수행한다.

## WL-20261001-01 — Thirteenth-target same-date replay closure and redesign decision

**Time:** 2026-10-01 18:45 KST  
**Status:** in progress — Gate D classification complete; Gate E contract approval pending  
**Gate:** Gate D — Migration decision  

### Objective

Exact 2022-10-04 KOSPI/KOSDAQ snapshots와 archived recommendation output을 결합하여 legacy selection compatibility를 계속 복원할 수 있는지 판정하고, 불가능할 경우 migration classification을 확정한다.

### Starting point

- Gate B는 exact `kosdaq20221004.xlsx` 부재 때문에 same-date replay가 막혀 있었다.
- Exact 2022-10-04 KOSPI half와 35-name recommendation output은 이미 확인되어 있었다.
- Candidate strategy notes와 result workbook은 존재했지만 authoritative final selection transform은 확인되지 않았다.

### Scope inspected

- `kospi20221004.xlsx`
- `kosdaq20221004.xlsx`
- archived `20221004추천종목.txt`
- legacy `stock program_ver*` family
- legacy `stock program_ver_naver*` family
- legacy `Values.*`
- existing composite/weighted-rank textual evidence
- canonical data-flow and migration-map documentation

### Work performed

- 두 exact 2022-10-04 snapshot의 file identity, workbook timestamp, active-row count를 재검증했다.
- 2,262-stock same-date universe에서 recommendation 35개를 exact name matching했다.
- Visible GPA-composite eligibility와 separately preserved weighted-rank expression을 diagnostic replay했다.
- Surviving source families에서 final ranking/top-N/recommendation-output logic이 보존되어 있는지 다시 추적했다.
- 사용자의 migration decision을 canonical documentation에 반영했다.

### Result

VERIFIED:

- KOSPI 768 + KOSDAQ 1,494 = 2,262-stock same-date universe.
- Recommendation 35/35 exact identification; KOSPI 11 / KOSDAQ 24.
- Visible GPA-composite eligibility는 historical selections 13개를 제외하므로 authoritative recommendation contract가 될 수 없음.
- Explicit weighted-rank expression의 combined-universe top-35는 historical set과 1/35만 일치.
- Surviving legacy code/result artifacts는 final selection transform을 deterministic하게 복원하기에 불충분.

### Decisions

USER DECISION:

- exact legacy final-selection semantics: **DEFER**
- renewal canonical domestic-equity selection semantics: **REDESIGN**
- `20221004추천종목.txt` 35-name set: historical evidence only; redesigned rule의 compatibility oracle로 사용하지 않음

Gate B evidence trace는 available evidence 범위에서 종료한다. Deterministic transform이 없으므로 legacy-compatible Gate C selection baseline은 freeze하지 않는다.

### Validation

- raw file SHA-256 및 Git blob identity 재계산
- workbook core timestamp / active-row count inspection
- 35-name exact membership comparison
- visible-filter diagnostic replay
- explicit weighted-rank diagnostic replay
- relevant legacy source-family search for final ranking/top-N generation logic

Key identities:

```text
KOSPI  SHA-256 a23280812be8c9e2dfb651af61cff497a7dcd8f4f118bb85001c6d5653aafc20
KOSPI  Git blob 6d8865d77a3c0abf47f302bea5529e084e5f0d8f
KOSDAQ SHA-256 c0e216f1f68661a8e5809b6166427894dd13da89a56c7ae25a6b6086e3fa1232
KOSDAQ Git blob bb18e1684c7c4c7132329203d42653f506151239
```

### Documentation impact

Updated canonical documentation:

- `docs/data-flow.md`
- `docs/data-flow.ko.md`
- `docs/migration/migration-map.md`
- `docs/migration/migration-map.ko.md`

Updated operational record:

- `docs/worklog/renewal-worklog.ko.md`

### Compatibility

- No claim of exact legacy final-selection compatibility.
- Historical same-date input/output pair is retained as evidence, not a frozen compatibility baseline.
- Upstream domestic fundamental-factor semantics remain unchanged.
- production code/tests/fixtures unchanged.
- legacy repository unchanged.

### Risks / unknowns

Redesigned canonical rule is not yet specified. Until it is approved, universe policy, factor score, eligibility, top-N/tie handling, rebalance timestamp, and missing-data behavior remain open and production implementation must not start.

### Next action

USER DECISION REQUIRED: approve the canonical renewal stock-selection contract and deterministic Gate E acceptance fixture before production implementation.

### References

- Docs: data-flow 29.14
- Docs: migration-map 23.9
- Legacy recommendation blob: `b9bc503e79b21d94f34127e525461a3793947bae`
- Working branch: `renewal/domestic-factor-ranking-gate-b-v2`
- Base before this change: `6897f6ba94cffe3decb25f5b4110bf5517d09ee3`

## WL-20261001-02 — Canonical domestic-equity selection contract approval

**Time:** 2026-10-01 19:20 KST  
**Status:** planned — Gate E contract approved; implementation not started  
**Gate:** Gate E — Small implementation slice  

### Objective

Legacy exact-selection semantics를 DEFER한 이후, 13번째 target을 구현 가능한 renewal-specific contract로 구체화하고 implementation 전에 필요한 acceptance evidence를 고정한다.

### Approved design

Canonical specification은 `docs/architecture.ko.md` / `docs/architecture.md` section 47에 기록했다.

핵심 결정:

- KOSPI/KOSDAQ joint universe.
- Point-in-time membership과 factor availability는 upstream contract로 명시.
- Ranking factor는 market cap, PER, PCR, PSR, GP/A의 5개.
- 각 factor는 competition rank, equal weight.
- Market cap/PER/PCR/PSR는 ascending, GP/A는 descending.
- Composite는 5개 rank sum이며 lower is better.
- Exact composite tie는 stock code ascending.
- `selected_count`는 required explicit config이며 default 없음.
- Positive-value eligibility를 적용하고 missing/not-yet-available candidate는 explicit exclusion reason으로 기록.
- Misleading legacy PBR/ROE outputs는 score에서 제외.
- Market timing/execution/portfolio/analytics는 scope 밖.

### Acceptance evidence

Synthetic fixture를 추가했다.

```text
tests/fixtures/domestic_equity_selection/input.csv
tests/fixtures/domestic_equity_selection/expected_ranking.csv
tests/fixtures/domestic_equity_selection/expected_exclusions.csv
tests/fixtures/domestic_equity_selection/metadata.json
```

Fixture config:

```text
selection_at   = 2026-09-30T18:00:00+09:00
selected_count = 3
```

Expected selected order:

```text
990002
990004
990006
```

Expected exclusions:

```text
990007 -> NONPOSITIVE_PER
990008 -> NOT_YET_AVAILABLE
990009 -> MISSING_PSR
```

### Decision status

USER REQUEST/APPROVAL:

사용자가 `새 canonical stock-selection contract를 설계하고 승인`하는 작업을 요청했다. 이 entry와 architecture/migration-map update는 그 승인된 project specification을 기록한다.

### Compatibility

- Legacy 35-name set과 exact-match requirement 없음.
- Legacy final-selection semantics는 계속 DEFER.
- Upstream domestic fundamental-factor compatibility implementation 변경 없음.
- Production selection code는 아직 없음.
- Generic/shared cross-asset ranking abstraction 승인 없음.

### Validation

- Existing domestic fundamental-factor public result fields와 naming을 대조했다.
- Contract가 Operating Standard의 point-in-time, explicit boundary, deterministic fixture, no-premature-abstraction 요구와 일치하는지 검토했다.
- Fixture component rank와 composite sum을 독립 계산하여 expected ranking을 확인했다.
- Fixture SHA-256을 metadata에 고정했다.

### Next action

`src/stockexercise/domestic_equity_selection.py`와 focused tests를 구현하여 approved fixture와 boundary validation을 통과시킨다.

## WL-20261001-03 — Domestic-equity selection Gate E implementation

**Time:** 2026-10-01 20:07 KST  
**Status:** implemented — focused validation passed; Gate F pending  
**Gate:** Gate E — Small implementation slice  

### Objective

Section 47의 approved canonical domestic-equity selection contract를 production module과 focused tests로 구현한다.

### Implementation

Added production module:

- `src/stockexercise/domestic_equity_selection.py`

Added focused tests:

- `tests/test_domestic_equity_selection.py`
- `tests/test_domestic_equity_selection_regression.py`

The implementation preserves the approved target-specific scope and introduces no generic ranking framework, pandas dependency, network access, market timing, execution, or portfolio/accounting behavior.

### Implemented behavior

- structural validation for selection timestamp, candidate availability timestamp, stock code, market, duplicate code, selected count, and finite numeric values;
- explicit eligibility exclusions for missing, not-yet-available, and non-positive ranking inputs;
- all applicable exclusion reasons retained per candidate;
- joint KOSPI/KOSDAQ competition ranking;
- equal-weight market-cap/PER/PCR/PSR/GP-A rank sum;
- deterministic stock-code tie break;
- exact selected-count behavior and explicit shortfall metadata;
- deterministic output independent of input row order.

### Validation

Focused pytest:

```text
15 passed in 0.09s
```

Additional checks:

- Python compile: passed;
- changed Python files with line length > 100: 0;
- Ruff: not run because the current execution environment has no Ruff module.

The first focused-test run exposed a test-data defect: the intended tie-break case did not actually create an equal composite score. Only the test data was corrected to make the two candidates factor-identical; production semantics were unchanged. The rerun then passed all 15 tests.

### Compatibility

- This remains a REDESIGN, not legacy selection compatibility.
- `20221004추천종목.txt` is not an acceptance oracle.
- Upstream domestic fundamental-factor semantics are unchanged.
- Legacy repository unchanged.

### Result

Gate E implementation is complete. Gate F remains pending because full repository pytest and Ruff have not yet been run in a complete checkout-equivalent environment.

### Next action

Run complete repository pytest and Ruff on the branch and reconcile any failures before Gate G closure.

### References

- Architecture: section 47.9
- Migration map: section 23.11
- Acceptance fixture: `tests/fixtures/domestic_equity_selection/`

## WL-20261002-01 — Thirteenth-target Gate F acceptance and PR preparation

**Time:** 2026-10-02 16:49 KST  
**Status:** validated — PR-ready, PR not opened  
**Gate:** Gate F — Validation and regression / Gate G handoff transition  

### Objective

사용자 로컬에서 실행한 complete repository validation을 canonical record에 반영하고,
13번째 target을 PR review 가능한 Gate G handoff 상태로 전환한다.

### User-local validation evidence

The user reported running validation from:

```text
renewal/domestic-factor-ranking-gate-b-v2
```

Results:

```text
python -m pytest -q
150 passed in 3.84s

python -m ruff check .
All checks passed!
```

Post-validation Git status:

```text
On branch renewal/domestic-factor-ranking-gate-b-v2
Your branch is up to date with 'origin/renewal/domestic-factor-ranking-gate-b-v2'.

nothing to commit, working tree clean
```

### GitHub readback before documentation write

- implementation HEAD: `beb4b4cf5e2c3315962abc8001aea4799a00bf6d`;
- main: `02d7a1f1700397aec881539861b89f9a1a8c7234`;
- branch ahead / behind: 9 / 0;
- open PR for this target: none.

### Result

- Gate F complete-repository regression: PASS.
- Ruff: PASS.
- Working tree remained clean after user-local validation.
- No post-validation implementation change was required.
- Contract/fixture/tolerance semantics remain unchanged.
- Legacy exact-selection reconstruction remains DEFERRED by prior user decision.

### Documentation impact

Updated canonical validation:

- `docs/validation.md`
- `docs/validation.ko.md`

Updated migration state:

- `docs/migration/migration-map.md`
- `docs/migration/migration-map.ko.md`

Updated operational handoff:

- `docs/worklog/renewal-worklog.ko.md`

### PR preparation

The branch is prepared for review after this documentation commit.

Planned PR boundary:

- base: `main`
- head: `renewal/domestic-factor-ranking-gate-b-v2`
- target: thirteenth migration slice — redesigned domestic-equity cross-sectional selection
- validation evidence: 150 complete-repository tests + Ruff PASS

PR creation is intentionally not performed in this step because the request is to prepare through the
PR-ready stage rather than to open/merge the PR.

### Next action

Review the final branch diff, then explicitly open the PR to `main`. After review and merge,
record integration closure in canonical docs/work log.

## WL-20261002-02 — PR #10 creation after final diff review

**Time:** 2026-10-02 17:22 KST  
**Status:** PR open — integration review pending  
**Gate:** Gate G — Documentation and handoff  

### Objective

13번째 target의 final branch diff를 review하고, Gate F PASS evidence가 유지되는 상태에서 main 대상 PR을 생성한다.

### Final diff review

PR 생성 직전 GitHub compare:

- base: `main@02d7a1f1700397aec881539861b89f9a1a8c7234`
- head: `ac21debfc83214a07d36be47167ce8d2c3b1697b`
- ahead / behind: 10 / 0

Review scope:

- production selector;
- focused unit/regression tests;
- synthetic acceptance fixture metadata;
- architecture/data-flow/inventory/migration/validation documentation;
- current handoff/work log.

No PR-blocking inconsistency was identified.

### PR creation

Created:

```text
PR #10
title: feat: add redesigned domestic equity selection
head: renewal/domestic-factor-ranking-gate-b-v2
base: main
state: open
draft: false
```

### Validation carried into PR

USER-VERIFIED:

```text
python -m pytest -q
150 passed in 3.84s

python -m ruff check .
All checks passed!
```

### Compatibility

- REDESIGN status unchanged.
- No claim that the selector reproduces the legacy 35-name recommendation.
- Exact legacy final-selection semantics remain DEFERRED.

### Next action

Inspect PR #10 current checks/review state and merge only after explicit approval. After merge, record main-integration closure.

## WL-20261002-03 — PR #10 merge and thirteenth-target main integration closure

**Time:** 2026-10-02 17:33 KST  
**Status:** validated  
**Gate:** Gate G — Documentation and handoff  

### Objective

PR #10의 실제 GitHub merge 상태를 기준으로 13번째 migration target의 main integration closure를 기록하고 stale handoff 상태를 해소한다.

### Starting point

- 기존 Current Handoff Snapshot은 PR #10을 `open / awaiting integration review`로 기록하고 있었다.
- 실제 GitHub 상태에서는 PR #10이 이미 merge되어 work log와 repository state가 충돌했다.

### Scope inspected

- PR #10 `feat: add redesigned domestic equity selection`
- `main` branch HEAD
- `docs/migration/migration-map.md`
- `docs/migration/migration-map.ko.md`
- `docs/worklog/renewal-worklog.ko.md`

### Work performed

- PR #10의 current state를 GitHub에서 재확인했다.
- merge identity와 merge time을 고정했다.
- migration map EN/KO pair에 section 23.14 main-integration closure를 추가했다.
- 13번째 target을 integrated / Gate G closed 상태로 handoff에 반영했다.

### Result

- VERIFIED: PR #10 state = merged.
- VERIFIED: merged at 2026-10-02 17:26:17 KST.
- VERIFIED: merge commit = `900e6a39119cfc1b247ec6449ba3b561d0db2e87`.
- VERIFIED: thirteenth target is integrated on `main`.
- Exact legacy final-selection semantics remain DEFERRED; historical 35-name recommendation remains diagnostic evidence only.

### Decisions

None.  
이번 entry는 이미 발생한 Git integration을 canonical/operational documentation에 반영하는 closure다.

### Validation

- GitHub PR readback: PR #10 = closed / merged.
- `main` HEAD readback: `900e6a39119cfc1b247ec6449ba3b561d0db2e87`.
- Merge 전 USER-VERIFIED acceptance는 `150 passed in 3.84s`, Ruff `All checks passed!`로 유지된다.
- Post-merge production code를 변경하지 않았다.

### Documentation impact

Updated:
- `docs/migration/migration-map.md`
- `docs/migration/migration-map.ko.md`
- `docs/worklog/renewal-worklog.ko.md`

### Compatibility

- 13번째 selector의 REDESIGN status unchanged.
- Legacy 35-name exact reproduction claim 없음.
- 기존 Gate F validation claim unchanged.

### Risks / unknowns

None for the integration closure.

### Next action

Remaining legacy candidate map을 기준으로 14번째 migration target을 선정한다.

### References

- PR: https://github.com/dj3r-lab/stockexercise/pull/10
- Git: `main@900e6a39119cfc1b247ec6449ba3b561d0db2e87`
- Docs: migration-map section 23.14


## WL-20261002-04 — Fourteenth-target selection: weighted-momentum/WMA quant/USD allocation

**Time:** 2026-10-02 17:33 KST  
**Status:** planned — Gate A target selected; Gate B pending  
**Gate:** Gate A — Inventory  

### Objective

PR #10 이후 남은 legacy `MIGRATE` 후보를 다시 대조하고, 다음으로 Gate B/C를 진행할 14번째 migration target을 evidence 기반으로 선정한다.

### Starting point

Remaining strongest candidates:

1. weighted-momentum/WMA quant/USD allocation;
2. `SmallMT.csv` 기반 quant/USD dollar market timing.

13번째 domestic-equity selection은 PR #10으로 `main` 통합 완료 상태다.

### Scope inspected

- `docs/migration/legacy-inventory.md`
- `docs/migration/legacy-inventory.ko.md`
- `docs/migration/migration-map.md`
- `docs/migration/migration-map.ko.md`
- `src/stockexercise/usd_quant_momentum_score.py`
- `src/stockexercise/usd_quant_accounting.py`
- legacy `실험용/달러+퀀트 백테스트_코드만.ipynb`
- legacy revision `7574aea6b09207b9704261338c3da10071d9cc95`

### Work performed

- Legacy notebook blob `f827e2fdca8529faef499d22dad306a84e586b92`를 직접 읽고 WMA cell `#동적자분2`를 확인했다.
- WMA policy가 기존 momentum-score와 다른 12-horizon weighted policy임을 확인했다.
- Current renewal의 validated narrow `usd_quant_accounting` family boundary와의 adjacency를 확인했다.
- 별도 `SmallMT.csv` dependency가 필요한 dollar-market-timing 후보와 비교했다.
- Canonical inventory EN/KO pair에 source evidence와 선정 결과를 추가했다.
- Canonical migration map EN/KO pair에 14번째 target, initial Gate B boundary, unresolved questions를 추가했다.

### Result

VERIFIED source observations:

- 12개 monthly gross return 이전에는 quant weight `a = 0.5`;
- horizon `h = 1..12`의 cumulative gross return이 `1` 이상인지 binary indicator를 만든다;
- source-equivalent weighted score는 `sum(h * I_h) / 78`;
- score가 `0`이면 `a = 1/12`, 그 외에는 `a = score`;
- source cell에는 `score == 1 -> 11/12` cap이 없어 `a = 1`이 가능하다;
- downstream에는 legacy-form monthly quant/USD rebalance/accounting block이 이어진다.

SELECTED:

```text
fourteenth migration target
= weighted-momentum/WMA quant/USD allocation
```

### Decisions

Gate A target-selection decision:

- WMA quant/USD allocation을 14번째 target으로 선정한다.
- Dollar-market-timing policy는 remaining `MIGRATE` candidate로 유지한다.
- 아직 KEEP/REDESIGN/DROP 등의 Gate D classification을 하지 않는다.
- Generic allocation engine 또는 project-wide execution abstraction을 승인하지 않는다.

### Validation

- Legacy source was read from exact Git blob `f827e2fdca8529faef499d22dad306a84e586b92`.
- WMA formula was derived from the executable source order rather than inferred from labels or result plots.
- Current renewal source confirms momentum-score allocation and shared accounting are separate boundaries.
- Documentation-only change; executable tests were not required for target selection.

### Documentation impact

Updated:
- `docs/migration/legacy-inventory.md`
- `docs/migration/legacy-inventory.ko.md`
- `docs/migration/migration-map.md`
- `docs/migration/migration-map.ko.md`
- `docs/worklog/renewal-worklog.ko.md`

No `docs/data-flow.*` update yet because Gate B trace has not started.

### Compatibility

- No WMA compatibility claim yet.
- No production code change.
- Existing fixed-50:50 / inverse-volatility / momentum-score behavior is unchanged.
- Shared accounting reuse remains a Gate B/C/D question for this target until reproducible comparison is established.

### Risks / unknowns

- Exact input fixture identity/date range for the WMA path is not yet frozen.
- Stored source output/oracle availability is not yet established.
- Binary64 operation-order sensitivity is not yet measured.
- Exact full-state compatibility with `usd_quant_accounting` is not yet demonstrated.

### Next action

Trace legacy `#동적자분2` end-to-end and write the paired Gate B as-is data-flow record before any baseline capture or implementation.

### References

- Legacy source: `stockexercise-legacy@7574aea6b09207b9704261338c3da10071d9cc95/실험용/달러+퀀트 백테스트_코드만.ipynb`
- Legacy notebook blob: `f827e2fdca8529faef499d22dad306a84e586b92`
- Renewal code: `src/stockexercise/usd_quant_momentum_score.py`, `src/stockexercise/usd_quant_accounting.py`
- Docs: legacy-inventory section 11.8; migration-map section 24
- Git: working branch `renewal/pr10-closure-target14-wma`

## WL-20261002-05 — Fourteenth-target Gate B WMA source/data-flow closure

**Time:** 2026-10-02 18:00 KST  
**Status:** validated  
**Gate:** Gate B — As-is behavior and data flow  

### Objective

14번째 target인 weighted-momentum/WMA quant/USD allocation의 legacy source, input contract, policy 계산 순서, accounting flow를 end-to-end로 추적하고 Gate B를 종료한다.

### Starting point

- Gate A에서 notebook cell 7 / `#동적자분2`를 14번째 target으로 선정했다.
- WMA의 수학적 개요는 확인했지만 exact input identity/date alignment, literal binary64 operation order, full historical replay는 아직 canonical Gate B record에 없었다.
- Gate C oracle은 존재하지 않았다.

### Scope inspected

- legacy revision `7574aea6b09207b9704261338c3da10071d9cc95`
- `실험용/달러+퀀트 백테스트_코드만.ipynb`, blob `f827e2fdca8529faef499d22dad306a84e586b92`
- selected cell index 7 / `#동적자분2`
- `실험용/원달러환율.csv`, blob `6c036dc264b5cb1f65f0885c9fffc861a2afed73`
- `실험용/2500거래내역.csv`, blob `8688993278a5ad071c5ee1ab203653202b7ee11a`
- `실험용/원본달러+퀀트 백테스트.ipynb`
- renewal locked fifth-slice normalized input identities
- current `src/stockexercise/usd_quant_accounting.py` boundary for source-level comparison

### Work performed

- Raw CSV schema, row count, date range, strict ordering, duplicate date, relevant missing/non-positive values를 검사했다.
- 모든 3,897 quant date에 exact FX row가 존재함을 확인했다.
- Source의 initialization, intra-month mark, month transition, WMA calculation, rebalance, row-state/summary flow를 추적했다.
- Literal WMA accumulation이 term별 division 후 addition이며 binary64-sensitive함을 확인했다.
- Archived input 전체에 source-derived replay를 수행했다.
- Notebook cell 5의 hard-coded `dynamic3 - WMA` summary와 replay CAGR/std를 비교했다.
- Data-flow EN/KO pair, inventory EN/KO pair, migration-map EN/KO pair를 동기화했다.

### Result

Input evidence:

```text
quant rows: 3,897
quant dates: 2007-01-02 .. 2022-10-07
FX rows: 4,117
FX dates: 2007-01-01 .. 2022-10-10
quant dates missing FX: 0
month transitions: 189
dynamic WMA updates: 178
```

Source-derived replay:

```text
INIT                1
FX_INIT_BUY         1
REBAL_BUY_USD     122
REBAL_SELL_USD     67
HOLD             3706

first dynamic row: 2008-01-02
raw WMA == 0: 0 occurrences
raw WMA == 1: 72 occurrences
applied weight range: 35/78 .. 1

final SMA:          3,810,401,618
final DMA:             48,665,616
final ResidualKRW:     -4,583,039.06461142
final USDHoldings:     37,618
final Asset:        3,859,067,234
legacy MDD:            -13.09%
legacy CAGR:       0.3175466814583976
daily pop std:     0.006582853765726935
```

Notebook `dynamic3 - WMA` hard-coded CAGR/std와 exact 일치했다.

### Decisions

None at Gate D level.

Gate B records observed behavior only:

- WMA-zero branch exists but is unexercised;
- WMA-one is uncapped and produces `a = 1`;
- literal term-wise WMA binary64 order is materially observable and must be frozen before compatibility classification.

### Validation

- Exact Git blobs에서 source/input을 읽었다.
- Quant/FX date alignment: 3,897 / 3,897 matched.
- Full source-derived replay completed over all quant-driven rows.
- Historical hard-coded WMA summary:
  - CAGR difference = 0
  - daily std difference = 0
- No row-level stored output was found in the inspected selected/counterpart notebook evidence.
- Production code was not changed.

### Documentation impact

Updated canonical documentation:
- `docs/data-flow.md`
- `docs/data-flow.ko.md`
- `docs/migration/legacy-inventory.md`
- `docs/migration/legacy-inventory.ko.md`
- `docs/migration/migration-map.md`
- `docs/migration/migration-map.ko.md`

Updated operational handoff:
- `docs/worklog/renewal-worklog.ko.md`

No architecture/backtest-assumption change is approved at Gate B.

### Compatibility

- No renewal WMA compatibility claim yet.
- Existing quant/USD implementations unchanged.
- Existing `usd_quant_accounting` kernel is source-structurally adjacent, but executable WMA row-state equivalence is not yet claimed.

### Risks / unknowns

- Gate C full-state oracle/checksum not yet frozen.
- Raw-WMA-zero branch needs later constructed boundary coverage if Gate D preserves source semantics.
- Literal term-wise WMA accumulation may diverge from algebraically simplified implementations.
- Gate D must decide which source quirks are compatibility requirements.

### Next action

Freeze the complete 3,897-row source-derived WMA state path as a target-specific Gate C oracle and record provenance/checksum in `docs/validation.md` / `docs/validation.ko.md`.

### References

- Legacy notebook blob: `f827e2fdca8529faef499d22dad306a84e586b92`
- FX blob: `6c036dc264b5cb1f65f0885c9fffc861a2afed73`
- Quant blob: `8688993278a5ad071c5ee1ab203653202b7ee11a`
- Docs: data-flow section 30; migration-map section 24.5; legacy-inventory section 11.9
- Git: working branch `renewal/pr10-closure-target14-wma`

## WL-20261002-06 — Fourteenth-target Gate C full-state oracle freeze

**Time:** 2026-10-02 18:00 KST  
**Status:** validated  
**Gate:** Gate C — Baseline capture  

### Objective

14번째 weighted-momentum/WMA quant/USD target의 verified Gate B source/input contract를 기준으로 complete 3,897-row behavioral oracle과 provenance metadata를 freeze한다.

### Starting point

- Gate B complete.
- Exact source/input identity와 full source-derived replay는 검증됨.
- Row-level stored WMA output은 없음.
- 따라서 Gate C는 exact archived source semantics에서 reproducible source-derived oracle을 생성해야 했다.

### Scope inspected

- legacy notebook cell 7 / `#동적자분2`
- raw FX/quant source identities
- locked fifth-slice normalized FX/quant fixture identities
- twelfth momentum-score Gate C fixture/metadata pattern
- `docs/validation.md` / `docs/validation.ko.md`
- migration-map and current handoff

### Work performed

- Literal source calculation order를 재생하여 3,897-row WMA state fixture를 생성했다.
- Mathematical weighted numerator와 literal binary64 RawWMA를 별도 field로 보존했다.
- Source/input provenance, notebook Python version, policy boundary, expected summary, comparison contract를 metadata에 기록했다.
- Fixture readback으로 row count, first dynamic row, last dynamic row, final state를 재확인했다.
- Expected-state fixture SHA-256을 계산하여 canonical validation 문서에 기록했다.
- Validation EN/KO pair, migration-map EN/KO pair, worklog Current Handoff Snapshot을 갱신했다.

### Result

Frozen fixture:

```text
tests/fixtures/usd_quant_wma/expected_states.csv
rows:   3897
blob:   a9e0eab0857f8ebbe8aee7d83fb5aba130072b91
sha256: 22c004177cf727c514d4467c56ed619ffbcc348ac7050b76ca529c799ac6f333

tests/fixtures/usd_quant_wma/metadata.json
blob:   18ebb244d99445764598cb8b60f061442071884f
```

Frozen key observations:

- 189 rebalances / 178 dynamic WMA updates;
- first dynamic row 2008-01-02 with RawWMA=1 and quant weight=1;
- raw-WMA-zero occurrence 0;
- raw-WMA-one occurrence 72;
- final Asset 3,859,067,234 KRW;
- running peak 4,388,694,093 KRW on 2022-01-05;
- legacy MDD -13.09%;
- legacy CAGR 0.3175466814583976;
- daily population std 0.006582853765726935;
- notebook hard-coded `dynamic3 - WMA` CAGR/std exact match.

### Decisions

Gate C behavior freeze only.

No Gate D migration classification, implementation approval, generic abstraction approval, or accounting-kernel compatibility claim is made by this entry.

### Validation

- Fixture readback: 3,897 data rows plus header.
- First dynamic row readback matches expected 2008-01-02 boundary.
- Last dynamic row readback matches 2022-10-04 WMA state.
- Final row readback matches 2022-10-07 final state.
- Expected-state SHA-256 recorded.
- Secondary CAGR/std historical point matches exactly.
- No production code changed.

### Documentation impact

Updated:
- `docs/validation.md`
- `docs/validation.ko.md`
- `docs/migration/migration-map.md`
- `docs/migration/migration-map.ko.md`
- `docs/worklog/renewal-worklog.ko.md`

Added:
- `tests/fixtures/usd_quant_wma/expected_states.csv`
- `tests/fixtures/usd_quant_wma/metadata.json`

### Compatibility

The frozen oracle preserves observed legacy state, including:

- uncapped quant weight 1;
- negative residual KRW;
- literal term-wise WMA floating-point accumulation;
- legacy `1 - b` accounting arithmetic;
- source-form summary metrics.

Whether these are required compatibility semantics is deferred to Gate D.

### Risks / unknowns

- Raw-WMA-zero source branch is not exercised by the frozen historical path.
- Floating-field tolerance has not yet been approved.
- Existing renewal accounting-kernel row equivalence for WMA has not yet been proven.
- No WMA production runtime exists yet.

### Next action

Perform Gate D classification using the frozen oracle, including diagnostic replay through the existing `usd_quant_accounting` kernel and an explicit decision on source quirks/boundary coverage.

### References

- Oracle: `tests/fixtures/usd_quant_wma/expected_states.csv`
- Oracle SHA-256: `22c004177cf727c514d4467c56ed619ffbcc348ac7050b76ca529c799ac6f333`
- Metadata: `tests/fixtures/usd_quant_wma/metadata.json`
- Docs: validation section 48; migration-map section 24.6
- Git: working branch `renewal/pr10-closure-target14-wma`

## WL-20261002-07 — Fourteenth-target Gate D WMA compatibility classification

**Time:** 2026-10-02 18:16 KST  
**Status:** validated  
**Gate:** Gate D — Migration classification  

### Objective

Frozen WMA Gate C oracle을 기준으로 migration semantics와 existing `usd_quant_accounting` reuse 여부를 확정한다.

### Work performed

- Frozen WMA target weight로 current accounting kernel을 3,897 row 전체에 diagnostic replay했다.
- Event, USDTradeQty, SMA, DMA, ResidualKRW, USDHoldings, Asset를 exact 비교했다.
- WMA source behavior를 KEEP/REIMPLEMENT, REUSE, REDESIGN/DROP, DEFER로 분류했다.
- Gate E target module/API와 regression boundary를 확정했다.

### Result

```text
rows compared:       3897
month rebalances:     189
exact mismatches:       0
```

Gate D 결론:

- WMA policy와 legacy compatibility semantics: KEEP / REIMPLEMENT
- accounting transition: existing `usd_quant_accounting` REUSE
- notebook-local mechanics/side effects: REDESIGN / DROP
- corrected accounting, canonical CAGR, generic allocation/execution abstraction: DEFER / NOT APPROVED

### Decisions

Gate E target은 `src/stockexercise/usd_quant_wma.py`다. Accounting loop 복사는 하지 않는다. RawWMA/weight는 exact binary64 regression을 요구하며 raw-WMA-zero와 uncapped one boundary를 constructed test로 검증한다.

### Validation

Full frozen accounting path에서 exact mismatch 0. 이는 accounting-kernel reuse를 검증하며 WMA production implementation 자체는 아직 존재하지 않는다.

### Next action

Implement the target-specific WMA runner and focused regression/boundary tests, then move to Gate F complete-repository validation.

### References

- Architecture: section 48
- Validation: section 49
- Migration map: sections 24.7–24.8
- Gate C oracle: `tests/fixtures/usd_quant_wma/expected_states.csv`

## WL-20261002-08 — Fourteenth-target Gate E WMA implementation

**Time:** 2026-10-02 18:33 KST  
**Status:** implemented — Gate F pending  
**Gate:** Gate E — Small implementation slice  

### Objective

Approved Gate D contract대로 WMA target-local policy module을 구현하고, shared accounting kernel을 재사용하며 focused boundary/regression test를 추가한다.

### Work performed

- `src/stockexercise/usd_quant_wma.py` 추가.
- WMA config/row/result dataclass와 runner 구현.
- Literal source-order term-wise WMA accumulation 구현.
- Shared `usd_quant_accounting` reuse; accounting logic duplication 없음.
- `tests/test_usd_quant_wma.py` 추가.
- `tests/test_usd_quant_wma_regression.py` 추가.
- shared-accounting regression을 3개 consumer에서 4개 consumer로 확장.
- Exact committed source readback으로 Gate D contract 반영 여부 재검토.
- Checkout-equivalent isolated environment에서 focused boundary tests 실행.

### Result

Implementation commit:

```text
27c490337cf2e5c585a1b494015ff25062d0e81f
feat: implement WMA quant USD compatibility
```

Focused executed validation:

```text
8 passed in 0.06s
```

Static compile check: PASS.

### Decisions

None beyond the already approved Gate D contract.

### Validation status

Gate E implementation is complete.

Gate F is **not yet PASS** because repository-backed commands remain to be executed:

```text
python -m pytest -q tests/test_usd_quant_wma.py tests/test_usd_quant_wma_regression.py
python -m pytest -q tests/test_usd_quant_accounting_refactor_regression.py
python -m pytest -q
python -m ruff check .
```

### Next action

Run the above commands in the actual repository environment and report exact outputs so Gate F can be closed.

### References

- Production: `src/stockexercise/usd_quant_wma.py`
- Oracle: `tests/fixtures/usd_quant_wma/expected_states.csv`
- Architecture: section 48.6
- Validation: section 50
- Migration map: section 24.9

## WL-20261002-09 — Fourteenth-target Gate F user-local executable acceptance

**Time:** 2026-10-02 18:37 KST  
**Status:** validated  
**Gate:** Gate F — Validation and regression  

### Objective

Gate E WMA implementation을 사용자 actual repository environment에서 focused/full regression 및 Ruff로 검증하고 Gate F PASS 여부를 판정한다.

### Validation evidence

USER-VERIFIED:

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

### Result

Gate F: **PASS**.

Validated:

- target-local WMA unit/boundary behavior;
- exact full 3,897-row WMA oracle regression;
- WMA as fourth shared-accounting policy consumer;
- complete repository regression;
- repository-wide Ruff.

### Compatibility

No compatibility exception was introduced. Frozen Gate C WMA behavior remains the accepted compatibility target.

### Documentation impact

Updated:
- `docs/validation.md`
- `docs/validation.ko.md`
- `docs/migration/migration-map.md`
- `docs/migration/migration-map.ko.md`
- `docs/worklog/renewal-worklog.ko.md`

### Risks / unknowns

- Final local `git status` was not included in the user report, so local working-tree cleanliness is not recorded as verified.
- No executable blocker remains for the committed branch.

### Next action

Perform final branch diff review against `main` and prepare the pull-request title/body. Open the PR only after explicit authorization.

### References

- Gate C oracle: `tests/fixtures/usd_quant_wma/expected_states.csv`
- Production: `src/stockexercise/usd_quant_wma.py`
- Validation: section 51
- Migration map: section 24.10
- Working branch: `renewal/pr10-closure-target14-wma`

## WL-20261002-10 — Fourteenth-target Gate G final diff review and PR preparation

**Time:** 2026-10-02 18:37 KST  
**Status:** validated — PR ready  
**Gate:** Gate G — Documentation and handoff  

### Objective

Gate F PASS 이후 `main` 대비 complete branch diff를 검토하고 PR scope/title/body를 준비한다.

### Result

```text
branch: renewal/pr10-closure-target14-wma
ahead of main: 8 commits
behind main: 0 commits
```

Changed files는 canonical docs/worklog, WMA production module, WMA fixture/metadata, WMA tests, shared-accounting regression update로 제한된다. Unrelated file은 확인되지 않았다.

Historical “Gate F pending” 문구는 earlier Gate E record에만 남아 있으며 current status와 충돌하지 않는다.

Prepared PR title:

```text
feat: add legacy-compatible WMA quant USD allocation
```

### Validation

Final PR-preparation review is documentation/diff review only. Executable acceptance remains the USER-VERIFIED Gate F evidence:

```text
10 passed in 0.47s
4 passed in 0.58s
161 passed in 2.75s
All checks passed!
```

### Next action

Await explicit user authorization to open the pull request. Do not merge or delete branches without separate authorization.

## WL-20261002-11 — PR #11 creation after fourteenth-target Gate G review

**Time:** 2026-10-02 18:46 KST  
**Status:** in progress — PR open  
**Gate:** Gate G — Documentation and handoff  

### Objective

Gate F PASS 및 final diff review가 완료된 14번째 WMA target branch를 pull request로 제출한다.

### Work performed

- Prepared Gate G title/body를 사용하여 PR #11을 생성했다.
- Base/head identity와 PR metadata를 확인했다.
- PR은 draft가 아닌 open review 상태로 생성했다.

### Result

```text
PR: #11
title: feat: add legacy-compatible WMA quant USD allocation
base: main@900e6a39119cfc1b247ec6449ba3b561d0db2e87
head: renewal/pr10-closure-target14-wma@7cf81cfcd68df34625725052af77ae798362ea5f
state: open
merged: false
draft: false
commits: 9
changed files: 17
```

### Validation

PR body carries the USER-VERIFIED Gate F evidence:

```text
WMA focused: 10 passed in 0.47s
shared accounting: 4 passed in 0.58s
full repository: 161 passed in 2.75s
Ruff: All checks passed!
```

### Compatibility

No compatibility or implementation change was introduced by PR creation.

### Risks / unknowns

- PR mergeability/check status must be reviewed after creation.
- Merge is not authorized by this step.

### Next action

Inspect PR #11 integration state. If clean, obtain explicit user authorization before merge.

### References

- PR: https://github.com/dj3r-lab/stockexercise/pull/11
- Branch: `renewal/pr10-closure-target14-wma`

## WL-20261002-12 — PR #11 integration review

**Time:** 2026-10-02 18:47 KST  
**Status:** validated — ready for merge authorization  
**Gate:** Gate G — Documentation and handoff  

### Objective

PR #11 생성 이후 current head 기준 integration state, mergeability, automated GitHub check evidence를 검토한다.

### Result

```text
PR #11
state: open
draft: false
merged: false
mergeable: true
head: db59306fe8e99b119fa1497cb827f40fb52eaf59
base: 900e6a39119cfc1b247ec6449ba3b561d0db2e87
changed files: 17
commits: 10
combined commit statuses: 0
pull-request workflow runs: 0
```

### Interpretation

- Merge conflict 없음.
- GitHub-hosted CI/status gate 없음.
- USER-VERIFIED Gate F evidence가 executable acceptance의 authoritative record다.
- Integration review는 clean하다.

### Decisions

PR #11은 merge authorization을 받을 준비가 되었다. 이번 step에서는 merge하지 않는다.

### Next action

Explicit user authorization을 받으면 PR #11을 `main`에 merge하고 main-integration closure를 기록한다.

## WL-20261002-13 — PR #11 merge and fourteenth-target main integration closure

**Time:** 2026-10-02 18:51 KST  
**Status:** validated  
**Gate:** Gate G — Documentation and handoff  

### Objective

Explicit user authorization에 따라 PR #11을 `main`에 merge하고 14번째 WMA migration target의 main-integration / Gate G closure를 기록한다.

### Starting point

- PR #11 open.
- Branch head `89cc8e07a1e8d2168ced4a1d323fc9387f614e37`.
- Base `main@900e6a39119cfc1b247ec6449ba3b561d0db2e87`.
- USER-VERIFIED Gate F PASS.
- Branch was 11 commits ahead / 0 behind main before merge.
- GitHub mergeability briefly reported an unknown/recalculation state; raw PR data confirmed `mergeable_state=unknown`, not a conflict.

### Work performed

- PR #11 merge executed with expected head SHA guard.
- GitHub returned successful merge.
- Current `main` head was re-read and confirmed as the merge commit.
- PR state was re-read and confirmed closed / merged.
- Migration-map EN/KO pair and worklog handoff were updated for final integration closure.

### Result

```text
PR: #11
state: closed
merged: true
merged at: 2026-10-02 18:51:27 KST
merge commit: d4627aa1ee2d4ec96330bb21aa051889d67d05de
```

Fourteenth target:

```text
Gate A: COMPLETE
Gate B: COMPLETE
Gate C: COMPLETE
Gate D: COMPLETE
Gate E: IMPLEMENTED
Gate F: PASS
Gate G: COMPLETE
main integration: COMPLETE
```

### Validation

Merge carried the exact reviewed/validated branch head into `main`.

Accepted executable evidence remains:

```text
10 passed in 0.47s
4 passed in 0.58s
161 passed in 2.75s
All checks passed!
```

No production code was changed after the merge by this closure step, so the executable suite was not re-run post-merge.

### Documentation impact

Updated on `main`:

- `docs/migration/migration-map.md`
- `docs/migration/migration-map.ko.md`
- `docs/worklog/renewal-worklog.ko.md`

### Compatibility

No compatibility decision changed during integration closure. Frozen WMA legacy-compatibility semantics remain authoritative.

### Risks / unknowns

None for the fourteenth-target integration closure.

### Next action

Return to Gate A inventory and select the fifteenth migration target from the remaining evidence-backed candidates.

### References

- PR: https://github.com/dj3r-lab/stockexercise/pull/11
- Merge commit: `d4627aa1ee2d4ec96330bb21aa051889d67d05de`
- Docs: migration-map section 24.14



## WL-20261006-01 — Fifteenth target selection and SmallMT Gate B trace

**Time:** 2026-10-06 17:30 KST  
**Status:** validated  
**Gate:** Gate B — As-is behavior and data flow

### Objective
`SmallMT.csv` 기반 dollar-market-timing path를 15번째 migration target으로 선정하고 source/input/state-transition flow를 검증한다.

### Result
Gate A selection과 Gate B trace를 완료했다. 3,897 quant dates 모두 FX/SmallMT와 정렬되며, 189 month transitions, 83 intra-month USD buys, 321 stop-trigger rows를 확인했다. 83 SmallMT buy는 모두 same-row liquidation이다. Negative USD-holding row는 3개다. Final Asset은 `600856828`, MDD는 `-13.85%`, CAGR은 `0.17088782893922638`이다.

### Decisions
Gate D compatibility decision과 production interface change는 아직 없다. Same-row liquidation과 negative USD holdings는 observed legacy behavior로만 기록한다.

### Validation
Fixed legacy revision의 exact source/input을 사용해 source-order replay를 수행했다. Gate C oracle/checksum은 아직 freeze하지 않았다.

### Next action
Deterministic 3,897-row Gate C full-state oracle을 provenance/checksum과 함께 freeze한다.


## WL-20261006-02 — SmallMT Gate C full-state oracle freeze

**Time:** 2026-10-06 17:45 KST  
**Status:** validated  
**Gate:** Gate C — Baseline capture

### Objective
15번째 SmallMT target의 source-derived 3,897-row state path를 deterministic regression oracle로 freeze한다.

### Result
`tests/fixtures/usd_quant_smallmt/expected_states.csv`와 `metadata.json`을 생성했다. Expected-state fixture는 3897 rows이며 Git blob은 `784a49c56e9f5d967238b677d2aeb1346099d354`, SHA-256은 `99dc63929c2e7629b509e21338dae7654856c87ebc128788d0dbb6a99fe6a5a6`다.

Readback 검증에서 SmallMT entry 83, stop-trigger 321, monetary liquidation 103, same-row entry/liquidation 83, negative-USD-holding row 3, final Asset `600856828`, MDD `-13.85%`가 frozen evidence와 일치했다.

### Decisions
None. Gate C는 behavior만 freeze한다.

### Next action
Gate D에서 preserve/fix/redesign/defer semantics와 shared-accounting reuse boundary를 결정한다.


## WL-20261006-03 — SmallMT Gate D KEEP WITH FIX decision

**Time:** 2026-10-06 18:10 KST  
**Status:** validated  
**Gate:** Gate D — Migration decision

### Result
사용자 승인 option B를 적용해 15번째 target을 KEEP WITH FIX로 분류했다. New-entry stop deferral과 long-only monthly sell fallback을 승인했다. Legacy Gate C oracle은 보존하고 corrected 3,897-row acceptance fixture를 별도로 freeze했다.

Corrected path: SmallMT entry 44, stop liquidation 56, long-only fallback 3, same-row entry/liquidation 0, negative USD holdings 0, final Asset `650691361`, MDD `-6.33%`.

### Compatibility
이번 target은 두 verified defect에 대해 intentionally incompatible하다. Existing shared compatibility accounting kernel은 변경하지 않는다.

### Next action
Gate E target-specific implementation 및 corrected row-level regression test 작성.


## WL-20261006-04 — Corrected SmallMT Gate E implementation

**Time:** 2026-10-06 18:18 KST  
**Status:** implemented  
**Gate:** Gate E — Small implementation slice

### Result
Target-local corrected implementation을 추가했다:
- `src/stockexercise/usd_quant_smallmt.py`
- `src/stockexercise/usd_quant_smallmt_csv.py`
- `tests/test_usd_quant_smallmt.py`
- `tests/test_usd_quant_smallmt_regression.py`

Implementation은 new-entry stop deferral과 long-only monthly fallback을 반영하며 `usd_quant_accounting`은 변경하지 않는다.

### Validation
Static review에서 production/test line-length >100은 0이다. Corrected full-regression test는 3,897-row fixture의 event/state/summary를 비교하고 same-row entry/liquidation 0, negative USD holdings 0을 요구한다.

Executable pytest/Ruff는 현재 GitHub-hosted CI가 없고 repository-local runner를 사용할 수 없어 아직 수행하지 않았다.

### Next action
사용자 repository environment에서 focused tests, full repository pytest, Ruff를 실행한다.


## WL-20261006-05 — Gate F initial run and test-only correction

**Time:** 2026-10-06 18:26 KST  
**Status:** in progress  
**Gate:** Gate F — Validation and regression

### Objective
User-local Gate F results를 판독하고 failure 원인을 production defect와 test defect로 분리한다.

### Result
Initial focused run은 `1 failed, 3 passed in 1.17s`, complete repository는
`1 failed, 164 passed in 5.42s`, Ruff는 `F841` 1건이었다.

Failure 원인은 `test_invalid_initial_dates_are_rejected`가 invalid-date `config`를 생성하고도
`run_usd_quant_smallmt`에 전달하지 않은 test-only defect다. Production implementation 변경은
필요하지 않다.

### Correction
`run_usd_quant_smallmt(fx_rows, quant_rows, signal_rows, config)`로 test call을 수정했다.

### Next action
Branch를 pull한 뒤 focused test, complete repository pytest, Ruff를 다시 실행한다.


## WL-20261006-06 — SmallMT Gate F executable acceptance

**Time:** 2026-10-06 18:31 KST  
**Status:** validated  
**Gate:** Gate F — Validation and regression

### Result
Test-only correction 이후 USER-VERIFIED 재실행이 모두 통과했다.

```text
focused SmallMT: 4 passed in 0.24s
complete repository: 165 passed in 2.59s
Ruff: All checks passed!
```

### Interpretation
- corrected SmallMT focused behavior PASS;
- corrected 3,897-row regression oracle PASS;
- complete repository regression PASS;
- lint PASS;
- production implementation 추가 수정 불필요.

### Gate status
Gate F: **PASS**.

### Next action
Gate G documentation/handoff와 final branch-vs-main integration review를 수행한다.


## WL-20261006-07 — Fifteenth target Gate G final branch review

**Time:** 2026-10-06 18:31 KST  
**Status:** validated  
**Gate:** Gate G — Documentation and handoff

### Result
`main@d50c84bef9987f984587b8b76cc8ee18d669ee1d` 대비 reviewed branch
`467ef74b5093c7bd09ad3a2a55a6644d1068ceac`의 tree를 비교했다.

Changed path는 22개다. Existing production module 수정은 없고, production addition은
`usd_quant_smallmt.py`와 `usd_quant_smallmt_csv.py` 두 파일뿐이다. Shared
`usd_quant_accounting`도 unchanged다. 나머지는 target fixture/test 및 canonical/operational docs다.

Gate F evidence:
`4 passed in 0.24s`, `165 passed in 2.59s`, `All checks passed!`.

### Integration review
**CLEAN / PR READY**.

### Next action
Explicit authorization을 받으면 pull request를 생성하고 integration review를 수행한다. Merge는 별도 승인 전에는 수행하지 않는다.


## WL-20261006-08 — PR #12 creation and integration review

**Time:** 2026-10-06 18:36 KST  
**Status:** validated  
**Gate:** Gate G — Integration review

### Result
PR #12 `feat: add corrected SmallMT dollar market timing`을 생성했다.

```text
head: c815d8ef0c9100ae54e2e63a34b3bc9e9418240a
base: d50c84bef9987f984587b8b76cc8ee18d669ee1d
state: open
mergeable: true
mergeable_state: clean
rebaseable: true
changed files: 24
commits: 10
```

GitHub-hosted combined status와 PR-triggered workflow run은 0건이고, review/review thread도 0건이다.

### Validation carried into integration review
- focused SmallMT: `4 passed in 0.24s`
- complete repository: `165 passed in 2.59s`
- Ruff: `All checks passed!`

### Integration review
**CLEAN / READY FOR MERGE AUTHORIZATION**.

### Next action
사용자의 explicit merge authorization이 있으면 expected-head guard를 사용해 PR #12를 merge한다.


## WL-20261006-09 — PR #12 main integration closure

**Time:** 2026-10-06 18:39 KST  
**Status:** validated  
**Gate:** Gate G — Main integration closure

### Result
PR #12 `feat: add corrected SmallMT dollar market timing`을 `main`에 merge했다.

```text
merged head: 8398af6bb099bc5a5c2e634292b4b7f8a410c1ad
previous main: d50c84bef9987f984587b8b76cc8ee18d669ee1d
merge commit: 716f9100f58e0ac839cb6856f0d328fc36084af4
```

PR 상태는 closed / merged이며 `main`이 merge commit을 가리키는 것을 확인했다.

### Validation carried into merge
- focused SmallMT: `4 passed in 0.24s`
- complete repository: `165 passed in 2.59s`
- Ruff: `All checks passed!`

Merged head는 exact USER-VERIFIED branch head다. Merge 이후 production code 변경은 없으며 이 closure commit은 documentation-only이므로 suite를 다시 실행하지 않았다.

### Final target status
15번째 SmallMT target Gates A–G 및 main integration: **COMPLETE**.

### Next action
2026-09-28 backlog의 remaining INSPECT 6개 family를 Gate A에서 다시 평가하고, 실제 MIGRATE 승격 대상이 있을 때만 16번째 target을 선정한다.


## WL-20261006-10 — Remaining INSPECT disposition and target #16 selection

**Time:** 2026-10-06 18:48 KST  
**Status:** validated  
**Gate:** Gate A — Inventory

### Objective
15번째 target 통합 이후 remaining INSPECT 6개 family를 다시 평가하고 실제 16번째 migration target으로 승격할 대상을 결정한다.

### Result
- `포트폴리오 이론.ipynb`: **MIGRATE**, target #16으로 선정.
- Pine-script strategy: **INSPECT / DEFER**.
- Remaining TradingView/crypto `.cell`: **ARCHIVE**.
- Latest domestic acquisition legacy implementation: **ARCHIVE / future redesign if needed**.
- Unmigrated volatility-breakout helper branch: **ARCHIVE**.
- Local-only `코스피 코스닥 정보/`: **INSPECT / DEFER**.

Portfolio target primary source는 notebook blob `63e686139055ccc3ea72d785dd07a5648029800a`, cell 0 / id
`ed439de7`이다. Source는 seed 없는 1,751 random hyperspherical sample, squared non-negative weights,
portfolio equity synthesis, CAGR/MDD/daily std, hard-coded CAGR 0.543 floor, minimum-risk retained sample
선택을 수행한다. Stored output은 없다.

### Decision
16번째 target = **portfolio allocation / constrained random-search optimizer**.

이는 compatibility decision이 아니다. Exact historical input combination, randomness, positional
alignment, hard-coded thresholds 때문에 Gate B/C evidence가 필요하다.

### Next action
Gate B에서 notebook variant와 representative input workbook의 as-is flow를 deep trace한다.


## WL-20261006-11 — Target #16 Gate B portfolio-optimizer deep trace

**Time:** 2026-10-06 19:11 KST  
**Status:** validated  
**Gate:** Gate B — As-is behavior and data flow

### Objective
Target #16의 source variant, input workbook contract, randomness, alignment, metric/output flow를 deep trace한다.

### Result
Primary source를 `포트폴리오 이론.ipynb` cell 0 / `ed439de7`로 확정했다. Cell 1은 manual evaluator이며 cell 2와 cell 16은 primary optimizer와 동등하지 않은 experimental/inconsistent variant다.

Primary flow는 ordered strategy-equity curve -> 1,751 random allocation -> static composite equity -> CAGR/daily population std/MDD -> CAGR 0.543 floor -> minimum daily-std selection -> asymmetric three-decimal rounding이다.

Upstream workbook writer가 `Date, Asset, CAGR, MDD`를 pandas default index와 함께 저장하고 optimizer가 `iloc[b][2]`로 Asset을 positional access하는 구조를 확인했다. Date는 first workbook만 사용하며 다른 input에 date join/validation이 없다.

Source formula에서 four-input sampler expected weight가 position별 0.5 / 0.25 / 0.125 / 0.125임을 수학적으로 확인했다. 따라서 input order는 financially material하다.

### Reproducibility
Historical exact input order, RNG seed/state, stored selected output이 없으므로 historical final-weight oracle은 복구할 수 없다. 이는 Gate C에서 명시적으로 제한해야 한다.

### Gate status
Gate B: **COMPLETE**.

### Next action
Gate C에서 immutable source characterization과 explicit input order/seed를 가진 deterministic representative replay를 분리해 baseline을 설계한다.


## WL-20261006-12 — Target #16 Gate C characterization builder

**Time:** 2026-10-06 21:39 KST  
**Status:** in progress  
**Gate:** Gate C — Baseline capture

### Objective
Historical selected optimizer output이 없는 상태에서 reproducible characterization baseline 생성 절차를 고정한다.

### Result
Stdlib-only builder와 README를 commit했다. Builder는 archived XLSX schema/date alignment를 검증하고
cell-0 random-search formula를 explicit seed/order로 replay한다.

Representative parameter:
- input order: archived 4-ETF family explicit order
- seed: 0
- trials: 1,751
- CAGR floor: 0.543
- initial Asset: 250,000 KRW

Seed/order는 historical fact가 아니라 characterization parameter다.

### Validation
Builder source committed. Real XLSX replay: NOT RUN in agent runtime.

### Next action
Local checkout에서 builder를 실행하고 console output을 확인한 뒤 generated fixture를 commit/readback한다.


## WL-20261006-13 — Target #16 Gate C characterization readback closure

**Time:** 2026-10-06 22:10 KST  
**Status:** validated  
**Gate:** Gate C — Baseline capture

### Objective

이미 생성·commit된 portfolio-optimizer characterization fixture를 repository에서 다시 읽어
source provenance, file identity, trial selection, summary metric을 검증하고 Gate C를 공식적으로
종료한다.

### Starting point

- Gate B는 complete였다.
- Stdlib-only builder는 commit되어 있었다.
- Branch head `6174bbfb58138ce1162c7e931c08b08581012527`에 generated fixture가 존재했지만
  worklog/canonical docs는 아직 local fixture generation pending 상태였다.
- Historical selected output, RNG seed/state, exact historical ordered input list는 archival evidence에
  존재하지 않으므로 historical final-weight equivalence는 복구할 수 없다.

### Scope inspected

- `tests/fixtures/portfolio_optimizer/input.csv`
- `tests/fixtures/portfolio_optimizer/expected_trials.csv`
- `tests/fixtures/portfolio_optimizer/expected_selected_equity.csv`
- `tests/fixtures/portfolio_optimizer/metadata.json`
- `tests/fixtures/portfolio_optimizer/build_fixture.py`
- exact four archived XLSX inputs at legacy revision
  `7574aea6b09207b9704261338c3da10071d9cc95`
- primary notebook `실험용/변동성돌파/포트폴리오 이론.ipynb`
- paired validation/migration canonical docs

### Work performed

- Generated CSV 3개의 UTF-8 byte count와 SHA-256을 독립적으로 계산해 metadata와 대조했다.
- Exact legacy revision에서 four XLSX의 Git blob과 raw SHA-256을 다시 검증했다.
- Input calendar row count/order/duplicate 여부를 확인했다.
- 1,751 trial을 readback하여 eligible count와 minimum-daily-std selection을 다시 계산했다.
- Selected trial 339의 full-precision weights/metrics를 metadata와 대조했다.
- Rounded selected-equity path에서 final Asset, CAGR, daily std, MDD를 독립 재계산했다.
- Canonical validation EN/KO와 migration-map EN/KO를 Gate C complete 상태로 동기화했다.

### Result

VERIFIED:

```text
input rows: 338
trial rows: 1751
eligible candidates: 1661
selected trial: 339

full-precision:
weights = [0.4505739651762505,
           0.21484883886081071,
           0.2718084908936947,
           0.06276870506924413]
Asset = 468575
CAGR = 0.5847926068661335
daily std = 0.009319908230117203
MDD = -8.31%

rounded replay:
weights = [0.45, 0.214, 0.271, 0.06499999999999995]
Asset = 468790
CAGR = 0.5853255350631232
daily std = 0.009321705134135804
MDD = -8.29%
CAGR floor = PASS
```

Generated CSV byte counts/SHA-256은 metadata와 exact match했다. Four archived XLSX의 Git blob과
raw SHA-256도 metadata와 exact match했다.

### Decisions

Gate C validation decision only:

- deterministic representative characterization baseline을 target #16 Gate C baseline으로 freeze한다.
- seed 0과 explicit four-ETF input order는 historical provenance가 아니라 characterization
  parameter다.
- historical selected-weight equivalence는 주장하지 않는다.
- preserve/fix/redesign semantics는 Gate D로 넘긴다.

### Validation

- `input.csv`: 338 data rows, strict increasing / unique dates, SHA-256
  `13dcb783048aaa8d9e118879302f77bf65bcdbfaeb89341dd8613b754773cfff`.
- `expected_trials.csv`: 1,751 rows, eligible 1,661, selected trial 339, SHA-256
  `b5020409afcf7e9a6a371b8fd4ebd69ded039f708c280940475646a09f63486d`.
- `expected_selected_equity.csv`: 338 rows, SHA-256
  `fca50ef917a959e7f231d672c2438582b774ed1f1945672eef3771bb838b68fb`.
- Independent rounded-path recomputation matched final Asset/CAGR/MDD exactly; daily std cross-runtime
  difference was `1.734723475976807e-18`.
- Production code change가 없으므로 repository-wide pytest/Ruff는 이번 closure에서 재실행하지 않았다.

### Documentation impact

Updated and synchronized:

- `docs/validation.md`
- `docs/validation.ko.md`
- `docs/migration/migration-map.md`
- `docs/migration/migration-map.ko.md`
- `docs/worklog/renewal-worklog.ko.md`

### Compatibility

- Renewal production behavior change 없음.
- Historical compatibility claim 추가 없음.
- Frozen artifact는 characterization-only baseline이다.
- Gate D 이전에 financially/architecturally meaningful semantics를 승인하지 않았다.

### Risks / unknowns

- Historical exact optimizer output/weights는 복구 불가.
- Source sampler는 input-order-biased다.
- Legacy source는 positional alignment, asymmetric rounding, hard-coded threshold/capital,
  zero-eligible uncaught failure를 포함한다.
- 위 항목의 migration classification은 아직 결정되지 않았다.

### Next action

Gate D에서 target #16의 observed behavior를 KEEP SEMANTICS / KEEP WITH FIX / REDESIGN / DROP /
DEFER로 분류하고, Gate E에 허용할 최소 implementation contract를 확정한다.

### References

- Generated-fixture head before closure: `6174bbfb58138ce1162c7e931c08b08581012527`
- Builder commit: `9d5bf99ed5af12772a8da84f78670a4b444605db`
- Canonical documentation commits:
  - `36a9a3ff4c7a53aaaceedb94395909034347626b`
  - `4eae0de92d595d5fde802b64526c7a1d3da9bd32`
  - `456c521c1cd0169b58e9e32e9187ab92239dace2`
  - `b49e3efe76593341e7729e4858fba4c502c17398`
- Legacy revision: `7574aea6b09207b9704261338c3da10071d9cc95`


## WL-20261006-14 — Target #16 Gate D redesign classification

**Time:** 2026-10-06 22:33 KST  
**Status:** validated  
**Gate:** Gate D — Migration decision

### Objective

Portfolio optimizer target의 Gate B/C evidence를 바탕으로 financially meaningful source semantics와
verified defect/ambiguity를 분리하고, Gate E에 허용할 최소 implementation contract를 확정한다.

### Starting point

- Gate C deterministic characterization baseline은 validated 상태였다.
- Historical selected output, RNG seed/state, exact historical ordered input list는 복구 불가능했다.
- Source-form sampler는 four-input case에서 position별 expected candidate weight가
  `0.5 / 0.25 / 0.125 / 0.125`로 분석되어 input-order bias가 확인됐다.
- Legacy source는 positional calendar alignment, asymmetric post-selection rounding, hard-coded
  parameters, zero-eligible uncaught failure를 포함했다.

### Scope inspected

- `stockexercise-legacy/실험용/변동성돌파/포트폴리오 이론.ipynb`
  - primary cell 0 / `ed439de7`
  - comparison cells 1, 2, 16
- `tests/fixtures/portfolio_optimizer/*`
- `src/stockexercise/metrics.py`
- `pyproject.toml`
- target #16 sections in canonical data-flow, backtest-assumptions, migration-map, validation,
  architecture, and legacy-deviations documentation

### Work performed

Gate D classification을 다음과 같이 확정했다.

- **KEEP SEMANTICS / REIMPLEMENT**
  - static long-only allocation role;
  - non-negative weights summing to one;
  - source integer-truncated composite equity;
  - adjacent simple returns;
  - unannualized daily population std objective;
  - `CAGR >= cagr_floor` eligibility;
  - minimum daily-std candidate selection;
  - calendar-day / 365 CAGR;
  - shared running-peak MDD;
  - no additional portfolio-layer fees/slippage/rebalancing.
- **REDESIGN**
  - order-biased hyperspherical sampler -> explicit seeded exchangeable Dirichlet(1,...,1) sampler;
  - row-position alignment -> exact common-calendar curve validation;
  - hard-coded trials/floor/capital/randomness -> explicit immutable config.
- **DROP from financial state**
  - asymmetric three-decimal post-selection truncation/replay.
- **KEEP WITH FIX**
  - zero eligible candidate -> explicit `NoEligiblePortfolioError`.
- **DEFER**
  - deterministic/global optimization, mean-variance/Sharpe/turnover objectives, short/leverage,
    automatic starting-capital normalization, generic portfolio/optimizer framework, persistence/reporting.

### Result

Gate D는 **COMPLETE**다.

Approved Gate E target:

```text
src/stockexercise/constrained_portfolio_search.py

PortfolioSearchConfig
PortfolioEquityCurve
PortfolioSearchCandidate
PortfolioSearchPoint
PortfolioSearchResult
NoEligiblePortfolioError
run_constrained_portfolio_search(...)
```

Optional normalized CSV adapter:

```text
src/stockexercise/constrained_portfolio_search_csv.py
load_constrained_portfolio_search_csv(...)
```

Sampler는 Python standard library만 사용해 각 coordinate에 동일한 exponential-transform rule을
적용하는 exchangeable Dirichlet(1,...,1) construction으로 고정했다.

### Decisions

- Sampler bias는 verified defect라고 단정하지 않고 **deliberate REDESIGN**으로 기록한다.
- Gate C source sampler/rounded replay는 immutable characterization evidence로 유지한다.
- Gate E production result는 full-precision selected weight 하나만 사용한다.
- Seed는 모든 run에서 explicit하게 제공한다. Gate C의 seed 0은 historical default가 아니다.
- Existing `calendar_cagr` / `running_peak_mdd`는 재사용한다.
- New generic optimizer hierarchy 또는 mode flag는 도입하지 않는다.

### Validation

Documentation-level Gate D consistency review:

- primary legacy cell 0을 다시 읽어 source trial count, sampler, integer equity, objective,
  threshold, rounding, zero-eligible behavior를 재확인했다.
- `src/stockexercise/metrics.py`가 approved CAGR/MDD formulas와 일치함을 확인했다.
- Runtime dependency가 비어 있는 현재 package policy를 확인해 standard-library-only target을 유지했다.
- Gate E validation contract에 source evaluator anchor와 redesigned seeded-search acceptance를 분리했다.
- No production code was changed in Gate D, so pytest/Ruff were not rerun.

### Documentation impact

Updated and synchronized:

- `docs/migration/migration-map.md`
- `docs/migration/migration-map.ko.md`
- `docs/backtest-assumptions.md`
- `docs/backtest-assumptions.ko.md`
- `docs/validation.md`
- `docs/validation.ko.md`
- `docs/architecture.md`
- `docs/architecture.ko.md`
- `docs/migration/legacy-deviations.md`
- `docs/migration/legacy-deviations.ko.md`
- `docs/worklog/renewal-worklog.ko.md`

### Compatibility

이번 target은 selected-portfolio historical compatibility target이 아니다.

Preserved claim:
- target-local source portfolio evaluator semantics.

Intentional incompatibilities:
- sampler distribution;
- input calendar/alignment validation;
- post-selection weight mutation;
- zero-eligible failure surface.

Historical selected weights/result를 재현한다는 claim은 하지 않는다.

### Risks / unknowns

- Redesigned sampler의 finite seed-0 result는 Gate E에서 새 renewal acceptance fixture로 freeze해야 한다.
- Random search는 sampled candidate set 밖의 global optimum을 보장하지 않는다.
- 다른 initial capital의 strategy-equity curve normalization policy는 아직 승인되지 않았다.

### Next action

Approved Gate D contract에 따라 target-local production module과 focused tests를 구현하고,
seed 0 / 1,751 trials / CAGR floor 0.543 / initial Asset 250,000의 redesigned renewal acceptance
fixture를 별도로 freeze한다.

### References

- Primary source: `stockexercise-legacy@7574aea6b09207b9704261338c3da10071d9cc95/실험용/변동성돌파/포트폴리오 이론.ipynb`
- Gate C characterization: `tests/fixtures/portfolio_optimizer/`
- Migration decision: `docs/migration/migration-map.md` section 26.5
- Validation contract: `docs/validation.md` section 60
- Planned architecture: `docs/architecture.md` section 50
- Intentional deviations: `docs/migration/legacy-deviations.md` section 2

## WL-20261026-01 — Gate F renewal reference correction

**Time:** 2026-10-26 12:53 KST
**Status:** in progress — executable rerun pending
**Gate:** Gate F — Validation and regression

### Objective
Gate F regression mismatch를 원인에 따라 분리하고 잘못된 renewal acceptance reference만 정정한다.

### Starting point
사용자 로컬 focused tests `29 passed, 1 failed`. Selected daily std:
expected 0.009315597261120669, actual 0.009315598744769317. 한편 선택된 trial 1270,
eligible count 1634, final Asset 465933, CAGR은 기존 assertion들을 통과했다.

### Scope inspected
- `tests/fixtures/portfolio_optimizer/input.csv` / 기존 `renewal_acceptance_seed0.json`
- `src/stockexercise/constrained_portfolio_search.py`
- `tests/test_constrained_portfolio_search_regression.py`
- `docs/validation.md`와 `.ko.md` counterpart

### Work performed
승인된 Python sampler / evaluator로 frozen input을 독립 재계산했다.
기존 reference의 첫 equity 불일치 20220104, 총 1 row를 확인했다.
New acceptance fixture의 selected equity path와 std를 정정했다.
정정된 selected daily std: 0.009315598744769317.

### Result
Reference correction prepared/applied. Production code와 frozen Gate C fixture는 unchanged.
Gate E implemented; Gate F validation rerun pending.

### Decisions
None. Gate D 계약은 변경하지 않았다. 기존 acceptance 계산값의 불일치를 정정한 것이다.

### Validation
Initial user-local Gate F: 29 passed, 1 failed (daily_std assertion).
Independent Python reference cross-check: recalculated selected path, std, and summary invariants.
Post-correction pytest/Ruff: NOT RUN; requires user-local execution.

### Documentation impact
`docs/validation.md` 및 `docs/validation.ko.md`의 수치를 정정하고 60.6 correction 근거를 기록했다.

### Compatibility
Gate C legacy characterization unchanged. Gate D redesigned sampler semantics unchanged.

### Risks / unknowns
새 fixture와 production implementation의 전 경로 비교는 재실행이 필요하다.

### Next action
Run target-focused pytest, entire repository pytest, and Ruff in the user checkout.

### References
- Code: `src/stockexercise/constrained_portfolio_search.py`
- Tests: `tests/test_constrained_portfolio_search_regression.py`
- Docs: `docs/validation.md` section 60.6 and `.ko.md` counterpart
- Git: `renewal/target16-portfolio-optimizer-gate-b`, result commit: not committed

## WL-20261026-02 — Gate F user-local rerun accepted; Gate G documentation prepared

**Time:** 2026-10-26 13:17 KST
**Status:** validated — Gate F PASS; Gate G review pending
**Gate:** Gate G — Documentation and handoff

### Objective
User-local target #16 regression acceptance를 검증 상태로 기록하고 영문·국문 canonical
문서와 README의 현재 상태를 동기화한다.

### Starting point
Gate E 구현 후 잘못된 renewal acceptance reference 때문에 최초 focused test는
`29 passed, 1 failed`였으며, 해당 오류를 별도 정정했다. 정정 후 전체 acceptance 대기 상태였다.

### Scope inspected
- `src/stockexercise/constrained_portfolio_search.py`, target #16 tests and new acceptance fixture
- `docs/validation.*`, `docs/migration/migration-map.*`, `docs/architecture.*`, `docs/data-flow.*`
- `README.md`, `README.ko.md`, 기존 Work Log correction record
- Original frozen Gate C files are explicitly excluded from edits.

### Work performed
- 사용자가 보고한 executable Gate F 결과를 공식 validation section 60.7에 기록.
- Migration/architecture/data-flow 영문·국문 쌍의 후속 상태를 추가.
- README의 12-target/135-pass stale current summary를 15-target main/195-pass local branch로 분리.
- 기존 reference correction history는 덮어쓰지 않고 보존.

### Result
Target #16 Gate F: **validated (user-reported)**. Gate G documents: updated locally;
full diff/staging review pending. GitHub commit, push, PR, merge: not performed.

### Decisions
None. Approved Gate D sampler, financial conventions, and intentional deviations unchanged.

### Validation
VERIFIED (user-reported from local notebook): `python -m pytest -q` => `195 passed in 3.70s`;
`python -m ruff check .` => `All checks passed!`; `git diff --check` => no output.
New documentation changes still require local diff review after applying this handoff update.

### Documentation impact
`docs/validation.*` section 60.7, `docs/migration/migration-map.*` section 26.7,
`docs/architecture.*` section 50.2, `docs/data-flow.*` section 34,
`README.md` and `README.ko.md`; Work Log snapshot and this entry.

### Compatibility
Source-form Gate C characterization left frozen. Source evaluator arithmetic is preserved;
Dirichlet sampler, alignment enforcement, selected-weight precision, and no-eligible error
are Gate D-approved redesigns. Historical selected portfolio equivalence is not claimed.

### Risks / unknowns
No direct agent execution of the complete private local checkout; executable evidence is user-reported.
No hosted CI check or merged-branch acceptance yet. README remains an overview rather than a
runnable end-to-end demonstration.

### Next action
Inspect local `git diff`, explicitly stage the target #16 files and paired documentation,
then run `git diff --cached --check` before preparing the branch commit.

### References
- Code: `src/stockexercise/constrained_portfolio_search.py`
- Tests: `tests/test_constrained_portfolio_search.py`, `tests/test_constrained_portfolio_search_regression.py`
- Docs: `docs/validation.md` 60.7 and `.ko.md`; `docs/migration/migration-map.md` 26.7 and `.ko.md`
- Git: branch `renewal/target16-portfolio-optimizer-gate-b`; base `b6f90c4e40e27689436cc5084857db7cf7e831ab`; result commit not committed

## WL-20261026-03 — Target #16 pushed-branch handoff

**Time:** 2026-10-26 13:49 KST
**Status:** validated — branch pushed; PR/integration pending
**Gate:** Gate G — Documentation and handoff

### Objective
16번째 target의 구현 커밋 및 GitHub Push 이후 상태를 실제 Git evidence와 일치시킨다.

### Starting point
Gate F 사용자 로컬 검증은 PASS였고 Gate G 문서가 준비되었으나,
README와 최신 snapshot에는 구현 커밋 전 상태가 남아 있었다.

### Scope inspected
- GitHub `main`과 `renewal/target16-portfolio-optimizer-gate-b` 비교
- 구현 커밋 `c4bf655133369ad2430288614fe4b1be8c396889` 및 변경 파일 16개
- README 영문·국문, migration-map 영문·국문, Current Handoff Snapshot

### Work performed
- README의 현재 상태를 커밋·Push 완료로 변경하고 `main` 미통합 상태를 유지함.
- 영문·국문 migration-map에 Gate G branch-handoff section 26.8 추가.
- Current Handoff Snapshot을 PR 생성·검토 단계로 갱신.
- 기존 chronological log의 과거 기록은 보존하고 이 entry를 추가함.

### Result
VERIFIED (GitHub readback): target branch head `c4bf655133369ad2430288614fe4b1be8c396889`;
`main` 대비 22 ahead / 0 behind; Gates A–G 전체 변경 파일 27개;
해당 시점 open PR 없음. 이번 후속 문서 커밋은 아직 생성하지 않았다.

### Decisions
None. Approved Gate D financial/search semantics unchanged.

### Validation
VERIFIED (user-local, preceding implementation commit): complete pytest
`195 passed in 3.70s`; Ruff `All checks passed!`; Git diff whitespace checks PASS.
이번 문서-only patch는 로컬 검사 후 별도 커밋으로 게시할 예정이다.
GitHub-hosted CI runs/checks: NONE observed; no CI PASS claim.

### Documentation impact
`README.md`, `README.ko.md`, `docs/migration/migration-map.md`,
`docs/migration/migration-map.ko.md`, Current Handoff Snapshot.

### Compatibility
Gate C source characterization unchanged. Approved Dirichlet redesign remains
an intentional deviation; historical selected-portfolio equivalence is not claimed.

### Risks / unknowns
PR mergeability/merged state has not been reviewed; hosted CI is not configured.

### Next action
Commit and push this documentation handoff; create and review PR into `main`.

### References
- Code: `src/stockexercise/constrained_portfolio_search.py`
- Tests: `tests/test_constrained_portfolio_search.py`; `tests/test_constrained_portfolio_search_regression.py`
- Docs: migration-map section 26.8 / Korean counterpart; validation section 60.7
- Git: `renewal/target16-portfolio-optimizer-gate-b`; implementation commit `c4bf655133369ad2430288614fe4b1be8c396889`

## WL-20261026-04 — Target #16 PR #13 main integration closure

**Time:** 2026-10-26 14:11 KST
**Status:** validated — merged into main; documentation-only closure prepared locally
**Gate:** Gate G — Documentation and handoff

### Objective
PR #13의 실제 `main` 통합을 검증하고 16번째 target의 최신 상태와 후속 작업을 정리한다.

### Starting point
16번째 target Gate F는 사용자 로컬에서 PASS였으며 Gate G 문서화와 PR 리뷰가 완료됐다.
기존 최신 문서에는 PR 통합 이전 상태가 남아 있었다.

### Scope inspected
- GitHub PR #13 상태, merge commit 및 `main` HEAD
- README 영문·국문, migration-map 영문·국문, validation 영문·국문
- Work Log의 Current Handoff Snapshot과 직전 `WL-20261026-03` 기록
- `renewal_acceptance_seed0.json`의 status와 변동 없는 금융 수치

### Work performed
- VERIFIED: GitHub PR #13이 2026-10-26 13:59:39 KST에 `main`으로 병합되었다.
- Main merge commit `75b2875c07bfea5dd7eec1f095d9d3aafd68b004` 및 PR head `107730095f71cb96a3a98678958301d14b980761` 확인.
- README에서 `main` 통합 대상 수를 16개로 갱신하고 별도 사후 테스트 미실행을 명시.
- 영문·국문 migration-map 및 validation에 integration closure를 append.
- Renewal acceptance fixture의 상태 문구만 갱신하도록 준비 (금융 데이터 불변).
- 과거 chronological entry는 수정하지 않고 최신 snapshot과 이번 entry를 갱신.

### Result
Target #16 Gate G integration: **VERIFIED COMPLETE**. Post-merge documentation-only patch는
로컬에 준비되었으며 `main`에 대한 별도 커밋/Push는 아직 수행하지 않았다.

### Decisions
None. Gate D approved redesign and financial contract remain unchanged.

### Validation
VERIFIED (GitHub): PR #13 merged=true, merge commit `75b2875c07bfea5dd7eec1f095d9d3aafd68b004`,
reviewed head `107730095f71cb96a3a98678958301d14b980761`. USER-REPORTED pre-merge source-branch: full pytest
`195 passed in 3.70s`, Ruff PASS, whitespace checks PASS. No independent post-merge
`main` pytest/Ruff or hosted CI PASS asserted. Documentation patch requires user-local
pytest, Ruff and `git diff --check` after application.

### Documentation impact
`README.md`, `README.ko.md`, `docs/migration/migration-map.md`,
`docs/migration/migration-map.ko.md`, `docs/validation.md`, `docs/validation.ko.md`;
Current Handoff Snapshot, this Work Log entry; renewal acceptance JSON status only.

### Compatibility
Gate C fixture remains immutable. Gate D redesigned seed-0 acceptance metrics and equity
path remain unchanged. Historical selected portfolio equivalence is not claimed.

### Risks / unknowns
No separate post-merge `main` suite or GitHub-hosted CI verification is available yet.

### Next action
Locally review `git diff`, run pytest/Ruff/whitespace checks, and commit the documentation-only
closure to `main`. Afterward select the next candidate under Gate A.

### References
- PR: `https://github.com/dj3r-lab/stockexercise/pull/13`
- Git: `main@75b2875c07bfea5dd7eec1f095d9d3aafd68b004`, reviewed PR head `107730095f71cb96a3a98678958301d14b980761`
- Code: `src/stockexercise/constrained_portfolio_search.py`
- Tests: `tests/test_constrained_portfolio_search.py`, `tests/test_constrained_portfolio_search_regression.py`
- Docs: migration-map section 26.9 / Korean counterpart; validation section 60.8 / Korean counterpart

## WL-20261026-05 — Post-merge verification report and Gate A handoff correction

**Time:** 2026-10-26 14:36 KST  
**Status:** in progress — Gate A backlog disposition  
**Gate:** Gate G — Documentation and handoff (transition to Gate A)

### Objective

16번째 target의 이미 완료된 post-merge documentation closure를 실제 GitHub 상태와 일치시키고, 사용자 로컬 검증 보고 및 remaining Gate A 작업을 다음 세션에서 추적할 수 있도록 기록한다.

### Starting point

- GitHub `main` HEAD는 `acf2e9a1459fb973dcb07a0d0c5a534b669e081c`였다.
- PR #13 통합은 완료되었고, 이전 Snapshot에는 이미 수행된 documentation-only commit이 아직 대기 중이라고 기록되어 있었다.
- 최종 테스트 결과의 정확한 출력은 ChatGPT에 제공되지 않았으며, 기존 증거는 source branch의 `195 passed in 3.70s`였다.
- Canonical Gate A inventory는 Pine Script와 local-only KOSPI/KOSDAQ archive 두 family를 `INSPECT / DEFER`로 기록한다.

### Scope inspected

- `docs/worklog/renewal-worklog.ko.md` Snapshot 및 마지막 chronological entry
- `docs/migration/legacy-inventory.ko.md` section 11.11
- GitHub `main` branch HEAD 및 documentation-closure commit
- Archived `stockexercise-legacy/코인전략/파인스크립트 코드.txt` 및 `코인전략/` artifact listing
- 사용자의 전체 검증 명령 정상 실행 보고

### Work performed

- `Current Handoff Snapshot`의 완료 여부를 실제 `main` revision에 맞게 수정했다.
- 사용자 보고를 `USER-REPORTED`로 표시하고, test count와 raw logs 및 로컬 HEAD를 독립 확인하지 못한 점을 분리했다.
- Active gate를 Gate A로 전환하고 미해결 `INSPECT / DEFER` 두 family를 명시했다.
- Pine Script의 baseline 확인을 다음 단일 작업으로 정했다.
- 이전 chronological entry는 변경하지 않고 이 entry를 append했다.

### Result

- VERIFIED (GitHub): `main@acf2e9a1459fb973dcb07a0d0c5a534b669e081c`에 16번째 target의 documentation-only closure가 이미 반영되어 있다.
- USER-REPORTED: 제시된 로컬 pytest, Ruff, Git 검증 명령은 정상 실행되었다. 실제 terminal output과 정확한 통과 개수는 미제공이며 GitHub CI PASS를 주장하지 않는다.
- PLANNED: 미해결 Gate A 두 family의 evidence-based disposition. 새로운 Gate D migration decision은 없다.

### Decisions

None. Existing `INSPECT / DEFER` classification, portfolio redesign, compatibility contracts, and data policy remain unchanged.

### Validation

- GitHub readback: pre-update `main` HEAD `acf2e9a1459fb973dcb07a0d0c5a534b669e081c`; pre-update Work Log blob `7cfaa8c70c4575a1b9e75b66148860c754f8dd77`.
- USER-REPORTED: `py -3.12 -m pytest -q`, `py -3.12 -m ruff check .`, `git diff --check`, and other suggested Git commands executed normally; exact counts/output not independently captured.
- Agent-executed pytest/Ruff: NOT RUN — no attached local checkout/execution environment for the user's `main` working tree.
- GitHub-hosted CI: no completed check run available at the time of this handoff.

### Documentation impact

Only the non-canonical operational record `docs/worklog/renewal-worklog.ko.md` is updated. No canonical documentation change required: no new migration classification, verified finance semantics, architecture contract, or reproducible baseline has been established.

### Compatibility

No executable code, frozen fixture, financial rule, or legacy behavior was changed. No new compatibility claim is made.

### Risks / unknowns

- Exact local test count/output and locally verified revision are not independently available.
- Pine Script lower-timeframe TradingView context and baseline remain unresolved.
- Local-only dated domestic archive remains outside the available GitHub source snapshot.

### Next action

Compare `stockexercise-legacy/코인전략/` candidate trade/result artifacts with `코인전략/파인스크립트 코드.txt` and determine whether a reproducible historical baseline exists; record any verified new inventory facts in the synchronized canonical EN/KO inventory pair.

### References

- Code: `stockexercise-legacy/코인전략/파인스크립트 코드.txt`; `src/stockexercise/constrained_portfolio_search.py`
- Tests: `tests/test_constrained_portfolio_search.py`, `tests/test_constrained_portfolio_search_regression.py`; user-reported full-suite command
- Docs: `docs/migration/legacy-inventory.md`, `docs/migration/legacy-inventory.ko.md`, `docs/migration/migration-map.md`, `docs/validation.md` and matching Korean counterpart
- Git: `main@acf2e9a1459fb973dcb07a0d0c5a534b669e081c` before this log-only commit; https://github.com/dj3r-lab/stockexercise/pull/13

## WL-20261026-06 — Local 2023-02-28 archive sample inspection and Gate A continuation

**Time:** 2026-10-26 18:47 KST  
**Status:** in progress — domestic local archive provenance  
**Gate:** Gate A — Inventory

### Objective

사용자 요청에 따라 TradingView Pine Script migration은 `INSPECT / DEFER` 상태로 유지하고 local-only `코스피 코스닥 정보/`의 2023-02-28 historical input/output 표본을 검사하여 baseline 가능성과 provenance blocker를 확인한다.

### Starting point

- 이전 GitHub Work Log `WL-20261026-05`, `main@dd09322eed6b39141306d4495a45ca1e275ed7ab`.
- 기존 2022-10-04 snapshot 및 35-name output은 조사 완료되었지만 exact legacy selection transform과 PIT acquisition policy가 미해결이다.
- 새 파일은 사용자 업로드 `archive-sample-20230228.zip`, 내부 원본 3개다.

### Scope inspected

- `kospi20230228.xlsx`; `kosdaq20230228.xlsx`; `20230228추천종목.txt`
- Legacy `20221004추천종목.txt`
- Archived `stock program_ver_naver007KOSPI.ipynb`, `stock program_ver_naver007KOSDAQ.ipynb`, `Values.py`
- Canonical inventory/data-flow history 및 GitHub `main` before update.

### Work performed

- 업로드 ZIP의 원본 바이트와 개별 SHA-256를 검사하고 XLSX 내부 OOXML을 read-only로 분석했다.
- Stored data column schemas, sheet row counts, nonformula values, stock codes, recommendation exact-name join과 eligibility discrepancy를 확인했다.
- 2022-10-04 archived recommendation과 2023-02-28 recommendation의 공통 회사명을 비교했다.
- Writer 후보 source의 filename pattern, exported sheets/columns, market-cap label을 확인했다.
- Canonical bilingual inventory section 11.12에 검증 결과 및 미확인 사항을 기록한다. Raw/proprietary XLSX/TXT는 저장소에 커밋하지 않는다.

### Result

- VERIFIED: `저장` KOSPI 773 + KOSDAQ 1,526 = 2,299 distinct companies; `20230228추천종목.txt` 32 unique names = 10 KOSPI + 22 KOSDAQ exact matches. `보류` KOSPI 33 / KOSDAQ 10; `재무정보_없음` 0 / 0 rows.
- VERIFIED: 56 named input fields + exported index; formula records absent; `NA`, `NA2`, nonbreaking blanks and comma-formatted financial strings exist.
- VERIFIED: historical 32 names include 8 negative PER, 5 negative PCR, 11 distinct failing current redesigned positive-factor filter. 2022-10-04 set has 20 names in common after `한솔pns` normalization.
- VERIFIED SOURCE / INFERRED LINK: two `stock program_ver_naver007*` notebooks contain matching named outputs; exact byte-generating source revision remains unproven. Market-cap unit contract is a known hazard.
- NOT VERIFIED: daily snapshots are point-in-time safe; original scraper environment, market calendar, provider acquisition timing and filing availability.
- Status: local archive remains `INSPECT / DEFER`. No Gate D decision or new migration slice.

### Decisions

- USER DECISION: keep Pine family deferred and prioritize local KOSPI/KOSDAQ inventory.
- No new finance rule, selected-stock compatibility baseline, or domestic data ingestion contract is approved.

### Validation

- Uploaded exact byte hashes are stored in `docs/migration/legacy-inventory.*` section 11.12.
- 32/32 matched, unique six-digit stock codes, and historical eligibility/count checks performed on uploaded data.
- XLSX read performed via bounded ZIP/OOXML inspection; bulk `artifact_tool` import timed out, so no whole-workbook recalculation or rendering is claimed.
- New executable code and tests: NONE; no pytest/Ruff re-run claimed.
- GitHub commit readback to be checked after documentation update.

### Documentation impact

- Paired canonical `docs/migration/legacy-inventory.md` and `docs/migration/legacy-inventory.ko.md` section 11.12.
- This operational `docs/worklog/renewal-worklog.ko.md` Snapshot and append-only chronological entry.

### Compatibility

No executable strategy/accounting code, input fixtures, previously frozen historical selection output, or user-provided original bytes were modified. The existing domestic selection redesign does not claim equivalence to the new historical 32-stock output.

### Risks / unknowns

- Vintage financial statement availability dates, provider timestamp and revision history not encoded.
- Header `시가총액(천)` contradicts `Values.py` print convention in won; inspect source and sample independently before fixing units.
- Exact production generator revision for uploaded 2023-02-28 snapshot unverified.

### Next action

Review `stock program_ver_naver007KOSPI/KOSDAQ.ipynb` and `Values.py` acquisition timestamp / statement availability / units in Gate A, then define a bounded provenance disposition or request missing acquisition logs.

### References

- Git legacy: `stockexercise-legacy@7574aea6b09207b9704261338c3da10071d9cc95`
- Docs: `docs/migration/legacy-inventory.md` and `docs/migration/legacy-inventory.ko.md` section 11.12; `docs/migration/migration-map.ko.md` section 23.9
- Upload: `archive-sample-20230228.zip` (private, not committed)
- Git baseline: `main@dd09322eed6b39141306d4495a45ca1e275ed7ab`

## WL-20261026-07 — Domestic source-lineage trace closure and latest retained 007 evidence

**Time:** 2026-10-26 19:26 KST  
**Status:** documentation update; bounded Gate A provenance inquiry concluded, residual blockers deferred  
**Gate:** Gate A — Inventory / Gate G — Documentation and handoff

### Objective

사용자에게서 더 이상 복구할 수 없는 2023년 2월 실행 버전/로그에 대한 정보를 받고, 이미 수행된 코드·원본 검증 결과와 분리하여 기록한다. 잘못된 exact legacy provenance 또는 point-in-time 주장 없이 local-only archive 조사 범위를 닫는다.

### Starting point

- GitHub `main@7a710734a94ecdf4407a55997a38f9e6ea1bf6ff`의 §11.12와 `WL-20261026-06`은 2023-02-28 대표 input/output pair를 기록했다.
- 이후 read-only trace는 `stock program_ver_naver007KOSPI/KOSDAQ.ipynb`와 `Values.py`에서 18:31 wall-clock guard, source scraping, 기록되지 않은 availability timestamp 및 KRW 시가총액 계산식을 확인했다.
- 정확한 실행 버전과 로그가 없다는 점은 이전까지 미해결 질문이었다.

### Scope inspected

- Archived `stockexercise-legacy@7574aea6b09207b9704261338c3da10071d9cc95`의 `stock program_ver_naver007KOSPI/KOSDAQ.ipynb`, `Values.py`.
- 기검증된 사용자 업로드 `archive-sample-20230228.zip` 표본 및 해당 OOXML/PER 검증 기록.
- 이번 사용자 확인: 최신 로컬 `stock program_ver_naver`은 `007`; 2023년 2월 당시 exact version과 2023-02-28 console log를 찾을 수 없음.
- 변경 대상: 영문/국문 canonical inventory 및 현재 Work Log만.

### Work performed

- Canonical `docs/migration/legacy-inventory.md`와 `docs/migration/legacy-inventory.ko.md`에 동기화된 §11.13을 추가했다.
- 18:31 guard와 OOXML 생성 시각의 **조건부** 불일치, 시가총액 KRW 단위의 표본 수준 검증, missing publication/availability timestamps, `007`의 불확실한 historical identity를 명시했다.
- 사용자 보고를 VERIFY된 파일 부재/역사적 실행 사실로 승격하지 않았다.
- 과거 chronological log entry는 수정하지 않고 이 entry를 추가했으며 Current Handoff Snapshot을 갱신했다.

### Result

- VERIFIED earlier source/numeric examination: saved `시가총액(천)` sample numeric values are KRW; evaluable PER 2,192/2,192 match KRW formula; current-page scraping and unsaved company-level timing apply to archived candidate notebooks.
- INFERRED CONDITIONALLY: KOSPI 18:08:49 KST OOXML create time precedes archived `007` 18:31 guard under a common KST/unmodified-metadata assumption. Actual producing source is unknown.
- USER-REPORTED: newest locally retained acquisition notebook version is `007`, without exact February 2023 source identification or recoverable console execution log.
- DECISION BOUNDARY: both local archive and Pine Script remain `INSPECT / DEFER`; no new Gate D migration/REDESIGN decision, compatibility claim, or implementation.

### Decisions

- User confirmed absence of actionable historical version/log evidence and approved **documentation only**.
- Stop repeated requests for the unavailable February 2023 run artifacts. Preserve the archive as historical/diagnostic evidence; PIT-aware data acquisition redesign, if needed, requires separate authorization.

### Validation

- Document-only change. Prior uploaded-sample arithmetic and source inspection are cited, **not rerun in this turn**.
- Check paired §11.13 substantive consistency, append-only chronology, and exact changed-file list at GitHub readback.
- No legacy code, XLSX/TXT, executable implementation, fixture, test, or source financial rule modified. pytest/Ruff/hosted CI: NOT RUN because this commit changes documentation only.

### Documentation impact

- Canonical: `docs/migration/legacy-inventory.md` and `docs/migration/legacy-inventory.ko.md`, §11.13.
- Operational: `docs/worklog/renewal-worklog.ko.md` Snapshot and WL-20261026-07.

### Compatibility

No legacy stock-selection equivalence or point-in-time safety asserted. Existing domestic-equity selection REDESIGN and all previous source/fixture behaviors are unchanged.

### Risks / unknowns

Historical workbook exact code version, statement availability/vintages, capture log, and point-in-time universe remain unresolved. The user's `007` latest-retained-version observation is not independent file-system proof.

### Next action

Offer a bounded next renewal target for user approval, without continuing open-ended searches for unavailable February 2023 artifacts.

### References

- Git baseline: `main@7a710734a94ecdf4407a55997a38f9e6ea1bf6ff`.
- Source: `stockexercise-legacy@7574aea6b09207b9704261338c3da10071d9cc95`; `실험용/stock program_ver_naver007KOSPI.ipynb`, `stock program_ver_naver007KOSDAQ.ipynb`, `Values.py`.
- Docs: `docs/migration/legacy-inventory.md` and `docs/migration/legacy-inventory.ko.md` §11.13; historical selection decision `docs/migration/migration-map.ko.md` §23.9.
- Source evidence outside repo: uploaded `archive-sample-20230228.zip`, prior read-only audit report; originals intentionally not committed.

## WL-20261027-01 — Integration audit and synthetic domestic factor-to-selection test

**Time:** 2026-10-27 10:35 KST  
**Status:** implemented — focused validation passed, full repository validation pending  
**Gate:** Gate F — Validation and regression; Gate G — Documentation and handoff

### Objective

16개 target 완료 후 구현 간 통합 검증 현황을 감사하고, 가장 작고 금융적 의미가 명확한 domestic factor calculation → domestic stock selection 경로를 합성 입력으로 검증한다.

### Starting point

- `main@a03363856a2b96ae4227040b41e13fca65a9e277`에서 16개 bounded target 완료.
- 기존 국내주식 factor 및 selector에는 각각 테스트가 있지만 계산 결과를 이어서 전달하는 통합 테스트는 확인되지 않았다.
- 두 deferred legacy family는 범위 밖에 유지한다.

### Scope inspected

- Package 28개 Python 파일, 44개 `tests/test_*.py`, 16개 fixture family, 관련 README/architecture/validation; previous read-only audit report.
- Production `domestic_fundamental_factors.py`, `domestic_equity_selection.py`의 byte-identical 로컬 사본.
- Existing USD/Quant shared-accounting four-policy regression, CSV→runner regressions, portfolio-search contract.

### Work performed

- Static integration audit: existing verified source call graphs, residual cross-module paths, PIT/data provenance blockers identified.
- `tests/test_domestic_factor_selection_integration.py` 추가: 두 기존 함수 연결, synthetic 5종목 선정·제외·순서, KRW/억원 단위, missing factors, naive time validation.
- Paired canonical `docs/validation.md`, `docs/validation.ko.md` §61 기록 및 Current Handoff Snapshot 갱신.
- No finance policy, live-data adapter, portfolio normalization, public API or frozen fixture modified.

### Result

- VERIFIED SOURCE: CSV→strategy and four-USD/Quant-shared-accounting connections exist with regression definitions. Strategy output→portfolio optimizer and production domestic source→PIT selector remain outside this test.
- VERIFIED EXECUTION: Python 3.13.5, pytest 9.0.2, exact production code blobs, `PYTHONPATH=src python -m pytest -q tests/test_domestic_factor_selection_integration.py` yielded **4 passed in 0.04s**; compileall succeeded.
- NOT VERIFIED: complete repo suite, Ruff, CI at new main; no full Gate F PASS claim.

### Decisions

- USER AUTHORIZED: audit documentation and a minimal integration test only.
- No new migration slice #17, generic integration architecture, or production adapter approved.

### Validation

- Tested local file Git blob SHA `e897da8f8269776c60cc0f087c492850c8f09fa5`; exact production blobs `7b633d6e8c5e7640a673ec2fdd94239aaffc0fef`, `f52db77026e5089ef853e2d3c662987fedd797f3`.
- Focused isolated test: **4 PASS**, no failures.
- Source compileall: PASS.
- Ruff: NOT RUN — not installed.
- Full pytest: NOT RUN — incomplete local checkout; user-local run requested.
- GitHub CI: no run observed.

### Documentation impact

- Canonical `docs/validation.md` and `docs/validation.ko.md` §61.
- Non-canonical operational `docs/worklog/renewal-worklog.ko.md` Snapshot / WL-20261027-01.
- Audit report available as separate session artifact; not added as redundant Git canonical doc.

### Compatibility

Synthetic timestamp and five security codes are not historical data. The test preserves all existing financial formulas/selected-ranking rules and adds no implied PIT claim. Existing regression fixtures unchanged.

### Risks / unknowns

- Without trusted upstream availability data, `data_available_at` can be syntactically valid but economically misleading.
- Numeric market cap can be 1,000x wrong while passing type checks; data-unit checking is upstream.
- Date matching and initial-capital semantics across strategy curves remain unresolved for portfolio-search integration.

### Next action

User syncs latest `main` and runs focused/full pytest and Ruff to confirm the new test within their complete local working tree; record the exact logs and HEAD.

### References

- Code: `src/stockexercise/domestic_fundamental_factors.py`, `src/stockexercise/domestic_equity_selection.py`.
- Tests: `tests/test_domestic_factor_selection_integration.py`, `tests/test_domestic_fundamental_factors_regression.py`, `tests/test_domestic_equity_selection_regression.py`.
- Docs: `docs/validation.md` and `docs/validation.ko.md` §61; `docs/architecture.ko.md` §47.
- Git: `main@a03363856a2b96ae4227040b41e13fca65a9e277` before this update, subsequent GitHub commit readback to follow.

## WL-20261027-02 — User-local full pytest/Ruff PASS and Gate F closure

**Time:** 2026-10-27 20:51 KST  
**Status:** validated — USER-REPORTED whole-repository result  
**Gate:** Gate F — Validation and regression; Gate G — Documentation and handoff

### Objective

`WL-20261027-01`의 최소 domestic factor calculation → selection 통합 테스트에 대해 사용자 로컬 전체 검증 결과를 확인하고 Gate F 상태를 정확한 증거 수준으로 종료한다.

### Starting point

- Test-only integration commit `main@74901dbbb4dc60c93498648cffecda2df10e95b0` 존재.
- 앞서 격리 환경 신규 파일 focused 4 PASS는 확인했으나 전체 suite 및 Ruff는 아직 사용자 검증 대기 상태였다.

### Scope inspected

- USER-PROVIDED: PowerShell의 `git rev-parse HEAD`, `python -m pytest -q` 출력.
- USER-REPORTED: `python -m ruff check .` 의 `All checks passed!`.
- GitHub current `main` 및 paired canonical `docs/validation.*` §61, Work Log Snapshot.

### Work performed

- 정확한 테스트 커밋 SHA와 전체 pytest 실행 결과를 대조했다.
- 감사 당시 상태 및 기존 기록을 덮어쓰지 않고, 영문·국문 canonical validation §61.4에 새로운 full-repository Gate F evidence를 추가했다.
- Work Log append-only entry와 Current Handoff Snapshot을 업데이트한다.

### Result

- USER-REPORTED VALIDATED: `74901dbbb4dc60c93498648cffecda2df10e95b0`, `199 passed in 3.32s`, Ruff `All checks passed!`.
- Gate F for this test-only domestic factor→selector integration: **PASS — user-local execution evidence**.
- 기존 16개 migration 계약, frozen fixtures, production finance code, 원시 historical data는 변경되지 않았다.

### Decisions

None. No new integration target or portfolio alignment semantics authorized.

### Validation

- `git rev-parse HEAD`: 사용자 붙여넣기 출력을 통해 exact SHA 확인.
- `python -m pytest -q`: 사용자 붙여넣기 출력 `199 passed in 3.32s`.
- `python -m ruff check .`: 사용자 확인 `All checks passed!`.
- Agent-run new full suite/Ruff: NOT RUN. GitHub-hosted CI: NOT OBSERVED.
- `git diff --check`, `git status --short`의 상세 사용자 출력: NOT CAPTURED.
- Documentation Git readback: commit 이후 확인 예정.

### Documentation impact

- Canonical `docs/validation.md`, `docs/validation.ko.md` §61.4 추가.
- Non-canonical `docs/worklog/renewal-worklog.ko.md` Snapshot 및 append-only `WL-20261027-02`.

### Compatibility

Only documentation changes during Gate F closure. No financial calculation, public API, selection result, or historical fixture modified. User-local tests correspond to the original test-only integration commit.

### Risks / unknowns

Full suite/Ruff execution is user reported rather than agent-run; historical PIT source and future portfolio-curve integration remain independent unresolved objectives.

### Next action

Read-only compare KFAC/volatility-breakout equity results with portfolio-search input calendar and initial-capital requirements; propose the narrowest justified next test scope for explicit user approval.

### References

- Code: `src/stockexercise/domestic_fundamental_factors.py`, `src/stockexercise/domestic_equity_selection.py`.
- Test: `tests/test_domestic_factor_selection_integration.py`.
- Docs: `docs/validation.md`, `docs/validation.ko.md` §61.4.
- Git test evidence: `main@74901dbbb4dc60c93498648cffecda2df10e95b0`.

## WL-20261027-03 — KFAC/volatility to portfolio-search Gate B read-only audit

**Time:** 2026-10-27 21:06 KST  
**Status:** validated — read-only audit completed  
**Gate:** Gate B — As-is behavior and data flow

### Objective

KFAC와 BTC 변동성 돌파의 저장된 equity를 portfolio-search의 계약에 연결할 수 있는지 전체 소스·fixture로 확인한다.

### Starting point

- `main@6035ed0b742cbb247e42ea4c4d77cefc0db8a7cb`.
- 두 전략의 개별 회귀 검증 및 portfolio-search의 독립 검증 존재. 세 모듈 연결 테스트 미구현.

### Scope inspected

- `src/stockexercise/{kfac,kfac_csv,volatility_breakout,volatility_breakout_csv,constrained_portfolio_search}.py`.
- 각 전략 원시 normalized input 및 frozen equity CSV 4개 전체 2,087행, regression tests, metadata.
- `docs/architecture.ko.md` §50, `docs/data-flow.ko.md` §32–34.

### Work performed

- 두 runner의 output field/timing/size/fees 확인, optimizer dates/positive asset/initial-capital 계약 확인.
- 원본 CSV 날짜·종가 및 frozen 자산 2,087행 비교, 기본 CAGR floor의 비실현 가능성 수학적으로 판정.

### Result

- VERIFIED DATA: 2,087일 exact aligned dates/closes, no invalid frozen equity, two 250,000 KRW initial assets.
- DERIVED: long-only 최대 CAGR ≈0.2681637426495731 < default floor 0.543.
- NOT ESTABLISHED: 실제 분할 자본으로 전략을 다시 운용했을 때의 복합 손익, 추가 매매비용, OOS 최적화.

### Decisions

None during Gate B; implementation boundary was not yet approved in the earlier read-only audit.

### Validation

GitHub source/file full readback and independent JS arithmetic. No code or Git modifications, Python pytest, Ruff or CI during Gate B.

### Documentation impact

Originally a local-only bounded audit report; now canonical `docs/data-flow.*` §35 and `docs/backtest-assumptions.*` §27 reference the inspected result.

### Compatibility

Existing individual strategy and target-local optimizer semantics unchanged.

### Risks / unknowns

KFAC same-close execution and volatility intraday OHLC assumption differ; fixed notional and stepped BTC lot imply non-linear funded-account scaling. Same underlying BTC, additional fees/rebalance unmodeled, portfolio search in-sample only.

### Next action

Apply the separately authorized Gate C–E analytical-curve test boundary.

### References

- Code: `src/stockexercise/kfac.py`, `src/stockexercise/volatility_breakout.py`, `src/stockexercise/constrained_portfolio_search.py`.
- Tests: `tests/fixtures/{kfac,volatility_breakout}/`, prior regression tests.
- Docs: `docs/data-flow.ko.md` §35; `docs/backtest-assumptions.ko.md` §27.
- Git: read-only baseline `6035ed0b742cbb247e42ea4c4d77cefc0db8a7cb`.

## WL-20261027-04 — Gate C–E minimal KFAC/breakout analytical equity integration

**Time:** 2026-10-27 21:36 KST  
**Status:** implemented — Gate F executable regression pending  
**Gate:** Gate E — Small implementation slice (Gate C/D and Gate G documentation)

### Objective

기존 KFAC와 BTC 돌파 전략의 전체 결과를 기존 portfolio-search에 **분석적으로만** 연결해, source frozen anchor·기본 조건의 예상 실패·테스트용 성공 경로를 검증할 수 있게 한다.

### Starting point

- Gate B 검증: 두 frozen curve 각각 2,087행, 초기 250,000원, 동일 BTC close 및 날짜.
- 기본 portfolio-search CAGR floor 0.543은 두 전략의 최종 자산 한계 때문에 항상 실패.
- 사용자는 Gate C~E 최소 통합 테스트 구현 및 문서화를 승인했다.

### Scope inspected

- Existing KFAC/volatility runners/CSV loaders, `constrained_portfolio_search` typed contract, four 2,087-row frozen/source files, optimizer regression and financial assumption docs.
- Current Work Log v1.0 and Operating Standard v1.4.

### Work performed

- Gate C: frozen 50:50 산술 anchor(최초 5행·최종 자산·CAGR·MDD) 고정; source-series lineage 및 default threshold 상한 확인.
- Gate D: runner/optimizer 규칙 그대로 재사용, test-only historical equity composition으로 범위 명시, test-only `cagr_floor=0.20` 채택(기본값 불변).
- Gate E: `tests/test_kfac_volatility_portfolio_integration.py` 파일에 4개 실행 경계·baseline·negative·seeded-positive 테스트 구현.
- Canonical paired data-flow §35, backtest-assumptions §27, validation §62 갱신; append-only Work Log 및 Snapshot 갱신.

### Result

- VERIFIED IMPLEMENTATION: test Git blob `e0a876636c2951aa2f0b626d53fb16f120f45970`; locally checked source bytes and Git blob match.
- VERIFIED STATIC: Python 3.13.5 syntax compile PASS; test file over-100-char lines 0.
- VERIFIED DATA/ARITHMETIC (prior Gate B): 2,087 rows aligned; 50:50 last 886097, CAGR ~0.2478332333234472, MDD -50.21.
- NOT VERIFIED: focused integration pytest, complete repo pytest, Ruff at current new code; Gate F not closed.

### Decisions

- User approved narrow Gate C–E analytical combination test, not financial portfolio execution model.
- Preserve strategy-local execution semantics, no public production API change, no frozen reference overwrite, no new generic abstractions.

### Validation

- Exact Git blob SHA of new test matched locally compiled file.
- Compile check PASS; style line-length check PASS.
- Focused/full pytest: NOT RUN (private full repo not available locally to agent).
- Ruff: NOT RUN (not installed in isolated environment).
- GitHub CI: NOT OBSERVED.
- User-local Gate F still required; previous 199 passed unrelated.

### Documentation impact

- Canonical `docs/data-flow.md`/`.ko.md` §35; `docs/backtest-assumptions.md`/`.ko.md` §27; `docs/validation.md`/`.ko.md` §62.
- Operational `docs/worklog/renewal-worklog.ko.md` Snapshot and WL-20261027-03/04.

### Compatibility

Unchanged live strategy calculations, frozen fixtures, optimizer defaults and ranking/candidate rules. Test-only lower floor is not a finance policy. Portfolio weighting is not a funded-sleeve multi-strategy backtest.

### Risks / unknowns

In-sample performance, same BTC underlying, same-close signal causality and intraday OHLC execution assumptions, absent portfolio-level transaction costs, non-linear sleeve scaling. Test runtime/performance and assertions pending full checkout run.

### Next action

User runs focused/full pytest and Ruff on the new main; capture command output and exact SHA before Gate F PASS.

### References

- Code: `src/stockexercise/kfac.py`, `src/stockexercise/volatility_breakout.py`, `src/stockexercise/constrained_portfolio_search.py`.
- Test: `tests/test_kfac_volatility_portfolio_integration.py`.
- Docs: `docs/data-flow.md`/`.ko.md` §35; `docs/backtest-assumptions.md`/`.ko.md` §27; `docs/validation.md`/`.ko.md` §62.
- Git: baseline `main@6035ed0b742cbb247e42ea4c4d77cefc0db8a7cb`; new commit readback required.

## WL-20261027-05 — KFAC/breakout analytical portfolio integration Gate F user-local acceptance

**Time:** 2026-10-27 21:54 KST  
**Status:** validated — user-reported focused/full pytest and Ruff  
**Gate:** Gate F — Validation and regression; Gate G — Documentation and handoff

### Objective

`WL-20261027-04`에서 Gate E까지 구현한 KFAC/BTC 돌파 자산곡선→portfolio-search 테스트의 사용자 로컬 실행 결과를 확인하고 전체 Gate F를 종료한다.

### Starting point

- 구현 커밋 `main@a9d5900d420518ca7574654c78ae8680f1703c11`.
- 단독 구문 검사, Git blob 일치 및 Gate B/C의 산술 근거까지 확보했으나 실제 focused/full pytest와 Ruff는 미검증.
- 최초 두 strategy runner, optimizer, frozen 자료는 금융 semantics를 보존한 상태였다.

### Scope inspected

- 사용자가 제공한 전체 PowerShell 세션: Git fetch/fast-forward, `git rev-parse HEAD`, focused pytest, full pytest, Ruff, `git diff --check`, 두 번의 `git status --short`.
- GitHub `main`의 paired `docs/validation.md`·`docs/validation.ko.md` §62와 Work Log.

### Work performed

- 출력의 exact SHA가 구현 커밋과 동일함을 검증했다.
- 신규 통합 테스트 4개·전체 203개·Ruff PASS·깨끗한 작업 트리의 증거를 서로 구분해 판정했다.
- 두 validation canonical 문서에 동기화된 §62.1을 추가하고 Work Log Snapshot을 교체하며 이 chronological entry를 **추가**했다. 이전 기록은 수정하지 않았다.

### Result

- **VERIFIED USER-REPORTED RESULTS:** `a9d5900d420518ca7574654c78ae8680f1703c11`; focused `4 passed in 4.11s`; full `203 passed in 7.42s`; Ruff `All checks passed!`.
- 사용자 출력에서 시작/종료 `git status --short`, `git diff --check`는 모두 출력 없음.
- Gate F: **PASS (사용자 로컬 실행)**. 테스트 전용 analytical composition 경로에 한정해 validated.
- 프로덕션 코드, 거래비용/시간 모델, frozen fixture, 기본 포트폴리오 탐색 조건은 변경하지 않았다.

### Decisions

None. 이전 승인된 test-only analytical equity composition의 검증 완료이며 새로운 trading portfolio semantics 또는 target 승인은 아니다.

### Validation

- 사용자 PowerShell 로그에서 exact HEAD 및 focused/full test 개수를 확인.
- Ruff 성공 문구를 사용자 출력에서 확인.
- Git 도구 실행에 오류 출력 없음; 사용자 로컬 작업 트리가 변경되지 않았다는 근거 확인.
- Agent-run complete repository pytest/Ruff: NOT RUN. GitHub CI: NOT OBSERVED.
- 문서 전용 후속 커밋은 사용자 로컬 테스트 실행 커밋과 구분하여 기록.

### Documentation impact

- Canonical `docs/validation.md`, `docs/validation.ko.md` §62.1 추가.
- Non-canonical operational `docs/worklog/renewal-worklog.ko.md` Snapshot 갱신 및 WL-20261027-05 추가.
- `docs/data-flow.*` §35, `docs/backtest-assumptions.*` §27은 내용 변경 없음: 금융 contract/semantics를 수정하지 않음.

### Compatibility

계산식과 interface를 변경하지 않은 test-only 검증. 실제 분할 자본 운용 성과, 새로운 PIT 가정, out-of-sample 성과는 검증하지 않았다.

### Risks / unknowns

두 전략은 동일 BTC 기초자산에 기반하며 기존 legacy execution-timing 가정과 개별 sizing 규칙을 보존한다. Portfolio-level 주문/리밸런싱/거래비용은 미구현. 실계좌 결합 성과로 해석하면 안 된다.

### Next action

다음 연구·검증 목표(예: 연구 워크플로우 사용성)의 한정 범위를 사용자에게 제안하고, 구현 전 승인받는다.

### References

- Code: `src/stockexercise/kfac.py`, `src/stockexercise/volatility_breakout.py`, `src/stockexercise/constrained_portfolio_search.py`.
- Tests: `tests/test_kfac_volatility_portfolio_integration.py`.
- Docs: `docs/validation.md`, `docs/validation.ko.md` §62.1; `docs/data-flow.ko.md` §35; `docs/backtest-assumptions.ko.md` §27.
- Git: tested source/test commit `main@a9d5900d420518ca7574654c78ae8680f1703c11`; Gate G documentation commit separately recorded by Git history.

## WL-20261224-01 — 채용 자료 적합성 검토 및 main 재검증

**Time:** 2026-12-24 11:14 KST
**Status:** validated — 현재 테스트 범위에 한정
**Gate:** Gate F — Validation and regression / Gate G — Documentation and handoff

### Objective
채용 지원 자료에서 재현 가능한 주장과 검증 범위를 확인한다.

### Starting point
`WL-20261027-05`의 사용자 로컬 결과는 `a9d5900` 기준이다. 그 뒤의 문서 커밋 `d914d20`에서 §62.1과 작업 기록을 확인했다.

### Scope inspected
GitHub 공개 범위, 기본 브랜치 전체 파일 목록, 양 언어 README, 검증·가정·이관 기록, 대표 전략과 포트폴리오 탐색 코드, 회귀 및 통합 테스트를 검토했다.

### Work performed
GitHub에서 받은 153개 파일 전부의 Git blob ID를 대조했다. 별도 가상 환경에 설치하고 전체 검사를 실행했다. 기존 SmallMT 기준 파일과 수정된 구현의 3,897개 행에서 진입·청산과 보유량을 비교했다.

### Result
- VERIFIED: SmallMT 진입 당일 청산은 기존 진입 83건 중 83건에서 수정 후 44건 중 0건으로 바뀌었다. 달러 보유량이 음수인 날은 3일에서 0일로 줄었다.
- VERIFIED: 수정 후에도 원화 잔액은 2017-10-10, 2017-10-11, 2022-07-01에 음수였다. 두 번은 달러 매도, 한 번은 전일 잔액 유지였다. 최저 잔액은 약 -13,575원이다.
- VERIFIED: README에 병합 후 미검증으로 표시된 정보는 §62.1보다 오래되었다. 비공개 저장소에서 GitHub Actions 워크플로 파일은 확인되지 않았다.
- INFERRED: 채용 시 계산 오류를 찾아 수정하고 회귀 검증한 사례를 우선 제시하는 것이 적절하다.

### Decisions
None. 신규 설계, 성과 주장, 외부 공개에 관한 결정은 없다.

### Validation
- Python 3.12.16, pytest 9.2.0, Ruff 0.17.8. 별도 환경에서 `python -m pip install -e ".[dev]"` 성공.
- `python -m pytest -q` → `203 passed in 6.26s`.
- `python -m ruff check .` → `All checks passed!`.
- KFAC와 BTC 돌파 입력의 날짜와 종가 2,087개가 모두 일치했다. GitHub 호스팅 CI는 미검증이다.

### Documentation impact
검토와 재실행만 수행하여 기존 명세, 동작, 검증 절차와 이관 상태의 변경은 없다. README와 검증 문서 상단의 과거 상태 표시는 정리 대상으로 남겼다.

### Compatibility
코드와 기준 파일은 변경하지 않았다. 레거시 원본은 재실행하지 않았다. 수정 전 수치는 저장된 기존 기준을 사용했다.

### Risks / unknowns
인버스 ETF의 당일 종가 참조, KFAC의 동일 종가 체결, SmallMT의 원화 부족, 통합 계좌 비용과 표본 외 성과는 별도 검토가 필요하다. 데이터 재배포 조건과 Git 전체 이력은 확인하지 않았다.

### Next action
채용용 정리 시 양 언어 README의 검증 요약을 §62.1 및 이번 재실행과 대조해 최신화한다.

### References
- Code: `src/stockexercise/usd_quant_smallmt.py`, `src/stockexercise/inverse_etf.py`, `src/stockexercise/kfac.py`.
- Tests: `tests/test_usd_quant_smallmt_regression.py`, `tests/fixtures/usd_quant_smallmt/expected_states.csv`, `tests/fixtures/usd_quant_smallmt/expected_corrected_states.csv`, `tests/test_kfac_volatility_portfolio_integration.py`.
- Docs: `README.md`, `README.ko.md`, `docs/validation.ko.md` §62.1, `docs/backtest-assumptions.ko.md` §§15, 25, 27, `docs/migration/legacy-deviations.ko.md` §1.
- Git: Branch: main. Base commit: `d914d20a3bcadfdb2d2b8e09488f709ff6884dca`. Result commit: not committed.

## WL-20261224-02 — 기여 범위 명시와 채용 검토용 재현 예제

**Time:** 2026-12-24 11:27 KST
**Status:** validated — 작업 브랜치, 별도 로컬 환경
**Gate:** Gate G — Documentation and handoff / Gate F — Validation and regression

### Objective
외부 검토자가 원본과 리뉴얼의 기여 범위를 이해하고 두 가지 설계 판단의 결과를 직접 검산할 수 있도록 한다.

### Starting point
`WL-20261224-01`에서 원격 `main@d914d20`의 203개 테스트를 확인했다. README와 검증 문서의 첫 화면에는 이전 시점의 수치가 남아 있었다. 직전 평가 기록도 이번에 함께 반영한다.

### Scope inspected
기본 브랜치의 153개 파일, SmallMT와 포트폴리오 표본추출 구현 및 기준 데이터, 이관·검증 기록, 데이터 출처와 기본 브랜치에서 도달 가능한 761개 커밋의 메시지 및 작성자 메타데이터를 확인했다.

### Work performed
- 한영 README에 작업 주체와 검증 범위를 명시하고 상세 정보는 관련 문서와 코드에 연결했다.
- 기존 기준값과 현재 실행을 비교하는 예제, 그래프 및 재현 테스트를 추가했다. README와 검증 기록의 최신 요약을 일치시켰다.
- 실제 시계열, 계산 결과, 합성 입력의 차이와 외부 공유 시 확인 사항을 데이터 문서에 정리했다.

### Result
- VERIFIED: 3,897개 날짜에서 SmallMT의 당일 청산, 달러 보유량과 원화 잔액을 구분해 출력한다.
- VERIFIED: 시드 0에서 두 방식별 후보 1,751개 전체의 입력 순서별 평균 비중을 비교했다. 표시한 8개 비중과 그래프 막대 길이를 확인했다.
- VERIFIED: 기존 커밋 작성자 이메일 필드에 연락처가 있다. 여기에는 값을 기록하지 않는다.

### Decisions
USER DECISION: 레거시 프로젝트 전체는 사용자 단독 작업이며 리뉴얼은 사용자와 ChatGPT가 함께 진행했다. 검증 통과 후 이번 변경 PR을 main에 병합하도록 승인했다. 외부 공개와 금융 계산 변경은 범위에 포함되지 않는다.

### Validation
- Python 3.12.16, pytest 9.2.0, Ruff 0.17.8. `python examples/review_backtests.py` 실행 성공.
- `python -m pytest -q tests/test_review_example.py tests/test_usd_quant_smallmt_regression.py tests/test_constrained_portfolio_search_regression.py` → 4 passed in 1.31s.
- `python -m pytest -q` → 204 passed in 6.13s. `python -m ruff check .` → All checks passed!
- `git diff --check` 통과. 양 언어 문서 5쌍의 링크 124개, 그래프 렌더링과 수치, 기존 연대순 기록 보존 확인. 변경 후 157개 파일에서 대표적인 인증정보·로컬 사용자 경로·이메일 패턴을 발견하지 못했다.

### Documentation impact
한영 README, 검증 문서 §1, 백테스트 가정 §25, 의도적 변경 기록과 데이터 안내를 갱신했다. 203개에서 204개로 늘어난 이유는 예제 테스트 1개다.

### Compatibility
전략 구현, 금융 계산 규칙, 기존 회귀 기준 파일 및 원본 보관 저장소는 변경하지 않았다. 예제는 원본 노트북 대신 저장된 기존 계산 결과를 읽는다.

### Risks / unknowns
과거 파일의 모든 버전과 데이터 재배포 조건은 미검증이다. 테스트는 실거래 가능성이나 표본 외 성과를 입증하지 않는다. 저장소의 비공개 설정은 유지한다.

### Next action
외부 공유 전에 `data/README.ko.md`의 자료별 출처를 기준으로 원본 제공처의 재배포 조건을 확인한다.

### References
- Code: `examples/review_backtests.py`, `src/stockexercise/usd_quant_smallmt.py`, `src/stockexercise/constrained_portfolio_search.py`.
- Tests: `tests/test_review_example.py`, `tests/test_usd_quant_smallmt_regression.py`, `tests/test_constrained_portfolio_search_regression.py`.
- Docs: `README.md`, `docs/validation.md`, `docs/backtest-assumptions.md`, `docs/migration/legacy-deviations.md`, `data/README.md` 및 한국어판, `docs/figures/portfolio-weights.svg`.
- Git: Branch `renewal/portfolio-review-examples`. Base commit `d914d20a3bcadfdb2d2b8e09488f709ff6884dca`. Result commit: not committed at entry time.
