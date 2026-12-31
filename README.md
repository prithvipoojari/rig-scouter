# RigScouter — Gaming PC systems analytics

[Project overview](https://prithvipoojari.github.io/rig-scouter/) · [Progress](PROGRESS.md) · [Verification notes](EXPERIMENTS.md)

**Which gaming PC offers better performance for the price at a given resolution?**
RigScouter will compare exact ORIGIN PC and VENGEANCE configurations with competitors
where compatible evidence exists. The project follows the four responsibilities
in CORSAIR's Systems Analytics Intern posting (9047).

The current release includes a static overview and a local DuckDB catalog.
The first record comes from [CORSAIR's US listing for SKU CS-9050166-NA](https://www.corsair.com/us/en/p/gaming-computers/cs-9050166-na/vengeance-i7600-gaming-pc-intel-core-ultra-7-270k-geforce-rtx-5070-ti-32gb-ddr5-1tb-ssd-win11-home-cs-9050166-na),
accessed December 31, 2026. Prices are snapshots. The analyses below are planned.
No benchmark results have been published.

## Decisions and evidence

| Decision | Evidence and reporting rules |
| --- | --- |
| Which PC is the better buy? | Compare exact configurations and dated offers in the same market and currency. Show cost per frame only for matched tests. Keep price-only listings visible. |
| Is a performance claim supported? | Separate individual runs from published summaries. Match workload version, resolution, preset, ray tracing, upscaling and frame generation. Define targets and exclusions before testing. Report supported, unsupported or insufficient evidence with source IDs. |
| Which issue needs investigation? | Report weekly failures, test attempts and affected systems by configuration. Separate interrupted tests and missing logs from confirmed failures. Show denominators and coverage. |
| Can the team trust a weekly summary? | Verify AI-generated claims against approved SQL facts including units, direction, period and evidence IDs. Fall back to a labeled deterministic report if verification fails. |

A benchmark crash alone cannot establish a hardware defect. We have no internal
factory or return data and cannot estimate manufacturer RMA rates.
Synthetic fixtures are for testing only.

## Delivery plan

1. Capture exact configurations and dated offers in the [market catalog](catalog/market.toml).
2. Record runs, test events and independently reported benchmarks, then validate matches.
3. Publish the comparator first, followed by claim checks, weekly quality and verified reports.

Python and DuckDB will prepare small reviewed exports for browser-side filtering.
GitHub Pages serves `docs/` from `main`. Price collection is manual.

## Automated checks

[Catalog checks](https://github.com/prithvipoojari/rig-scouter/actions/workflows/catalog.yml)
run on pull requests targeting `main` and pushes to `main`. A clean Linux runner
checks for tracked files matching repository ignore rules, verifies the Python
dependencies and runs pytest. Tests reload the public catalog into a temporary
database, check source attribution and verify that replay adds zero records.
These checks need no private files or API keys. Review the original pages for
price accuracy and freshness before using the results.

## Local setup

From the repository root in PowerShell with Python 3.14 installed, run

```powershell
py -3.14 -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
.\.venv\Scripts\python -m pytest -q
.\.venv\Scripts\python -m rig_scouter.catalog
```

The importer reads the reviewed catalog offline and creates `data/rig_scouter.duckdb`.
Run it twice. The second import should insert zero rows across all three tables.
Keep databases and private records under the ignored `data/` directory.

See the [catalog contract](catalog/README.md) for capture rules and an example
query. The test suite uses temporary databases. Synthetic fixtures stay outside
the market catalog and GitHub Pages.

Independent project by Prithvi Manjunath Poojari. Developed with AI assistance.
No affiliation with or endorsement by CORSAIR, ORIGIN PC, Backblaze or any other manufacturer.
