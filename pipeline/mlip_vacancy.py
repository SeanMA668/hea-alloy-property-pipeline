#!/usr/bin/env python3
"""
mlip_vacancy.py - Vacancy formation energies with MACE-MPA-0, for composition-resolved
diffusion in the creep model (creep.py assumes Q = 17 R Tm, i.e. diffusion set by the solidus).

Step 1, validation on the five pure bcc metals (4x4x4 cubic cell, 128 sites, as the reference):
  E_v = E(N-1, relaxed) - (N-1)/N * E(N)          lattice relaxed with MACE, cell fixed with the vacancy
  Reference: Ma & Dudarev, Phys. Rev. Materials 3, 013605 (2019), Table IV, VASP-PBE, 128-site cell
  (MACE-MPA-0 is trained on PBE data, so PBE is the like-for-like comparison). Experiment
  (Schultz & Ehrhart, Landolt-Boernstein III/25, as listed by Korhonen et al., PRB 51, 9526 (1995))
  is shown for context only.

  PASS CRITERION (fixed before any vacancy was computed, 2026-12-19):
    (a) |E_v(MACE) - E_v(PBE)| <= 0.30 eV for every element, and
    (b) spread of the signed errors (max - min over the five elements) <= 0.30 eV.
  (b) matters most: the creep use is a ranking of alloys, so a uniform offset cancels, but an
  element-dependent error does not. 0.30 eV is about 10 % of E_v and about 2 kT at 1300 C.
  If either fails, alloy vacancy energies are not computed.

Step 2 (only if step 1 passes): E_v distribution in 128-site icet SQS cells of the alloys.
  E_v,i = E(N-1, site i removed, relaxed) - E(N) + mu_X(i)
  With the "average atom" convention mu_X = E(N)/N for every species. The
  concentration-weighted mean over sites does not depend on how mu is split between species
  (as long as sum_X c_X mu_X = E(N)/N), so that mean is the number used for the creep check.

Usage: python -m pipeline.mlip_vacancy --pure
       python -m pipeline.mlip_vacancy --alloy [--sites=N] [--seed=S] ALLOY [ALLOY ...]
       python -m pipeline.mlip_vacancy            (report from committed CSVs)
"""
from __future__ import annotations

import sys
import warnings

import numpy as np
import pandas as pd

from pipeline import paths as P
from pipeline.mlip_planar import DFT_A, MODEL
from pipeline.strength_model import ELEMENTS

PURE_OUT = P.DATA / "mlip" / "vacancy_pure.csv"
ALLOY_OUT = P.DATA / "mlip" / "vacancy_alloy.csv"
K_B_EV = 8.617333262e-5

PBE_EV = {"V": 2.036, "Nb": 2.646, "Ta": 2.864, "Mo": 2.787, "W": 3.223}   # Ma & Dudarev 2019, Table IV
EXP_EV = {"V": "2.2", "Nb": "2.6", "Ta": "2.8", "Mo": "~3.0", "W": "3.6-4.1"}
TOL_ABS, TOL_SPREAD = 0.30, 0.30
MELT_K = {"W": 3695, "Mo": 2896, "Ta": 3290, "Nb": 2750, "V": 2183}


def passes(mace: dict, ref: dict = PBE_EV, tol_abs=TOL_ABS, tol_spread=TOL_SPREAD):
    """Pre-registered criterion. Returns (passed, max |error|, spread of signed errors)."""
    err = np.array([mace[e] - ref[e] for e in ref])
    mx, spread = float(np.abs(err).max()), float(err.max() - err.min())
    return bool(mx <= tol_abs and spread <= tol_spread), mx, spread


def vacancy_energy(e_perfect: float, e_defect: float, n: int, mu: float | None = None) -> float:
    """E_v with mu = E(N)/N (pure metal, or alloy 'average atom') unless mu is given."""
    mu = e_perfect / n if mu is None else mu
    return e_defect - e_perfect + mu


def weighted_mean(df: pd.DataFrame) -> float:
    """Concentration-weighted mean E_v: mean per species, weighted by the cell's site counts."""
    w = df.groupby("removed")["n_species"].first()
    m = df.groupby("removed")["Ev_eV"].mean()
    return float((m * w).sum() / w.sum())


def _relax(atoms, calc, fmax=0.005, steps=1000):
    from ase.optimize import FIRE
    atoms.calc = calc
    FIRE(atoms, logfile=None).run(fmax=fmax, steps=steps)
    return atoms.get_potential_energy()


def pure(el, calc, reps=4):
    from ase.build import bulk
    from ase.filters import FrechetCellFilter
    from ase.optimize import BFGS
    at = bulk(el, "bcc", a=DFT_A[el], cubic=True)
    at.calc = calc
    BFGS(FrechetCellFilter(at), logfile=None).run(fmax=1e-4, steps=200)
    a = float(at.cell.lengths()[0])
    sc = bulk(el, "bcc", a=a, cubic=True).repeat(reps)
    n = len(sc)
    sc.calc = calc
    e0 = sc.get_potential_energy()
    d = sc.copy()
    del d[0]
    e1 = _relax(d, calc)
    ev = vacancy_energy(e0, e1, n)
    return {"element": el, "a_mace": a, "n_sites": n, "Ev_eV": ev, "Ev_pbe_eV": PBE_EV[el],
            "Ev_exp_eV": EXP_EV[el], "model": MODEL}


def sqs_bulk(comp, a, reps=4, seed=1):
    from ase.build import bulk
    from icet import ClusterSpace
    from icet.tools.structure_generation import generate_sqs_from_supercells
    present = [e for e in ELEMENTS if comp.get(e, 0) > 0]
    prim = bulk("W", "bcc", a=a)
    sc = bulk("W", "bcc", a=a, cubic=True).repeat(reps)
    n = len(sc)
    frac = np.array([comp[e] for e in present], float)
    frac /= frac.sum()
    counts = np.floor(frac * n).astype(int)
    for i in np.argsort(-(frac * n - counts))[: n - counts.sum()]:
        counts[i] += 1
    cs = ClusterSpace(prim, cutoffs=[6.0, 4.6], chemical_symbols=[present])
    sqs = generate_sqs_from_supercells(cs, supercells=[sc],
                                       target_concentrations={e: c / n for e, c in zip(present, counts)},
                                       n_steps=20000, random_seed=seed)
    return sqs, dict(zip(present, counts.tolist()))


def pick_sites(symbols, n_sites, seed=1):
    """Sites to vacate: species in proportion to concentration (at least two of each)."""
    rng = np.random.default_rng(seed)
    symbols = np.asarray(symbols)
    species, cnt = np.unique(symbols, return_counts=True)
    k = np.maximum(2, np.round(n_sites * cnt / cnt.sum()).astype(int))
    out = []
    for s, kk in zip(species, k):
        idx = np.where(symbols == s)[0]
        out += rng.choice(idx, min(kk, len(idx)), replace=False).tolist()
    return sorted(out)


def alloy(name, calc, n_sites=16, seed=1):
    from ase.filters import FrechetCellFilter
    from ase.optimize import FIRE

    from pipeline.mlip_alloy_d import _vegard_a, composition
    warnings.filterwarnings("ignore")
    comp = composition(name)
    sqs, counts = sqs_bulk(comp, _vegard_a(comp), seed=seed)
    sqs.calc = calc
    FIRE(FrechetCellFilter(sqs, hydrostatic_strain=True), logfile=None).run(fmax=0.005, steps=500)
    sqs = sqs.copy()
    e0 = _relax(sqs, calc)
    n = len(sqs)
    a = (sqs.get_volume() / n * 2) ** (1 / 3)
    rows = []
    for i in pick_sites(sqs.get_chemical_symbols(), n_sites, seed):
        d = sqs.copy()
        sym = d[i].symbol
        del d[i]
        e1 = _relax(d, calc)
        rows.append({"alloy": name, "seed": seed, "site": i, "removed": sym,
                     "n_species": counts[sym], "a_mace": a, "n_sites": n,
                     "E_bulk_eV": e0, "E_def_eV": e1, "Ev_eV": vacancy_energy(e0, e1, n),
                     "model": MODEL})
        print(rows[-1], flush=True)
        _save_alloy(rows, name, seed)
    return rows


def _save_alloy(rows, name, seed):
    old = pd.read_csv(ALLOY_OUT) if ALLOY_OUT.exists() else pd.DataFrame()
    if len(old):
        old = old[~((old["alloy"] == name) & (old["seed"] == seed))]
    pd.concat([old, pd.DataFrame(rows)]).to_csv(ALLOY_OUT, index=False)


def report() -> str:
    L = ["# Vacancy formation energies (MACE-MPA-0)\n",
         "Code: `pipeline/mlip_vacancy.py`. Purpose: test whether composition-resolved vacancy "
         "energetics would change the creep ranking in `creep.md`, which sets the diffusion "
         "activation energy from the solidus alone (Q = 17·R·Tm).\n",
         "## Step 1: pure-metal check\n",
         "Method: 4×4×4 cubic cell (128 sites), lattice relaxed with MACE, one vacancy, positions "
         "relaxed at fixed cell (FIRE, fmax 0.005 eV/Å); E_v = E(N−1) − (N−1)/N·E(N). Reference: "
         "Ma & Dudarev, *Phys. Rev. Materials* 3, 013605 (2019), Table IV (VASP-PBE, same cell "
         "size). MACE-MPA-0 is fitted to PBE data, so PBE is the like-for-like comparison; "
         "experiment (Schultz & Ehrhart, Landolt–Börnstein III/25, as listed by Korhonen et al., "
         "*PRB* 51, 9526 (1995)) is shown for context.\n",
         f"**Pass criterion, fixed before computing:** |MACE − PBE| ≤ {TOL_ABS:.2f} eV for every "
         f"element, and spread of the signed errors ≤ {TOL_SPREAD:.2f} eV (a uniform offset "
         "cancels in an alloy ranking; an element-dependent one does not).\n"]
    if not PURE_OUT.exists():
        return "\n".join(L + ["Not computed yet.\n"])
    p = pd.read_csv(PURE_OUT).set_index("element").loc[[e for e in ELEMENTS]]
    L += ["| Element | a MACE (Å) | E_v MACE (eV) | E_v PBE (eV) | Error (eV) | Error (%) | E_v exp. (eV) |",
          "|---|---:|---:|---:|---:|---:|---|"]
    for el, r in p.iterrows():
        err = r["Ev_eV"] - r["Ev_pbe_eV"]
        L.append(f"| {el} | {r['a_mace']:.3f} | {r['Ev_eV']:.2f} | {r['Ev_pbe_eV']:.2f} | "
                 f"{err:+.2f} | {100 * err / r['Ev_pbe_eV']:+.0f} | {r['Ev_exp_eV']} |")
    ok, mx, spread = passes(p["Ev_eV"].to_dict())
    from scipy.stats import spearmanr
    rho = spearmanr(p["Ev_eV"], p["Ev_pbe_eV"]).statistic
    L.append(f"\nLargest |error| {mx:.2f} eV; spread of signed errors {spread:.2f} eV; "
             f"Spearman ρ with PBE {rho:.2f}. **Verdict: {'PASS' if ok else 'FAIL'}.**\n")
    if not ok:
        err = (p["Ev_eV"] - p["Ev_pbe_eV"])
        bad = [f"{e} ({err[e]:+.2f} eV)" for e in err.index if abs(err[e]) > TOL_ABS]
        rest = err.drop([e for e in err.index if abs(err[e]) > TOL_ABS])
        L.append(f"Elements outside ±{TOL_ABS:.2f} eV: {', '.join(bad) or 'none'}. Without them the "
                 f"spread of signed errors is {rest.max() - rest.min():.2f} eV "
                 f"({rest.idxmax()} {rest.max():+.2f}, {rest.idxmin()} {rest.min():+.2f}). The sign "
                 "pattern matters for the intended use: MACE raises E_v for the group-6 metals "
                 "(W, Mo) and lowers it for Ta and Nb, which would exaggerate exactly the "
                 "W-rich (R5-1) versus Nb/Ta-rich (R5-4) difference the creep check is about.\n")
        L.append("V is the largest miss, and MACE's V value is also about 0.5 eV above the "
                 "experimental ~2.2 eV, so the failure is not an artefact of the choice of reference. "
                 "The criterion was fixed in advance and is applied as stated.\n")
        L += ["The potential does not meet the criterion, so alloy vacancy energies were not "
              "computed and the creep model is left as it is (Q from the solidus). A "
              "composition-resolved diffusion model needs DFT vacancy data or a potential "
              "validated on defects.\n"]
        return "\n".join(L)
    if not ALLOY_OUT.exists():
        return "\n".join(L + ["## Step 2: alloys\n", "Not computed yet.\n"])
    a = pd.read_csv(ALLOY_OUT)
    st = pd.read_csv(P.CALPHAD / "study_results.csv").set_index("alloy")
    L += ["## Step 2: alloy SQS cells\n",
          "128-site icet SQS cell per alloy (seed given), lattice and positions relaxed; vacancies "
          "on sites chosen in proportion to concentration (at least two per species). "
          "Per-species means use the average-atom convention μ = E(N)/N; the "
          "concentration-weighted mean does not depend on that convention.\n",
          "| Alloy | Seed | Sites | E_v weighted mean (eV) | sd over sites | min–max | Solidus (K) | E_v / (k·Tm) |",
          "|---|---:|---:|---:|---:|---:|---:|---:|"]
    summ = {}
    for (al_, sd_), g in a.groupby(["alloy", "seed"]):
        m = weighted_mean(g)
        tm = st.loc[al_, "solidus_C"] + 273.15
        summ.setdefault(al_, []).append((m, tm, g))
        L.append(f"| {al_} | {sd_} | {len(g)} | {m:.2f} | {g['Ev_eV'].std():.2f} | "
                 f"{g['Ev_eV'].min():.2f}–{g['Ev_eV'].max():.2f} | {tm:.0f} | {m / (K_B_EV * tm):.1f} |")
    L += ["", "| Alloy | Removed | Sites | Mean E_v (eV, μ = E/N) | min–max |", "|---|---|---:|---:|---:|"]
    for al_, g in a.groupby("alloy"):
        for s, h in g.groupby("removed"):
            L.append(f"| {al_} | {s} | {len(h)} | {h['Ev_eV'].mean():.2f} | "
                     f"{h['Ev_eV'].min():.2f}–{h['Ev_eV'].max():.2f} |")
    ratio_p = (p["Ev_eV"] / (K_B_EV * pd.Series(MELT_K))).loc[ELEMENTS]
    L += ["", f"Pure metals with MACE: E_v/(k·Tm) = {ratio_p.min():.1f}–{ratio_p.max():.1f} "
          f"(mean {ratio_p.mean():.1f}).\n"]
    if {"R5-1", "R5-4"} <= set(summ):
        m1 = np.mean([x[0] for x in summ["R5-1"]])
        t1 = summ["R5-1"][0][1]
        m4 = np.mean([x[0] for x in summ["R5-4"]])
        t4 = summ["R5-4"][0][1]
        g1 = pd.concat([x[2] for x in summ["R5-1"]])
        g4 = pd.concat([x[2] for x in summ["R5-4"]])
        se = np.sqrt(g1["Ev_eV"].var() / len(g1) + g4["Ev_eV"].var() / len(g4))
        # creep model: Q proportional to Tm. If instead Q scales with E_v, Q4' = Q1 * m4/m1.
        q1 = 17 * 8.314462618 * t1
        q4_tm = 17 * 8.314462618 * t4
        q4_ev = q1 * m4 / m1
        T = 1300 + 273.15
        fac = np.exp((q4_ev - q4_tm) / (8.314462618 * T))
        L += ["## Does the creep ranking need correcting?\n",
              f"- Solidus ratio R5-1/R5-4 = {t1 / t4:.3f}; MACE vacancy-energy ratio = {m1 / m4:.3f} "
              f"(difference of means {m1 - m4:+.2f} ± {se:.2f} eV, standard error over sites).",
              f"- creep.py uses Q = 17·R·Tm: R5-4 {q4_tm / 1e3:.0f} kJ/mol vs R5-1 {q1 / 1e3:.0f}. "
              f"If Q instead scaled with the MACE vacancy energy, R5-4 would have "
              f"Q = {q4_ev / 1e3:.0f} kJ/mol, which changes its creep rate at 1300 °C by "
              f"{fac:.2g}× (rate relative to R5-1 divided by {fac:.2g}).",
              ]
    return "\n".join(L)


def _main():
    from pipeline.mlip_planar import _calc
    args = [x for x in sys.argv[1:] if not x.startswith("--")]
    opt = dict(x[2:].split("=", 1) for x in sys.argv[1:] if x.startswith("--") and "=" in x)
    if "--pure" in sys.argv:
        calc = _calc()
        rows = []
        for el in args or ELEMENTS:
            rows.append(pure(el, calc))
            print(rows[-1], flush=True)
            old = pd.read_csv(PURE_OUT) if PURE_OUT.exists() else pd.DataFrame()
            old = old[old["element"] != el] if len(old) else old
            pd.concat([old, pd.DataFrame([rows[-1]])]).to_csv(PURE_OUT, index=False)
    if "--alloy" in sys.argv:
        ok, *_ = passes(pd.read_csv(PURE_OUT).set_index("element")["Ev_eV"].to_dict())
        if not ok:
            sys.exit("pure-metal check failed; alloy vacancies not computed (see report)")
        calc = _calc()
        seed = int(opt.get("seed", 1))
        for name in args:
            alloy(name, calc, n_sites=int(opt.get("sites", 16)), seed=seed)
    txt = report()
    (P.REPORTS / "mlip_vacancy.md").write_text(txt)
    print(txt)


if __name__ == "__main__":
    _main()
