# Legacy Inventory

[한국어 버전](legacy-inventory.ko.md)

## 1. Scope

This document records the inspected legacy state used as evidence for the `stockexercise` renewal project.

- Legacy GitHub repository: `dj3r-lab/stockexercise-legacy`
- Reference revision: `7574aea6b09207b9704261338c3da10071d9cc95`
- Repository status: archived, private
- Snapshot purpose: sanitized historical reference
- Additional evidence: local legacy working directory inspected on 2026-09-17
- Important limitation: the GitHub snapshot does not contain all local legacy artifacts.

This inventory is evidence of what exists or existed. It is **not** a migration decision. No component is classified as keep, rewrite, redesign, or drop here.

## 2. Status Vocabulary

- `not inspected` — path or artifact identified, contents not yet reviewed
- `inspected` — contents or structure reviewed sufficiently to state its current responsibility
- `baseline captured` — reproducible legacy behavior/reference output captured
- `deferred` — inspection intentionally postponed
- `dropped` — reserved for later migration decisions; not used by this inventory

## 3. Repository Overview

The legacy project is a mixed research workspace rather than a single packaged application. It contains:

- domestic-equity data acquisition and fundamental scraping experiments;
- KOSPI/KOSDAQ research notebooks and dated market snapshots;
- factor/value research and market-timing experiments;
- volatility-breakout research and backtests;
- cryptocurrency strategy notes, TradingView-related artifacts, and backtest files;
- BTC backtest code under `KFAC/`;
- historical figures, spreadsheets, notes, and other research artifacts;
- notebooks and files explicitly named as unused or temporary.

The GitHub snapshot contains a sanitized subset of this workspace. Local inspection shows two dominant directory groups by size:

| Local legacy area | Size (MB) | Inventory interpretation |
|---|---:|---|
| `실험용/` | 492.54 | mixed research code, notebooks, datasets, and strategy experiments |
| `코스피 코스닥 정보/` | 428.76 | local-only archive dominated by dated KOSPI/KOSDAQ spreadsheets and recommendation records |
| `코인전략/` | 22.67 | crypto/TradingView strategy research artifacts |
| `정보 정리/` | 9.19 | historical figures, spreadsheets, and research/reference material |
| `.ipynb_checkpoints/` | 4.77 | generated Jupyter checkpoint artifacts |
| `KFAC/` | 0.29 | BTC backtest code, input data, and outputs |
| `안쓰는파일/` | 0.15 | legacy notebooks marked by directory name as unused; actual obsolescence not yet verified |

## 4. Component Inventory

| Legacy path / family | Verified responsibility | Observed dependencies / assumptions | Status |
|---|---|---|---|
| `KFAC/백테스트.py` | Reads BTC OHLC data from Excel, computes a 5-day SMA, generates buy/sell decisions, applies trading fee logic, tracks cash/BTC/equity, computes CAGR/MDD, plots results, and writes an Excel output. | `numpy`, `pandas`, `matplotlib`, Excel I/O (`openpyxl` through pandas), hard-coded local working directory. | `inspected` |
| `KFAC/*.xlsx` | BTC input data and backtest output artifacts associated with `KFAC/백테스트.py`. | Gate C documents exact input/output blob identity, input schema, date integrity, and full-period output reproducibility. | `baseline captured` |
| `실험용/DownloadingKOSPIList.py` | Uses Selenium to download the KRX listed-company table, converts the downloaded table to Excel, and prepares KOSPI identifiers for later processing. | `pandas`, `selenium`, `BeautifulSoup`, `requests`, local ChromeDriver, hard-coded machine-specific filesystem paths. | `inspected` |
| `실험용/Values.py` | Scrapes company financial-statement data, computes growth and valuation/factor-related values, and accumulates company-level fields. | `pandas`, `selenium`, `BeautifulSoup`, `requests`, HTML parser dependency, browser automation, global/intermediate state. | `inspected` |
| `stock program_ver*.ipynb` | Family of early KOSPI/KOSDAQ research/data-processing notebooks with multiple versions. | Notebook outputs are large; exact responsibility differs by version. | `not inspected` individually |
| `실험용/stock program_ver_naver*.ipynb` | Later notebook family related to domestic-equity data/fundamental processing. | Multiple KOSPI/KOSDAQ variants and versions. | `not inspected` individually |
| `실험용/변동성돌파/` | Volatility-breakout research area containing ETF/BTC datasets, backtest outputs, notebooks, GUI/broker experiments, and backup material. BTC `k=0.2` is already migrated; ETF cell 2 is the sixth target using KODEX 반도체 full-period `k=0.2`. | ETF Gates B/C/D/E/F/G complete. Full 4,181-row exact state regression is included in complete current-main validation: `61 passed in 1.07s`, Ruff `All checks passed!`. Corrected `open == high` execution and broader generic abstractions remain deferred. | `migrated / validated` |
| `실험용/달러+퀀트 백테스트_코드만.ipynb` and related files | USD/quant portfolio backtest experiment family. Code cell 0 is the fifth migration target. | Gates B/C/D/E/F/G complete. Full 3,897-row regression is included in complete current-main validation: `50 passed in 1.07s`, Ruff `All checks passed!`. Corrected accounting and generic portfolio/rebalancing abstractions remain deferred. | `migrated / validated` |
| `실험용/달러+퀀트 백테스트_코드만.ipynb`, code cell 8 | Risk-parity-labeled dynamic quant/USD allocation. Uses previous-month quant-account and FX-close return volatility to set two-sleeve inverse-volatility weights before monthly rebalance/accounting. | Gates B/C/D/E/F/G complete and integrated into `main` via PR #6 (merge commit `0a2b0b1a78f85c64425e33c2654b5aba12aec1a1`). Full 3,897-row regression passed; focused target validation `13 passed in 0.35s`, complete repository validation `112 passed in 1.25s`, Ruff `All checks passed!`. Corrected cash accounting and shared accounting-kernel extraction remain deferred. | `migrated / validated` |
| `실험용/달러+퀀트 백테스트_코드만.ipynb`, code cell 6 | Momentum-score dynamic quant/USD allocation. Builds twelve trailing cumulative-return horizon flags from monthly quant-sleeve gross returns, maps their mean to a quant weight with endpoint caps, then uses the legacy monthly two-sleeve rebalance/accounting path. | Twelfth migration target. Gates B/C/D/E/F/G complete and integrated into `main` via PR #7 (merge commit `63efd6257fc385aa57a454f1ddbdbbf0864c9d83`). the 3,897-row oracle remains frozen at `tests/fixtures/usd_quant_momentum_score/expected_states.csv` (SHA-256 `e4602e27ee68bb69aa29fe42b30acf75142abfd6ea5b6c06bf78c2080c34e2b8`). The target-specific implementation passed focused `15 passed in 0.72s`, complete repository `127 passed in 3.23s`, and Ruff `All checks passed!`. Narrow accounting extraction remains a separate later behavior-preserving refactor candidate. | `migrated / validated` |
| `실험용/양방향백테스트_코드만.ipynb` | Bidirectional leverage/inverse breakout experiment family. Cell 0 migrated as the fourth compatibility slice. | Gates B/C/D/E/F/G complete; 4,717-row source-derived state regression validated with final repository result `37 passed in 0.43s`, Ruff clean. | `migrated / validated` |
| `실험용/인버스 백테스트.ipynb` | Inverse-product backtest experiment. Cell 1 migrated as the third compatibility slice. | Gates B/C/D/E/F/G complete; 301-row state regression validated, final `POCKET=5,501,100`, `OUTPUTRATE=10.022%`. | `migrated / validated` |
| `실험용/마켓타이머*.ipynb` | Composite KOSPI Small + KOSDAQ Small market-timing experiment using 3/5/10-observation moving averages. The notebook versions use different acquisition providers but the same downstream signal rule. | Tenth-target Gates B-G complete. Complete validation including the 2,107-row normalized input / 2,098-row full oracle and focused boundary tests reports `99 passed in 1.01s`; Ruff `All checks passed!`. Original CSV acquisition provenance and live/execution semantics remain deferred. Integrated into `main` via PR #5. | `migrated / validated` |
| `코인전략/` | Crypto strategy notes, TradingView-related artifacts, Pine Script text, notebooks, CSV/XLSX outputs, and `.cell` files. The `트레이딩뷰 모의투자전략 4_170101-` accounting/analytics workbook is the seventh migrated target, and `트레이딩뷰 업비트 비트코인 전략.ipynb` provides the eighth migrated target via its fixed-return `Kriskmanagement` path. | Strategy-4 Gates B-G are complete. The eighth target is also complete through Gate G; its 65-input / 66-state / 65-managed-return regression is included in complete validation `79 passed in 1.14s`, Ruff `All checks passed!`. Embedded-return provenance remains unknown. Other crypto/TradingView artifacts remain only family/directory-level inspected. | seventh/eighth targets `migrated / validated`; remaining family partially inspected |
| `정보 정리/` | Historical research/reference archive including figures, spreadsheets, and notes. | Contains many result images and spreadsheet artifacts. | `inspected` at directory level |
| `안쓰는파일/` | Small group of `Untitled*.ipynb` notebooks. | Directory name suggests deprecation, but no deletion/drop decision is justified yet. | `inspected` at directory level |
| root-level CSV/XLSX/TXT files | Historical datasets, recommendations, calculations, and research outputs. | Mixed input/output provenance. | `not inspected` individually |

## 5. Local-Only and Generated Artifacts

The local legacy working directory contains material that is not present in the sanitized GitHub snapshot.

### 5.1 `코스피 코스닥 정보/`

This local-only directory is approximately 428.76 MB and contains a large date-indexed archive, including:

- many `kospi*.xlsx` snapshots;
- many `kosdaq*.xlsx` snapshots;
- many `YYYYMMDD추천종목.txt` / `.xlsx` records;
- copy/duplicate-named spreadsheet variants;
- smaller derived files such as `quantile_result.csv`.

The exact generator and schema for this archive have not yet been traced. For Gate A it is classified as a **local-only historical data/output archive**, not as source code.

### 5.2 Large local file

One file above 50 MB was identified:

- `실험용/변동성돌파/변동성돌파 백업/변동성 돌파.ipynb` — approximately 286.42 MB

Its large size strongly indicates embedded notebook output or other bulky notebook state, but that cause has not yet been verified. It is therefore recorded as a **large local notebook artifact** rather than assumed to be source data or generated output.

### 5.3 Generated/tooling artifacts

The local legacy root also contains:

- `.ipynb_checkpoints/` — generated Jupyter checkpoint content;
- `chromedriver.exe` — local Selenium browser-driver binary;
- `folder_tree.txt` — local inventory/helper output created during renewal preparation.

These are environment/tooling artifacts, not renewal source modules.

## 6. Environment and Dependency Assumptions

Verified legacy environment characteristics:

- reusable code contains machine-specific absolute filesystem paths;
- some data acquisition depends on Selenium and a locally installed ChromeDriver;
- several workflows read and write Excel files;
- some workflows depend on external websites and browser automation;
- the inspected GitHub snapshot does not establish a reproducible dependency manifest such as `requirements.txt` or `setup.py`;
- exact historical Python and package versions remain unknown.

Observed libraries from inspected source include:

- `pandas`
- `numpy`
- `matplotlib`
- `selenium`
- `beautifulsoup4`
- `requests`
- an HTML parser such as `lxml`
- Excel support such as `openpyxl`

This is an observed dependency list, not yet a complete or versioned environment specification.

## 7. Structural Risks and Migration-Relevant Observations

The following are verified structural observations, not yet migration classifications:

1. Data acquisition, parsing, factor calculation, strategy logic, portfolio accounting, metrics, plotting, and persistence are often combined in notebooks or scripts.
2. Machine-specific paths are embedded in inspected legacy code.
3. Input data and generated results are frequently stored in the same research directories.
4. Notebook families contain many versioned copies rather than a single canonical implementation.
5. Local historical data/output archives are much larger than the sanitized GitHub snapshot.
6. Several directories contain files named as copies, backups, temporary files, or unused files; redundancy is likely but must be verified before any `DROP` decision.
7. Ordinary legacy behavior is not currently protected by automated regression tests.

## 8. Hypotheses Requiring Verification

The following items are hypotheses only:

- `안쓰는파일/` may contain obsolete experiments.
- many `- 복사본` files may be redundant duplicates.
- the 286.42 MB notebook may be large primarily because of embedded outputs.
- `코스피 코스닥 정보/` may be mostly reproducible generated data/output rather than irreplaceable source input.
- multiple notebook version families may represent successive implementations of the same workflow.

None of these hypotheses authorizes deletion or migration classification.

## 9. Gate A Open Items

Gate A has sufficient evidence for a high-level inventory, but the following remain intentionally unresolved for later targeted inspection:

- exact entry point(s) for the domestic-equity workflow;
- per-version semantics of the `stock program_ver*` notebook families;
- provenance, schema, timestamp semantics, and generation method for `코스피 코스닥 정보/`;
- exact semantics of `.cell` files under `코인전략/` other than the selected strategy-4 accounting/analytics workbook;
- exact historical dependency versions;
- which additional remaining legacy results beyond the selected eighth-target `Kriskmanagement` path are suitable as reproducible Gate C baselines.

These unresolved items should be investigated only when they become relevant to a Gate B migration target.

## 10. Gate A Conclusion

Gate A establishes that the legacy project is a heterogeneous research workspace with a sanitized GitHub reference plus substantial local-only historical data/output artifacts.

The inventory is now sufficient to begin Gate B on a **selected migration target** without first exhaustively reverse-engineering every historical file. No migration, deletion, or compatibility decision is implied by this document.

## 11. Remaining Legacy Backlog Triage — 2026-09-28

This section records a breadth-first Gate A triage of the remaining legacy backlog after twelve integrated migration slices. It is a candidate map, not a Gate D migration classification and not authorization to delete legacy artifacts.

### 11.1 Scope verified

At legacy revision `7574aea6b09207b9704261338c3da10071d9cc95`:

- 267 Git blobs were enumerated;
- 125 artifacts are source-bearing candidates by extension (`.py`, `.ipynb`, `.txt`, `.tex`, `.html`, `.cell`);
- 141 artifacts are primarily data/result/output candidates (`.csv`, `.xlsx`, images, PDF, ZIP);
- the previously inventoried local-only `코스피 코스닥 정보/` archive remains approximately 428.76 MB and is not present in the sanitized GitHub snapshot.

Representative source-bearing families were inspected directly. Exact duplicate Git blobs were also identified, including the identical `stock program_ver004KOSDAQ.ipynb` / `stock program_ver004KOSPI.ipynb` pair and identical TradingView copy pairs.

### 11.2 Candidate triage vocabulary

The following labels are Gate A planning labels only:

- **MIGRATE** — independent semantics with enough evidence to justify a future Gate B/C path;
- **INSPECT** — potentially relevant source/provenance remains unresolved;
- **ARCHIVE** — historical/reference value exists, but no current reason to move the artifact into renewal executable scope;
- **DROP-CANDIDATE** — generated, exact-duplicate, superseded, or trivial material with strong removal potential, but still requiring reference/entry-point checks before any DROP decision.

These labels do not replace the Gate D classifications `KEEP SEMANTICS / REIMPLEMENT`, `KEEP WITH FIX`, `REDESIGN`, `DROP`, and `DEFER`.

### 11.3 Remaining candidate map

| Legacy family / artifact | Gate A candidate | Evidence / reason |
| --- | --- | --- |
| `정보 정리/엑셀/` domestic factor-ranking / stock-selection family | **MIGRATE** | coherent cross-sectional selection family with fixed-identity `.cell`, simple-factor, composite, backtest, direct-investment, and factor-analysis artifacts |
| `실험용/달러+퀀트 백테스트_코드만.ipynb` weighted-momentum/WMA policy | **MIGRATE** | independent allocation policy remains after fixed/inverse-volatility/momentum-score slices |
| same notebook dollar-market-timing policy using `SmallMT.csv` | **MIGRATE** | distinct market-timing interaction with the quant/USD account state |
| `실험용/변동성돌파/포트폴리오 이론.ipynb` | **INSPECT** | portfolio optimizer semantics exist, but search is unseeded/non-deterministic and no stable historical oracle is established |
| `코인전략/파인스크립트 코드.txt` | **INSPECT** | explicit Pine v5 strategy with lower-timeframe arrays; matching archived lower-timeframe baseline remains unresolved |
| remaining TradingView / crypto `.cell` strategy family | **INSPECT** | binary workbook semantics remain only partially decoded |
| latest domestic acquisition representatives: `stock program_ver_naver007*`, `Values.py`, `DownloadingKOSPIList.py` | **INSPECT** | acquisition/data-lineage responsibility is not yet represented in renewal and is relevant to point-in-time assumptions |
| earlier `stock program_ver*` / `stock program_ver_naver001~006*` families | **ARCHIVE** | historical predecessor/version evidence; latest representatives cover the architectural role more directly |
| `실험용/안쓰는파일/` and root `안쓰는파일/` prototypes | **DROP-CANDIDATE** | inspected content is predominantly superseded scraping/prototyping or isolated experiments |
| un-migrated helper branches in `실험용/변동성돌파/변동성 돌파.ipynb` | **INSPECT** | acquisition, generic-stock, resampling, and BTC helper semantics must be separated from already migrated breakout slices |
| broker examples / Shinhan Indi / mock-trading GUI / Kakao integration | **ARCHIVE** | integration/tooling experiments outside the current research-core migration boundary |
| historical figures, research notes, result workbooks, source baselines | **ARCHIVE** | retained as provenance/baseline evidence rather than renewal executable source |
| local-only `코스피 코스닥 정보/` | **INSPECT** | exact generator, schema, timestamp semantics, and relationship to factor-selection baselines remain unresolved |
| exact duplicate blobs, checkpoints, browser-driver/tooling artifacts, trivial scratch files | **DROP-CANDIDATE** | strong generated/duplicate/non-semantic evidence; deletion still requires reference validation |

### 11.4 Gate A consequence

The backlog is now reduced from a file-by-file problem to a small set of semantic families. The highest-evidence next migration target is the domestic cross-sectional factor-ranking / stock-selection family. The older branch `renewal/domestic-factor-ranking-gate-b` is retained only as historical evidence because it has diverged materially from current `main`; its commits must not be merged wholesale into the renewed target branch.

### 11.5 Original binary inspection update

The previously candidate binary/result family is now inspected at raw-file level using uploaded originals whose Git blob hashes match the archived legacy snapshot.

Reclassification within the family:

- primary/composite/simple/GenPort `.cell` files: **ARCHIVE evidence + Gate B reference**, not executable ranking source; they are BIFF/OLE performance-export workbooks and the primary candidates contain no ranking formulas;
- simple PER/PBR/PSR and 15-stock XLSX files: **ARCHIVE evidence + result baseline candidates**, not selection-input/oracle files; they contain result/performance sheets and no selected-stock identifiers;
- local-only dated KOSPI/KOSDAQ snapshots and recommendation files: remain **INSPECT** and are promoted to the highest-priority Gate B evidence source because the supplied result workbooks do not contain the missing selected-stock path.

No DROP or migration classification is implied.

### 11.6 Dated local archive evidence — 2022-01-06

A complete KOSDAQ/KOSPI factor snapshot pair for 2022-01-06 is now inspected at raw workbook level.

Stable uploaded-byte identities:

- `kosdaq20220106.xlsx` — Git blob `127d2c6ad953b7714671acc882f843ea1072e2f8`
- `kospi20220106.xlsx` — Git blob `c79888f95473c46129bec33adcb547ed6d30d7fc`
- `20220106추천종목.xlsx` — Git blob `94cbebf97266fb098ce737c5ce3dba27e08d9687`

The last file is not a recommendation subset. It is the KOSDAQ snapshot followed by the KOSPI snapshot, preserving per-market order and indices, with only binary64-level numeric serialization differences.

Inventory consequence:

- dated KOSPI/KOSDAQ snapshots: **INSPECT / Gate B input evidence**;
- `YYYYMMDD추천종목.xlsx` files of this observed shape: do not assume selected-output semantics from filename alone;
- actual selected-only TXT/XLSX outputs remain the required Gate B oracle candidates.

The 2022-01-06 bundle is preserved as provenance evidence; no migration or DROP classification is made.

### 11.7 2022-10 upload-date verification

The newly supplied files are not a same-date pair.

- `kospi20221004.xlsx`: verified 2022-10-04 snapshot.
- `kosdaq20221014.xlsx`: verified 2022-10-14 snapshot from both filename and workbook core timestamp.

Inventory consequence: keep both as **INSPECT / provenance evidence**, but do not combine them into one historical universe baseline.

The exact 2022-10-04 KOSPI half already provides useful negative evidence against several strict legacy-filter interpretations. Exact joint replay still requires `kosdaq20221004.xlsx`.

### 11.8 Post-PR #10 backlog update and fourteenth-target selection — 2026-10-02

PR #10 integrated the redesigned domestic-equity cross-sectional selection slice into `main` at merge commit `900e6a39119cfc1b247ec6449ba3b561d0db2e87`. The exact legacy final-selection transform remains DEFERRED as documented in the migration map; the renewal selector is not a legacy-regression implementation.

Among the remaining Gate A `MIGRATE` candidates, the strongest two are now:

1. `실험용/달러+퀀트 백테스트_코드만.ipynb` weighted-momentum/WMA quant/USD allocation;
2. the same notebook's `SmallMT.csv`-driven dollar-market-timing policy.

The weighted-momentum/WMA path was inspected directly at legacy revision `7574aea6b09207b9704261338c3da10071d9cc95`.

Verified source evidence:

- notebook Git blob: `f827e2fdca8529faef499d22dad306a84e586b92`;
- relevant code cell marker: `#동적자분2`;
- the policy consumes the same FX/quant source families as the already migrated quant/USD allocation slices;
- after twelve monthly quant-sleeve gross returns are available, it forms twelve cumulative-return horizon indicators and combines them with horizon weights `1..12`, normalized by `78`;
- the resulting policy weight feeds the same legacy-form quant/USD rebalance/accounting block represented in renewal by the narrow `usd_quant_accounting` boundary;
- unlike the dollar-market-timing candidate, this path does not introduce the additional `SmallMT.csv` signal dependency.

Gate A consequence: select the **weighted-momentum/WMA quant/USD allocation** as the fourteenth migration target. This is a target-selection decision only, not a Gate D compatibility classification. Gate B must still trace exact input identity, operation order, warm-up/boundary behavior, and a reproducible full-state oracle.

### 11.9 Fourteenth-target deep inspection — WMA quant/USD policy

The selected fourteenth target has now moved from breadth-level MIGRATE evidence to deep Gate B inspection.

Deep-inspected artifacts:

- `실험용/달러+퀀트 백테스트_코드만.ipynb` cell 7 / `#동적자분2`;
- `실험용/원달러환율.csv`;
- `실험용/2500거래내역.csv`;
- `실험용/원본달러+퀀트 백테스트.ipynb` as a stored-output/counterpart check.

Verified architecture-relevant result:

- the WMA target is a distinct allocation-policy layer over the established quant/USD monetary-transition family;
- the source consumes the same aligned FX/quant input family as the integrated fixed/inverse-volatility/momentum-score slices;
- its distinctive semantics are the 12 cumulative-horizon flags and literal term-wise weighted accumulation;
- the source permits uncapped quant weight `a = 1`;
- no inspected row-level stored WMA output exists, although the notebook's hard-coded `dynamic3 - WMA` CAGR/std point exactly matches the Gate B replay.

Inventory status: **MIGRATE — selected / Gate B deep-inspected**. Gate C baseline capture is next; no Gate D classification is implied.



### 11.10 Fifteenth target disposition — SmallMT dollar market timing

The remaining explicit Gate A `MIGRATE` candidate, the `SmallMT.csv`-driven dollar-market-timing path, has been selected and processed as the fifteenth migration target.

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

The renewal intentionally corrects two verified legacy defects: same-row SmallMT entry/liquidation and negative USD holdings on would-short monthly rebalances. Legacy characterization remains frozen separately from the corrected acceptance path.

After this target, there are no remaining candidates still carrying the explicit `MIGRATE` label from the 2026-09-28 backlog table. The six `INSPECT` families remain to be re-evaluated before any sixteenth target is selected. `ARCHIVE` and `DROP-CANDIDATE` families remain disposition/cleanup work, not automatic migration targets.


### 11.11 Re-evaluation of the six remaining INSPECT families — 2026-10-06

The six remaining INSPECT families were re-opened against the archived legacy revision
`7574aea6b09207b9704261338c3da10071d9cc95`.

Current Gate A disposition:

| Family | New disposition | Evidence |
| --- | --- | --- |
| `실험용/변동성돌파/포트폴리오 이론.ipynb` | **MIGRATE — select as target #16** | independent portfolio-allocation semantics are explicit; source and representative strategy-equity workbooks are present; the role is not represented in renewal today |
| `코인전략/파인스크립트 코드.txt` | **INSPECT / DEFER** | explicit Pine v5 strategy logic exists, but the exact TradingView execution context and matching lower-timeframe historical baseline are absent |
| remaining TradingView / crypto `.cell` family | **ARCHIVE** | twelve workbook artifacts reduce to ten unique blobs; two exact-duplicate groups exist; strategy 4 already has a migrated analytics slice, while strategies 5–8 have notes but no separately recoverable executable source/baseline established |
| latest domestic acquisition representatives (`stock program_ver_naver007*`, `Values.py`, `DownloadingKOSPIList.py`) | **ARCHIVE legacy implementation / future REDESIGN if needed** | current-snapshot Selenium/Naver/WiseReport/KRX scraping, local absolute paths, broad exception swallowing, and no point-in-time acquisition contract; direct migration would preserve brittle provenance semantics rather than a reliable data layer |
| unmigrated helper branch in `실험용/변동성돌파/변동성 돌파.ipynb` | **ARCHIVE** | financially material BTC/ETF breakout semantics and price/quantity-step helpers are already represented by migrated breakout modules; remaining cells are acquisition, resampling, pyupbit download, and scratch helpers rather than an independent strategy target |
| local-only `코스피 코스닥 정보/` | **INSPECT / DEFER** | repository source is unavailable and current Project/Library search did not recover matching raw files; historical snapshots remain provenance evidence, while the exact generator/schema/timestamp path is still unresolved |

#### Selected sixteenth target

The strongest promotion candidate is the portfolio-allocation family in
`실험용/변동성돌파/포트폴리오 이론.ipynb`.

Primary source evidence:

```text
notebook blob: 63e686139055ccc3ea72d785dd07a5648029800a
primary cell: 0 / id ed439de7
execution_count: null
stored outputs: none
```

Observed primary-cell semantics:

- interactively loads `n` strategy/equity workbooks;
- generates 1,751 random hyperspherical samples with no random seed;
- converts coordinates to non-negative weights via squared coordinates;
- constructs portfolio equity from each input workbook's third column;
- computes daily population standard deviation, CAGR, and running MDD;
- retains samples with hard-coded `CAGR >= 0.543`;
- chooses the retained sample with minimum daily standard deviation;
- truncates displayed weights to three decimals and assigns the residual to the final weight.

Representative portfolio/backtest result workbooks are present under the same legacy subtree, including
the `포폴/` ETF asset-result family. The exact historical input combination for the primary cell is
not fixed by source, and the notebook has no stored output or random seed.

Gate A consequence: **promote this family to MIGRATE and select it as migration target #16**.
This selection does not claim legacy compatibility. Gate B must trace the source variants, input
contract/alignment assumptions, random-search behavior, hard-coded return floor, and the boundary
between observed role and defects that may require Gate D redesign.

The Pine-script and local-only families remain the only two unresolved INSPECT families after this
reclassification.

### 11.12 Local domestic snapshot representative inspection — 2026-10-26

Gate A resumed on the local-only `코스피 코스닥 정보/` family after the user elected to retain the separate Pine Script family as `INSPECT / DEFER`. The user supplied `archive-sample-20230228.zip`; its three extracted members were inspected read-only. Original raw data are not added to Git.

**Original-byte evidence:**

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| `kospi20230228.xlsx` | 404,981 | `a5fa3448b1690dc9b6e26bc196a984c93af8386d58569c8e2075cf8a6d81db16` |
| `kosdaq20230228.xlsx` | 705,951 | `39e2152534f7eb5d0ffcf985641a07a5d9aca5e3784e5304b2cc4e7d97cee18f` |
| `20230228추천종목.txt` | 460 | `1afa40f52082bda7179b51dcada569a98258b3f969caf6934f7b8cd2adbfd9cb` |

**Verified representative structure:**

- Both dated XLSX files contain sheets `저장`, `재무정보_없음`, `보류`. Their `저장` sheets have matching 56 named data columns plus an unnamed exported index column, and no stored Excel formula records.
- `kospi20230228.xlsx`: `저장` 773 company rows; `보류` 33 company rows; `재무정보_없음` has no company rows.
- `kosdaq20230228.xlsx`: `저장` 1,526 company rows; `보류` 10 company rows; `재무정보_없음` has no company rows.
- Combined `저장` universe: 2,299 company rows. Its company names and six-character stock codes are unique within and across the two supplied markets; no duplicate cross-market code was observed.
- `20230228추천종목.txt` has 32 distinct nonblank company names. Exact company-name matching identifies **32/32** in the same-date `저장` universe: 10 KOSPI and 22 KOSDAQ; identifiers are recovered from the matching snapshot rows. This establishes an observed historical input/output pairing, **not** the generating selection algorithm.
- Of the 32 historically recommended names, 8 have negative PER, 5 have negative PCR and 11 distinct names have at least one of the two negatives. The current redesigned positive-factor eligibility contract would exclude those 11; historical recommendation-set identity is not a valid redesign acceptance claim.
- Compared to archived `20221004추천종목.txt` (35 names), the 2023-02-28 list (32 names) has 20 names in common after the historical `한솔pns` -> `한솔피엔에스` name normalization. This is a descriptive cross-date comparison only.
- Material cleaning hazards include mixed numeric/string financial statement columns (e.g., comma-grouped amounts), `NA` and `NA2` sentinels, and nonbreaking-space cells.
- XLSX core properties report 2023-02-28 09:08:49 UTC (KOSPI) and 11:07:40 UTC (KOSDAQ). These are workbook metadata timestamps, **not** verified provider receipt timestamps or filing-level availability timestamps.
- Surviving `실험용/stock program_ver_naver007KOSPI.ipynb` and `stock program_ver_naver007KOSDAQ.ipynb` have matching `kospi/kosdaq + YYYYMMDD + .xlsx` output filename patterns, named fields, and three-sheet export structure. They are **candidate generator source families**, not proven exact generator versions for the supplied 2023-02-28 bytes. The writer's `시가총액(천)` field label and `Values.py` output in won appear unit-inconsistent; verify the financial unit contract before normalization.
- The archived source uses current-page scraping; no per-company original filing, revision, provider capture time, or statement availability timestamp is present in the supplied XLSX columns. The sample cannot be certified as point-in-time survivorship-safe.

**Gate A consequence:** preserve this local family as **INSPECT / DEFER — historical evidence and provenance investigation**. It is no longer correct to say that no representative raw local snapshot can be inspected, but reconstructing the exact capture environment, statement-availability semantics and period-to-provider linkage remains open. No new MIGRATE/REDESIGN decision is authorized by this sample; the separate domestic-equity selection REDESIGN and existing historical compatibility exclusions remain unchanged.

**Next:** trace the candidate `stock program_ver_naver007*` notebooks and `Values.py` through acquisition, field construction, filename/timestamp, and statement availability; inspect any surviving original acquisition metadata or newer representative samples before making a disposition decision.

### 11.13 Domestic source-lineage trace and user-reported historical evidence limit — 2026-10-26

This section extends section 11.12. It covers a read-only source-level trace of archived revision `7574aea6b09207b9704261338c3da10071d9cc95` and the user's subsequent report about retained acquisition scripts. No raw workbook is added to Git.

**VERIFIED archived source behavior**

- `실험용/stock program_ver_naver007KOSPI.ipynb` and `stock program_ver_naver007KOSDAQ.ipynb` each have a 626-line code cell. The code-cell differences are the KRX market toggle and the `kospi`/`kosdaq` output prefix. Each notebook implements its own metric helpers; an import or invocation of `Values.py` by these notebooks was not established.
- The outer `while True` checks naive `datetime.datetime.now()` for `18:31`, and sets the `YYYYMMDD` filename using a separate wall-clock call. `start_time` is printed *after* the KRX-listed-company download, `done_time` is printed after the per-company loop, and neither a row-level collection timestamp nor a persistent run log is included in the three-sheet XLSX.
- A KRX listed-company file supplies the then-current candidate universe. The notebook reads annual/quarterly WiseReport financial tables through Selenium and the displayed Naver Finance price/share-count page separately. There is no preserved statement-publication/first-availability timestamp, filing identifier or vendor revision identifier, or proof of an as-of/survivorship-safe historical vintage.
- The stored 2023-02-28 KOSPI workbook OOXML creation property is `2023-02-28T09:08:49Z` (18:08:49 KST if the metadata are trustworthy); KOSDAQ is `2023-02-28T11:07:40Z` (20:07:40 KST). **INFERRED CONDITIONAL CONFLICT:** if the acquisition host used a KST clock and the stored metadata reflect actual creation time without modification, the KOSPI file cannot originate from the archived notebook *as-is* under the 18:31 start guard. The exact historical script/run path is not proven either way; workbook metadata are not provider capture timestamps.
- `stock_tvalue = stock_price * float(NofStock)` is printed as won but saved under misleading `시가총액(천)`. The notebook ratio denominator is `100000000 * trailing_financial_amount_in_억원`. On the uploaded 2023-02-28 sample, **2,192 / 2,192** evaluable PER rows reproduced `PER = stored_cap / (100000000 * trailing_net_income_억원)` to the checked numeric tolerance (KOSPI 765, KOSDAQ 1,427); all 2,299 numeric price/cap rows imply integer share counts. Thus this sample's numeric capitalization is in **KRW (won), not KRW-thousands**. Do not multiply values by 1,000 based on the column label, or assume all uninspected vintages share the same convention.
- Positional HTML extraction, mutable page contents, and broad exception suppression further limit reliable source-vintage and completeness claims; this is source-observed risk, not proof that any particular historical row is wrong.

**USER-REPORTED evidence and stopping rule**

- The user cannot identify the exact `stock program_ver_naver` version that ran during February 2023.
- The user cannot recover the 2023-02-28 execution/console log.
- The **highest version number retained in the user's local environment** is `007`; this does not prove that `007` was the producing version or that no other historical version ever existed. These statements are user reports, **not independently audited absence of files**.
- Accordingly, stop repeated requests to locate this specific unavailable version/log. Treat `007` only as the **latest known locally retained representative source**, not as a deterministic historical generator or a Gate C baseline.

**Gate A disposition:** `코스피 코스닥 정보/` remains **INSPECT / DEFER — preserve as historical/diagnostic evidence**. The observed 2022-10-04 and 2023-02-28 date-matched input/output sets are useful for descriptive investigation, but neither proves the missing legacy selection transform nor point-in-time or no-lookahead compatibility. The existing approved domestic-equity selection REDESIGN is unchanged. No new acquisition implementation, Gate D decision, or deletion is approved here. If genuinely PIT-aware domestic historical data is required, propose a **separate, explicitly approved** acquisition/normalization redesign specifying `published_at`, `available_at`, `captured_at`, revisions, market-universe timestamps, source, timezone, units and missing-data policy.

**Next:** close this bounded Gate A provenance inquiry, retain both unresolved Pine Script and local-only archive as separately deferred, and select a new justified renewal objective rather than search again for the unavailable 2023 run artifacts.
