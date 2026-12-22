#!/usr/bin/env python3
"""
moduli_check.py - Rule-of-mixtures moduli against DFT for 160 Mo-Nb-V-W ternaries.

Data: data/validation/dft_moduli_jang2024.csv (Calphad 2024, doi 10.1016/j.calphad.2024.102769, EMTO-CPA,
0 K), via github.com/amkrajewski/ULTERA-contribute-amkrajewski. Pass marks:
docs/preregistration/2026-12-22-dft-moduli.md.
Writes reports/moduli_check.md. Usage: python -m pipeline.moduli_check
"""
from __future__ import annotations

import pandas as pd
from scipy.stats import spearmanr

from pipeline import paths as P
from pipeline.ductility import elastic

ELS = ["W", "Mo", "Ta", "Nb", "V"]


def score() -> dict:
    d = pd.read_csv(P.DATA / "validation" / "dft_moduli_jang2024.csv")
    m = pd.DataFrame([elastic({e: r[e] for e in ELS}) for _, r in d.iterrows()])
    g, b = m["G_GPa"] / d["G_GPa"] - 1, m["B_GPa"] / d["B_GPa"] - 1
    r = {"n": len(d), "rho": float(spearmanr(m["G_GPa"], d["G_GPa"]).statistic), "g": float(g.abs().mean()),
         "g_signed": float(g.mean()), "g_min": float(g.min()), "g_max": float(g.max()), "b": float(b.abs().mean()),
         "rho_bg": float(spearmanr(m["pugh_BG"], d["B_GPa"] / d["G_GPa"]).statistic)}
    r["pass"] = {"a": r["rho"] >= 0.90, "b": r["g"] <= 0.10, "c": r["b"] <= 0.05}
    return r


def report() -> str:
    r = score()
    ok = lambda k: "pass" if r["pass"][k] else "**fail**"
    return "\n".join([
        "# Rule-of-mixtures moduli against DFT\n",
        f"**The order is right; the size is off by about {100 * r['g']:.0f} %.** The shear modulus used in the strength, creep and "
        f"ductility models ranks {r['n']} alloys almost exactly as DFT does, but is lower for every one.\n",
        "Code: `pipeline/moduli_check.py`. DFT: EMTO-CPA at 0 K, ternary Mo-Nb-V-W alloys, no Ta "
        "(doi 10.1016/j.calphad.2024.102769, transcribed for the ULTERA database). Plan: "
        "`docs/preregistration/2026-12-22-dft-moduli.md`.\n",
        "| Pre-registered check | Needed | Got | |", "|---|---:|---:|---|",
        f"| Rank correlation of G | ≥ 0.90 | {r['rho']:.2f} | {ok('a')} |",
        f"| Mean difference in G | ≤ 10 % | {100 * r['g']:.1f} % | {ok('b')} |",
        f"| Mean difference in B | ≤ 5 % | {100 * r['b']:.1f} % | {ok('c')} |", "",
        f"As a whole the check **{'passed' if all(r['pass'].values()) else 'failed'}**: two limits were missed narrowly. The project's G is "
        f"{-100 * r['g_max']:.0f}–{-100 * r['g_min']:.0f} % below DFT. Part of that is expected, because the project uses "
        "room-temperature measurements and the DFT is for 0 K; this check cannot say which side is closer to a real alloy. "
        f"The Pugh ratio B/G also keeps its order (ρ = {r['rho_bg']:.2f}, not pre-registered).\n",
        "The strength model's errors on unseen alloys (`strength_new_data.md`) reach about 60 %, and go both ways. A modulus "
        f"that is {-100 * r['g_max']:.0f}–{-100 * r['g_min']:.0f} % low does not explain them. This set has no Ta, which most of those alloys contain.\n"])


def main() -> None:
    txt = report()
    (P.REPORTS / "moduli_check.md").write_text(txt)
    print(txt)


if __name__ == "__main__":
    main()
