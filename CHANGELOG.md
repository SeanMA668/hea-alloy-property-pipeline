# Changelog

All notable changes to this project. Dates are when the change was made; versions follow
[Semantic Versioning](https://semver.org/) from 0.1.0.

## [Unreleased]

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
