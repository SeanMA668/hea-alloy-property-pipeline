"""The strength model on nine unseen alloys: data handling and the recorded verdict."""
import pandas as pd
import pytest

from pipeline import ductility as D
from pipeline import strength_model as S
from pipeline import strength_new_data as N


@pytest.fixture(scope="module")
def data():
    return N.load()


def test_each_paper_counted_once_and_microstructures_averaged(data):
    assert not data.duplicated(["alloy", "doi", "T_C"]).any()
    raw = pd.read_csv(N.DATA)
    raw = raw[(raw["quantity"] == "yield") & raw["formula"].str.startswith("V5 Nb17") & (raw["T_C"] == 1000)]
    row = data[(data["alloy"] == "W25Mo19Ta34Nb17V5") & (data["T_C"] == 1000)].iloc[0]
    assert len(raw) == 2 and row["measured"] == pytest.approx(raw["value"].mean())


def test_unseen_alloys_are_unseen(data):
    seen = [tuple(c[e] for e in N.ELS) for _, c, *_ in S.MEASURED]
    new = data[data["new"]].drop_duplicates("alloy")
    assert len(new) == 9
    assert not any(tuple(round(r[e]) for e in N.ELS) in seen for _, r in new.iterrows())


def test_compositions_add_up():
    d = pd.read_csv(N.DATA)
    assert (d[N.ELS].sum(axis=1) - 100).abs().max() < 0.05
    r = d[d["formula"] == "Nb0.4 (MoTaW)0.2"].iloc[0]
    assert [r[e] for e in N.ELS] == [20, 20, 20, 40, 0]


def test_recorded_verdict():
    r = N.score()
    assert not any(r["pass"].values())
    assert r["mae"] == pytest.approx(346, abs=2) and r["rho"] == pytest.approx(0.28, abs=0.01)
    assert r["guess"] == pytest.approx(319, abs=2)


def test_forest_verdict(data):
    f = N.score_forest(data)
    assert f["pass"] == {"a": False, "b": True, "c": False, "d": True}
    assert f["hot"] == pytest.approx(108, abs=6)


def test_ge_ductility_verdict():
    r = D.ge_test()
    assert (r["n"], r["n_sub"]) == (82, 15)
    assert r["pass"] == {"a": False, "b": False, "c": True}
