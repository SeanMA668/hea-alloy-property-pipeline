# Changelog

All notable changes to this project. Dates are when the change was made; versions follow
[Semantic Versioning](https://semver.org/) from 0.1.0.

## [Unreleased]

### Tests against new measurements, 2026-12-22
Reported numbers that changed (old → new):
- MACE check of the optimizer's γ_usf predictions: 8 alloys with one cell → 10 alloys with two cells;
  mean error 0.091 → 0.090 J/m²; within 2σ 8 of 8 → 9 of 10 (BO-9 is outside).
- Strength model: the 154 MPa error on four alloys is unchanged, but now stands beside **346 MPa on nine
  unseen alloys**.
- Ductility indicators vs measured strain, 4 → 13 alloys: B/G +0.95 → +0.52, Cauchy +0.95 → +0.35,
  VEC −0.89 → −0.81.

Added:
- `strength_new_data.md`: nine W-Mo-Ta-Nb-V alloys the models had never seen, pre-registered. The
  Maresca-Curtin model **failed**; the random forest failed at 25 °C and did better at 1000 °C and up.
- `ductility.md`: VEC **failed** a pre-registered test on 82 GE Research alloys, and holds on 13 alloys
  of our own system (exploratory).
- `moduli_check.md`: rule-of-mixtures moduli rank 160 alloys as DFT does (ρ 0.99) but are 11.5 % low;
  two of three limits missed narrowly.
- `mlip_alloy_d.md`: R5-4 against R5-1 in 216-atom cells, pre-registered, **passed**: every R5-4 value of D is
  above every R5-1 value, and the scatter fell from 0.25 to 0.11. The 96-atom numbers are unchanged.
- `strength_refit.md`: the forest retrained on the in-system data, leave-one-paper-out, pre-registered. **Failed**
  at 25 °C; **passed** at 1000 °C and up (114 MPa, against 231 for an average), so usable for hot strength only. The added data did not improve it.
- `film_hardness.md`: strength-model trend against two sets of sputtered films; mixed (ρ 0.83 and 0.37),
  **failed** as planned.
- `mobo.md`: γ_usf against measured strain. Without the strength objective, six of BO-1 to BO-8 add nothing.
- `mobo_robust.md`: a second batch, BO-11 to BO-18, chosen without the strength model and valid for either
  reading of T3. `run_plan.md` now recommends it. MACE check of its γ_usf: mean error 0.038 J/m², 8 of 8
  within 2σ (partly luck: cell scatter alone would give about 0.06).
- Data files with sources: `ultera_in_system.csv`, `ge_ductility.csv`, `dft_moduli_jang2024.csv`.

### High-temperature strength, surrogate checks and research run, 2026-12-22
No reported number changed.

Added:
- `isopleth_check.md`: the surrogates against a Thermo-Calc isopleth never used for training.
  Passed all four pre-registered checks (solidus 0.9 °C, split 22 °C mean error), but a straight-line
  fit does as well on the split (19 °C), so only the solidus result is strong.
- `tolerance.md`: how far the finalists' compositions can drift.
- `strength_retention.md`: a pre-registered attempt to fix high-temperature strength. **Failed**
  (288 MPa error at 1200-1600 °C against 178 for the current model). Nothing was adopted.
- `validation.md`: a third hot alloy from an independent source (NbMoTa, 2.3× underpredicted) and a
  comparison of the two published line-tension constants (the current one stays).
- Research run 2026-12-22: high-temperature strength models and data, elastic constants, oxidation.
- `tests/test_readme_numbers.py`: 28 numbers in the README are checked against the data.
- The docs site is published next to the dashboard, at `/docs/`.

Fixed:
- Dashboard page, stale copies (the reports were right): hypervolume gain +0.046 → +0.049, γ_usf
  leave-one-out error 0.08 → 0.07 J/m², creep exponent range n = 3–5 → 1–5.
- `validation.md`: "moduli fall with temperature" was too strong for V, Nb and Ta.
- Research run 2026-11-09 said the Senkov et al. 2011 strength samples were annealed at 1400 °C. They
  were as cast. Dated corrections added; no strength value changes.

### Installable without a clone, 2026-12-22
No reported number changed.
- The package now ships the small tables its models are fitted on, so `hea predict` and
  `pipeline.api` work after `pip install git+https://github.com/SeanMA668/hea-alloy-property-pipeline`.
  Before, an installed copy failed with `FileNotFoundError`.
- Commands that need the repository say so instead of crashing.

### Ready for the next Thermo-Calc results, 2026-12-22
No reported number changed.

Added:
- `reports/run_plan.md` (`hea run-plan`): order, entry values and expected results of the next
  session, with replacements BO-9 and BO-10 if T3 turns out to be a mass-% error.
- `hea check-run <ID>`: compares a new export with the model and with common entry mistakes.
  On past runs: 10 of 11 entry errors identified, 1 false alarm in 44. `--accept` relabels a
  mass-% run and keeps both results.
- `tests/study_size.py`: the tests fail when new alloys are added until the report texts have
  been read through.

Fixed:
- Results saved for BO-1 to BO-8 would have been ignored: the optimizer's batches were never
  read as planned compositions. They now are (`data/rounds/mobo_batch*_points.csv`).
- Rerunning the optimizer after new results would have reused the names BO-1 to BO-8 for other
  alloys. A BO number now always means one composition.
- BO alloys, and rounds from 10 on, would have been counted as round 1 in the by-round forecasts.
- Alloy counts in five reports were typed into the text; they are now computed.

### Audit, 2026-12-22 (`reports/audit.md`)
Reported numbers that changed (old → new). No finalist result changed.
- ML strength model, repeated MPEA measurements now counted once: tests 337 → 295, error
  202 → 196 MPa, R² 0.71 → 0.69, guess-the-mean error 414 → 410 MPa. ML strength column of
  `study_results.md` and `properties_results.md` shifts with it (R5-4 at 1000 °C 795 → 766 MPa;
  R5-1 574 → 575).
- README, solidus vs γ_usf correlation: 0.81 → 0.79 (stale copy; the report was right).
- γ_usf model card: leave-one-out 0.207/0.076 → 0.205/0.068 J/m², 26 → 36 cells, single-cell
  scatter 0.13 → 0.104 J/m² (stale copy; the report was right).

Added:
- `validation.md`: check of the proposed batch against the suspect T3 point. BO-1 and BO-6 pass
  the single-phase constraint only with T3 as recorded.
- `creep.md`: the measured activation energy of VNbMoTaW as a check on Q, and the note that the
  n = 4.1 study rejects climb (both from the 2026-12-19 research run, not applied before).
- `calphad-summary`, `calphad-vs-ml` and `properties` are now in `hea reports`.

Fixed:
- `calphad_results.md` was missing the Scheil row for alloy #5.
- Wrong statement that the solidus calibration factor is not used by the optimizer, API and
  dashboard; optimizer limit labelled 500 °C instead of 550 °C; Q = 17·R·Tm credited to the wrong
  paper in three places; shear modulus called "Hill" in the creep docs.
- `benchmark_search.py`: median runs now counts failed searches (table unchanged).

### Added
- Second SQS seed of γ_usf for 10 alloys; GP noise now set from the pooled single-cell
  scatter (0.104 J/m²); out-of-sample γ_usf check on the 8 MOBO proposals (#22).
- `pipeline/mlip_vacancy.py`: MACE vacancy-energy check with a pass criterion fixed in
  advance. Result: FAIL (V +0.68 eV vs PBE), so no alloy vacancy runs (#22).
- Dashboard v2: ductility, creep, γ_usf, MOBO front and side-by-side comparison (#23).
- `pipeline/validation.py`, `pipeline/uncertainty.py`: strength vs temperature against all
  measured W-Mo-Ta-Nb-V data, finalist Monte Carlo, GP coverage, optional conformal
  intervals (#25).
- Research run 2026-12-19 with independent fact-check and audit (#26).
- `hea validation` and `hea mlip-vacancy` subcommands; both are in `hea reports`.

### Changed
- Creep: activation-energy formula credited to Cahoon & Sherby (1992); n = 1 added to the
  sensitivity check (finalist order unchanged) (#27).
- README updated for everything merged through #27.

### Fixed
- Lint errors and a stale `site/data.json` introduced when #22–#27 were merged together.

## [0.1.0] - 2026-12-19
First packaged release. No scientific result or reported number changed.

### Added
- `pyproject.toml` packaging as `hea-design` with extras `mp`, `mlip`, `dev`.
- `hea` command line: one subcommand per pipeline script (`hea list`), `hea predict`,
  `hea reports`.
- `pipeline.api.predict(composition)`: every modelled property for one composition, with
  input validation (mole %, W/Mo/Ta/Nb/V, sums to 100), plus tests that it reproduces the
  committed report tables.
- Documentation site (`mkdocs.yml`, `docs/`): quickstart, API, reproducibility, one model
  card per model.
- `Makefile` (`make reports`, `make check-reports`, `make test`, ...) and a `Dockerfile`.
- CI: ruff lint job, coverage report, CLI smoke test.

### Fixed
- `python -m pipeline.active_learning` and `python -m pipeline.study_design` crashed with
  `UnboundLocalError`: a local variable `P` (the candidate pool) shadowed the
  `pipeline.paths` module. Renamed; regression tests added.

### Changed
- Lint fixes (unused imports, import order, unused variables); no behaviour change.

## Before 0.1.0
Research history (Thermo-Calc rounds, strength, ductility, MACE, MOBO and creep work) is in
the git log, `docs/STATUS.md` and `reports/`.
