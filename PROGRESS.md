# RigScouter progress

## Milestone 1 — Setup and data contracts

Prithvi defined the scope and architecture and chose comparative gaming PC performance as the central question.
Development uses AI assistance. Work proceeds one reviewed commit at a time.

- Local Python environment and DuckDB storage check complete.
- Commit 2 updates the GitHub Pages overview and README around competitive comparisons, benchmark claims, weekly test quality and verified AI reporting. No measured results published.
- Retired the drive-day draft. The original reviews remain in the experiment log as historical work.
- Commit 3 adds the [catalog contract](catalog/README.md), DuckDB schema, offline importer and a dated CORSAIR US offer. Replaying the catalog inserts zero additional records. The original configuration and price history remain separate. Tests use synthetic scenarios and replay the public catalog in isolation.
- The pilot captures one offer per page, configuration, seller, market, currency and terms per UTC day. No FPS or value ranking is attached to the listing.
- Next step is to run the catalog checks automatically on pull requests and complete Milestone 1 verification before expanding the price sample.
- Before collecting benchmarks, confirm hardware availability and shared workloads.
- Scheduled refresh, benchmark ingestion and analytic dashboards remain pending.
