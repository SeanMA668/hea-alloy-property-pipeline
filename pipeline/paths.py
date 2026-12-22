"""Locations used by every pipeline script.

In a clone (or an editable install) everything is read from and written to the repository. In a
plain install there is no repository, so the results the models are fitted on come from the copy
packaged in pipeline/_data. That is enough for `hea predict` and pipeline.api, not for reports."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
IN_REPO = (ROOT / "data" / "calphad").is_dir() and (ROOT / "reports").is_dir()
DATA = ROOT / "data" if IN_REPO else Path(__file__).resolve().parent / "_data"
MPEA = DATA / "MPEA_dataset.csv"        # Borg et al., Sci. Data 7, 430 (2020)
CALPHAD = DATA / "calphad"              # Thermo-Calc exports: hea_<ID>.csv / .png
ROUNDS = DATA / "rounds"                # compositions sent to Thermo-Calc, one file per round
COMPARISON = CALPHAD / "calphad_vs_ml.csv"
REPORTS = ROOT / "reports"
FIGURES = REPORTS / "figures"
