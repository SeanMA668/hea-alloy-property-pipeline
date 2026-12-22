#!/usr/bin/env python3
"""
strength_retention.py - High-temperature strength from how other refractory alloys lose strength.

    sigma(T) = sigma_MC(25 C) * R,   ln R = -(theta/theta0)^m,
    theta = (T - 298.15 K) / (Tm - 298.15 K),   Tm = mole-fraction mean of elemental melting points

sigma_MC is the Maresca-Curtin room-temperature strength (strength_model.py). theta0 and m are
fitted to measured ratios sigma(T)/sigma(room temperature) of refractory BCC alloys that contain
Ti, Zr, Hf, Cr or Re. No alloy made only of W, Mo, Ta, Nb and V is used, so the measurements of
MoNbTaW and WMoTaNbV remain an independent test. Form, data rules and pass criteria were fixed in
docs/preregistration/2026-12-22-strength-retention.md before fitting.

RESULT: FAILED (worse than Maresca-Curtin above 600 C). Kept as a record, not used anywhere.

Writes reports/strength_retention.md, reports/figures/strength_retention.png and
data/validation/strength_retention_*.csv.
Usage: python -m pipeline.strength_retention
"""
from __future__ import annotations

import warnings
from functools import lru_cache

import numpy as np
import pandas as pd
from scipy.optimize import least_squares

from pipeline import hea_properties as HP
from pipeline import paths as P
from pipeline import strength_model as S
from pipeline import validation as V

T0 = 298.15
REFRACTORY = {"Ti", "Zr", "Hf", "V", "Nb", "Ta", "Cr", "Mo", "W", "Re"}
LIMITS = {"a": 89.0, "b": 100.0, "d": 0.35}      # pre-registered


def melting_point(comp: dict) -> float:
    """Mole-fraction mean of the elemental melting points (K)."""
    from pymatgen.core import Element
    n = sum(comp.values())
    return sum(float(x) * float(Element(e).melting_point) for e, x in comp.items()) / n


def training_data() -> pd.DataFrame:
    """One row per hot test: alloy, source, T, measured ratio to the same source's room value."""
    warnings.filterwarnings("ignore")
    df = HP.load(HP.DATA)
    s = HP.strength_rows(df)
    YS, T, DOI = (HP.col(df, c) for c in ("YS (MPa)", "Test temperature", "doi"))
    PM = HP.col(df, "Processing method")
    s = s[s["els"].map(lambda e: set(e) <= REFRACTORY and not set(e) <= V.SYSTEM)]
    rows = []
    for (f, doi, pm), g in s.groupby(["FORMULA", DOI, PM], dropna=False):
        cold, hot = g[g[T].between(15, 30)], g[g[T] >= 600]
        if len(cold) == 0 or len(hot) == 0:
            continue
        rt = float(cold[YS].mean())
        comp = dict(zip(g["els"].iloc[0], g["fracs"].iloc[0]))
        for _, r in hot.iterrows():
            rows.append({"alloy": f.replace(" ", ""), "doi": doi, "process": pm, "T_C": float(r[T]), "rt_MPa": rt,
                         "hot_MPa": float(r[YS]), "R": float(r[YS]) / rt, "Tm_K": melting_point(comp)})
    return pd.DataFrame(rows)


def theta(T_C, Tm_K, homologous: bool = True) -> np.ndarray:
    dT = np.asarray(T_C, float) + 273.15 - T0
    return dT / (np.asarray(Tm_K, float) - T0) if homologous else dT / 1000.0


def retention(th, p) -> np.ndarray:
    return np.exp(-(np.maximum(np.asarray(th, float), 0.0) / p[0]) ** p[1])


def fit(d: pd.DataFrame, homologous: bool = True) -> tuple[float, float]:
    th, y = theta(d["T_C"], d["Tm_K"], homologous), np.log(d["R"].to_numpy(float))
    r = least_squares(lambda q: -(th / np.exp(q[0])) ** np.exp(q[1]) - y,
                      x0=[np.log(0.5 if homologous else 1.2), np.log(2.0)])
    return float(np.exp(r.x[0])), float(np.exp(r.x[1]))


def leave_one_alloy_out(d: pd.DataFrame, homologous: bool = True) -> np.ndarray:
    """Error of ln R for each test, predicted by a fit without that alloy (any source)."""
    err = np.zeros(len(d))
    for a in d["alloy"].unique():
        m = (d["alloy"] == a).to_numpy()
        p = fit(d[~m], homologous)
        err[m] = np.log(retention(theta(d["T_C"][m], d["Tm_K"][m], homologous), p)) - np.log(d["R"][m])
    return err


@lru_cache(maxsize=1)
def fitted() -> tuple[float, float]:
    return fit(training_data())


def yield_strength(comp: dict, T_C: float) -> float:
    """MPa. Equal to the Maresca-Curtin value at 25 C and below."""
    comp = {e: v for e, v in comp.items() if v > 0}
    return S.yield_strength(comp, T0) * float(retention(theta(T_C, melting_point(comp)), fitted()))


def transfer_test() -> pd.DataFrame:
    d = V.strength_comparison()
    d = d[d["main"] & (d["T_C"] > 30)].copy()
    d["new"] = [yield_strength(c, t) for c, t in zip(d["comp"], d["T_C"])]
    return d[["alloy", "T_C", "measured", "mc", "new"]].reset_index(drop=True)


def verdicts() -> dict:
    t, d = transfer_test(), training_data()
    hot, mid = t["T_C"] >= 1200, t["T_C"] < 1200
    mae = lambda m, c: float((t.loc[m, c] - t.loc[m, "measured"]).abs().mean())
    piv = t.pivot(index="T_C", columns="alloy", values="new")
    rms = lambda e: float(np.sqrt(np.mean(e ** 2)))
    e_h, e_t = rms(leave_one_alloy_out(d)), rms(leave_one_alloy_out(d, False))
    v = {"a": mae(hot, "new"), "a_mc": mae(hot, "mc"), "b": mae(mid, "new"), "b_mc": mae(mid, "mc"),
         "c": int((piv["WMoTaNbV"] > piv["MoNbTaW"]).sum()), "c_n": len(piv), "d": e_h, "e": e_t}
    v["pass"] = {"a": v["a"] <= LIMITS["a"], "b": v["b"] <= LIMITS["b"], "c": v["c"] == v["c_n"],
                 "d": e_h <= LIMITS["d"], "e": e_h < e_t}
    return v


def figure(d: pd.DataFrame, t: pd.DataFrame, out=None):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    from pipeline.figures import BLUE, INK, INK2, MUTED, ORANGE

    fig, ax = plt.subplots(figsize=(7.0, 4.4), dpi=160)
    zrhf = d["alloy"].str.contains("Zr|Hf")
    th = theta(d["T_C"], d["Tm_K"])
    ax.scatter(th[~zrhf], d["R"][~zrhf], s=26, color=MUTED, label="Training alloys without Zr or Hf")
    ax.scatter(th[zrhf], d["R"][zrhf], s=26, facecolor="none", edgecolor=MUTED, label="Training alloys with Zr or Hf")
    x = np.linspace(0, 0.65, 100)
    ax.plot(x, retention(x, fitted()), color=INK2, lw=1.5, label="Fitted law")
    for a, c in (("WMoTaNbV", BLUE), ("MoNbTaW", ORANGE)):
        g = t[t["alloy"] == a]
        tm = melting_point({"W": 1, "Mo": 1, "Ta": 1, "Nb": 1, **({"V": 1} if a == "WMoTaNbV" else {})})
        ax.scatter(theta(g["T_C"], tm), g["measured"] / _room_temperature()[a], s=48, color=c, edgecolor="white",
                   zorder=3, label=f"{a}, measured (not used in the fit)")
    ax.set_xlabel("Fraction of the way from room temperature to melting")
    ax.set_ylabel("Strength / room-temperature strength")
    ax.set_ylim(0, 1)
    ax.set_title("W-Mo-Ta-Nb(-V) alloys keep more strength than the law predicts", loc="left", color=INK,
                 fontsize=10.5, fontweight="bold")
    ax.legend(frameon=False, fontsize=7.5, labelcolor=INK2)
    fig.tight_layout()
    fig.savefig(out or P.FIGURES / "strength_retention.png")
    plt.close(fig)


def _room_temperature() -> dict:
    d = V.strength_comparison()
    d = d[d["main"] & (d["T_C"] <= 30) & (d["doi"] == "10.1016/j.intermet.2011.01.004")]
    return d.groupby("alloy")["measured"].mean().to_dict()


def report() -> str:
    d, t, v = training_data(), transfer_test(), verdicts()
    d.to_csv(P.DATA / "validation" / "strength_retention_training.csv", index=False)
    t.to_csv(P.DATA / "validation" / "strength_retention_transfer.csv", index=False)
    figure(d, t)
    ok = lambda k: "pass" if v["pass"][k] else "**fail**"
    every = all(v["pass"].values())
    rt = _room_temperature()
    own = t.assign(alt=[rt[a] * m / S.yield_strength(c, T0) for a, m, c in zip(
        t["alloy"], t["new"], [{e: 1 for e in ("W", "Mo", "Ta", "Nb", *(("V",) if a == "WMoTaNbV" else ()))}
                               for a in t["alloy"]])])
    hot = own["T_C"] >= 1200
    alt = float((own.loc[hot, "alt"] - own.loc[hot, "measured"]).abs().mean())
    p = fitted()
    L = ["# Can other alloys' loss of strength predict ours at high temperature?\n",
         f"**{'Yes' if every else 'No'}: the test {'passed' if every else 'failed'}.** "
         "Code: `pipeline/strength_retention.py`. The method and pass marks were committed before fitting "
         "(`docs/preregistration/2026-12-22-strength-retention.md`).\n",
         "## Idea\n",
         "The Maresca–Curtin (MC) model is about right at room temperature and 1.3–1.9× too low at "
         "1200–1600 °C (`validation.md`). This test keeps its room-temperature value and takes the loss of strength "
         f"on heating from {d['alloy'].nunique()} other refractory BCC alloys ({len(d)} hot tests), scaled by melting "
         "point. No W-Mo-Ta-Nb-V alloy was used in the fit.\n",
         "## Result\n",
         "| Pre-registered check | Needed | Got | |", "|---|---:|---:|---|",
         f"| Error at 1200–1600 °C, two in-system alloys | ≤ {LIMITS['a']:.0f} MPa | {v['a']:.0f} MPa (MC: {v['a_mc']:.0f}) | {ok('a')} |",
         f"| Error at 600–1000 °C | ≤ {LIMITS['b']:.0f} MPa | {v['b']:.0f} MPa (MC: {v['b_mc']:.0f}) | {ok('b')} |",
         f"| WMoTaNbV stronger than MoNbTaW | {v['c_n']} of {v['c_n']} temperatures | {v['c']} of {v['c_n']} | {ok('c')} |",
         f"| Error of ln(ratio), each training alloy held out | ≤ {LIMITS['d']:.2f} | {v['d']:.2f} | {ok('d')} |",
         f"| Scaling by melting point beats plain temperature | < {v['e']:.2f} | {v['d']:.2f} | {ok('e')} |", "",
         "![Strength retention](figures/strength_retention.png)\n",
         "| Alloy | T (°C) | Measured (MPa) | MC (MPa) | This model (MPa) |", "|---|---:|---:|---:|---:|"]
    for r in t.itertuples():
        L.append(f"| {r.alloy} | {r.T_C:.0f} | {r.measured:.0f} | {r.mc:.0f} | {r.new:.0f} |")
    c3, t3, m3 = V.NBMOTA
    L += ["", f"Fit: θ₀ = {p[0]:.3f}, m = {p[1]:.2f}.\n",
          "**Extra alloy.** The plan was to also score any further W-Mo-Ta-Nb-V alloy found by research run "
          f"2026-12-22. One was found: laser-clad NbMoTa, {m3:.0f} MPa at {t3:.0f} °C, about 12 % below full density. "
          f"This model gives {yield_strength(c3, t3):.0f} MPa and MC gives {S.yield_strength(c3, t3 + 273.15):.0f}. "
          "Both are far too low; this model is closer. One point does not change the verdict.\n",
          "**Detail not in the plan.** Hot and room-temperature values were also matched by processing method. "
          "Without that step the results are 289, 124 and 0.52, so the verdict is the same.\n",
          "## What it shows\n",
          "- Melting point explains part of the loss of strength, but not enough.",
          "- From 1000 °C up, MoNbTaW and WMoTaNbV keep more of their strength than the law allows. At 600 °C they keep "
          "less. So the measured curves are flatter than the law.",
          "- At 1200–1600 °C the error comes from the temperature law, not the MC starting value: starting from the "
          f"measured room-temperature strength still leaves {alt:.0f} MPa error.",
          "- Most training alloys contain Zr or Hf, and many of those soften quickly. That is a possible reason, seen "
          "after the fact and not tested here.\n",
          "## Decision\n",
          "Nothing in the pipeline changes. MC stays the high-temperature estimate, to be read as a ranking and a low "
          "estimate. No second form was tried on the same data, because choosing among forms after seeing the answer "
          "would make a pass meaningless.\n"]
    return "\n".join(L)


def main() -> None:
    warnings.filterwarnings("ignore")
    txt = report()
    (P.REPORTS / "strength_retention.md").write_text(txt)
    print(txt)


if __name__ == "__main__":
    main()
