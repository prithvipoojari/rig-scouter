# RigScouter — Gaming PC systems analytics

[Project overview](https://prithvipoojari.github.io/rig-scouter/) · [Progress](PROGRESS.md) · [Verification notes](EXPERIMENTS.md)

**Which gaming PC offers better performance for the price at a given resolution?**
RigScouter will compare exact ORIGIN PC and VENGEANCE configurations with competitors
where compatible evidence exists. The project follows the four responsibilities
in CORSAIR's Systems Analytics Intern posting (9047).

The current release includes a static overview and a DuckDB storage smoke test.
The analyses below are planned. No benchmark results have been published.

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

1. Define configuration, offer, run and test-event records with stable IDs and sources.
2. Capture dated listings and independently reported benchmarks, then validate matches.
3. Publish the comparator first, followed by claim checks, weekly quality and verified reports.

Python and DuckDB will prepare small reviewed exports for browser-side filtering.
GitHub Pages serves `docs/` from `main`. Automated data refresh and validation are pending.

## Local setup

From the repository root in PowerShell with Python 3.14 installed, run

```powershell
py -3.14 -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
.\.venv\Scripts\python -m pytest -q
```

The synthetic Parquet round trip checks that a leading-zero identifier, date and
failure flag survive storage. Keep raw inputs, databases and private records under
the ignored `data/` directory.

Independent project by Prithvi Manjunath Poojari. Developed with AI assistance.
No affiliation with or endorsement by CORSAIR, ORIGIN PC, Backblaze or any other manufacturer.
