# 레거시 인벤토리

[English version](legacy-inventory.md)

## 1. 범위

이 문서는 `stockexercise` renewal 프로젝트의 근거로 사용하기 위해 실제로 확인한 legacy 상태를 기록한다.

- Legacy GitHub 저장소: `dj3r-lab/stockexercise-legacy`
- 기준 revision: `7574aea6b09207b9704261338c3da10071d9cc95`
- 저장소 상태: archived, private
- Snapshot 목적: 정리된 역사적 참조본
- 추가 근거: 2026-09-17에 확인한 로컬 legacy 작업 디렉터리
- 중요한 한계: GitHub snapshot에는 로컬 legacy artifact 전체가 포함되어 있지 않다.

이 inventory는 무엇이 존재하거나 존재했는지에 대한 근거이다. **migration 결정 문서가 아니다.** 여기서는 어떤 component도 keep, rewrite, redesign, drop으로 분류하지 않는다.

## 2. 상태 용어

- `not inspected` — 경로나 artifact의 존재만 확인했고 내용은 아직 검토하지 않음
- `inspected` — 현재 역할을 기술할 수 있을 정도로 내용 또는 구조를 검토함
- `baseline captured` — 재현 가능한 legacy 동작/reference output을 확보함
- `deferred` — 검토를 의도적으로 뒤로 미룸
- `dropped` — 이후 migration decision에서만 사용하며 이 inventory에서는 사용하지 않음

## 3. 저장소 개요

Legacy 프로젝트는 하나의 패키징된 application이라기보다 여러 연구 작업이 함께 축적된 research workspace이다. 다음 영역이 함께 존재한다.

- 국내주식 데이터 수집 및 재무정보 scraping 실험;
- KOSPI/KOSDAQ 연구 notebook과 날짜별 market snapshot;
- factor/value 연구와 market-timing 실험;
- 변동성 돌파 연구와 backtest;
- 암호화폐 전략 메모, TradingView 관련 artifact, backtest 파일;
- `KFAC/` 아래의 BTC backtest 코드;
- 과거 figure, spreadsheet, note 및 기타 research artifact;
- 미사용 또는 임시 파일로 명명된 notebook과 파일.

GitHub snapshot은 이 작업공간의 sanitized subset이다. 로컬 조사 결과 용량 기준 주요 directory는 다음과 같다.

| Local legacy 영역 | 크기 (MB) | Inventory 해석 |
|---|---:|---|
| `실험용/` | 492.54 | research code, notebook, dataset, strategy experiment가 혼재 |
| `코스피 코스닥 정보/` | 428.76 | 날짜별 KOSPI/KOSDAQ spreadsheet와 추천종목 기록 중심의 local-only archive |
| `코인전략/` | 22.67 | crypto/TradingView 전략 연구 artifact |
| `정보 정리/` | 9.19 | 과거 figure, spreadsheet, research/reference material |
| `.ipynb_checkpoints/` | 4.77 | Jupyter가 생성한 checkpoint artifact |
| `KFAC/` | 0.29 | BTC backtest 코드, 입력 데이터, 결과 |
| `안쓰는파일/` | 0.15 | directory 이름상 미사용으로 표시된 legacy notebook; 실제 obsolete 여부는 아직 미검증 |

## 4. Component Inventory

| Legacy 경로 / family | 확인된 역할 | 관찰된 dependency / 가정 | 상태 |
|---|---|---|---|
| `KFAC/백테스트.py` | Excel의 BTC OHLC 데이터를 읽고, 5일 SMA를 계산하고, 매수/매도 판단을 생성하며, 거래 수수료를 적용하고, cash/BTC/equity를 추적하고, CAGR/MDD를 계산하고, 결과를 plotting한 뒤 Excel로 저장함. | `numpy`, `pandas`, `matplotlib`, pandas를 통한 Excel I/O(`openpyxl`), hard-coded local working directory. | `inspected` |
| `KFAC/*.xlsx` | `KFAC/백테스트.py`와 연결된 BTC 입력 데이터 및 backtest output artifact. | Gate C에서 exact input/output blob identity, input schema, date integrity, full-period output reproducibility를 문서화함. | `baseline captured` |
| `실험용/DownloadingKOSPIList.py` | Selenium으로 KRX 상장법인 table을 다운로드하고, 다운로드한 table을 Excel로 변환한 뒤 후속 처리용 KOSPI identifier를 준비함. | `pandas`, `selenium`, `BeautifulSoup`, `requests`, local ChromeDriver, hard-coded machine-specific filesystem path. | `inspected` |
| `실험용/Values.py` | 기업 재무제표 데이터를 scraping하고, 성장률 및 valuation/factor 관련 값을 계산하며, 기업별 field를 누적함. | `pandas`, `selenium`, `BeautifulSoup`, `requests`, HTML parser dependency, browser automation, global/intermediate state. | `inspected` |
| `stock program_ver*.ipynb` | 여러 버전으로 존재하는 초기 KOSPI/KOSDAQ research/data-processing notebook family. | Notebook output이 크며 버전별 정확한 역할은 서로 다를 수 있음. | 개별 파일 `not inspected` |
| `실험용/stock program_ver_naver*.ipynb` | 국내주식 data/fundamental processing과 관련된 후속 notebook family. | 여러 KOSPI/KOSDAQ variant와 version이 존재. | 개별 파일 `not inspected` |
| `실험용/변동성돌파/` | ETF/BTC dataset, backtest output, notebook, GUI/broker experiment, backup material을 포함한 변동성 돌파 연구 영역. BTC `k=0.2`는 이미 migration했고 ETF cell 2를 여섯 번째 target으로 확정. Representative case는 KODEX 반도체 full-period `k=0.2`. | ETF Gate B/C/D/E/F/G 완료. Full 4,181-row exact state regression이 complete current-main validation `61 passed in 1.07s`, Ruff `All checks passed!`에 포함됨. Corrected `open == high` execution과 broader generic abstraction은 deferred 유지. | `migrated / validated` |
| `실험용/달러+퀀트 백테스트_코드만.ipynb` 및 관련 파일 | USD/quant portfolio backtest experiment family. Code cell 0은 다섯 번째 migration target. | Gate B/C/D/E/F/G 완료. Full 3,897-row regression이 complete current-main validation `50 passed in 1.07s`, Ruff `All checks passed!`에 포함됨. Corrected accounting과 generic portfolio/rebalancing abstraction은 deferred 유지. | `migrated / validated` |
| `실험용/달러+퀀트 백테스트_코드만.ipynb`, code cell 8 | Risk-parity-labeled dynamic quant/USD allocation. 직전 월 quant-account와 FX-close return volatility로 two-sleeve inverse-volatility weight를 정한 뒤 monthly rebalance/accounting을 수행함. | Gate B/C/D/E/F/G 완료 후 PR #6을 통해 `main`에 통합되었다 (merge commit `0a2b0b1a78f85c64425e33c2654b5aba12aec1a1`). Full 3,897-row regression 통과; focused target validation `13 passed in 0.35s`, complete repository validation `112 passed in 1.25s`, Ruff `All checks passed!`. Corrected cash accounting과 shared accounting-kernel extraction은 deferred 유지. | `migrated / validated` |
| `실험용/달러+퀀트 백테스트_코드만.ipynb`, code cell 6 | Momentum-score dynamic quant/USD allocation. Monthly quant-sleeve gross return에서 1~12개월 trailing cumulative-return horizon flag 12개를 만들고 평균을 quant weight로 사용하되 endpoint를 cap한 뒤 legacy monthly two-sleeve rebalance/accounting path를 수행함. | 열두 번째 migration target. Gate B/C/D/E/F/G 완료 후 PR #7을 통해 `main`에 통합됨 (merge commit `63efd6257fc385aa57a454f1ddbdbbf0864c9d83`). full 3,897-row oracle은 `tests/fixtures/usd_quant_momentum_score/expected_states.csv`에 유지됨 (SHA-256 `e4602e27ee68bb69aa29fe42b30acf75142abfd6ea5b6c06bf78c2080c34e2b8`). Target-specific implementation이 focused `15 passed in 0.72s`, complete repository `127 passed in 3.23s`, Ruff `All checks passed!`를 통과함. Narrow accounting extraction은 이후 별도 behavior-preserving refactor candidate로 유지. | `migrated / validated` |
| `실험용/양방향백테스트_코드만.ipynb` | leverage/inverse 두 상품 양방향 breakout experiment family. Cell 0을 네 번째 compatibility slice로 migration. | Gate B/C/D/E/F/G 완료; 4,717-row source-derived state regression 검증, final repository result `37 passed in 0.43s`, Ruff clean. | `migrated / validated` |
| `실험용/인버스 백테스트.ipynb` | inverse-product backtest experiment. Cell 1을 세 번째 compatibility slice로 migration. | Gate B/C/D/E/F/G 완료; 301-row state regression 검증, final `POCKET=5,501,100`, `OUTPUTRATE=10.022%`. | `migrated / validated` |
| `실험용/마켓타이머*.ipynb` | KOSPI Small + KOSDAQ Small 종가의 3/5/10-observation composite moving-average market-timing experiment. 두 notebook version은 acquisition provider는 다르지만 downstream signal rule은 동일함. | 열 번째 target Gate B-G 완료. 2,107-row normalized input + 2,098-row full oracle, focused/boundary tests를 포함한 complete validation `99 passed in 1.01s`, Ruff `All checks passed!`. Original CSV acquisition provenance와 live/execution semantics는 deferred. PR #5를 통해 `main`에 통합됨. | `migrated / validated` |
| `코인전략/` | 암호화폐 전략 note, TradingView 관련 artifact, Pine Script text, notebook, CSV/XLSX output, `.cell` 파일. `트레이딩뷰 모의투자전략 4_170101-` accounting/analytics workbook은 일곱 번째 migrated target이며, `트레이딩뷰 업비트 비트코인 전략.ipynb`의 fixed-return `Kriskmanagement` path를 여덟 번째 target으로 선정했다. | Strategy-4 Gate B-G 완료. 여덟 번째 target도 Gate G까지 완료했으며 full 65-input / 66-state / 65-managed-return regression이 complete validation `79 passed in 1.14s`, Ruff `All checks passed!`에 포함된다. Embedded return provenance는 여전히 미확인이다. 다른 crypto/TradingView artifact는 family/directory 수준 inspection만 완료. | seventh/eighth target `migrated / validated`; remaining family partially inspected |
| `정보 정리/` | figure, spreadsheet, note를 포함한 과거 research/reference archive. | 다수의 result image 및 spreadsheet artifact 포함. | directory 수준 `inspected` |
| `안쓰는파일/` | 소수의 `Untitled*.ipynb` notebook. | directory 이름상 deprecation 가능성이 있으나 삭제/drop 판단 근거는 아직 없음. | directory 수준 `inspected` |
| root-level CSV/XLSX/TXT 파일 | 과거 dataset, 추천종목, 계산 및 research output. | input/output provenance가 혼재. | 개별 파일 `not inspected` |

## 5. Local-Only 및 Generated Artifact

로컬 legacy 작업 디렉터리에는 sanitized GitHub snapshot에 존재하지 않는 자료가 있다.

### 5.1 `코스피 코스닥 정보/`

이 local-only directory는 약 428.76 MB이며, 날짜 기반 archive가 대량으로 존재한다. 확인된 예시는 다음과 같다.

- 다수의 `kospi*.xlsx` snapshot;
- 다수의 `kosdaq*.xlsx` snapshot;
- 다수의 `YYYYMMDD추천종목.txt` / `.xlsx` 기록;
- copy/duplicate 이름을 가진 spreadsheet variant;
- `quantile_result.csv`와 같은 소규모 derived file.

이 archive의 정확한 generator와 schema는 아직 추적하지 않았다. Gate A에서는 source code가 아니라 **local-only historical data/output archive**로 분류한다.

### 5.2 대용량 로컬 파일

50 MB 이상 파일은 현재 한 개 확인되었다.

- `실험용/변동성돌파/변동성돌파 백업/변동성 돌파.ipynb` — 약 286.42 MB

큰 용량은 embedded notebook output 또는 기타 notebook state 때문일 가능성이 높지만 아직 검증하지 않았다. 따라서 source data 또는 generated output이라고 단정하지 않고 **large local notebook artifact**로 기록한다.

### 5.3 Generated/tooling artifact

로컬 legacy root에는 다음 항목도 존재한다.

- `.ipynb_checkpoints/` — Jupyter가 생성한 checkpoint content;
- `chromedriver.exe` — 로컬 Selenium browser-driver binary;
- `folder_tree.txt` — renewal 준비 과정에서 생성된 local inventory/helper output.

이들은 renewal source module이 아니라 environment/tooling artifact이다.

## 6. 환경 및 Dependency 가정

확인된 legacy 환경 특성:

- reusable code에 machine-specific absolute filesystem path가 포함되어 있음;
- 일부 데이터 수집은 Selenium과 로컬 ChromeDriver에 의존함;
- 여러 workflow가 Excel 파일을 읽고 씀;
- 일부 workflow가 외부 website와 browser automation에 의존함;
- 확인한 GitHub snapshot에는 `requirements.txt`, `setup.py`와 같은 reproducible dependency manifest가 확립되어 있지 않음;
- 정확한 과거 Python 및 package version은 현재 미확인.

검토한 source에서 관찰된 library:

- `pandas`
- `numpy`
- `matplotlib`
- `selenium`
- `beautifulsoup4`
- `requests`
- `lxml`과 같은 HTML parser
- `openpyxl`과 같은 Excel support

이는 관찰된 dependency 목록이며, 아직 완전하거나 version이 고정된 environment specification은 아니다.

## 7. 구조적 위험 및 Migration 관련 관찰

다음은 확인된 구조적 관찰이며 migration classification은 아니다.

1. 데이터 수집, parsing, factor 계산, strategy logic, portfolio accounting, metric, plotting, persistence가 notebook 또는 script 하나에 함께 존재하는 경우가 있다.
2. 확인한 legacy code에는 machine-specific path가 포함되어 있다.
3. input data와 generated result가 같은 research directory에 함께 저장되는 경우가 많다.
4. Notebook family가 하나의 canonical implementation 대신 여러 version copy 형태로 존재한다.
5. 로컬 historical data/output archive는 sanitized GitHub snapshot보다 훨씬 크다.
6. 여러 directory에 copy, backup, temporary, unused로 이름 붙은 파일이 존재한다. redundancy 가능성은 높지만 `DROP` 판단 전에 검증해야 한다.
7. 일반적인 legacy 동작을 보호하는 자동화된 regression test는 현재 확인되지 않았다.

## 8. 검증이 필요한 가설

다음 내용은 가설일 뿐이다.

- `안쓰는파일/`은 obsolete experiment를 포함할 수 있다.
- 다수의 `- 복사본` 파일은 redundant duplicate일 수 있다.
- 286.42 MB notebook의 용량 대부분은 embedded output 때문일 수 있다.
- `코스피 코스닥 정보/`의 대부분은 대체 불가능한 source input이 아니라 재생성 가능한 generated data/output일 수 있다.
- 여러 notebook version family가 동일 workflow의 successive implementation일 수 있다.

어느 가설도 삭제나 migration classification을 정당화하지 않는다.

## 9. Gate A 미해결 항목

Gate A 수준의 high-level inventory를 만들기에는 충분한 근거가 확보되었지만, 다음 사항은 이후의 targeted inspection을 위해 의도적으로 미해결 상태로 둔다.

- 국내주식 workflow의 정확한 entry point;
- `stock program_ver*` notebook family의 버전별 semantics;
- `코스피 코스닥 정보/`의 provenance, schema, timestamp semantics, generation method;
- selected strategy-4 accounting/analytics workbook을 제외한 `코인전략/` `.cell` 파일의 정확한 semantics;
- 과거 dependency의 정확한 version;
- 선택한 여덟 번째 `Kriskmanagement` path 외에 어떤 추가 remaining legacy result가 재현 가능한 Gate C baseline에 적합한지.

이 항목들은 Gate B migration target과 관련될 때만 우선적으로 조사한다.

## 10. Gate A 결론

Gate A 조사 결과, legacy 프로젝트는 sanitized GitHub reference와 상당량의 local-only historical data/output artifact가 함께 존재하는 heterogeneous research workspace이다.

모든 역사적 파일을 먼저 완전히 reverse-engineering하지 않더라도, **선택한 migration target**에 대해 Gate B를 시작할 수 있을 정도로 inventory가 확보되었다.

이 문서는 migration, deletion, compatibility 결정을 의미하지 않는다.

## 11. Remaining Legacy Backlog 재분류 — 2026-09-28

이 절은 12개 migration slice가 `main`에 통합된 이후 남은 legacy backlog를 breadth-first로 다시 분류한 Gate A 기록이다. 아래 분류는 후보 지도이며 Gate D migration classification이나 legacy artifact 삭제 승인이 아니다.

### 11.1 확인 범위

legacy revision `7574aea6b09207b9704261338c3da10071d9cc95` 기준:

- Git blob 267개를 열거했다.
- 확장자 기준 source-bearing 후보(`.py`, `.ipynb`, `.txt`, `.tex`, `.html`, `.cell`)는 125개다.
- data/result/output 성격의 후보(`.csv`, `.xlsx`, image, PDF, ZIP)는 141개다.
- 기존 inventory에 기록된 local-only `코스피 코스닥 정보/` 약 428.76 MB archive는 sanitized GitHub snapshot에 포함되어 있지 않다.

대표 source-bearing family를 직접 확인했고, Git blob SHA가 완전히 같은 중복도 확인했다. 예를 들어 `stock program_ver004KOSDAQ.ipynb`와 `stock program_ver004KOSPI.ipynb`는 동일 blob이며, TradingView copy pair 중에도 동일 blob이 존재한다.

### 11.2 후보 분류 용어

아래 네 용어는 Gate A planning label이다.

- **MIGRATE** — 독립적인 semantics가 있고 향후 Gate B/C로 진행할 충분한 근거가 있는 후보
- **INSPECT** — 관련 가능성이 있으나 source/provenance가 아직 충분히 해소되지 않은 후보
- **ARCHIVE** — 역사적/reference 가치는 있으나 현재 renewal executable scope로 옮길 이유가 낮은 후보
- **DROP-CANDIDATE** — generated, exact duplicate, superseded, trivial 성격이 강하지만 최종 DROP 전에 reference/entry-point 검증이 필요한 후보

이 용어들은 Gate D의 `KEEP SEMANTICS / REIMPLEMENT`, `KEEP WITH FIX`, `REDESIGN`, `DROP`, `DEFER`를 대체하지 않는다.

### 11.3 Remaining candidate map

| Legacy family / artifact | Gate A 후보 | 근거 |
| --- | --- | --- |
| `정보 정리/엑셀/` domestic factor-ranking / stock-selection family | **MIGRATE** | fixed-identity `.cell`, simple-factor, composite, backtest, direct-investment, factor-analysis artifact가 하나의 cross-sectional selection family를 이룬다 |
| `실험용/달러+퀀트 백테스트_코드만.ipynb` weighted-momentum/WMA policy | **MIGRATE** | fixed/inverse-volatility/momentum-score 이후에도 독립 allocation policy가 남아 있다 |
| 같은 notebook의 `SmallMT.csv` 기반 dollar-market-timing policy | **MIGRATE** | quant/USD account state와 다른 방식으로 상호작용하는 별도 policy다 |
| `실험용/변동성돌파/포트폴리오 이론.ipynb` | **INSPECT** | portfolio optimizer semantics는 있으나 unseeded search이며 stable historical oracle이 없다 |
| `코인전략/파인스크립트 코드.txt` | **INSPECT** | lower-timeframe array를 사용하는 명시적 Pine v5 strategy지만 대응 historical lower-timeframe baseline이 확인되지 않았다 |
| 나머지 TradingView / crypto `.cell` family | **INSPECT** | binary workbook semantics가 부분적으로만 해독되었다 |
| 최신 domestic acquisition 대표본: `stock program_ver_naver007*`, `Values.py`, `DownloadingKOSPIList.py` | **INSPECT** | acquisition/data-lineage 책임이 renewal에 아직 없고 point-in-time 가정과 연결된다 |
| 과거 `stock program_ver*` / `stock program_ver_naver001~006*` family | **ARCHIVE** | 최신 representative가 architecture 역할을 더 직접적으로 나타내는 historical predecessor/version evidence다 |
| `실험용/안쓰는파일/`, root `안쓰는파일/` prototype | **DROP-CANDIDATE** | 직접 확인 결과 대부분 superseded scraping/prototyping 또는 고립된 실험이다 |
| `실험용/변동성돌파/변동성 돌파.ipynb`의 미이전 helper branch | **INSPECT** | acquisition/generic-stock/resampling/BTC helper를 이미 migration된 breakout semantics와 분리해야 한다 |
| broker example / Shinhan Indi / mock-trading GUI / Kakao integration | **ARCHIVE** | 현재 research-core migration boundary 밖의 integration/tooling experiment다 |
| historical figure, research note, result workbook, source baseline | **ARCHIVE** | renewal executable source가 아니라 provenance/baseline evidence로 유지한다 |
| local-only `코스피 코스닥 정보/` | **INSPECT** | generator, schema, timestamp semantics, factor-selection baseline과의 관계가 아직 불명확하다 |
| exact duplicate blob, checkpoint, browser-driver/tooling artifact, trivial scratch file | **DROP-CANDIDATE** | generated/duplicate/non-semantic 근거가 강하지만 삭제 전 reference validation이 필요하다 |

### 11.4 Gate A 결론

남은 backlog는 파일별 문제가 아니라 소수의 semantic family 문제로 축소되었다. 다음 migration target으로 가장 강한 근거를 가진 대상은 domestic cross-sectional factor-ranking / stock-selection family다. 과거 `renewal/domestic-factor-ranking-gate-b` branch는 현재 `main`과 크게 diverge되어 있으므로 historical evidence로만 유지하며 새 branch에 wholesale merge하지 않는다.

### 11.5 원본 binary inspection 갱신

기존 binary/result family를 업로드 원본의 raw file 수준에서 검사했으며 Git blob hash가 archived legacy snapshot과 일치함을 확인했다.

Family 내부 재분류:

- primary/composite/simple/GenPort `.cell`: **ARCHIVE evidence + Gate B reference**. Executable ranking source가 아니라 BIFF/OLE performance-export workbook이며 primary candidate에는 ranking formula가 없다.
- simple PER/PBR/PSR 및 15종목 XLSX: **ARCHIVE evidence + result baseline candidate**. Result/performance sheet만 존재하며 selected-stock identifier가 없다.
- local-only 날짜별 KOSPI/KOSDAQ snapshot + recommendation file: **INSPECT** 유지. 이번 원본 검사로 result workbook에 missing selection path가 없다는 것이 확인되어 Gate B 최우선 evidence source로 승격한다.

DROP 또는 formal migration classification을 의미하지 않는다.

### 11.6 날짜별 local archive evidence — 2022-01-06

2022-01-06 KOSDAQ/KOSPI factor snapshot pair를 raw workbook 수준에서 확인했다.

Uploaded-byte stable identity:

- `kosdaq20220106.xlsx` — Git blob `127d2c6ad953b7714671acc882f843ea1072e2f8`
- `kospi20220106.xlsx` — Git blob `c79888f95473c46129bec33adcb547ed6d30d7fc`
- `20220106추천종목.xlsx` — Git blob `94cbebf97266fb098ce737c5ce3dba27e08d9687`

마지막 파일은 추천 subset이 아니다. KOSDAQ snapshot 뒤에 KOSPI snapshot을 market별 순서와 index를 유지한 채 붙인 combined universe이며 numeric field 차이는 binary64 serialization 수준뿐이다.

Inventory consequence:

- 날짜별 KOSPI/KOSDAQ snapshot: **INSPECT / Gate B input evidence**
- 이 구조의 `YYYYMMDD추천종목.xlsx`: filename만으로 selected-output semantics를 가정하지 않음
- 실제 selected-only TXT/XLSX output이 Gate B oracle candidate로 여전히 필요

2022-01-06 bundle은 provenance evidence로 보존하며 migration 또는 DROP classification은 하지 않는다.

### 11.7 2022-10 업로드 날짜 검증

새로 제공된 두 파일은 same-date pair가 아니다.

- `kospi20221004.xlsx`: verified 2022-10-04 snapshot
- `kosdaq20221014.xlsx`: filename과 workbook core timestamp 모두 actual 2022-10-14 snapshot

Inventory consequence: 두 파일 모두 **INSPECT / provenance evidence**로 보존하되 하나의 historical universe baseline으로 결합하지 않는다.

Exact 2022-10-04 KOSPI half만으로도 여러 strict legacy-filter interpretation을 배제할 수 있다. Exact joint replay에는 `kosdaq20221004.xlsx`가 계속 필요하다.

### 11.8 PR #10 이후 backlog 갱신 및 14번째 target 선정 — 2026-10-02

PR #10으로 redesigned domestic-equity cross-sectional selection slice가 merge commit `900e6a39119cfc1b247ec6449ba3b561d0db2e87`에서 `main`에 통합되었다. Exact legacy final-selection transform은 migration map에 기록된 대로 계속 DEFER 상태이며, renewal selector는 legacy-regression implementation이 아니다.

남은 Gate A `MIGRATE` 후보 중 현재 가장 강한 두 대상은 다음이다.

1. `실험용/달러+퀀트 백테스트_코드만.ipynb`의 weighted-momentum/WMA quant/USD allocation;
2. 같은 notebook의 `SmallMT.csv` 기반 dollar-market-timing policy.

Weighted-momentum/WMA path는 legacy revision `7574aea6b09207b9704261338c3da10071d9cc95`에서 원본 source를 직접 확인했다.

확인된 source evidence:

- notebook Git blob: `f827e2fdca8529faef499d22dad306a84e586b92`;
- 관련 code cell marker: `#동적자분2`;
- 이미 migration된 quant/USD allocation slice들과 같은 FX/quant source family를 사용한다;
- quant sleeve의 월간 gross return이 12개 이상 쌓이면 1~12개월 cumulative-return horizon indicator 12개를 만들고, horizon weight `1..12`를 적용한 뒤 `78`로 정규화한다;
- 계산된 policy weight는 renewal의 narrow `usd_quant_accounting` boundary로 표현되는 동일 legacy-form quant/USD rebalance/accounting block에 공급된다;
- dollar-market-timing 후보와 달리 추가 `SmallMT.csv` signal dependency를 도입하지 않는다.

Gate A 결론: **weighted-momentum/WMA quant/USD allocation**을 14번째 migration target으로 선정한다. 이는 target-selection 결정일 뿐 Gate D compatibility classification이 아니다. Gate B에서는 exact input identity, operation order, warm-up/boundary behavior, reproducible full-state oracle을 별도로 추적해야 한다.

### 11.9 14번째 target deep inspection — WMA quant/USD policy

선정된 14번째 target은 breadth-level MIGRATE evidence에서 deep Gate B inspection 단계로 진행했다.

Deep-inspected artifact:

- `실험용/달러+퀀트 백테스트_코드만.ipynb` cell 7 / `#동적자분2`;
- `실험용/원달러환율.csv`;
- `실험용/2500거래내역.csv`;
- stored-output/counterpart 확인용 `실험용/원본달러+퀀트 백테스트.ipynb`.

확인된 architecture-relevant 결과:

- WMA target은 기존 quant/USD monetary-transition family 위에 놓이는 distinct allocation-policy layer다;
- 이미 integrated된 fixed/inverse-volatility/momentum-score slice와 같은 aligned FX/quant input family를 사용한다;
- 고유 semantics는 12개 cumulative-horizon flag와 literal term-wise weighted accumulation이다;
- source는 uncapped quant weight `a = 1`을 허용한다;
- 검사 범위에는 row-level stored WMA output이 없지만 notebook의 hard-coded `dynamic3 - WMA` CAGR/std point는 Gate B replay와 exact 일치한다.

Inventory status: **MIGRATE — selected / Gate B deep-inspected**. 다음 단계는 Gate C baseline capture이며 Gate D classification을 의미하지 않는다.



### 11.10 15번째 target disposition — SmallMT 달러 마켓타이밍

Remaining explicit Gate A `MIGRATE` 후보였던 `SmallMT.csv` 기반 dollar-market-timing path를 15번째 migration target으로 선정하고 처리했다.

Current disposition:

```text
Gate A: COMPLETE
Gate B: COMPLETE
Gate C: COMPLETE
Gate D: COMPLETE — KEEP WITH FIX
Gate E: IMPLEMENTED
Gate F: PASS
Gate G: READY
```

Renewal은 검증된 legacy defect 두 개, 즉 same-row SmallMT entry/liquidation과 would-short monthly rebalance의 negative USD holdings를 의도적으로 수정한다. Legacy characterization과 corrected acceptance path는 별도로 freeze해 유지한다.

이번 target 이후 2026-09-28 backlog table에서 명시적으로 `MIGRATE` label을 유지하는 후보는 더 이상 없다. 16번째 target을 선정하기 전에 `INSPECT` 6개 family를 다시 평가해야 한다. `ARCHIVE`와 `DROP-CANDIDATE` family는 자동 migration target이 아니라 disposition/cleanup 작업으로 남는다.


### 11.11 Remaining INSPECT 6개 family 재평가 — 2026-10-06

Remaining INSPECT 6개 family를 archived legacy revision
`7574aea6b09207b9704261338c3da10071d9cc95` 기준으로 다시 검사했다.

현재 Gate A disposition:

| Family | 재분류 | Evidence |
| --- | --- | --- |
| `실험용/변동성돌파/포트폴리오 이론.ipynb` | **MIGRATE — 16번째 target으로 선정** | 독립 portfolio-allocation semantics가 source에 명시되어 있고 representative strategy-equity workbook도 존재하며, 현재 renewal에 이 역할이 없다 |
| `코인전략/파인스크립트 코드.txt` | **INSPECT / DEFER** | Pine v5 strategy logic은 명시적이지만 exact TradingView execution context와 대응 lower-timeframe historical baseline이 없다 |
| remaining TradingView / crypto `.cell` family | **ARCHIVE** | 12개 workbook artifact가 10개 unique blob으로 축소되고 exact duplicate group 2개가 존재한다. strategy 4는 이미 analytics slice가 migration되었고, strategy 5–8은 note는 있으나 별도 executable source/baseline이 확립되지 않았다 |
| latest domestic acquisition representative (`stock program_ver_naver007*`, `Values.py`, `DownloadingKOSPIList.py`) | **ARCHIVE legacy implementation / 필요 시 future REDESIGN** | current-snapshot Selenium/Naver/WiseReport/KRX scraping, local absolute path, broad exception swallowing, point-in-time acquisition contract 부재가 확인된다. 직접 migration하면 reliable data layer보다 brittle provenance semantics를 보존하게 된다 |
| `실험용/변동성돌파/변동성 돌파.ipynb`의 unmigrated helper branch | **ARCHIVE** | financially material BTC/ETF breakout semantics와 price/quantity-step helper는 이미 migrated breakout module에 반영되어 있다. 남은 cell은 acquisition, resampling, pyupbit download, scratch helper이며 독립 strategy target이 아니다 |
| local-only `코스피 코스닥 정보/` | **INSPECT / DEFER** | repository source가 없고 current Project/Library search에서도 matching raw file을 복구하지 못했다. Historical snapshot은 provenance evidence로 남지만 exact generator/schema/timestamp path는 아직 미해결이다 |

#### 16번째 target 선정

가장 강한 promotion candidate는
`실험용/변동성돌파/포트폴리오 이론.ipynb`의 portfolio-allocation family다.

Primary source evidence:

```text
notebook blob: 63e686139055ccc3ea72d785dd07a5648029800a
primary cell: 0 / id ed439de7
execution_count: null
stored outputs: none
```

Primary cell에서 직접 확인한 semantics:

- `n`개의 strategy/equity workbook을 interactive하게 입력받는다.
- random seed 없이 hyperspherical random sample 1,751개를 생성한다.
- 좌표를 제곱해 non-negative portfolio weight로 변환한다.
- 각 input workbook의 세 번째 column을 합성해 portfolio equity를 만든다.
- daily population std, CAGR, running MDD를 계산한다.
- hard-coded `CAGR >= 0.543` sample만 남긴다.
- 그중 daily standard deviation이 최소인 sample을 선택한다.
- 표시 weight는 세 자리에서 truncate하고 마지막 weight에 residual을 배정한다.

같은 legacy subtree에는 `포폴/`의 ETF asset-result family 등 representative portfolio/backtest
workbook이 존재한다. 다만 primary cell이 실제 역사적으로 사용한 exact input combination은 source에
고정되어 있지 않고 notebook에는 stored output과 random seed가 없다.

Gate A consequence: **이 family를 MIGRATE로 승격하고 16번째 migration target으로 선정한다**.
이는 legacy compatibility claim이 아니다. Gate B에서는 source variant, input contract/alignment
assumption, random-search behavior, hard-coded return floor, 그리고 Gate D redesign이 필요할 수 있는
observed role/defect boundary를 추적해야 한다.

이번 재분류 후 unresolved INSPECT는 Pine-script family와 local-only family 두 개만 남는다.

### 11.12 로컬 국내주식 스냅샷 대표 표본 검사 — 2026-10-26

사용자가 Pine Script family의 `INSPECT / DEFER` 유지를 선택함에 따라 Gate A 조사 대상을 local-only `코스피 코스닥 정보/` family로 전환했다. 사용자가 제공한 `archive-sample-20230228.zip`의 3개 파일을 원본 변경 없이 확인했다. 원시 데이터는 Git에 추가하지 않는다.

**원본 바이트 근거:**

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| `kospi20230228.xlsx` | 404,981 | `a5fa3448b1690dc9b6e26bc196a984c93af8386d58569c8e2075cf8a6d81db16` |
| `kosdaq20230228.xlsx` | 705,951 | `39e2152534f7eb5d0ffcf985641a07a5d9aca5e3784e5304b2cc4e7d97cee18f` |
| `20230228추천종목.txt` | 460 | `1afa40f52082bda7179b51dcada569a98258b3f969caf6934f7b8cd2adbfd9cb` |

**검증된 대표 파일 구조:**

- 두 날짜별 XLSX에는 `저장`, `재무정보_없음`, `보류` 시트가 존재한다. `저장`에는 이름을 가진 데이터 필드 56개와 별도 이름 없는 exported index 열이 공통으로 있으며 저장된 Excel 수식 record는 없다.
- `kospi20230228.xlsx`: `저장` 773개 회사 행, `보류` 33개 회사 행, `재무정보_없음` 회사 행 0개.
- `kosdaq20230228.xlsx`: `저장` 1,526개 회사 행, `보류` 10개 회사 행, `재무정보_없음` 회사 행 0개.
- `저장` 통합 universe는 2,299개 회사 행이다. 제공된 두 시장에서 회사명과 6자리 종목코드가 중복되지 않았고, cross-market 종목코드 중복도 관찰되지 않았다.
- `20230228추천종목.txt`에는 중복 없는 회사명 32개가 있다. 동일 날짜 `저장`에서 회사명 exact match로 **32/32** 모두 찾았으며 KOSPI 10개, KOSDAQ 22개다. 종목코드는 matching snapshot에서 획득했다. 이는 역사적 input/output pair의 존재를 뒷받침하지만 **해당 추천종목을 산출한 알고리즘을 확정하지 않는다**.
- 추천종목 32개 중 PER 음수 8개, PCR 음수 5개이며 양자 중 하나라도 음수인 고유 종목은 11개다. 현재 redesigned 양수 factor eligibility는 이 11개를 제외하므로 역사적 추천목록의 exact reproduction은 redesign acceptance 대상이 아니다.
- archived `20221004추천종목.txt` 35개와 2023-02-28의 32개를 `한솔pns` -> `한솔피엔에스` normalization 후 비교하면 공통 종목은 20개다. 날짜 간 설명적 비교일 뿐 생성 rule 검증은 아니다.
- 원시 재무제표 열은 천단위 구분자가 포함된 문자열과 수치형이 혼재하고 `NA`, `NA2`, nonbreaking space가 별개의 missing representation으로 존재한다.
- XLSX core metadata의 timestamp는 KOSPI 2023-02-28 09:08:49 UTC, KOSDAQ 11:07:40 UTC이다. workbook timestamp는 provider 데이터 수신 시각이나 개별 공시 availability timestamp의 검증 결과가 아니다.
- legacy `실험용/stock program_ver_naver007KOSPI.ipynb`와 `stock program_ver_naver007KOSDAQ.ipynb`에는 `kospi/kosdaq + YYYYMMDD + .xlsx` 저장 패턴, 동일한 필드 명칭 및 3개 시트 출력이 존재한다. **generator source 후보**이나 이번 업로드 2023-02-28 파일을 생성한 exact version이라고 입증하지 못했다. writer의 `시가총액(천)` 레이블과 `Values.py`의 원화 기준 출력이 불일치하는 정황이 있어 정규화 전 단위 계약을 검증해야 한다.
- legacy 코드의 current-page scraping과 제공 XLSX 열에는 개별 기업 공시 원본, revision, provider capture time, 회계정보 availability timestamp가 결여되어 있다. 이 표본은 point-in-time 또는 survivorship-safe data라는 증거가 아니다.

**Gate A 결론:** 이 local family를 **INSPECT / DEFER — historical evidence 및 provenance 조사**로 유지한다. 이제 대표 원본 스냅샷을 전혀 확인하지 못한 상태는 아니지만, exact 수집 환경과 보고서 availability semantics 및 파일-수집버전 연결은 계속 미해결이다. 이 표본만으로 새 MIGRATE/REDESIGN 결정을 내리지 않으며, 기존 국내주식 선정 REDESIGN 및 historical compatibility 제외 정책은 유지한다.

**다음 작업:** `stock program_ver_naver007*` 노트북과 `Values.py`의 수집·필드 생성·파일명/타임스탬프·공시 시각 처리를 추적한다. 존재한다면 원래 수집 metadata 또는 다른 날짜의 대표 원본을 검토한 뒤 disposition을 결정한다.

### 11.13 국내주식 수집 소스 추적 및 사용자 확인에 따른 과거 근거 한계 — 2026-10-26

11.12절의 후속 조사다. archived revision `7574aea6b09207b9704261338c3da10071d9cc95`에서 수집 코드 경로를 읽기 전용으로 추적하고, 사용자가 추가로 확인한 로컬 보관 상태를 기록한다. 원본 엑셀은 Git에 추가하지 않는다.

**VERIFIED — archived source에서 확인한 동작**

- `실험용/stock program_ver_naver007KOSPI.ipynb`와 `stock program_ver_naver007KOSDAQ.ipynb`는 각각 626개 source line의 code cell을 가진다. 양쪽 코드 차이는 KRX 시장 선택과 출력 파일의 `kospi`/`kosdaq` 접두어다. 지표 helper는 노트북 내부에 구현돼 있으며, 이 노트북이 `Values.py`를 import하거나 호출했다는 증거는 없다.
- 바깥 `while True`는 timezone 없는 `datetime.datetime.now()`에서 18:31 조건을 검사하고, 별도 wall-clock 호출로 `YYYYMMDD` 파일명을 생성한다. `start_time`은 KRX 상장법인 목록 다운로드 **이후**, `done_time`은 종목별 수집 반복 **이후** 콘솔에 출력된다. 세 시트 XLSX에는 종목별 수집 시각이나 보존된 실행 로그가 없다.
- KRX의 당시 상장법인 다운로드 목록에서 후보 universe를 가져오며, Selenium으로 WiseReport 연간/분기 재무 테이블을, 별도 요청으로 Naver Finance 화면의 가격·주식 수를 읽는다. 개별 재무제표 공시/최초 이용 가능 시각, 공시 식별자, vendor revision 또는 당시 데이터 vintage에 대한 point-in-time/survivorship 보장 정보가 남아 있지 않다.
- 제공된 2023-02-28 엑셀의 OOXML 생성 metadata는 KOSPI `2023-02-28T09:08:49Z`(KST 18:08:49), KOSDAQ `2023-02-28T11:07:40Z`(KST 20:07:40)이다. **조건부 INFERRED 불일치:** 수집 PC의 시계가 KST이고 metadata가 수정되지 않은 실제 생성 시각이라면, 18:08 KOSPI 파일은 18:31 guard를 가진 archived 코드 그대로의 실행 결과일 수 없다. 그러나 당시의 실제 프로그램 버전과 실행 경로는 확인되지 않았으며 파일 metadata가 provider 수신시각인 것도 아니다.
- `stock_tvalue = stock_price * float(NofStock)`를 원 단위로 출력하면서도 엑셀에서는 `시가총액(천)`으로 저장한다. ratio 계산의 분모는 `100000000 * trailing_financial_amount_in_억원`이다. 제공된 2023-02-28 표본에서 유효한 PER **2,192/2,192행**이 `PER = stored_cap / (100000000 * trailing_net_income_억원)`을 검사한 수치 허용오차 내에서 재현했고(KOSPI 765, KOSDAQ 1,427), 가격/시가총액 수치가 있는 2,299행의 역산 주식 수는 정수였다. 따라서 **이 표본**의 `시가총액(천)` 수치는 천 원이 아니라 **원(KRW)** 기준이다. 레이블만 보고 1,000배 변환하지 않으며 검사하지 않은 과거 날짜에 무조건 일반화하지 않는다.
- HTML 셀 위치 의존, 실행 시점의 현재 페이지 참조, 광범위한 예외 무시는 소스에서 확인되는 위험이다. 모든 역사적 행에 실제 오류가 발생했다는 주장은 아니다.

**USER-REPORTED — 보관된 자료와 탐색 중단 기준**

- 사용자는 2023년 2월에 실제 실행한 `stock program_ver_naver`의 정확한 버전을 특정할 수 없다.
- 2023-02-28 실행·콘솔 로그를 복구할 수 없다.
- 사용자 로컬 환경에 **최신으로 보관된 버전 번호는 `007`**이다. 이 보고가 `007`이 2023-02-28 파일의 실제 생성 버전임을 입증하거나 당시 다른 버전이 존재하지 않았음을 증명하지는 않는다. 파일 부재의 독립적인 filesystem 감사 결과가 아닌 사용자 보고임을 유지한다.
- 따라서 해당 버전/로그를 계속 찾도록 요청하지 않는다. `007`은 **확인 가능한 최신 로컬 보관 소스의 대표**로 취급하고, 역사적 생성기 identity 또는 Gate C deterministic baseline으로 취급하지 않는다.

**Gate A disposition:** `코스피 코스닥 정보/`의 분류는 **INSPECT / DEFER — 역사적/진단용 근거 보존**이다. 2022-10-04 및 2023-02-28의 같은 날짜 input/output 세트는 설명적 조사 근거지만 미복원 legacy 종목 선정 transform이나 point-in-time/no-lookahead compatibility를 증명하지 않는다. 기존 승인된 국내주식 선정 REDESIGN도 변경하지 않는다. 새 수집 구현, Gate D 결정, 자료 삭제는 승인된 바 없다. 향후 실제로 point-in-time 국내주식 연구 데이터가 필요하다면 `published_at`, `available_at`, `captured_at`, revision, 상장 universe의 기준시각, 출처, timezone, 단위, missing policy를 명시한 **별도 승인 REDESIGN**을 제안해야 한다.

**다음 작업:** 이 범위의 Gate A provenance 조사를 종료하고 Pine Script와 local-only archive 두 family를 별도 `INSPECT / DEFER`로 유지한다. 확보 불가능한 2023년 실행 자료를 반복 탐색하는 대신 새로운 근거 중심 리뉴얼 목표를 선정한다.
