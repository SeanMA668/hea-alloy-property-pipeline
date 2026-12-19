# Product-engineering progress log

- 2026-12-19 15:55 CST: packaging (`hea-design`, `hea` CLI), `pipeline.api.predict` with tests,
  ruff in CI with coverage. Found and fixed a crash in `active_learning`/`study_design` main().
  Docs (mkdocs, model cards), Makefile, Dockerfile, CHANGELOG drafted; reports rebuild verified.

- **2026-12-19 17:30 CST (main session)**: Reran the two reports not checked earlier. `python -m pipeline.mobo` (35 s) and `python -m pipeline.benchmark_search` (2 min 33 s) leave every `reports/*.md` byte-identical, so `make check-reports` now covers all 15 report steps. `data/benchmark/search_benchmark.csv` differs only by GP optimizer round-off (largest |Δ gap_C| = 5.5e-5 °C) and the figure PNG by a few bytes; neither was committed.
