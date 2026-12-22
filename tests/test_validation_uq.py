import numpy as np
import pytest

from pipeline import creep
from pipeline import strength_model as sm
from pipeline import uncertainty as U
from pipeline import validation as V
from pipeline.hea_properties import density


def test_parse_formula_and_names():
    assert V.parse_formula("Mo1 Nb1 Ta0.5 W") == {"Mo": 1.0, "Nb": 1.0, "Ta": 0.5, "W": 1.0}
    assert V.alloy_name({"W": 1, "Mo": 1, "Ta": 1, "Nb": 1}) == "MoNbTaW"


def test_measured_strengths_are_deduplicated_and_in_system():
    d = V.measured_strengths()
    key = d.assign(Tk=np.where(d["T_C"] <= 30, 25, d["T_C"]))[["alloy", "Tk", "measured"]]
    assert not key.duplicated().any()
    assert all(set(c) <= V.SYSTEM for c in d["comp"])
    # Senkov et al. 2011: two alloys, 600-1600 C
    hot = d[d["T_C"] > 30]
    assert set(hot["alloy"]) == {"WMoTaNbV", "MoNbTaW"} and len(hot) == 12


def test_comparison_uses_default_physics():
    d = V.strength_comparison()
    r = d[(d["alloy"] == "MoNbTaW") & (d["T_C"] == 1000)].iloc[0]
    assert r["mc"] == pytest.approx(sm.yield_strength(r["comp"], 1273.15, 1e-3))


def test_correction_is_identity_at_room_temperature_and_recovers_beta():
    assert V.corrected([1000.0], [25.0], 0.7)[0] == pytest.approx(1000.0)
    T = np.array([25, 600, 1000, 1400.0])
    ratio = np.exp(0.3 * V._x(T))
    assert V.fit_correction(T, ratio) == pytest.approx(0.3)


def test_loao_holds_out_the_scored_alloy():
    d, info = V.loao_correction(V.strength_comparison())
    hot = d[d["T_C"] > 30]
    b_w = V.fit_correction(hot[hot["alloy"] == "MoNbTaW"]["T_C"], hot[hot["alloy"] == "MoNbTaW"]["ratio"])
    assert info["betas"]["WMoTaNbV"] == pytest.approx(b_w)
    assert d["mc_corr_loao"].notna().all()


def test_coverage_gaussian_and_censoring():
    rng = np.random.default_rng(0)
    y = rng.standard_normal(20000)
    c = V.coverage(y, np.zeros_like(y), np.ones_like(y))
    assert c["cov68"] == pytest.approx(0.68, abs=0.01) and c["cov95"] == pytest.approx(0.95, abs=0.01)
    # censored at 500: true value <= 500, covered if interval reaches 500
    c = V.coverage([500.0, 500.0, 600.0], [505.0, 700.0, 600.0], [10.0, 10.0, 10.0], censor_at=500.0)
    assert c["cov68"] == pytest.approx(2 / 3) and c["n_censored"] == 2


def test_density_validation_in_system_is_accurate():
    d = V.density_validation()
    assert d["in_system"].sum() == 2
    assert d[d["in_system"]]["err_pct"].abs().max() < 1.0


def test_vectorised_strength_matches_strength_model():
    f = U.finalists()
    comp = f[U.E].to_numpy(float)
    frac = comp / comp.sum(1, keepdims=True)
    a0, C0 = U.nominal_inputs()
    for li, law in enumerate(U.LAWS):
        for T in (298.15, 1273.15, 1573.15):
            v = U.yield_strength_vec(frac, a0, C0, T, law=np.array([li]))[0]
            ref = [sm.yield_strength(dict(zip(U.E, c)), T, 1e-3, law=law) for c in comp]
            assert v == pytest.approx(ref, rel=1e-10)
    mu, nu, b, _ = U.descriptors_vec(frac, a0, C0)
    d = sm.descriptors(dict(zip(U.E, comp[0])))
    assert mu[0, 0] == pytest.approx(d["mu_GPa"]) and b[0, 0] == pytest.approx(d["b_A"])


def test_vectorised_density_and_creep_match():
    comp = U.finalists()[U.E].to_numpy(float)
    frac = comp / comp.sum(1, keepdims=True)
    assert U.density_vec(frac)[0] == pytest.approx(density(U.E, list(frac[0])))
    c0 = dict(zip(U.E, comp[0]))
    d = sm.descriptors(c0)
    ref = creep.log_creep_strength(c0, 3000.0, 1573.15, n=4, kappa=0.5)
    assert U.log_creep_strength_vec(d["mu_GPa"], d["b_A"], 3000.0, 1573.15, 4, 0.5) == pytest.approx(ref)


def test_sampling_respects_documented_ranges():
    rng = np.random.default_rng(0)
    a, C = U.sample_inputs(2000, rng)
    nb, mo = U.E.index("Nb"), U.E.index("Mo")
    assert C[:, nb, 1].min() >= 130 and C[:, nb, 1].max() <= 139
    assert C[:, mo, 0].min() >= 450 and C[:, mo, 0].max() <= 480
    assert a[:, nb].min() >= 3.3004 and a[:, nb].max() <= 3.3063
    cs = U.sample_compositions(np.array([[35.0, 21.4, 28.8, 8.4, 6.4]]), 500, rng)
    assert np.allclose(cs.sum(-1), 1) and (cs >= 0).all()


def test_uq_outputs_bracket_nominal_ranking():
    s, r = U.strength_uq(n=500)
    assert (r[r["scenario"].str.startswith("elemental")]["P(full order)"] == 1.0).all()
    c, cr = U.creep_uq(n=500)
    assert cr.iloc[0]["P(full order)"] == 1.0          # n and kappa alone never reorder
    assert (c[c["alloy"] == "R5-1"]["median"] == 1.0).all()


def test_t3_entry_check_columns():
    t = V.entry_check("T3")
    assert len(t) == 6
    assert np.allclose(t[U.E].sum(1), 100.0)


def test_line_tension_choice_and_third_alloy():
    """1/12 is better at room temperature, 1/6 slightly better hot; ranking unaffected."""
    t = V.line_tension_table().set_index("alpha")
    rt, hot = "RT (23-25 C)", "1200-1600 C"
    assert t.loc["1/12", rt] < 0.6 * t.loc["1/6", rt] and t.loc["1/6", hot] < t.loc["1/12", hot]
    assert t["order_1300C"].nunique() == 1
    c, T, meas = V.NBMOTA
    assert meas / sm.yield_strength(c, T + 273.15) > 2
