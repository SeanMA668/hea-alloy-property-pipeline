#!/usr/bin/env python3
"""
creep.py - Physics-based ranking of power-law (dislocation-climb) creep resistance.

Mukherjee-Bird-Dorn equation:
    eps_dot = A * D * G * b / (k T) * (sigma / G)^n,     D = D0 exp(-Q / (R T))
Inputs, none fitted to creep data:
  Tm  - Thermo-Calc solidus (measured study alloys) or the solidus GP (new compositions);
        the solidus is used because diffusion speeds up as the solid nears melting.
  Q   - lattice-diffusion activation energy, Q = R Tm (16 + V) with Engel-Brewer valence
        V = 1 for bcc (Cahoon & Sherby, Metall. Trans. A 23 (1992) 2491,
        doi:10.1007/BF02658053), i.e. Q = 17 R Tm.
  G   - shear modulus sqrt(C44 (C11-C12)/2) from rule-of-mixtures Cij (strength_model.py;
        within 2 % of the Hill average for the finalists), softened with
        temperature as G(T) = G0 [1 - kappa (T - 300)/Tm], kappa = 0.5 (assumption, varied).
  b   - Burgers vector from Vegard lattice parameter.
  n   - stress exponent 4 (Nb45Ta25Ti15Hf15 measured 4.1, Sahragard-Monfared et al.).
        Equiatomic VNbMoTaW shows n ~ 1 at 130-390 MPa (lowest stress tested 130 MPa) and n ~ 4
        only at 390-520 MPa,
        1123-1173 K (Shen et al., J. Mater. Res. Technol. 24 (2023) 4796; abstract), so n = 1
        is included in the sensitivity check.
A and D0 are not known for these alloys, so results are relative to a reference alloy
(R5-1): rate ratio at fixed stress, and creep-strength ratio (stress for the same rate).
Diffusion in HEAs may be sluggish and is not composition-resolved here; no mobility database
(MOBHEA) is available. This is a ranking, not a creep-life prediction.

Usage: python -m pipeline.creep
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

from pipeline import paths as P
from pipeline.strength_model import ELEMENTS, descriptors

R = 8.314462618
K_B = 1.380649e-23
REF = "R5-1"
T_C = (1100, 1300, 1500)
N_DEFAULT, KAPPA_DEFAULT, SIGMA_MPA = 4.0, 0.5, 100.0


def activation_energy(Tm_K: float | np.ndarray) -> np.ndarray:
    return 17.0 * R * np.asarray(Tm_K, float)       # J/mol


def _G_b(comp, T_K, Tm_K, kappa):
    d = descriptors(comp)
    G = d["mu_GPa"] * 1e9 * (1.0 - kappa * (T_K - 300.0) / Tm_K)
    return G, d["b_A"] * 1e-10


def log_rate(comp: dict, Tm_K: float, T_K: float, sigma_MPa: float = SIGMA_MPA,
             n: float = N_DEFAULT, kappa: float = KAPPA_DEFAULT) -> float:
    """ln(eps_dot) up to the unknown constant ln(A D0)."""
    G, b = _G_b(comp, T_K, Tm_K, kappa)
    return (-activation_energy(Tm_K) / (R * T_K) + np.log(G * b / (K_B * T_K))
            + n * np.log(sigma_MPa * 1e6 / G))


def log_creep_strength(comp: dict, Tm_K: float, T_K: float, n: float = N_DEFAULT,
                       kappa: float = KAPPA_DEFAULT) -> float:
    """ln(stress for a fixed creep rate), up to a constant: solve the equation for sigma."""
    G, b = _G_b(comp, T_K, Tm_K, kappa)
    return np.log(G) + (activation_energy(Tm_K) / (R * T_K) - np.log(G * b / (K_B * T_K))) / n


def table(n: float = N_DEFAULT, kappa: float = KAPPA_DEFAULT) -> pd.DataFrame:
    d = pd.read_csv(P.CALPHAD / "study_results.csv")
    d = d[d["single_phase_500C"]].reset_index(drop=True)
    comps = [{e: r[e] for e in ELEMENTS} for _, r in d.iterrows()]
    Tm = d["solidus_C"].to_numpy() + 273.15
    out = d[["alloy"] + ELEMENTS + ["solidus_C"]].copy()
    out["Q_kJmol"] = activation_energy(Tm) / 1e3
    iref = int(np.where(d["alloy"] == REF)[0][0])
    for Tc in T_C:
        T = Tc + 273.15
        lr = np.array([log_rate(c, m, T, n=n, kappa=kappa) for c, m in zip(comps, Tm)])
        ls = np.array([log_creep_strength(c, m, T, n=n, kappa=kappa) for c, m in zip(comps, Tm)])
        out[f"rate_rel_{Tc}C"] = np.exp(lr - lr[iref])
        out[f"strength_rel_{Tc}C"] = np.exp(ls - ls[iref])
    out["G_GPa"] = [descriptors(c)["mu_GPa"] for c in comps]
    return out


def sensitivity() -> pd.DataFrame:
    """Does the ranking at 1300 C survive changes to n and kappa?"""
    base = table()["strength_rel_1300C"]
    rows = []
    for n in (1.0, 3.0, 4.0, 5.0):
        for kappa in (0.3, 0.5, 0.7):
            s = table(n, kappa)["strength_rel_1300C"]
            rows.append({"n": n, "kappa": kappa, "rho_vs_base": spearmanr(base, s).statistic,
                         "spread": s.max() / s.min()})
    return pd.DataFrame(rows)


def figure(t, out=None):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    out = out or P.FIGURES / "creep_ranking.png"
    fig, ax = plt.subplots(figsize=(6.8, 4.6), dpi=150)
    ax.scatter(t["solidus_C"], t["strength_rel_1300C"], c=t["G_GPa"], cmap="viridis", s=36,
               edgecolor="k", lw=0.4)
    sm = plt.cm.ScalarMappable(cmap="viridis",
                               norm=plt.Normalize(t["G_GPa"].min(), t["G_GPa"].max()))
    fig.colorbar(sm, ax=ax, label="Shear modulus G (GPa, rule of mixtures)")
    for _, r in t[t["alloy"].isin(["R5-1", "R5-2", "R5-13", "R5-4", "T6"])].iterrows():
        ax.annotate(r["alloy"], (r["solidus_C"], r["strength_rel_1300C"]), xytext=(4, 3),
                    textcoords="offset points", fontsize=7.5, weight="bold")
    ax.set_yscale("log")
    ax.set_xlabel("Solidus (°C, Thermo-Calc)")
    ax.set_ylabel(f"Creep strength at 1300 °C relative to {REF}")
    ax.set_title(f"Power-law creep ranking, {len(t)} single-phase alloys", fontsize=10)
    fig.tight_layout()
    fig.savefig(out)
    plt.close(fig)
    return out


def q_check() -> tuple[float, float, float]:
    """17 R Tm (kJ/mol) for equiatomic WMoTaNbV and its excess (%) over the top and bottom of
    the measured high-temperature range, 307-373 kJ/mol (Shen et al. 2023, abstract)."""
    d = pd.read_csv(P.CALPHAD / "study_results.csv").set_index("alloy")
    q = float(activation_energy(d.loc["#5", "solidus_C"] + 273.15)) / 1e3
    return q, 100 * (q / 373 - 1), 100 * (q / 307 - 1)


def report() -> str:
    t = table()
    q5, q_lo, q_hi = q_check()
    s = sensitivity()
    t.to_csv(P.CALPHAD / "creep_ranking.csv", index=False)
    figure(t)
    rho_sol = spearmanr(t["solidus_C"], t["strength_rel_1300C"]).statistic
    resid = np.log(t["strength_rel_1300C"]) - np.polyval(
        np.polyfit(t["solidus_C"], np.log(t["strength_rel_1300C"]), 1), t["solidus_C"])
    rho_G = spearmanr(resid, t["G_GPa"]).statistic
    top = t.sort_values("strength_rel_1300C", ascending=False)
    fin = t[t["alloy"].isin(["R5-1", "R5-2", "R5-13", "R5-4", "T6"])].sort_values(
        "strength_rel_1300C", ascending=False)
    L = ["# Creep-resistance ranking (power-law creep)\n",
         "Code: `pipeline/creep.py`. Mukherjee–Bird–Dorn power law, "
         "ε̇ = A·D·G·b/(kT)·(σ/G)^n with D = D0·exp(−Q/RT). Inputs are physical, none fitted "
         "to creep data:\n",
         "- **Tm**: Thermo-Calc solidus.",
         "- **Q = R·Tm·(16 + V)**, Engel–Brewer valence V = 1 for bcc, so Q = 17·R·Tm "
         "(Cahoon & Sherby, *Metall. Trans. A* 23 (1992) 2491, doi:10.1007/BF02658053).",
         "- **G, b**: shear modulus √(C44·(C11 − C12)/2) from rule-of-mixtures elastic constants "
         "(within 2 % of the Hill average for the finalists) and Vegard Burgers vector "
         "(`strength_model.py`); G(T) = G0[1 − κ(T − 300)/Tm], κ = 0.5 (assumption).",
         "- **n = 4**: Nb45Ta25Ti15Hf15 measured n = 4.1 in vacuum tensile creep "
         "(Sahragard-Monfared et al.). The only W-Mo-Ta-Nb-V creep study (equiatomic VNbMoTaW, "
         "Shen et al., *J. Mater. Res. Technol.* 24 (2023) 4796; abstract only) found n ≈ 1 at "
         "130–390 MPa (lowest stress tested; 100 MPa is slightly below it) and n ≈ 4 only at 390–520 MPa and 1123–1173 K, so n = 1 is in the "
         "sensitivity table below.\n",
         f"A and D0 are unknown for these alloys, so everything is relative to {REF}: the creep "
         f"**rate** at the same stress ({SIGMA_MPA:.0f} MPa) and the **creep strength**, the "
         "stress that gives the same rate. Diffusion is treated as a function of the solidus only; "
         "composition-specific (sluggish) diffusion is not modelled, because no HEA mobility "
         "database is available.\n",
         "## Finalists\n",
         "| Alloy | Solidus (°C) | Q (kJ/mol) | G (GPa) | Creep strength vs R5-1, 1100 / 1300 / 1500 °C | Creep rate vs R5-1 at 1300 °C, 100 MPa |",
         "|---|---:|---:|---:|---|---:|"]
    for _, r in fin.iterrows():
        L.append(f"| {r['alloy']} | {r['solidus_C']:.0f} | {r['Q_kJmol']:.0f} | {r['G_GPa']:.0f} | "
                 f"{r['strength_rel_1100C']:.2f} / {r['strength_rel_1300C']:.2f} / {r['strength_rel_1500C']:.2f} | "
                 f"{r['rate_rel_1300C']:.1f}× |")
    L += ["", f"## Top 5 of the {len(t)} single-phase alloys at 1300 °C\n",
          "| Alloy | W | Mo | Ta | Nb | V | Solidus (°C) | Creep strength vs R5-1 |",
          "|---|---:|---:|---:|---:|---:|---:|---:|"]
    for _, r in top.head(5).iterrows():
        L.append(f"| {r['alloy']} | " + " | ".join(f"{r[e]:.1f}" for e in ELEMENTS) +
                 f" | {r['solidus_C']:.0f} | {r['strength_rel_1300C']:.2f} |")
    L += ["", "![Creep ranking](figures/creep_ranking.png)\n",
          "## What drives the ranking\n",
          f"- Creep strength follows the solidus almost exactly (Spearman ρ = {rho_sol:.2f} across "
          f"the {len(t)} alloys), because Q scales with Tm and enters an exponential: 100 °C of solidus "
          f"changes the creep rate at 1300 °C by about {np.exp(17 * 100 / 1573.15):.0f}×.",
          f"- After removing the solidus trend, the remainder tracks the shear modulus "
          f"(ρ = {rho_G:.2f}): at equal solidus, stiffer alloys creep slower.",
          "- So, within this model, adding creep to the optimizer would mostly duplicate the "
          "solidus objective. Real creep differences beyond this (sluggish diffusion, solute drag, "
          "grain size, oxidation) need experiments or diffusion data.\n",
          "## Sensitivity (ranking at 1300 °C)\n",
          "| n | κ | Spearman ρ vs base case | Max/min creep strength |",
          "|---:|---:|---:|---:|"]
    for _, r in s.iterrows():
        L.append(f"| {r['n']:.0f} | {r['kappa']:.1f} | {r['rho_vs_base']:.3f} | {r['spread']:.2f} |")
    s1 = s[s["n"] == 1.0]
    L += ["", f"The ranking barely moves with n or κ (lowest ρ = {s['rho_vs_base'].min():.3f}); "
          "only the size of the differences changes. With n = 1 (diffusional or viscous creep, "
          f"the low-stress regime seen in VNbMoTaW) ρ ≥ {s1['rho_vs_base'].min():.3f}, but the "
          f"max/min spread grows to {s1['spread'].max():.0f}×, because the stress no longer "
          "absorbs the diffusion difference. The n = 1 case is still a power-law-form ranking; "
          "true Coble/Nabarro-Herring creep would also depend on grain size, which is not "
          "modelled.\n",
          "## Caveats\n",
          "- Ranking only; no absolute creep rates or rupture lives (A and D0 unknown).",
          f"- The one like-for-like check of Q: 17·R·Tm gives {q5:.0f} kJ/mol for equiatomic WMoTaNbV, "
          f"{q_lo:.0f}–{q_hi:.0f} % above the 307–373 kJ/mol measured for VNbMoTaW at high temperature "
          "(Shen et al. 2023, abstract only; `docs/research/run-2026-12-19`).",
          "- The study behind n = 4.1 attributes it to screw dislocations and cross-kinks, not climb, so "
          "it supports the exponent used here but not the climb picture.",
          "- Power-law creep applies above roughly half the melting point; at lower temperatures "
          "glide-controlled creep (for example the Rao–Suzuki screw-dislocation model, Scripta "
          "Mater. 265 (2025)) would be the right physics and is not included.",
          "- Uses the solidus, so it inherits the Thermo-Calc (TCHEA6) solidus uncertainty; "
          "grain size, oxidation and microstructure are ignored.",
          "- Composition-resolved vacancy energetics were attempted with MACE-MPA-0 and dropped: "
          "the potential failed its pre-registered pure-metal check (V +0.68 eV vs PBE; "
          "`mlip_vacancy.md`), so Q stays tied to the solidus.\n"]
    return "\n".join(L)


def main() -> None:
    txt = report()
    (P.REPORTS / "creep.md").write_text(txt)
    print(txt)


if __name__ == "__main__":
    main()
