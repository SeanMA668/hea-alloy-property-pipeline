#!/usr/bin/env python3
"""
dashboard.py - Data for the browser dashboard (site/index.html, served by GitHub Pages).

Exports everything the page needs to predict a composition client-side, with no server:
  - the two Gaussian-process surrogates (solidus and two-BCC split temperature) fitted on
    the 50 Thermo-Calc results: training compositions, kernel hyperparameters, alpha,
    Cholesky factor, y normalisation, and the leave-one-out calibration of the uncertainty;
  - elemental inputs of the Maresca-Curtin strength model and of rule-of-mixtures density;
  - the ductility indicators of pipeline/ductility.py (VEC, Pugh ratio, Cauchy pressure);
  - the power-law creep ranking of pipeline/creep.py (creep strength relative to R5-1);
  - the gamma_usf Delta-learning model of pipeline/mobo.py (rule of mixtures of MACE
    elemental values + GP on SQS residuals), with its leave-one-out check;
  - the MOBO front (Thermo-Calc single-phase alloys), the proposed batch
    (data/rounds/mobo_proposal.csv) and the finalists;
  - reference predictions from the Python models for a JavaScript self-check
    (tests/test_dashboard.py).

Nothing is refitted differently from the pipeline: every model is the pipeline's own object
(same seeds), only serialised. Usage: python -m pipeline.dashboard   (writes site/data.json)
"""
from __future__ import annotations

import json

import numpy as np
import pandas as pd
from pymatgen.core import Element

from pipeline import active_learning as al
from pipeline import creep as CR
from pipeline import ductility as DU
from pipeline import mobo as MB
from pipeline import paths as P
from pipeline import strength_model as S
from pipeline.hea_properties import density

OUT = P.ROOT / "site" / "data.json"
SEED = 0
CHECK_RNG = 7          # random compositions for the JS self-check
N_RANDOM_CHECK = 12


def export_gp(X, y):
    cv = al.loo(X, y, SEED)
    m = al.gp(SEED).fit(X, y)
    k = m.kernel_
    return {
        "const": float(k.k1.k1.constant_value),
        "length": [float(v) for v in np.atleast_1d(k.k1.k2.length_scale)],
        "noise": float(k.k2.noise_level),
        "alpha": m.alpha_.ravel().tolist(),
        "L": m.L_.tolist(),
        "y_mean": float(m._y_train_mean), "y_std": float(m._y_train_std),
        "calib": cv["calib"], "loo_mae": cv["mae"],
    }, m


def export_usf(u: MB.UsfModel):
    """gamma_usf Delta-learning model: ROM + GP(ConstantKernel * RBF) on residuals.
    sklearn's predictive sd for this GP is sqrt(k(x,x) - |L^-1 k*|^2) (per-point noise is in
    alpha, not in the kernel), multiplied by the model's LOO calibration factor."""
    k = u.gp.kernel_
    lu = u.loo()
    elem = pd.read_csv(P.DATA / "mlip" / "elemental_planar.csv").set_index("element")
    return {
        "X": u.X.tolist(), "alloys": u.table["alloy"].tolist(),
        "y": u.y.tolist(), "n_cells": [int(v) for v in u.n],
        "const": float(k.k1.constant_value),
        "length": [float(v) for v in np.atleast_1d(k.k2.length_scale)],
        "alpha": u.gp.alpha_.ravel().tolist(), "L": u.gp.L_.tolist(),
        "calib": float(u.calib), "sqs_sd": MB.SQS_SD,
        "elemental": {e: float(elem.loc[e, "usf_mace"]) for e in al.ELS},
        "loo": [{"alloy": r.alloy, "sqs": float(r.measured), "rom": float(r.rom),
                 "delta": float(r.delta_gp), "sd": float(r.sd)} for r in lu.itertuples()],
        "loo_mae_rom": float((lu["rom"] - lu["measured"]).abs().mean()),
        "loo_mae_delta": float((lu["delta_gp"] - lu["measured"]).abs().mean()),
    }


def ductility_export():
    val = DU.validation_alloys()
    return {
        "valence": {e: DU.VALENCE[e] for e in al.ELS},
        "pugh_ductile": DU.PUGH_DUCTILE, "vec_ductile": DU.VEC_DUCTILE,
        "elements": [{"id": r.alloy, "BG": float(r.pugh_BG), "cauchy": float(r.cauchy_GPa),
                      "VEC": float(r.VEC), "observed": r.observed}
                     for r in DU.element_table().itertuples()],
        "measured": [{"id": r.alloy, "strain": float(r.fracture_strain_pct),
                      "BG": float(r.pugh_BG), "cauchy": float(r.cauchy_GPa), "VEC": float(r.VEC)}
                     for r in val.itertuples()],
    }


def creep_export(study):
    ref = study.loc[CR.REF]
    return {"ref": CR.REF, "ref_comp": {e: float(ref[e]) for e in al.ELS},
            "ref_solidus_C": float(ref["solidus_C"]), "n": CR.N_DEFAULT, "kappa": CR.KAPPA_DEFAULT,
            "temps_C": list(CR.T_C), "q_factor": 17.0}


def mobo_export(study, usf):
    ok = study[study["single_phase_500C"].astype(bool)]
    # same columns and same pareto test as mobo.run (normalisation is monotone, so the mask
    # on raw values with the objective senses equals the mask on normalised values)
    X = ok[al.ELS].to_numpy() / 100
    Y = np.column_stack([ok["solidus_C"], MB.strength(X), MB.density(X), usf.predict(X)])
    front = MB.pareto_mask(Y * MB.SENSE)
    obs = [{"id": a, **{e: float(ok.loc[a, e]) for e in al.ELS},
            "solidus": float(y[0]), "ys1300": float(y[1]), "density": float(y[2]),
            "usf": float(y[3]), "on_front": bool(f)}
           for a, y, f in zip(ok.index, Y, front)]
    prop = pd.read_csv(P.ROUNDS / "mobo_proposal.csv")
    return {"objectives": MB.OBJ, "sense": MB.SENSE.tolist(), "p_min": MB.P_MIN,
            "observed": obs, "proposal": prop.to_dict(orient="records")}


def main():
    d = pd.read_csv(P.COMPARISON)
    st = pd.read_csv(P.CALPHAD / "study_results.csv").set_index("alloy")
    X = d[al.ELS].to_numpy() / 100
    g_sol, m_sol = export_gp(X, d["solidus_C"].to_numpy())
    g_split, m_split = export_gp(X, d["split_C"].to_numpy())
    usf = MB.UsfModel(SEED)
    alloys = []
    for _, r in d.iterrows():
        alloys.append({"id": r.alloy, **{e: float(r[e]) for e in al.ELS},
                       "solidus": float(r.solidus_C), "split": float(r.split_C),
                       "single": bool(st.loc[r.alloy, "single_phase_500C"]) if r.alloy in st.index else bool(r.single_to_500),
                       "density": float(density(al.ELS, r[al.ELS].to_numpy() / 100))})

    # reference values for the JS self-check: finalists, MOBO batch, random compositions
    comps = dict(S.finalist_compositions())
    for r in pd.read_csv(P.ROUNDS / "mobo_proposal.csv").itertuples():
        comps[r.id] = {e: float(getattr(r, e)) for e in al.ELS}
    rng = np.random.default_rng(CHECK_RNG)
    for i, x in enumerate(al.pool(N_RANDOM_CHECK, rng)):
        c = {e: round(100 * float(v), 1) for e, v in zip(al.ELS, x) if e != "W"}
        comps[f"rand-{i}"] = {"W": round(100 - sum(c.values()), 1), **c}
    check = []
    ref = st.loc[CR.REF]
    ref_c = {e: float(ref[e]) for e in al.ELS}
    for a, comp in comps.items():
        comp = {e: float(comp[e]) for e in al.ELS}
        x = np.array([[comp[e] / 100 for e in al.ELS]])
        x = x / x.sum()
        sol_mu = float(m_sol.predict(x)[0])
        m = DU.metrics(comp)
        u_mu, u_sd = usf.predict(x, return_std=True)
        row = {"id": a, **comp,
               "solidus": sol_mu, "split": float(m_split.predict(x)[0]),
               "ys25": S.yield_strength(comp, 298.15), "ys1300": S.yield_strength(comp, 1573.15),
               "density": float(density(al.ELS, x[0])),
               "VEC": float(m["VEC"]), "BG": float(m["pugh_BG"]), "cauchy": float(m["cauchy_GPa"]),
               "usf": float(u_mu[0]), "usf_sd": float(u_sd[0]), "usf_rom": float(MB.usf_rom(x)[0])}
        for Tc in CR.T_C:     # creep strength vs R5-1, Tm from the given solidus (here the GP)
            T = Tc + 273.15
            ls = CR.log_creep_strength(comp, sol_mu + 273.15, T)
            ls0 = CR.log_creep_strength(ref_c, float(ref["solidus_C"]) + 273.15, T)
            row[f"creep{Tc}"] = float(np.exp(ls - ls0))
        check.append(row)

    data = {
        "elements": al.ELS,
        "X": X.tolist(), "gp_solidus": g_sol, "gp_split": g_split,
        "split_goal": al.SPLIT_GOAL,
        "strength": {"lattice_A": S.LATTICE_A, "elastic_GPa": S.ELASTIC, "alpha": S.ALPHA,
                     "taylor": S.TAYLOR, "eps0": S.EPS0, "strain_rate": 1e-3},
        "mass": {e: float(Element(e).atomic_mass) for e in al.ELS},
        "rho": {e: float(Element(e).density_of_solid) / 1000 for e in al.ELS},
        "alloys": alloys, "finalists": S.FINALISTS + [], "check": check,
        "ductility": ductility_export(),
        "creep": creep_export(st),
        "usf": export_usf(usf),
        "mobo": mobo_export(st, usf),
    }
    OUT.write_text(json.dumps(data, separators=(",", ":")))
    print(f"wrote {OUT} ({OUT.stat().st_size / 1024:.0f} kB); LOO MAE solidus "
          f"{g_sol['loo_mae']:.0f} C, split {g_split['loo_mae']:.0f} C, "
          f"gamma_usf {data['usf']['loo_mae_delta']:.3f} J/m2")


if __name__ == "__main__":
    main()
