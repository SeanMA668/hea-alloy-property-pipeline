#!/usr/bin/env python3
"""
strength_refit.py - Can the measured W-Mo-Ta-Nb-V alloys repair the strength model?

Leave-one-paper-out test of the random forest retrained with in-system measurements added.
Plan and pass marks: docs/preregistration/2026-12-22-strength-refit.md.
Writes reports/strength_refit.md and data/validation/strength_refit.csv.
Usage: python -m pipeline.strength_refit
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

from pipeline import hea_model as hm
from pipeline import hea_properties as H
from pipeline import paths as P
from pipeline import strength_model as S
from pipeline import strength_new_data as N

ELS = N.ELS
ADDITIVE = "10.1016/j.addlet.2022.100079"
POWDER = {2612.0, 1217.0, 996.0}       # powder-processed or second reports, not targets
WINDOW_C = 150.0
SHARE, RHO = 0.75, 0.50


def _forest_rows() -> tuple[pd.DataFrame, list[str]]:
    s = H.strength_rows(H.load(H.DATA))
    T, YS, DOI = (H.col(s, c) for c in ("Test temperature", "YS (MPa)", "doi"))
    feats = hm.FEATURES + ["rho_mix"]
    d = s[feats].copy()
    d["T_C"], d["measured"], d["doi"] = s[T], s[YS], s[DOI].fillna("")
    comp = s["comp"].map(lambda c: {e: 100 * float(c[e]) for e in ELS})
    for e in ELS:
        d[e] = comp.map(lambda c, e=e: c[e])
    d["inside"] = s["els"].map(lambda es: set(es) <= set(ELS))
    return d, feats


def in_system() -> pd.DataFrame:
    """Every in-system measurement: the new papers, and the earlier alloys from the MPEA data."""
    t = N.load()
    t = t[t["doi"] != ADDITIVE][[*ELS, "T_C", "strain_rate", "measured", "doi", "alloy"]]
    old, _ = _forest_rows()
    old = old[old["inside"] & ~old["measured"].isin(POWDER)].copy()
    old["alloy"] = old.apply(N.name, axis=1).replace({"W20Mo20Ta20Nb20V20": "WMoTaNbV"})
    old = old[old["alloy"] != "NbTaVW"].assign(strain_rate=1e-3)
    return pd.concat([t, old[t.columns]], ignore_index=True)


def predict(seed: int = 42) -> pd.DataFrame:
    base, feats = _forest_rows()
    d = in_system()
    els = [[e for e in ELS if r[e] > 0] for _, r in d.iterrows()]
    fr = [[r[e] / sum(r[ELS]) for e in es] for es, (_, r) in zip(els, d.iterrows())]
    f = hm.compute_features_general(els, fr)[hm.FEATURES].reset_index(drop=True)
    f["rho_mix"] = [H.density(e, x) for e, x in zip(els, fr)]
    d["mc"] = [S.yield_strength({e: r[e] for e in ELS}, r["T_C"] + 273.15, r["strain_rate"]) for _, r in d.iterrows()]
    X = np.column_stack([f[feats].to_numpy(), d["T_C"]])
    for c in ("forest", "constant", "linear", "plain", "no_powder"):
        d[c] = np.nan
    for doi in d["doi"].unique():
        te, tr = (d["doi"] == doi).to_numpy(), (d["doi"] != doi).to_numpy()
        b = base[(base["doi"] != doi) & ~(base["inside"] & ~base["measured"].isin(POWDER))]
        m = H.rf(seed).fit(np.vstack([b[[*feats, "T_C"]].to_numpy(), X[tr]]), np.r_[b["measured"], d.loc[tr, "measured"]])
        d.loc[te, "forest"] = m.predict(X[te])
        p = base[base["doi"] != doi]            # after the result: nothing added
        d.loc[te, "plain"] = H.rf(seed).fit(p[[*feats, "T_C"]].to_numpy(), p["measured"]).predict(X[te])
        q = b[~b["inside"]]                     # after the result: powder values and second report removed
        d.loc[te, "no_powder"] = H.rf(seed).fit(np.vstack([q[[*feats, "T_C"]].to_numpy(), X[tr]]),
                                                np.r_[q["measured"], d.loc[tr, "measured"]]).predict(X[te])
        for i in d.index[te]:
            T = d.loc[i, "T_C"]
            near = tr & (((d["T_C"] - T).abs() <= WINDOW_C) if T > 25 else (d["T_C"] == 25)).to_numpy()
            if near.sum():
                d.loc[i, "constant"] = d.loc[near].groupby("alloy")["measured"].mean().mean()
            if near.sum() >= 4:
                k, c = np.polyfit(d.loc[near, "mc"], d.loc[near, "measured"], 1)
                d.loc[i, "linear"] = k * d.loc[i, "mc"] + c
    return d


def score(d: pd.DataFrame) -> dict:
    rt, hot = d[d["T_C"] == 25], d[(d["T_C"] >= 1000) & d["constant"].notna()]
    cols = ("forest", "constant", "linear", "mc", "plain", "no_powder")
    r = {"rt": {c: N.by_alloy(rt, c) for c in cols}, "hot": {c: N.by_alloy(hot.dropna(subset=[c]), c) for c in cols},
         "n_rt": rt["alloy"].nunique(), "n_hot": hot["alloy"].nunique(), "papers": d["doi"].nunique()}
    g = rt.groupby("alloy")[["forest", "measured"]].mean()
    r["rho"] = float(spearmanr(g["forest"], g["measured"]).statistic)
    r["pass"] = {"a": r["rt"]["forest"] <= SHARE * r["rt"]["constant"], "b": r["rho"] >= RHO,
                 "c": r["hot"]["forest"] <= SHARE * r["hot"]["constant"]}
    return r


def finalists(seed: int = 42) -> pd.DataFrame:
    """The forest trained on everything, at the finalists."""
    base, feats = _forest_rows()
    d = in_system()
    b = base[~(base["inside"] & ~base["measured"].isin(POWDER))]

    def x(t):
        els = [[e for e in ELS if r[e] > 0] for _, r in t.iterrows()]
        fr = [[r[e] / sum(r[ELS]) for e in es] for es, (_, r) in zip(els, t.iterrows())]
        f = hm.compute_features_general(els, fr)[hm.FEATURES].to_numpy()
        return np.column_stack([f, [H.density(e, y) for e, y in zip(els, fr)], t["T_C"]])

    m = H.rf(seed).fit(np.vstack([b[[*feats, "T_C"]].to_numpy(), x(d)]), np.r_[b["measured"], d["measured"]])
    g = pd.DataFrame([{**c, "alloy": a, "T_C": T} for a, c in S.finalist_compositions().items() for T in (1000, 1300)])
    g["MPa"] = m.predict(x(g))
    return g.pivot(index="alloy", columns="T_C", values="MPa")


def report() -> str:
    d = predict()
    d.drop(columns=ELS).round(1).to_csv(P.DATA / "validation" / "strength_refit.csv", index=False)
    r, f = score(d), finalists()
    ok = lambda k: "pass" if r["pass"][k] else "**fail**"
    L = ["# Can today's measurements repair the strength model?\n",
         f"**No, but the random forest was already usable when hot.** At 1000 °C and above the retrained forest is off by "
         f"{r['hot']['forest']:.0f} MPa, against {r['hot']['constant']:.0f} for guessing the average of the other papers. Without the added "
         f"measurements it does as well ({r['hot']['plain']:.0f} MPa). At 25 °C no planned model beats that guess.\n",
         "Code: `pipeline/strength_refit.py`. Plan: `docs/preregistration/2026-12-22-strength-refit.md`. The forest of "
         "`hea_properties.py` was retrained with the W-Mo-Ta-Nb-V measurements added, and each paper was predicted without using that "
         f"paper ({r['papers']} papers, {r['n_rt']} alloys at 25 °C, {r['n_hot']} when hot).\n",
         "| Pre-registered check | Needed | Got | |", "|---|---:|---:|---|",
         f"| Forest error at 25 °C | ≤ {SHARE * r['rt']['constant']:.0f} MPa | {r['rt']['forest']:.0f} MPa | {ok('a')} |",
         f"| Rank correlation at 25 °C | ≥ {RHO:.2f} | {r['rho']:.2f} | {ok('b')} |",
         f"| Forest error at 1000 °C and up | ≤ {SHARE * r['hot']['constant']:.0f} MPa | {r['hot']['forest']:.0f} MPa | {ok('c')} |", "",
         "By the plan, that makes the forest **usable for hot strength only**. No default was changed.\n",
         "| Mean error (MPa) | 25 °C | 1000 °C and up |", "|---|---:|---:|"]
    for k, lab in (("forest", "Retrained forest"), ("constant", "Average of the other papers"),
                   ("linear", "Maresca–Curtin, rescaled on the other papers"), ("mc", "Maresca–Curtin as it is"),
                   ("plain", "Forest without the added data (looked at afterwards)"),
                   ("no_powder", "Retrained forest without three odd values (looked at afterwards)")):
        L.append(f"| {lab} | {r['rt'][k]:.0f} | {r['hot'][k]:.0f} |")
    L += ["", "The three odd values are two powder-processed samples (WMoTaNbV 2612 MPa, MoNbTaW 1217 MPa) and a second report of "
          "MoNbTaW (996 MPa). They are in the forest's own data, so the plan kept them. Removing them helps at 25 °C "
          f"({r['rt']['no_powder']:.0f} MPa, against {r['rt']['constant']:.0f} for the average), but not enough to pass, and that was found "
          "after the result.\n",
          "## Finalists when hot\n", f"Forest trained on all the data, in MPa. The typical miss is about {r['hot']['forest']:.0f} MPa, and single "
          "alloys have been missed by over 200.\n",
          "| Alloy | 1000 °C | 1300 °C |", "|---|---:|---:|"]
    L += [f"| {a} | {f.loc[a, 1000]:.0f} | {f.loc[a, 1300]:.0f} |" for a in S.FINALISTS]
    span = f[1300].max() - f[1300].min()
    L += ["", f"The finalists differ by {span:.0f} MPa at 1300 °C, {'less' if span < r['hot']['forest'] else 'more'} than the error, so this "
          "does not rank them.\n",
          "## Limits\n",
          "- Most of the added values are transcribed and not yet checked against their papers "
          "(`docs/research/run-2026-12-22/factcheck-strength-data.md`).",
          "- Room-temperature strength depends on processing, grain size and impurities, which none of these models sees. Two "
          "laboratories differ by up to 269 MPa on the same nominal cast alloy. A compression test of a finalist would settle more than another model.",
          "- Few alloys and papers, so the error itself is uncertain.\n"]
    return "\n".join(L)


def main() -> None:
    txt = report()
    (P.REPORTS / "strength_refit.md").write_text(txt)
    print(txt)


if __name__ == "__main__":
    main()
