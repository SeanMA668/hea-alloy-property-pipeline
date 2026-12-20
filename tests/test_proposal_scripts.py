"""Smoke tests for the Thermo-Calc batch-proposal scripts.

Both scripts used to crash with UnboundLocalError: a local variable named ``P`` (the
candidate pool) shadowed the ``pipeline.paths`` module inside ``main``. Outputs are
redirected to a temporary directory so the repository is not touched.
"""

import pandas as pd
import pytest

from pipeline import active_learning, study_design
from pipeline import paths as P


@pytest.fixture
def tmp_outputs(tmp_path, monkeypatch):
    monkeypatch.setattr(P, "ROUNDS", tmp_path)
    monkeypatch.setattr(P, "REPORTS", tmp_path)
    return tmp_path


def test_active_learning_main_runs(tmp_outputs, capsys):
    active_learning.main(["--batch", "2"])
    batch = pd.read_csv(tmp_outputs / "calphad_round2_points.csv")
    assert len(batch) == 2
    assert (batch[active_learning.ELS].sum(axis=1).round(1) == 100.0).all()
    assert (tmp_outputs / "active_learning.md").exists()


def test_study_design_main_runs(tmp_outputs, capsys):
    study_design.main(["--batch", "3", "--explore", "1"])
    assert list(tmp_outputs.glob("calphad_round*_points.csv"))
    assert (tmp_outputs / "study_design.md").exists()
