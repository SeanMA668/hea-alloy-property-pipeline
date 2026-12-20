# Reproducibility

## Environment
- `requirements.txt` pins the exact versions the published reports were produced with
  (Python 3.13). It is the lock file: CI and the Dockerfile install from it.
- `pyproject.toml` declares lower bounds only, so the package can be installed into other
  environments; results there may differ in the last digits.
- `Dockerfile` builds a pinned image without the heavy MACE stack:
  `docker build -t hea-design .`, then `docker run --rm hea-design hea reports`.

## Rebuilding every report

```bash
make reports          # = hea reports
make check-reports    # rebuild, then fail if any reports/*.md changed
```

`hea reports` runs, in order: study-results, figures, finalists, sensitivity, cost, ashby,
strength, ductility, creep, mlip-strength, mlip-planar, mlip-alloy-d, mobo, benchmark,
dashboard. Everything they need is committed (`data/calphad/` for Thermo-Calc results,
`data/mlip/` for MACE results), so neither Thermo-Calc, MACE nor a Materials Project key
is needed.

Not included, by design:
- `active-learning`, `study-design`: each run proposes a new Thermo-Calc batch and writes a
  new round file.
- `screen`, `properties`, `calphad-summary`, `calphad-vs-ml`: the upstream ML screen and
  Thermo-Calc import steps. `calphad-vs-ml` rewrites `data/calphad/calphad_vs_ml.csv`, the
  surrogates' training table.
- `--compute` modes of the MACE scripts and `mlip-volumes` (need the `mlip` extra and hours
  of CPU).

## What "reproducible" means here
Checked on 2026-12-19 for the 13 fast steps (all except mobo and benchmark): every
Markdown report and figure came back byte-identical. Four CSVs in `data/calphad/` changed
only in the last digits (largest relative difference 4×10⁻⁷, from GP optimizer round-off),
which is why `check-reports` compares the Markdown reports rather than the CSVs.
`mobo` and `benchmark` were not rerun in that check (several CPU-minutes each).
