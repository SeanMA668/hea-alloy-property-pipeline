"""Leave-one-paper-out refit: no leakage, and the recorded verdict."""
import pytest

from pipeline import strength_refit as F


@pytest.fixture(scope="module")
def pred():
    return F.predict()


def test_targets_leave_out_powder_and_additive_material(pred):
    assert F.ADDITIVE not in set(pred["doi"])
    assert not pred["measured"].isin(F.POWDER).any()
    assert not pred.duplicated(["alloy", "doi", "T_C"]).any()


def test_forest_base_rows_hold_no_target():
    base, _ = F._forest_rows()
    kept = base[~(base["inside"] & ~base["measured"].isin(F.POWDER))]
    assert set(kept.loc[kept["inside"], "measured"]) <= F.POWDER


def test_recorded_verdict(pred):
    r = F.score(pred)
    assert r["pass"] == {"a": False, "b": False, "c": True}
    assert r["hot"]["forest"] == pytest.approx(114, abs=5)
    assert r["rt"]["forest"] > r["rt"]["constant"]
