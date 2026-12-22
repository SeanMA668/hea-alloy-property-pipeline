import numpy as np
import pytest

from pipeline import active_learning as al
from pipeline import tolerance as T


@pytest.fixture(scope="module")
def cases():
    return T.cases()


def test_more_scatter_never_helps(cases):
    for t in cases.values():
        assert (t["p_nominal"] >= t["p_sd1"] - 0.005).all() and (t["p_sd1"] >= t["p_sd2"] - 0.005).all()


def test_report_uses_the_less_favourable_case(cases):
    a, b = (x.set_index("alloy") for x in cases.values())
    low = T.lower(cases).set_index("alloy")
    assert (low <= a + 1e-12).all().all() and (low <= b + 1e-12).all().all()


def test_room_is_where_the_prediction_crosses():
    model, _ = T.split_model()
    c = np.array([35.0, 21.4, 28.8, 8.4, 6.4])           # R5-1
    r = T.room(model, c, al.ELS.index("V"))
    at = lambda s: model.predict(T.perturb(c[None] / 100, al.ELS.index("V"), s / 100))[0]
    assert at(r) > al.SPLIT_GOAL >= at(r - 0.25)
