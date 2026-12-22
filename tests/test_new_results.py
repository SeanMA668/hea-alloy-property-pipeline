"""Reading the next Thermo-Calc results: IDs, rounds, entry-error check, relabelling a rerun."""
import numpy as np
import pandas as pd
import pytest

from pipeline import active_learning as al
from pipeline import calphad_vs_ml as CV
from pipeline import check_run as CR
from pipeline import mobo as M
from pipeline import paths as P

T = "Temperature [°C]"


def export(path, solidus, split=None):
    """A minimal Thermo-Calc sweep table."""
    A, B, L = (f"Amount of {p} [mol]" for p in ("BCC_B2", "BCC_B2#2", "LIQUID"))
    rows = [{T: float(t), A: 0.8 if split and t < split else 1.0, B: 0.2 if split and t < split else np.nan}
            for t in range(500, int(solidus), 50)]
    if split:
        rows.append({T: split, A: 1.0, B: 0.0})
    rows += [{T: solidus, A: 1.0, L: 0.0}, {T: solidus + 100, A: 0.0, L: 1.0}, {T: 3000.0, L: 1.0}]
    pd.DataFrame(rows, columns=[T, A, B, L]).sort_values(T).to_csv(path, sep="\t", index=False)


@pytest.fixture
def scratch(tmp_path, monkeypatch):
    """Private copies of the folders that --accept writes to."""
    cal, rnd = tmp_path / "calphad", tmp_path / "rounds"
    cal.mkdir()
    rnd.mkdir()
    for f in P.ROUNDS.glob("*.csv"):
        (rnd / f.name).write_bytes(f.read_bytes())
    for n in ("hea_T3.csv", "hea_T3.png"):
        (cal / n).write_bytes((P.CALPHAD / n).read_bytes())
    monkeypatch.setattr(P, "CALPHAD", cal)
    monkeypatch.setattr(P, "ROUNDS", rnd)
    return tmp_path


def test_optimizer_picks_are_read_as_planned_compositions():
    c = CV.compositions()
    prop = pd.read_csv(P.ROUNDS / "mobo_batch1_points.csv").set_index("id")
    for i in prop.index:
        assert [100 * c[i][e] for e in al.ELS] == pytest.approx(prop.loc[i, al.ELS].tolist())


def test_round_numbers():
    assert [al.round_of(a) for a in ("#1", "T3", "T3m", "R2-1m", "R5-13", "R12-1", "BO-1")] == [1, 1, 1, 2, 5, 12, 6]
    with pytest.raises(KeyError):
        al.round_of("BO-999")


def test_bo_number_never_changes_meaning():
    b = pd.read_csv(P.ROUNDS / "mobo_batch1_points.csv")
    same = b[al.ELS].to_dict(orient="records")
    assert M.batch_ids(same) == b["id"].tolist()
    other = [{**same[0], "W": same[0]["W"] + 1, "V": same[0]["V"] - 1}]
    assert M.batch_ids(other) == ["BO-19"]            # 1-8 first batch, 9-10 its alternates, 11-18 second batch


def test_shift_variant_matches_what_happened_in_round_3():
    c = CV.compositions()
    r4, r3 = (np.array([c[i][e] for e in al.ELS]) for i in ("R4-1", "R3-1"))
    assert CR.variants(r4)["shifted 1 element(s)"] == pytest.approx(r3)


def test_check_run_verdicts(tmp_path):
    f = tmp_path / "x.csv"
    export(f, 2508.0)
    assert CR.check("BO-8", f)[0] == "ok"
    export(f, 1900.0)
    assert CR.check("BO-8", f)[0] == "unexplained"
    assert CR.check("T3")[0] == "typed as mass %"


def test_accept_rerun_keeps_both_runs(scratch):
    new = scratch / "new_T3.csv"
    export(new, 2600.0)
    old = (P.CALPHAD / "hea_T3.csv").read_bytes()
    CR.accept_rerun("T3", new)
    assert (P.CALPHAD / "hea_T3m.csv").read_bytes() == old and (P.CALPHAD / "hea_T3m.png").exists()
    assert (P.CALPHAD / "hea_T3.csv").read_bytes() == new.read_bytes()
    x = pd.read_csv(P.ROUNDS / "calphad_extra_points.csv").set_index("id")
    assert x.loc["T3m", al.ELS].tolist() == pytest.approx([3.0, 35.7, 16.6, 33.8, 10.9], abs=0.1)
    assert len(x) == 6 and CV.compositions()["T3m"]["V"] == pytest.approx(0.109, abs=0.001)


@pytest.mark.parametrize("solidus, split", [(2460.0, 668.0), (2200.0, None)])
def test_accept_rerun_refuses_without_evidence(scratch, solidus, split):
    new = scratch / "new_T3.csv"
    export(new, solidus, split)
    with pytest.raises(SystemExit, match="nothing changed"):
        CR.accept_rerun("T3", new)
    assert not (P.CALPHAD / "hea_T3m.csv").exists()
