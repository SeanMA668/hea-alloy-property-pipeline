import pandas as pd
import pytest

from pipeline import mlip_planar as M


def test_committed_results_cover_all_elements_and_dft_d():
    d = pd.read_csv(M.OUT).set_index("element")
    assert set(d.index) == set(M.ELEMENTS)
    for el in M.ELEMENTS:
        assert d.loc[el, "D_dft"] == pytest.approx(M.DFT_SURF110[el] / M.DFT_USF[el])
        assert d.loc[el, "usf_shift"] == pytest.approx(0.5)


def test_group6_below_group5_in_both():
    d = pd.read_csv(M.OUT).set_index("element")
    for col in ("D_mace", "D_dft"):
        assert d.loc[["W", "Mo"], col].max() < d.loc[["Ta", "Nb", "V"], col].min()


def test_alloy_d_table_consistent():
    from pipeline import mlip_alloy_d as A
    d = pd.read_csv(A.OUT)
    assert not d.duplicated(["alloy", "seed"]).any()
    assert (d["D"] - d["surf110"] / d["usf110"]).abs().max() < 1e-9
    assert (d.groupby("alloy")["seed"].nunique() >= 1).all()
