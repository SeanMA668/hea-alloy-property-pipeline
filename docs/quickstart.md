# Quickstart

## Install

**Only predictions?** No clone needed (Python 3.11+):

```bash
pip install git+https://github.com/SeanMA668/hea-alloy-property-pipeline
hea predict W=35 Mo=21.4 Ta=28.8 Nb=8.4 V=6.4
```

This installs current versions of the dependencies, so the last digits can differ from the reports.

**Reports, the optimizer or new Thermo-Calc data** need a clone, because those commands read
and write files in the repository:

```bash
git clone https://github.com/SeanMA668/hea-alloy-property-pipeline
cd hea-alloy-property-pipeline
python -m venv .venv && source .venv/bin/activate      # Python 3.11+; results made with 3.13
pip install -r requirements.txt                         # exact versions used for the reports
pip install --no-deps -e .                              # installs the `hea` command
```

Optional extras (`pip install -e ".[name]"`):

| Extra | Adds | Needed for |
|---|---|---|
| `mp` | `mp-api` | Materials Project lookups in the ML screen (falls back to pymatgen data; set `MP_API_KEY`) |
| `mlip` | `mace-torch`, `atomman`, `icet`, `ase` | Recomputing the MACE results (`--compute` flags). Heavy; the results are committed, so reports rebuild without it |
| `dev` | `pytest`, `pytest-cov`, `ruff`, `mkdocs-material` | Tests, lint, these docs |

Thermo-Calc is **not** needed: its results are committed in `data/calphad/`.

## Predict one composition

```bash
hea predict W=35 Mo=21.4 Ta=28.8 Nb=8.4 V=6.4
```

prints JSON with solidus and split temperature (with uncertainty), density, yield strength
at 25/1000/1300 °C, ductility indicators, γ_usf, creep strength relative to R5-1 and
raw-material cost. Values are **mole percent** and must sum to 100; omitted elements are 0.
The first call takes about 15 s to fit the surrogates; `--no-gp` skips them.

From Python, see [the API page](api.md).

## Run the pipeline scripts

`hea list` shows every command. Each one runs an existing `python -m pipeline.<module>`
script with the same arguments and outputs, for example:

```bash
hea creep            # = python -m pipeline.creep      -> reports/creep.md
hea mobo --batch 8   # = python -m pipeline.mobo --batch 8
hea reports          # rebuild every report that needs only committed data
```

`hea active-learning` and `hea study-design` propose the next Thermo-Calc batch and write a
new `data/rounds/calphad_round<N>_points.csv`, so they are not part of `hea reports`.

## Tests and lint

```bash
pip install -e ".[dev]" --no-deps && pip install pytest-cov ruff
pytest -q --cov
ruff check pipeline tests
```
