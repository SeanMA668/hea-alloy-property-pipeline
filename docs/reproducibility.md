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

`hea reports` runs, in order: calphad-summary, calphad-vs-ml, properties, study-results,
figures, finalists, sensitivity, cost, ashby, strength, ductility, creep, mlip-strength,
mlip-planar, mlip-alloy-d, mlip-vacancy, mobo, validation, benchmark, dashboard. Everything they need is committed (`data/calphad/` for Thermo-Calc results,
`data/mlip/` for MACE results), so neither Thermo-Calc, MACE nor a Materials Project key
is needed.

Not included, by design:
- `active-learning`, `study-design`: each run proposes a new Thermo-Calc batch and writes a
  new round file. Their reports are records of the round they proposed, not current results.
- `screen`: `reports/results.md` lists Materials Project entries, so it needs `MP_API_KEY`.
  Without a key everything else in it comes back identical (checked 2026-12-22).
- `--compute` modes of the MACE scripts and `mlip-volumes` (need the `mlip` extra and hours
  of CPU).

## What "reproducible" means here
Checked on 2026-12-22 from a fresh clone, all steps: every Markdown report came back
byte-identical. CSVs can differ in the last digits (GP optimizer round-off) and PNG figures in
rendering, which is why `check-reports` compares only the Markdown reports.
