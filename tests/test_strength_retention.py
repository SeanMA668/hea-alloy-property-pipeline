"""The pre-registered high-temperature strength test (failed; kept as a record)."""
import numpy as np
import pandas as pd
import pytest

from pipeline import strength_model as S
from pipeline import strength_retention as R
from pipeline import validation as V


@pytest.fixture(scope="module")
def train():
    return R.training_data()


def test_training_never_contains_an_in_system_alloy(train):
    assert len(train) > 40
    for f in train["alloy"].unique():
        assert not set(V.parse_formula(f)) <= V.SYSTEM


def test_fit_recovers_known_parameters():
    d = pd.DataFrame({"T_C": np.linspace(600, 1500, 12), "Tm_K": 2700.0})
    d["R"] = R.retention(R.theta(d["T_C"], d["Tm_K"]), (0.45, 1.8))
    assert R.fit(d) == pytest.approx((0.45, 1.8), rel=1e-4)


def test_room_temperature_value_is_maresca_curtin():
    c = {"W": 25, "Mo": 25, "Ta": 25, "Nb": 25, "V": 0}
    assert R.yield_strength(c, 25.0) == pytest.approx(S.yield_strength(c, 298.15))
    assert R.yield_strength(c, 1300) < R.yield_strength(c, 800)


def test_recorded_verdict():
    v = R.verdicts()
    assert v["pass"] == {"a": False, "b": False, "c": True, "d": False, "e": True}
    assert v["a"] == pytest.approx(288, abs=3)
    assert v["b"] == pytest.approx(124, abs=3)
    assert v["d"] == pytest.approx(0.52, abs=0.01)
