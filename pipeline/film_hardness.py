#!/usr/bin/env python3
"""
film_hardness.py - Do the strength model and the moduli follow composition in sputtered films?

Data: data/validation/film_hardness.csv, two one-laboratory sets transcribed for the ULTERA database
(github.com/amkrajewski/ULTERA-contribute-amkrajewski). Plan and pass marks:
docs/preregistration/2026-12-22-film-hardness.md. Nothing is refitted.
Writes reports/film_hardness.md. Usage: python -m pipeline.film_hardness
"""
from __future__ import annotations

import pandas as pd
from scipy.stats import rankdata, spearmanr

from pipeline import paths as P
from pipeline import strength_model as S
from pipeline.ductility import elastic

ELS = ["W", "Mo", "Ta", "Nb", "V"]
TIP_E, TIP_NU = 1141.0, 0.07       # diamond indenter, GPa
PASS = 0.50


def reduced_modulus(comp: dict) -> float:
    m = elastic(comp)
    E = 9 * m["B_GPa"] * m["G_GPa"] / (3 * m["B_GPa"] + m["G_GPa"])
    return 1 / ((1 - m["poisson"] ** 2) / E + (1 - TIP_NU ** 2) / TIP_E)


def partial_rank(x, y, z) -> float:
    """Spearman correlation of x and y with the rank-linear effect of z removed."""
    r = pd.DataFrame({"x": rankdata(x), "y": rankdata(y), "z": rankdata(z)}).corr()
    a, b, c = r.loc["x", "y"], r.loc["x", "z"], r.loc["y", "z"]
    return float((a - b * c) / ((1 - b ** 2) * (1 - c ** 2)) ** 0.5)


def score() -> dict:
    d = pd.read_csv(P.DATA / "validation" / "film_hardness.csv")
    comps = [{e: r[e] for e in ELS} for _, r in d.iterrows()]
    d["mc"] = [S.yield_strength(c, 298.15) for c in comps]
    d["er"] = [reduced_modulus(c) for c in comps]
    rho = lambda a, b: float(spearmanr(a, b).statistic)
    out = {}
    for k, g in d.groupby("set"):
        single = {e: rho(g[e], g["H_GPa"]) for e in ELS if g[e].max() > 0}
        best = max(single, key=lambda e: abs(single[e]))
        out[k] = {"n": len(g), "mc": rho(g["mc"], g["H_GPa"]), "er": rho(g["er"], g["Er_GPa"]), "mc_er": rho(g["mc"], g["er"]),
                  "soft": partial_rank(g["mc"], g["H_GPa"], g["Er_GPa"] / g["er"]), "best": best,
                  "best_rho": single[best], "h_er": rho(g["H_GPa"], g["Er_GPa"]),
                  "partial": partial_rank(g["mc"], g["H_GPa"], g["Er_GPa"]),
                  "er_meas": float(g["Er_GPa"].mean()), "er_pred": float(g["er"].mean())}
    out["pass"] = {"a": out["A"]["mc"] >= PASS, "b": out["B"]["mc"] >= PASS, "c": out["A"]["er"] >= PASS}
    return out


def report() -> str:
    r = score()
    a, b = r["A"], r["B"]
    ok = lambda k: "pass" if r["pass"][k] else "**fail**"
    return "\n".join([
        "# Composition trends against film hardness\n",
        "**Mixed, and weaker evidence than it looks.** The strength model orders one large set of films well and a small one "
        "poorly, so it failed the test as planned.\n",
        "Code: `pipeline/film_hardness.py`. Plan: `docs/preregistration/2026-12-22-film-hardness.md`. Set A: "
        f"{a['n']} Mo-Nb-Ta-W films (doi 10.1007/s44210-022-00007-3). Set B: {b['n']} Mo-Nb-Ta-V-W films "
        "(doi 10.1016/j.jmrt.2025.02.011). Both were transcribed for the ULTERA database; the values were not checked against "
        "the papers.\n",
        "| Check | Needed | Got | |", "|---|---:|---:|---|",
        f"| (a) Strength model vs hardness, set A | ρ ≥ {PASS:.2f} | {a['mc']:.2f} | {ok('a')} |",
        f"| (b) Strength model vs hardness, set B | ρ ≥ {PASS:.2f} | {b['mc']:.2f} | {ok('b')} |",
        f"| (c) Rule-of-mixtures modulus vs measured, set A | ρ ≥ {PASS:.2f} | {a['er']:.2f} | {ok('c')} |", "",
        "The model needed both (a) and (b).\n",
        "## Why set A is not strong support\n",
        f"- **It cannot tell the strength model from simple stiffness.** In set A the strength model orders the films almost exactly "
        f"as the rule-of-mixtures modulus does (ρ = {a['mc_er']:.3f}), so either would score the same.",
        f"- The films in set A are far too soft elastically: reduced modulus {a['er_meas']:.0f} GPa on average, where the "
        f"compositions should give about {a['er_pred']:.0f}. Set B matches ({b['er_meas']:.0f} vs {b['er_pred']:.0f}). Porosity or "
        f"oxygen could explain that. It does not explain the trend, though: allowing for each film's softness, ρ is still {a['soft']:.2f}.",
        f"- Hardness and measured modulus rise together in set A (ρ = {a['h_er']:.2f}). With the modulus trend removed, the model's "
        f"correlation with hardness is {a['partial']:.2f}: little is left that stiffness does not already carry.",
        f"- One element alone does nearly as well in set A: {a['best']} content gives ρ = {a['best_rho']:.2f}.\n",
        "These points were looked at after the result.\n",
        "## Reading\n",
        "This does not rescue the strength model, which failed on bulk alloys (`strength_new_data.md`).\n"])


def main() -> None:
    txt = report()
    (P.REPORTS / "film_hardness.md").write_text(txt)
    print(txt)


if __name__ == "__main__":
    main()
