# Current Handoff Snapshot

Last updated: 2026-09-20 13:18 KST  
Active gate: Gate D — Migration decision  
Active target: `stockexercise-legacy/KFAC/백테스트.py` at legacy revision `7574aea6b09207b9704261338c3da10071d9cc95`  
Overall status: Gate C complete — verified legacy baseline captured

Last completed:
- VERIFIED: Gate A high-level legacy inventory is sufficient to proceed target-by-target.
- VERIFIED: Gate B as-is data flow for the first migration target, `KFAC/백테스트.py`, has been traced and documented in both English and Korean.
- VERIFIED: Gate C input identity and structural integrity were captured for `KFAC/KRW-BTC_20230613.xlsx`.
- VERIFIED: Legacy behavior was reproduced against the validated input and matched the stored full-period output workbook row-for-row across all 2,087 rows.
- VERIFIED: Stored reference output identity, final equity, CAGR, MDD, and intermediate execution evidence are recorded in `docs/validation.md` and `docs/validation.ko.md`.
- VERIFIED: No KFAC-equivalent renewal backtest flow is implemented yet.

Current work:
- PLANNED: classify observed KFAC legacy behaviors before implementing renewal code.

Blockers:
- None currently established.

Open questions:
- Whether same-row close signal/execution should be preserved or intentionally changed.
- Whether fixed trade notional, final-position handling, row-level rounding, and CAGR/MDD conventions should be preserved or revised.
- Original market-data provider/acquisition provenance, upstream timezone convention, and historical dependency versions remain unknown.

Next action:
- Create the Gate D migration decision record for KFAC, classifying signal/execution timing, fee handling, fixed trade notional, accounting, rounding, final-position handling, and metrics conventions as `KEEP SEMANTICS / REIMPLEMENT`, `KEEP WITH FIX`, `REDESIGN`, `DROP`, or `DEFER`.

Relevant evidence:
- Code: `stockexercise-legacy/KFAC/백테스트.py` at `7574aea6b09207b9704261338c3da10071d9cc95`.
- Tests: no renewal financial regression test exists yet.
- Documentation: `docs/migration/legacy-inventory.md`, `docs/migration/legacy-inventory.ko.md`, `docs/data-flow.md`, `docs/data-flow.ko.md`, `docs/validation.md`, `docs/validation.ko.md`.
- Git: input blob `db2c9ff361f5e972e7d8b016deed028652c2a600`, input SHA-256 `17069b227d7082601fa2f060ea1f2d10a92e0c41af1f205b967a130ebf6646f8`; verified output blob `38857ea05f9deb6cb7857dae0acbd7276e9b3e70`, output SHA-256 `a5abea4cf9eb1fea95c43f7fb7d78f0238f24d05ba098a5c53d181aa096b4fc2`.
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
