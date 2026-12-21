# Changelog

All notable changes to this project. Dates are when the change was made; versions follow
[Semantic Versioning](https://semver.org/) from 0.1.0.

## [Unreleased]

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
