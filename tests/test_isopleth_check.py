"""Surrogates against the digitised R5-1 isopleth."""
import numpy as np
import pytest

from pipeline import isopleth_check as I


@pytest.fixture(scope="module")
def scored():
    return I.score()


def test_digitised_curves_are_smooth_and_hit_r5_1(scored):
    d, _, v = scored
    assert abs(v["read_error"]) < 5
    s = d["solidus_C"].dropna().to_numpy()
    assert (np.diff(s) < 0).all()
    assert (np.diff(d["split_C"]) >= 0).all() and d["split_C"].max() < 820


def test_pre_registered_checks_pass(scored):
    assert all(scored[2]["pass"].values())


def test_headline_errors(scored):
    d, s, _ = scored
    assert s.iloc[0]["solidus_mae"] == pytest.approx(0.9, abs=0.2)
    assert s.iloc[0]["split_mae"] == pytest.approx(21.7, abs=1.0)
    assert I.linear_baseline(d)["split_mae"] == pytest.approx(18.9, abs=0.3)


def test_crossing():
    assert I.crossing([0, 1, 2], [500, 540, 560]) == pytest.approx(1.5)
    assert np.isnan(I.crossing([0, 1], [500, 510]))
