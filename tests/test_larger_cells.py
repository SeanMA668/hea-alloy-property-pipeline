"""Scoring of the pre-registered 216-atom ductility test, on made-up numbers."""
import pandas as pd
import pytest

from pipeline import mlip_alloy_d as A


def write(path, r54, r51):
    rows = [{"alloy": a, "seed": i + 1, "surf110": 2.5, "usf110": 1.0, "D": v}
            for a, x in (("R5-4", r54), ("R5-1", r51)) for i, v in enumerate(x)]
    pd.DataFrame(rows).to_csv(path, index=False)
    return path


def test_scores_each_criterion(tmp_path):
    small = write(tmp_path / "s.csv", [2.0, 2.3, 2.6], [1.5, 1.8, 2.1])
    good = A.large_cells(write(tmp_path / "a.csv", [2.2, 2.3, 2.4], [1.7, 1.8, 1.9]), small)
    assert good["pass"] == {"a": True, "b": True, "c": True}
    assert good["sd"] == pytest.approx(0.1) and good["sd_small"] == pytest.approx(0.3)
    bad = A.large_cells(write(tmp_path / "b.csv", [1.6, 1.9, 2.2], [1.5, 1.8, 2.1]), small)
    assert bad["pass"] == {"a": False, "b": False, "c": False}


def test_incomplete_set_is_not_scored(tmp_path):
    small = write(tmp_path / "s.csv", [2.0, 2.3, 2.6], [1.5, 1.8, 2.1])
    part = write(tmp_path / "p.csv", [2.2, 2.3], [1.7])
    assert not A.large_cells(part, small)["complete"]
    assert "3 of 6 planned runs" in "\n".join(A.large_section(part, small))
    assert A.large_section(tmp_path / "missing.csv") == []


def test_recorded_verdict():
    r = A.large_cells()
    assert r["complete"] and r["pass"] == {"a": True, "b": True, "c": True}
    assert r["gap"] == pytest.approx(0.28, abs=0.01)
