"""Film hardness: the recorded verdict and the partial correlation."""
import numpy as np
import pytest

from pipeline import film_hardness as F


def test_recorded_verdict():
    r = F.score()
    assert (r["A"]["n"], r["B"]["n"]) == (311, 28)
    assert r["pass"] == {"a": True, "b": False, "c": True}
    assert r["A"]["mc"] == pytest.approx(0.83, abs=0.01) and r["B"]["mc"] == pytest.approx(0.37, abs=0.01)


def test_partial_rank_removes_a_shared_cause():
    rng = np.random.default_rng(0)
    z = rng.normal(size=3000)
    x, y = z + 0.3 * rng.normal(size=3000), z + 0.3 * rng.normal(size=3000)
    assert np.corrcoef(x, y)[0, 1] > 0.8
    assert abs(F.partial_rank(x, y, z)) < 0.1


def test_reduced_modulus_of_tungsten():
    assert F.reduced_modulus({"W": 100}) == pytest.approx(322, abs=8)      # E 410 GPa, nu 0.28
