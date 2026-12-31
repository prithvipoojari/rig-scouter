# RigScouter experiments

## 2026-12-31 — Commit 5 system catalog and component checks

- Reviewed nine US offers and nine manufacturer part records. The [catalog notes](catalog/README.md) explain the source links and terms. Eight systems list an RTX 5070 Ti and one lists an RTX 5080. No new benchmarks were collected.
- Upgraded the existing one-offer DuckDB file without replacing it. The importer added 17 sources, eight builds, eight offers and nine parts. The first price remained 309999 cents for CS-9050166-NA. Replay added zero rows in all seven tables.
- Only three configurations have an exact match to a sourced motherboard. Across two proposed processors per system, 3 of 18 socket checks were conditional, 3 had conflicting sockets and 12 lacked evidence. These counts include original CPUs and do not describe observed system failures.
- Of four candidate card and case pairs, one exceeded the published length limit by 16 mm. The other three remain conditional. These are specification comparisons only.
- Review found that inconsistent socket spelling could produce a false mismatch. Restricted the pilot to canonical AM5 and LGA1851 labels. All 38 local tests passed, including missing dimensions, exact clearance, laptop exclusion and cross-file rollback.

## 2026-12-31 — Commit 4 reproducibility and CI

- Exported the staged files to an isolated directory, installed the pinned requirements into a new Windows Python 3.14 environment and ran pip check. No dependency conflicts. All 30 tests passed without a preexisting database or private inputs.
- The command-line import added one source, one configuration and one offer. A second run added zero records in each table. Tests now reject missing publishers and access dates and check for the synthetic fixture domain in the public register.
- Ran the workflow's Bash file check on a clean temporary Git index and again after force-adding a synthetic database in that isolated directory. The clean index passed. The second check failed as intended without printing the filename. This does not scan file contents.
- [Hosted test history](https://github.com/prithvipoojari/rig-scouter/actions/workflows/catalog.yml) records the independent Linux runs. The workflow has read-only repository access and does not refresh prices or deploy Pages.

## 2026-12-31 — Commit 3 catalog verification

- Recorded one CORSAIR US listing from the [source register](catalog/market.toml). SKU CS-9050166-NA showed USD 3,099.99 with a regular price of USD 3,299.99. The offer excludes the separate peripheral bundle promotion. No game performance was inferred.
- Loaded the catalog into a fresh DuckDB file. First pass inserted one source, one configuration and one offer. A second run inserted zero rows in each table. The history query returned the expected SKU, UTC date, currency and both amounts in cents.
- Initial test run had 17 passes and 3 failures. The invalid-price and RAM tests triggered the existing-key conflict check before reaching SQL constraints. Split first-import and conflicting-replay cases. Added checks for unsafe URL formats, currency precision, revised builds and duplicate rows within one batch.
- Final local run passed 27 tests. Synthetic cases confirmed rollback of a partial batch, preserved two daily prices for one build and kept distinct purchase terms separate. No test fixtures were loaded into the market database.

## 2026-12-31 — Scope review for commit 2

Compared the first design with job 9047. Drive snapshots cannot identify a tested gaming PC configuration, its benchmark settings or its validation outcome. Retired that draft from the active project. The weekly quality view will track system test outcomes when logs are available. No factory or return records were obtained. The five contract reviews below describe the retired design.

Local HTML checks passed for nesting, internal anchors, SVG references and four disclosure panels. The sandbox could not access the pytest temporary directory. Running the unchanged storage test under the repository owner's account passed (1/1).

## 2026-12-31 — Contract review 1

Engineering support manually checked the owner's draft against hypothetical records. Observing the same drive on two days causes a collision under the proposed serial-only key. Reimporting one day's record is indistinguishable under that key. Line 24 also turns validation errors into hardware failures. Revision and recheck pending. No real measurements were used.

## 2026-12-31 — Contract review 2

Manual walkthrough of five scenarios using synthetic examples. Model and date distinguish consecutive days but collide for two drives of one model on the same day. The owner specified no double counting for repeated rows and files. Conflict deletion leaves evidence retention and counting unclear. No import code was run.

## 2026-12-31 — Contract review 3

Manual review of revision 2. Serial and date distinguish different serials within a model and consecutive observations. Repeated rows and files have the intended count policy. A synthetic replay with flags 0, 0, 1 for one key demonstrates that uniqueness alone cannot distinguish a repeat from a conflict. Retention, investigation and analytical treatment remain unspecified. No ingestion tests run.

## 2026-12-31 — Contract review 4

The owner proposed a temporary database and inclusion of unresolved observations. Engineering support compared synthetic same-key flags in orders 0 then 1 and 1 then 0. The reversed definitions could discard a disagreement as a repeat, making a first-row choice order dependent. No durable resolution trail or repeat-import count rule is specified. Manual review only.

## 2026-12-31 — Contract review 5

Revision 4 excludes unresolved conflicts. Manual walkthrough found no explicit rule for same-key capacity disagreements with equal failure flags, a conflict arriving after acceptance, or replaying a file. Lines 21 and 25 disagree about storage lifetime. No ingestion tests run.

## 2026-12-31 — Commit 1 verification

Python 3.14.7 passed pip check and one synthetic Parquet round-trip test. Git ignored all five probes covering the environment, private CSV, secrets file, log and DuckDB storage. No source imports, CI runs or benchmark measurements were attempted.
