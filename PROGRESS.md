# RigScouter progress

## Milestone 1 — Setup and data contracts

Prithvi defined the scope and architecture and chose comparative gaming PC performance as the central question.
Development uses AI assistance. Work proceeds one reviewed commit at a time.

- Local Python environment and DuckDB storage check complete.
- Commit 2 updates the GitHub Pages overview and README around competitive comparisons, benchmark claims, weekly test quality and verified AI reporting. No measured results published.
- Retired the drive-day draft. The original reviews remain in the experiment log as historical work.
- Commit 3 adds the [catalog contract](catalog/README.md), DuckDB schema, offline importer and a dated CORSAIR US offer. Replaying the catalog inserts zero additional records. The original configuration and price history remain separate. Tests use synthetic scenarios and replay the public catalog in isolation.
- The pilot captures one offer per page, configuration, seller, market, currency and terms per UTC day. No FPS or value ranking is attached to the listing.
- Commit 4 adds [Catalog checks](https://github.com/prithvipoojari/rig-scouter/actions/workflows/catalog.yml) on pull requests to main and pushes to main. A fresh Windows environment passed all 30 tests, including attribution, duplicate imports and isolated synthetic fixtures. The linked runs record the Linux results for each revision.
- The tracked-file check found no files covered by repository ignore rules and rejected a dummy database in a temporary checkout. It checks paths only. Review file contents before publishing.

## Milestone 2 — Gaming PC specifications and pricing

- Commit 5 expands the [US sample](catalog/market.toml) to nine configurations across six brands. Offers are dated December 31, 2026. Preserve bundle, pickup, assembly and availability differences in the comparison UI.
- The approved Rig Builder addition now has [nine candidate parts and board records](catalog/components.toml) and two preliminary DuckDB checks. Exact board coverage is 3/9. Check results describe hypothetical combinations. No compatibility guarantee or benchmark result applies to a proposed build.
- Next step is to find a pair of independently tested systems with matching configurations and settings for the benchmark database. Keep price-only records when a match cannot be established.
- Deliver the interactive comparison dashboard before the Rig Builder UI. Future validation includes BIOS support, RAM, power connectors and capacity, case and cooler fit, and storage interfaces. Do not infer a pass from missing evidence.
- Before collecting benchmarks, confirm hardware availability and shared workloads.
- Scheduled refresh, benchmark ingestion and analytic dashboards remain pending.
