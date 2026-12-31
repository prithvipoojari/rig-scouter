# RigScouter

[View the project on GitHub Pages](https://prithvipoojari.github.io/rig-scouter/)

An independent systems analytics portfolio project by Prithvi Manjunath Poojari.
No affiliation with or endorsement by CORSAIR, ORIGIN PC, Backblaze or any other manufacturer.

The project asks how a gaming PC team can investigate reliability signals,
evaluate performance claims and compare configurations fairly. Planned public
drive telemetry will illustrate monitoring methods. It cannot establish gaming
PC failure rates or returns. No internal factory or RMA data is used.

## Local setup

Run these commands from the repository root in PowerShell with Python 3.14.

```powershell
py -3.14 -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
.\.venv\Scripts\python -m pytest -q
```

The first test writes a synthetic observation to temporary Parquet storage and
reads it back with DuckDB. It checks that a leading-zero identifier, date and
failure flag survive the round trip. No measured results are available yet.

Keep raw inputs, databases and quarantine records under the ignored `data/`
directory. Only reviewed aggregates will be eligible for GitHub Pages.

Developed with AI assistance.
See [progress](PROGRESS.md) and [verification notes](EXPERIMENTS.md).
