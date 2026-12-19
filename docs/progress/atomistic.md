# Atomistic / ML compute progress (branch `atomistic-compute`)

- **2026-12-19 15:55 CST** — Started seed-2 γ_usf SQS runs for the 10 alloys in `alloy_usf.csv` (one MACE job at a time, ~7 min each). Wrote `pipeline/mlip_vacancy.py` with the vacancy pass criterion fixed before any vacancy was computed: |MACE − PBE (Ma & Dudarev 2019)| ≤ 0.30 eV per element and spread of signed errors ≤ 0.30 eV. `mlip_alloy_d.composition` now also resolves MOBO proposal ids for item 3.
