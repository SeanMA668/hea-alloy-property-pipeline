import json
import shutil
import subprocess

import numpy as np
import pandas as pd
import pytest

from pipeline import creep as CR
from pipeline import ductility as DU
from pipeline import mobo as MB
from pipeline import paths as P
from tests.study_size import N_ALLOYS, N_SINGLE

SITE = P.ROOT / "site"
ELS = ["W", "Mo", "Ta", "Nb", "V"]
needs_node = pytest.mark.skipif(shutil.which("node") is None, reason="node not installed")


def run_js(body: str):
    js = f"""
    const m = require({json.dumps(str(SITE / 'model.js'))});
    const d = require({json.dumps(str(SITE / 'data.json'))});
    m.setData(d);
    {body}
    """
    return json.loads(subprocess.check_output(["node", "-e", js], text=True))


@pytest.fixture(scope="module")
def data():
    return json.loads((SITE / "data.json").read_text())


@needs_node
def test_browser_models_match_python(data):
    """The dashboard's JavaScript must reproduce the Python surrogate, strength and density."""
    out = run_js("""console.log(JSON.stringify(d.check.map(f => { const r = m.predict(f);
      return [r.sol.mu - f.solidus, r.ys25 - f.ys25, r.ys1300 - f.ys1300, r.rho - f.density]; })));""")
    assert len(out) == len(data["check"]) >= 20
    for d_sol, d_ys, d_ys13, d_rho in out:
        assert abs(d_sol) < 0.5 and abs(d_ys) < 0.5 and abs(d_ys13) < 0.5 and abs(d_rho) < 1e-3


@needs_node
def test_browser_ductility_usf_creep_match_python(data):
    """VEC, Pugh, Cauchy, gamma_usf (mean, sd, rule of mixtures) and creep vs R5-1."""
    out = run_js("""console.log(JSON.stringify(d.check.map(f => { const r = m.predict(f);
      return {VEC: r.duct.VEC, BG: r.duct.BG, cauchy: r.duct.cauchy, usf: r.usf.mu, usf_sd: r.usf.sd,
              usf_rom: r.usf.rom, c1100: r.creep[1100].mid, c1300: r.creep[1300].mid, c1500: r.creep[1500].mid}; })));""")
    for js, py in zip(out, data["check"]):
        assert js["VEC"] == pytest.approx(py["VEC"], abs=1e-9)
        assert js["BG"] == pytest.approx(py["BG"], rel=1e-9)
        assert js["cauchy"] == pytest.approx(py["cauchy"], abs=1e-9)
        assert js["usf"] == pytest.approx(py["usf"], abs=1e-6)
        assert js["usf_sd"] == pytest.approx(py["usf_sd"], abs=1e-5)
        assert js["usf_rom"] == pytest.approx(py["usf_rom"], abs=1e-9)
        for T in (1100, 1300, 1500):
            assert js[f"c{T}"] == pytest.approx(py[f"creep{T}"], rel=1e-6)


@needs_node
def test_browser_ductility_matches_ductility_module():
    """Independent of data.json: JS indicators equal pipeline/ductility.py on the 50 alloys."""
    study = DU.study_table()
    comps = [{e: float(r[e]) for e in ELS} for _, r in study.iterrows()]
    out = run_js(f"console.log(JSON.stringify({json.dumps(comps)}.map(c => m.ductility(c))));")
    for js, (_, py) in zip(out, study.iterrows()):
        assert js["VEC"] == pytest.approx(py["VEC"], abs=1e-9)
        assert js["BG"] == pytest.approx(py["pugh_BG"], rel=1e-9)
        assert js["cauchy"] == pytest.approx(py["cauchy_GPa"], abs=1e-9)


@needs_node
def test_browser_creep_matches_creep_table():
    """With the Thermo-Calc solidus as Tm, JS reproduces creep.table() for all 28 alloys."""
    t = CR.table()
    rows = [{"c": {e: float(r[e]) for e in ELS}, "s": float(r["solidus_C"])} for _, r in t.iterrows()]
    out = run_js(f"console.log(JSON.stringify({json.dumps(rows)}.map(r => "
                 "[1100, 1300, 1500].map(T => m.creepRel(r.c, r.s, T)))));")
    for js, (_, py) in zip(out, t.iterrows()):
        for v, T in zip(js, (1100, 1300, 1500)):
            assert v == pytest.approx(py[f"strength_rel_{T}C"], rel=1e-6)


@needs_node
def test_browser_reproduces_mobo_proposal():
    """The proposed batch's predicted solidus, strength, density and gamma_usf (as written to
    data/rounds/mobo_proposal.csv, rounded) are recovered by the browser models."""
    prop = pd.read_csv(P.ROUNDS / "mobo_proposal.csv")
    comps = [{e: float(r[e]) for e in ELS} for _, r in prop.iterrows()]
    out = run_js(f"console.log(JSON.stringify({json.dumps(comps)}.map(c => {{ const r = m.predict(c);"
                 " return [r.sol.mu, r.sol.sd, r.ys1300, r.rho, r.usf.mu, r.usf.sd, r.p]; })));")
    for (sol, sol_sd, ys, rho, u, u_sd, p), (_, r) in zip(out, prop.iterrows()):
        # compositions in the CSV are rounded to 0.1 at.%, so allow a little more than rounding
        assert abs(sol - r["pred_solidus_C"]) <= 3
        assert abs(sol_sd - r["solidus_sd_C"]) <= 2
        assert abs(ys - r["YS_1300C_MPa"]) <= 3
        assert abs(rho - r["density_gcc"]) <= 0.011
        assert abs(u - r["pred_usf_Jm2"]) <= 0.011
        assert abs(u_sd - r["usf_sd_Jm2"]) <= 0.011
        assert abs(p - r["p_single_phase"]) <= 0.03


@needs_node
def test_browser_pareto_matches_python(data):
    """Every exported front alloy is undominated in JS, every other observed alloy dominated."""
    out = run_js("console.log(JSON.stringify(d.mobo.observed.map(o => "
                 "m.dominators([o.solidus, o.ys1300, o.density, o.usf]).length)));")
    obs = data["mobo"]["observed"]
    Y = np.array([[o["solidus"], o["ys1300"], o["density"], o["usf"]] for o in obs])
    mask = MB.pareto_mask(Y * MB.SENSE)
    assert [n == 0 for n in out] == mask.tolist() == [o["on_front"] for o in obs]


def test_data_file_is_current(data):
    assert len(data["alloys"]) == len(data["X"]) == N_ALLOYS
    prop = pd.read_csv(P.ROUNDS / "mobo_proposal.csv")
    assert [p["id"] for p in data["mobo"]["proposal"]] == prop["id"].tolist()
    assert len(data["mobo"]["observed"]) == N_SINGLE
    u = MB.UsfModel(0)
    assert data["usf"]["alloys"] == u.table["alloy"].tolist()
    assert np.allclose(data["usf"]["y"], u.y)
    assert data["creep"]["ref"] == CR.REF and data["creep"]["n"] == CR.N_DEFAULT
    assert data["ductility"]["vec_ductile"] == DU.VEC_DUCTILE
