#!/usr/bin/env python3
"""
ductility.py - Room-temperature ductility screen for the W-Mo-Ta-Nb-V study.

Three cheap criteria, all from elemental inputs only (nothing fitted):

  * Pugh ratio B/G (Pugh, Philos. Mag. 45 (1954) 823): B/G > 1.75 read as ductile.
  * Cauchy pressure C12 - C44 (Pettifor, Mater. Sci. Technol. 8 (1992) 345):
    positive read as metallic, ductile-like bonding.
  * Valence electron concentration (Sheikh et al., J. Appl. Phys. 120 (2016) 164902):
    VEC < 4.5 proposed, tentatively, for tensile ductility (> 5 % elongation) in
    single-phase BCC refractory HEAs, from nine alloys.

Alloy elastic constants are the rule-of-mixtures single-crystal constants already used by
`strength_model.py`; polycrystal moduli are Voigt-Reuss-Hill averages for cubic symmetry.

The Rice D parameter (surface energy / unstable stacking-fault energy) is not computed:
it needs DFT on the alloy, and Borges, Ritchie & Asta (Sci. Adv. 10 (2024) eadp7670) find
rule-of-mixtures estimates of it give trends that disagree with experiment. Published
values for the two nearest alloys are quoted in the report instead.

Each criterion is checked against (1) the five pure elements, whose room-temperature
behaviour is known, (2) the four W-Mo-Ta-Nb-V alloys with measured compressive fracture
strain in the MPEA dataset, and (3), for VEC only, every single-phase BCC refractory alloy
in the dataset with a room-temperature fracture strain.

Writes reports/ductility.md, reports/figures/ductility_map.png and
data/calphad/ductility.csv.
Usage: python -m pipeline.ductility
"""
from __future__ import annotations

import re

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

from pipeline import paths as P
from pipeline.strength_model import ELASTIC, ELEMENTS, FINALISTS, MEASURED

PUGH_DUCTILE = 1.75
VEC_DUCTILE = 4.5

# Valence electrons (s + d), as used for VEC in the HEA literature.
VALENCE = {"Ti": 4, "Zr": 4, "Hf": 4, "V": 5, "Nb": 5, "Ta": 5,
           "Cr": 6, "Mo": 6, "W": 6, "Re": 7}
REFRACTORY = set(VALENCE)

# Room-temperature behaviour of the pure metals (recrystallised, commercial purity).
# W's ductile-brittle transition is well above room temperature; Mo's is near it and
# very sensitive to interstitials and grain size; group-V metals are ductile.
ELEMENT_BEHAVIOUR = {"W": "brittle", "Mo": "brittle to marginal", "Ta": "ductile",
                     "Nb": "ductile", "V": "ductile"}

# Rice D = gamma_surf / gamma_usf on (110) as listed by Hu et al., Acta Mater. 210 (2021)
# 116800, Table C.1 (predicted by their model trained on SQS DFT), with the compressive
# fracture strain they list.
PUBLISHED_D = {"MoNbTaW": (2.113, 2.1), "MoNbTaVW": (2.280, 1.7)}
D_DUCTILE = 3.5   # Rice criterion threshold used by Borges et al. (2024)


def _fractions(comp: dict, elements=ELEMENTS) -> np.ndarray:
    c = np.array([float(comp.get(e, 0.0)) for e in elements])
    return c / c.sum()


def elastic(comp: dict) -> dict:
    """Rule-of-mixtures Cij (GPa) and Voigt-Reuss-Hill polycrystal moduli."""
    c = _fractions(comp)
    c11, c12, c44 = c @ np.array([ELASTIC[e] for e in ELEMENTS])
    cp = c11 - c12
    B = (c11 + 2.0 * c12) / 3.0
    g_v = (cp + 3.0 * c44) / 5.0
    g_r = 5.0 * cp * c44 / (4.0 * c44 + 3.0 * cp)
    G = 0.5 * (g_v + g_r)
    nu = (3.0 * B - 2.0 * G) / (2.0 * (3.0 * B + G))
    return {"C11": c11, "C12": c12, "C44": c44, "B_GPa": B, "G_GPa": G,
            "pugh_BG": B / G, "poisson": nu, "cauchy_GPa": c12 - c44,
            "zener_A": 2.0 * c44 / cp}


def vec(comp: dict) -> float:
    total = sum(float(v) for v in comp.values())
    return sum(VALENCE[e] * float(v) for e, v in comp.items()) / total


def metrics(comp: dict) -> dict:
    m = elastic(comp)
    m["VEC"] = vec({e: comp.get(e, 0.0) for e in ELEMENTS})
    m["pugh_ductile"] = m["pugh_BG"] > PUGH_DUCTILE
    m["cauchy_ductile"] = m["cauchy_GPa"] > 0
    m["vec_ductile"] = m["VEC"] < VEC_DUCTILE
    return m


def element_table() -> pd.DataFrame:
    rows = []
    for e in ELEMENTS:
        r = {"alloy": e, **metrics({e: 100.0}), "observed": ELEMENT_BEHAVIOUR[e]}
        rows.append(r)
    return pd.DataFrame(rows)


def study_table() -> pd.DataFrame:
    d = pd.read_csv(P.CALPHAD / "study_results.csv")
    rows = []
    for _, r in d.iterrows():
        comp = {e: r[e] for e in ELEMENTS}
        rows.append({"alloy": r["alloy"], **comp, **metrics(comp),
                     "single_phase_500C": bool(r["single_phase_500C"]),
                     "finalist": r["alloy"] in FINALISTS})
    return pd.DataFrame(rows)


# ---------- validation against measured fracture strain (MPEA dataset) ----------

def _parse_formula(f: str) -> dict:
    out = {}
    for el, amt in re.findall(r"([A-Z][a-z]?)([0-9.]*)", f):
        out[el] = out.get(el, 0.0) + (float(amt) if amt else 1.0)
    return out


def mpea_rt_bcc() -> pd.DataFrame:
    """Single-phase BCC, refractory-only alloys with a room-temperature strain to failure."""
    d = pd.read_csv(P.MPEA)
    d.columns = [c.replace("PROPERTY: ", "") for c in d.columns]
    t = d["Test temperature ($^\\circ$C)"]
    d = d[t.between(15, 30) & d["Elongation (%)"].notna()]
    d = d[d["Microstructure"].astype(str).str.strip() == "BCC"]
    d = d.assign(comp=d["FORMULA"].map(_parse_formula))
    d = d[d["comp"].map(lambda c: set(c) <= REFRACTORY)]
    d = d.assign(VEC=d["comp"].map(vec), test=d["Type of test"],
                 strain=d["Elongation (%)"], doi=d["REFERENCE: doi"])
    return d[["FORMULA", "Processing method", "test", "strain", "VEC", "doi"]].reset_index(drop=True)


def validation_alloys() -> pd.DataFrame:
    """The four W-Mo-Ta-Nb-V alloys used for strength validation, with fracture strain."""
    m = mpea_rt_bcc()
    rows = []
    for alloy, comp, _, _, _ in MEASURED:
        key = set(e for e, v in comp.items() if v > 0)
        hit = m[(m["test"] == "C") & m["FORMULA"].map(lambda f, key=key: set(_parse_formula(f)) == key)]
        rows.append({"alloy": alloy, **metrics(comp),
                     "fracture_strain_pct": float(hit["strain"].iloc[0]) if len(hit) else np.nan,
                     "process": hit["Processing method"].iloc[0] if len(hit) else "",
                     "doi": hit["doi"].iloc[0] if len(hit) else ""})
    return pd.DataFrame(rows)


def vec_validation() -> dict:
    m = mpea_rt_bcc()
    out = {}
    for test, ductile_cut in (("T", 5.0), ("C", 20.0)):
        s = m[m["test"] == test].drop_duplicates(["FORMULA", "strain"])
        pred = s["VEC"] < VEC_DUCTILE
        obs = s["strain"] > ductile_cut
        out[test] = {"n": len(s), "cut": ductile_cut,
                     "tp": int((pred & obs).sum()), "fp": int((pred & ~obs).sum()),
                     "fn": int((~pred & obs).sum()), "tn": int((~pred & ~obs).sum()),
                     "rho": spearmanr(s["VEC"], s["strain"]).correlation,
                     "max_vec_ductile": float(s.loc[obs, "VEC"].max()) if obs.any() else np.nan,
                     "frame": s}
    return out


# ---------- composition derivatives ----------

def element_derivatives(comp: dict, step: float = 1.0) -> pd.DataFrame:
    """Change per +1 at.% of each element, taken proportionally from the others
    (same perturbation as reports/sensitivity.md)."""
    base = metrics(comp)
    c = _fractions(comp) * 100.0
    rows = []
    for i, e in enumerate(ELEMENTS):
        new = c * (100.0 - c[i] - step) / (100.0 - c[i])
        new[i] = c[i] + step
        m = metrics(dict(zip(ELEMENTS, new)))
        rows.append({"element": e, "d_pugh": m["pugh_BG"] - base["pugh_BG"],
                     "d_cauchy": m["cauchy_GPa"] - base["cauchy_GPa"],
                     "d_VEC": m["VEC"] - base["VEC"]})
    return pd.DataFrame(rows)


# ---------- outputs ----------

def figure(study: pd.DataFrame, elem: pd.DataFrame, val: pd.DataFrame, out=None):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    out = out or P.FIGURES / "ductility_map.png"
    y0, y1 = 1.75, 3.05
    fig, ax = plt.subplots(figsize=(7.6, 5.2), dpi=150)
    ax.axvspan(3.9, VEC_DUCTILE, color="#2a9d8f", alpha=0.10, lw=0)
    ax.axvline(VEC_DUCTILE, color="#2a9d8f", ls="--", lw=1)
    rest = study[~study["finalist"]]
    ax.scatter(rest["VEC"], rest["pugh_BG"], s=18, c="#adb5bd", label="Study alloys", zorder=2)
    fin = study[study["finalist"]]
    ax.scatter(fin["VEC"], fin["pugh_BG"], s=50, c="#e76f51", edgecolor="k", lw=0.5,
               label="Finalists", zorder=4)
    offs = {"R5-1": (6, -10), "R5-2": (-30, -2), "R5-13": (7, -2), "T6": (6, 4), "R5-4": (6, 2)}
    for _, r in fin.iterrows():
        ax.annotate(r["alloy"], (r["VEC"], r["pugh_BG"]), xytext=offs.get(r["alloy"], (4, 3)),
                    textcoords="offset points", fontsize=7.5, weight="bold")
    ax.scatter(val["VEC"], val["pugh_BG"], s=44, marker="s", c="#264653",
               label="Measured alloys (compressive fracture strain)", zorder=3)
    voffs = {"WMoTaNbV": (-82, 4), "MoNbTaW": (6, 5), "NbTaVW": (-70, -3), "MoNbTaV": (7, 2)}
    for _, r in val.iterrows():
        ax.annotate(f"{r['alloy']} {r['fracture_strain_pct']:.0f}%", (r["VEC"], r["pugh_BG"]),
                    xytext=voffs.get(r["alloy"], (4, -9)), textcoords="offset points",
                    fontsize=7, color="#264653")
    col = {"brittle": "#9d0208", "brittle to marginal": "#dc2f02", "ductile": "#2a9d8f"}
    clip = elem[elem["pugh_BG"] > y1]
    for _, r in elem[elem["pugh_BG"] <= y1].iterrows():
        ax.scatter(r["VEC"], r["pugh_BG"], s=60, marker="D", c=col[r["observed"]],
                   edgecolor="k", lw=0.5, zorder=5)
        ax.annotate(f"{r['alloy']} ({r['observed']})", (r["VEC"], r["pugh_BG"]), xytext=(-6, 0),
                    textcoords="offset points", fontsize=7, ha="right", va="center")
    if len(clip):
        ax.scatter([clip["VEC"].iloc[0]], [y1 - 0.04], s=60, marker="^", c=col["ductile"],
                   edgecolor="k", lw=0.5, zorder=5)
        lab = ", ".join(f"{r['alloy']} {r['pugh_BG']:.2f}" for _, r in clip.iterrows())
        ax.annotate(f"off scale: {lab} (ductile)", (clip["VEC"].iloc[0], y1 - 0.04),
                    xytext=(-6, 0), textcoords="offset points", fontsize=7, ha="right", va="center")
    ax.text(3.95, 1.80, "VEC < 4.5:\nproposed ductile\n(Sheikh 2016)", fontsize=7,
            color="#2a9d8f", va="bottom")
    ax.text(3.95, 2.93, "Pugh 'ductile' (B/G > 1.75)\napplies to the whole plot,\ntungsten included",
            fontsize=7, color="#6c757d", va="top")
    ax.set_xlim(3.9, 6.15)
    ax.set_ylim(y0, y1)
    ax.set_xlabel("Valence electron concentration (VEC)")
    ax.set_ylabel("Pugh ratio B/G (rule-of-mixtures, Hill)")
    ax.set_title("Room-temperature ductility indicators, W-Mo-Ta-Nb-V", fontsize=10)
    ax.legend(fontsize=7, loc="lower left", bbox_to_anchor=(0.0, 0.18), frameon=False)
    fig.tight_layout()
    fig.savefig(out)
    plt.close(fig)
    return out


def _f(x, n=2):
    return f"{x:.{n}f}"


GE_VALENCE = {**VALENCE, "Ru": 8}


def ge_table() -> pd.DataFrame:
    """GE Research screening data (Detor et al. 2022), repeat rows of one composition averaged."""
    d = pd.read_csv(P.DATA / "validation" / "ge_ductility.csv")
    els = [e for e in d.columns if e in GE_VALENCE]
    key = d[els].round(0).astype(int).astype(str).agg("-".join, axis=1)
    g = d.groupby(key)[[*els, "rank"]].mean().reset_index(drop=True)
    g["VEC"] = (g[els] * pd.Series(GE_VALENCE)[els]).sum(axis=1) / g[els].sum(axis=1)
    return g


def ge_test() -> dict:
    """docs/preregistration/2026-12-22-vec-ductility.md"""
    g = ge_table()
    q = g[(g["Re"] == 0) & (g["Ru"] == 0)]
    r = {"n": len(g), "n_sub": len(q), "rho": float(spearmanr(g["VEC"], g["rank"]).statistic),
         "rho_sub": float(spearmanr(q["VEC"], q["rank"]).statistic)}
    high = g[g["VEC"] >= 5.5]
    r["high_n"], r["high_ductile"] = len(high), int((high["rank"] >= 4).sum())
    low = g[g["VEC"] < 4.5]
    r["low_n"], r["low_ductile"] = len(low), int((low["rank"] >= 4).sum())
    r["pass"] = {"a": r["rho"] <= -0.5, "b": r["rho_sub"] <= -0.5, "c": r["high_ductile"] <= 0.1 * r["high_n"]}
    return r


def in_system_strain() -> pd.DataFrame:
    """Room-temperature compressive strain of every measured in-system alloy found, with the indicators."""
    from pipeline.strength_new_data import DATA, name
    d = pd.read_csv(DATA)
    d = d[(d["quantity"] == "fracture_strain") & (d["T_C"] == 25) & ~d["name"].str.startswith("estimated")].copy()
    d["alloy"] = d.apply(name, axis=1)
    comps = {a: c for a, c, *_ in MEASURED}
    rows = [{"alloy": r["alloy"], "strain": r["value"], **{e: r[e] for e in ELEMENTS}} for _, r in d.iterrows()]
    rows += [{"alloy": r["alloy"], "strain": r["fracture_strain_pct"], **{e: comps[r["alloy"]].get(e, 0) for e in ELEMENTS}}
             for _, r in validation_alloys().iterrows()]
    t = pd.DataFrame(rows).groupby("alloy").mean().reset_index()
    m = pd.DataFrame([metrics({e: r[e] for e in ELEMENTS}) for _, r in t.iterrows()])
    return pd.concat([t, m[["pugh_BG", "cauchy_GPa", "VEC"]].set_axis(["B/G", "Cauchy", "VEC"], axis=1)], axis=1)


def new_data_section() -> list[str]:
    r, t = ge_test(), in_system_strain()
    ok = lambda k: "pass" if r["pass"][k] else "**fail**"
    rho = {k: float(spearmanr(t[k], t["strain"]).statistic) for k in ("B/G", "Cauchy", "VEC")}
    old = {a for a, *_ in MEASURED}
    t9 = t[~t["alloy"].isin(old)]
    rho9 = float(spearmanr(t9["VEC"], t9["strain"]).statistic)
    g = ge_table()
    band = lambda lo, hi: g[(g["VEC"] >= lo) & (g["VEC"] < hi)]["rank"]
    shares = "; ".join(f"{lab} {int((band(*b) >= 4).sum())} of {len(band(*b))}" for lab, b in (
        ("below 4.5", (0, 4.5)), ("4.5 to 5", (4.5, 5)), ("5 to 5.5", (5, 5.5)), ("5.5 and above", (5.5, 9))))
    L = ["### Checks on data added on 2026-12-22\n",
         "**GE Research screening (pre-registered: failed).** Detor et al. (*Data in Brief* 45 (2022) 108582) squeezed "
         f"{r['n']} arc-melted Hf-Mo-Nb-Re-Ru-Ta-Ti-W-Zr alloys and ranked them 0 (brittle) to 5 (ductile). Plan: "
         "`docs/preregistration/2026-12-22-vec-ductility.md`.\n",
         "| Check | Needed | Got | |", "|---|---:|---:|---|",
         f"| VEC vs rank, all {r['n']} alloys | ρ ≤ −0.50 | {r['rho']:.2f} | {ok('a')} |",
         f"| Without Re and Ru, {r['n_sub']} alloys | ρ ≤ −0.50 | {r['rho_sub']:.2f} | {ok('b')} |",
         f"| Alloys with VEC ≥ 5.5 ranked 4 or 5 | ≤ 10 % | {r['high_ductile']} of {r['high_n']} | {ok('c')} |", "",
         f"So VEC does not order these alloys well. High-VEC alloys were rarely ductile, but most alloys in the set were not. "
         f"Ranked 4 or 5, by VEC: {shares}. Most of the set contains Re or Ru, where second phases can "
         "decide the outcome.\n",
         f"**Inside our system (exploratory).** With measurements found the same day (`strength_new_data.md`), {len(t)} "
         "W-Mo-Ta-Nb-V alloys now have a room-temperature compressive strain. Rank correlation with strain: "
         f"B/G {rho['B/G']:+.2f}, Cauchy {rho['Cauchy']:+.2f}, VEC {rho['VEC']:+.2f}, against "
         "+0.95, +0.95 and −0.89 on the first four alloys. On the nine added alloys alone, VEC gives "
         f"{rho9:+.2f}. MoNbTaV's strain is partly a minimum value (one sample did not break).\n",
         "| Alloy | Strain (%) | B/G | Cauchy (GPa) | VEC |", "|---|---:|---:|---:|---:|"]
    for _, x in t.sort_values("strain").iterrows():
        L.append(f"| {x['alloy']} | {x['strain']:.0f} | {x['B/G']:.2f} | {x['Cauchy']:.0f} | {x['VEC']:.2f} |")
    return [*L, ""]


def report() -> str:
    elem, study, val, vv = element_table(), study_table(), validation_alloys(), vec_validation()
    fin = study[study["finalist"]].set_index("alloy").loc[FINALISTS].reset_index()
    sp = study[study["single_phase_500C"]]
    rho = {k: spearmanr(val[k], val["fracture_strain_pct"]).correlation
           for k in ("pugh_BG", "cauchy_GPa", "poisson", "VEC")}
    der = element_derivatives(fin.set_index("alloy").loc["R5-1", ELEMENTS].to_dict())
    L = []
    L.append("# Room-temperature ductility screen\n")
    L.append("Code: `pipeline/ductility.py`. Elemental inputs only; nothing fitted. Elastic "
             "constants are the rule-of-mixtures single-crystal constants from "
             "`pipeline/strength_model.py` (sources there), averaged to polycrystal moduli "
             "with the Voigt-Reuss-Hill scheme for cubic crystals.\n")
    L.append("## Criteria\n")
    L.append("| Criterion | Read as ductile when | Source |\n|---|---|---|")
    L.append("| Pugh ratio B/G | > 1.75 | Pugh, *Philos. Mag.* 45 (1954) 823 |")
    L.append("| Cauchy pressure C12 − C44 | > 0 | Pettifor, *Mater. Sci. Technol.* 8 (1992) 345 |")
    L.append("| Valence electron concentration | < 4.5 (tensile elongation > 5 %) | Sheikh et al., "
             "*J. Appl. Phys.* 120 (2016) 164902; proposed tentatively from nine alloys |")
    L.append("| Rice D = γ_surf/γ_usf (110) | > 3.5 | Not computed (needs alloy DFT); published "
             "values quoted in §4 |\n")

    L.append("## 1. Check on the pure elements\n")
    L.append("| Element | B/G | Cauchy (GPa) | VEC | Observed at 25 °C | Pugh | Cauchy | VEC |")
    L.append("|---|---:|---:|---:|---|---|---|---|")
    ok = lambda pred, obs: "right" if pred == obs.startswith("ductile") else "**wrong**"
    for _, r in elem.iterrows():
        L.append(f"| {r['alloy']} | {_f(r['pugh_BG'])} | {r['cauchy_GPa']:.0f} | {r['VEC']:.0f} | "
                 f"{r['observed']} | {ok(r['pugh_ductile'], r['observed'])} | "
                 f"{ok(r['cauchy_ductile'], r['observed'])} | {ok(r['vec_ductile'], r['observed'])} |")
    L.append("\nPugh and Cauchy call every element ductile, tungsten included; VEC calls every "
             "element brittle, the ductile group-V metals included. No criterion gets all five "
             "right. Each one can only be used to say which way composition pushes, not where "
             "the line is.\n")

    L.append("## 2. Check on measured W-Mo-Ta-Nb-V alloys\n")
    L.append("Room-temperature compressive strain to failure from the MPEA dataset (Borg et al. "
             "2020); the four alloys are the strength-validation set.\n")
    L.append("| Alloy | Fracture strain (%) | Route | B/G | Poisson | Cauchy (GPa) | VEC |")
    L.append("|---|---:|---|---:|---:|---:|---:|")
    for _, r in val.sort_values("fracture_strain_pct").iterrows():
        L.append(f"| {r['alloy']} | {r['fracture_strain_pct']:.0f} | {r['process'].lower()} | "
                 f"{_f(r['pugh_BG'])} | {_f(r['poisson'],3)} | {r['cauchy_GPa']:.0f} | {_f(r['VEC'])} |")
    L.append(f"\nSpearman ρ with fracture strain (n = 4, two tied at 2 %): B/G {rho['pugh_BG']:+.2f}, "
             f"Poisson {rho['poisson']:+.2f}, Cauchy {rho['cauchy_GPa']:+.2f}, VEC {rho['VEC']:+.2f}. "
             "Inside this system all three criteria put the four alloys in the order of their "
             "fracture strain, so they work as a relative ranking here even though their "
             "absolute cut-offs fail (§1): all four lie on the 'ductile' side of Pugh and Cauchy "
             "and the 'brittle' side of VEC. The two alloys with both W and Mo fail at 2 %; "
             "dropping either W (MoNbTaV, 21 %) or Mo (NbTaVW, 12 %) gives far more strain. "
             "Four points is too few for significance.\n")

    L.append("## 3. VEC across all refractory BCC alloys in the dataset\n")
    L.append("Single-phase BCC entries made only of Ti, Zr, Hf, V, Nb, Ta, Cr, Mo, W and Re, "
             "tested at room temperature. Compression entries listed at 50 % did not fracture.\n")
    for test, name in (("T", "Tension"), ("C", "Compression")):
        v = vv[test]
        L.append(f"- **{name}** ({v['n']} entries, 'ductile' = strain > {v['cut']:.0f} %): of the "
                 f"alloys with VEC < 4.5, {v['tp']} were ductile and {v['fp']} not; of those with "
                 f"VEC ≥ 4.5, {v['fn']} were ductile and {v['tn']} not. Spearman ρ (VEC, strain) "
                 f"= {v['rho']:+.2f}.")
    c = vv["C"]["frame"]
    hi = c[c["VEC"] >= study["VEC"].min()]
    hi53 = c[c["VEC"] >= 5.3]
    L.append(f"\nLow VEC reliably goes with ductility, but VEC ≥ 4.5 does not imply brittleness: "
             "many Mo- and V-containing alloys between 4.5 and 5.25 deform 20–30 % in "
             "compression. Tensile data stop at VEC 4.67, because brittle alloys are rarely "
             "tension-tested, so the tension check says nothing about our range. The relevant "
             f"slice is compression at VEC ≥ {study['VEC'].min():.2f} (our study spans "
             f"{study['VEC'].min():.2f}–{study['VEC'].max():.2f}): {len(hi)} entries, strain "
             f"{hi['strain'].min():.0f}–{hi['strain'].max():.0f} %; above VEC 5.3, {len(hi53)} entries, "
             f"none above {hi53['strain'].max():.1f} %.\n")

    L += new_data_section()
    L.append("## 4. Published D parameter for the nearest alloys\n")
    L.append("Hu et al., *Acta Mater.* 210 (2021) 116800, Table C.1 (D predicted by their "
             "model trained on 106 SQS DFT calculations):\n")
    L.append("| Alloy | D | Their listed fracture strain (%) |\n|---|---:|---:|")
    for a, (d, s) in PUBLISHED_D.items():
        L.append(f"| {a} | {d:.3f} | {s} |")
    L.append(f"\nBoth sit well below the D > {D_DUCTILE} associated with ductility "
             "(Borges, Ritchie & Asta, *Sci. Adv.* 10 (2024) eadp7670), while their ductile "
             "Ti-Zr-Hf-Nb-Ta alloys reach about 3.5–3.8. Borges et al. also report that "
             "rule-of-mixtures D gives trends that disagree with experiment, which is why it "
             "is not computed here.\n")

    L.append(f"## 5. The {len(study)} study alloys and finalists\n")
    L.append("![Ductility map](figures/ductility_map.png)\n")
    L.append(f"All {len(study)} alloys: B/G {study['pugh_BG'].min():.2f}–{study['pugh_BG'].max():.2f}, "
             f"Cauchy {study['cauchy_GPa'].min():.0f}–{study['cauchy_GPa'].max():.0f} GPa, VEC "
             f"{study['VEC'].min():.2f}–{study['VEC'].max():.2f}. The {len(sp)} single-phase alloys: "
             f"B/G {sp['pugh_BG'].min():.2f}–{sp['pugh_BG'].max():.2f}.\n")
    L.append("| Alloy | W | Mo | Ta | Nb | V | B/G | Poisson | Cauchy (GPa) | Zener A | VEC |")
    L.append("|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
    for _, r in fin.iterrows():
        L.append(f"| {r['alloy']} | " + " | ".join(f"{r[e]:.1f}" for e in ELEMENTS) +
                 f" | {_f(r['pugh_BG'])} | {_f(r['poisson'],3)} | {r['cauchy_GPa']:.0f} | "
                 f"{_f(r['zener_A'])} | {_f(r['VEC'])} |")
    L.append("\n**Composition levers** (R5-1, +1 at.% taken proportionally from the others):\n")
    L.append("| Element | ΔB/G | ΔCauchy (GPa) | ΔVEC |\n|---|---:|---:|---:|")
    for _, r in der.iterrows():
        L.append(f"| {r['element']} | {r['d_pugh']:+.4f} | {r['d_cauchy']:+.2f} | {r['d_VEC']:+.4f} |")
    best = fin.loc[fin["cauchy_GPa"].idxmax(), "alloy"]
    L.append(f"\nNb is the strongest lever on both elastic criteria and W the weakest. This "
             "matches the thin-film VNbMoTaW result that replacing Mo with Nb raised ductility "
             f"most (Tuhser et al. 2025, literature notes C23). Among the finalists {best} "
             "(35 % Nb, least W) ranks first on Cauchy pressure and Pugh ratio, and the W-rich "
             "R5-1 and R5-2 last.\n")

    L.append("## Conclusions\n")
    r54 = fin.set_index("alloy").loc["R5-4"]
    others = fin[fin["alloy"] != "R5-4"]
    L.append("- **Expect the finalists to be brittle at room temperature, R5-1, R5-2, R5-13 and "
             f"T6 most of all.** Their VEC ({others['VEC'].min():.2f}–{others['VEC'].max():.2f}) "
             "is above both measured W+Mo alloys (5.40–5.50, 2 % compressive strain), and the "
             "published D values for those two alloys are far below the ductile range. "
             f"No dataset alloy above VEC 5.3 exceeds {hi53['strain'].max():.1f} % compressive strain.\n"
             f"- **R5-4 is the exception worth testing.** At VEC {r54['VEC']:.2f} and B/G "
             f"{r54['pugh_BG']:.2f} it sits next to NbTaVW and MoNbTaV (VEC 5.25, 12–21 %), "
             "the most deformable measured alloys in the system; it also has the least W.\n"
             "- **Pugh and Cauchy carry no absolute information here** (they call pure tungsten "
             "ductile); they and VEC are used only as relative rankings, which do order the "
             "four measured alloys correctly.\n"
             "- **Trade-off:** Nb raises the ductility indicators most and W lowers them most, "
             "while W and Ta raise solidus and strength (sensitivity.md, strength_model.md). "
             "R5-1, strongest and highest-melting, is the worst on ductility.\n"
             "- **What would settle it:** DFT (SQS) D for R5-4 and R5-1, or compression tests.\n")
    L.append("## Caveats\n")
    L.append("- Rule-of-mixtures elastic constants ignore alloying effects (see strength_model.md "
             "caveats); DFT C44 for MoNbTaVW is much lower than the rule of mixtures.\n"
             "- Measured strains are compressive, mostly as-cast, and sensitive to oxygen, "
             "grain size and casting defects; the MPEA 'Elongation' column mixes fracture and "
             "total strain.\n"
             "- The element verdicts are for ordinary-purity recrystallised metal; Mo is "
             "borderline at room temperature.\n")
    return "\n".join(L)


def main() -> None:
    study = study_table()
    study.to_csv(P.CALPHAD / "ductility.csv", index=False)
    figure(study, element_table(), validation_alloys())
    (P.REPORTS / "ductility.md").write_text(report())
    print((P.REPORTS / "ductility.md").read_text())


if __name__ == "__main__":
    main()
