import numpy as np
import pandas as pd
import pytest

from pipeline import mlip_vacancy as V


def test_criterion_passes_uniform_offset_and_fails_element_dependent_error():
    ref = V.PBE_EV
    assert V.passes({e: v - 0.2 for e, v in ref.items()})[0]
    bad = dict(ref, W=ref["W"] - 0.25, V=ref["V"] + 0.25)     # each within 0.3, spread 0.5
    ok, mx, spread = V.passes(bad)
    assert not ok and mx == pytest.approx(0.25) and spread == pytest.approx(0.5)
    assert not V.passes(dict(ref, Nb=ref["Nb"] - 0.4))[0]


def test_vacancy_energy_pure_metal_convention():
    # perfect cell of 128 atoms at -10 eV each; defect cell 127 atoms at -10 eV plus 3 eV
    assert V.vacancy_energy(-1280.0, -1270.0 + 3.0, 128) == pytest.approx(3.0)


def test_weighted_mean_independent_of_mu_split():
    df = pd.DataFrame({"removed": ["W", "W", "V", "V"], "n_species": [96, 96, 32, 32],
                       "Ev_eV": [3.0, 3.2, 2.0, 2.2]})
    base = V.weighted_mean(df)
    # shift mu so that sum c_X mu_X is unchanged: +0.1 on W (c=0.75), -0.3 on V (c=0.25)
    shifted = df.assign(Ev_eV=df["Ev_eV"] + np.where(df["removed"] == "W", 0.1, -0.3))
    assert V.weighted_mean(shifted) == pytest.approx(base)


def test_pick_sites_covers_every_species():
    sym = ["W"] * 100 + ["V"] * 5 + ["Ta"] * 23
    idx = V.pick_sites(sym, 16, seed=3)
    got = {sym[i] for i in idx}
    assert got == {"W", "V", "Ta"} and len(set(idx)) == len(idx)


def test_committed_pure_results_if_present():
    if not V.PURE_OUT.exists():
        pytest.skip("not computed")
    d = pd.read_csv(V.PURE_OUT)
    assert set(d["element"]) == set(V.ELEMENTS)
    assert (d["Ev_eV"] > 0.5).all() and (d["Ev_eV"] < 6).all()
