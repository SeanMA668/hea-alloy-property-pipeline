"""Rule-of-mixtures moduli against DFT: the recorded verdict."""
import pytest

from pipeline import moduli_check as M


def test_recorded_verdict():
    r = M.score()
    assert r["n"] == 160
    assert r["pass"] == {"a": True, "b": False, "c": False}
    assert r["rho"] == pytest.approx(0.99, abs=0.01) and r["g"] == pytest.approx(0.115, abs=0.002)
    assert r["g_max"] < 0
