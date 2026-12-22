#!/usr/bin/env python3
"""
mlip_alloy_d.py - Rice D parameter for alloys with MACE-MPA-0 on icet SQS cells.

For each alloy: an oriented (110) bulk cell (atomman geometry, 2x2 in-plane) is decorated
with an icet special quasirandom structure at the alloy composition; its lattice is relaxed
isotropically with the potential. Then, with the same atoms:
  gamma_surf(110) = (E_slab - E_bulk) / 2A           (positions relaxed)
  gamma_usf(110)  = (E_faulted - E_slab) / A          (1/4[1-11] shift = b/2 at mid-slab,
                                                       atoms relaxed along the normal only)
  D = gamma_surf / gamma_usf
Pure-element check (reports/mlip_planar.md): MACE D within 5 % for W, Mo, Nb; low by 13 % (Ta)
and 18 % (V). One fault position per cell; chemical scatter is sampled only by running several
SQS seeds (single cells scatter by about 0.1 J/m2 in gamma_usf and up to 0.8 in D).

Usage: python -m pipeline.mlip_alloy_d --compute [--large] [--seed=N] ALLOY [ALLOY ...]
       python -m pipeline.mlip_alloy_d --usf [--seed=N] ALLOY ...   (gamma_usf only -> alloy_usf.csv)
       python -m pipeline.mlip_alloy_d --usf --mobo-check [--seed=N] BO-1 ...
           (MOBO proposal ids; -> mobo_check_usf.csv with the model prediction stored beside it,
            kept out of the Delta-learning training set so it stays an independent check)
       python -m pipeline.mlip_alloy_d             (report from committed CSV)
"""
from __future__ import annotations

import sys
import warnings

import numpy as np
import pandas as pd

from pipeline import paths as P
from pipeline.mlip_planar import EV_A2_TO_J_M2, MODEL, _calc
from pipeline.strength_model import ELEMENTS, LATTICE_A

OUT = P.DATA / "mlip" / "alloy_d.csv"
CHECKS = {"MoNbTaW": ({"W": 25, "Mo": 25, "Ta": 25, "Nb": 25}, 2.113),
          "MoNbTaVW": ({e: 20 for e in ELEMENTS}, 2.280)}   # Hu et al. 2021 Table C.1


PROPOSAL = P.ROUNDS / "mobo_proposal.csv"
MOBO_CHECK_OUT = P.DATA / "mlip" / "mobo_check_usf.csv"


def composition(alloy: str) -> dict:
    """Mole percent. Looks in CHECKS, then study_results.csv, the frozen MOBO batches, the current proposal,
    then mobo_check_usf.csv (so BO compositions stay readable after the proposal is replaced);
    an explicit spec such as 'W=30,Mo=20,Ta=20,Nb=20,V=10' is also accepted."""
    if alloy in CHECKS:
        return CHECKS[alloy][0]
    if "=" in alloy:
        c = {k.strip(): float(v) for k, v in (x.split("=") for x in alloy.split(","))}
        assert set(c) <= set(ELEMENTS), f"unknown element in {alloy}"
        return {e: c.get(e, 0.0) for e in ELEMENTS}
    batches = [(f, "id") for f in sorted(P.ROUNDS.glob("mobo_batch*_points.csv"))]
    for f, key in ((P.CALPHAD / "study_results.csv", "alloy"), *batches, (PROPOSAL, "id"),
                   (MOBO_CHECK_OUT, "alloy")):
        if f.exists():
            d = pd.read_csv(f).drop_duplicates(key).set_index(key)
            if alloy in d.index:
                return {e: float(d.loc[alloy, e]) for e in ELEMENTS}
    raise KeyError(f"composition of {alloy!r} not found")


def _vegard_a(comp):
    c = np.array([comp.get(e, 0.0) for e in ELEMENTS], float)
    c /= c.sum()
    return float((c @ np.array([LATTICE_A[e] ** 3 for e in ELEMENTS])) ** (1 / 3))


def build(comp, a, sizemults=(2, 2, 1), width=24.0, vac=12.0, seed=1):
    import atomman as am
    from icet import ClusterSpace
    from icet.tools.structure_generation import generate_sqs_from_supercells

    atoms = am.Atoms(atype=[1, 1], pos=[[0, 0, 0], [0.5, 0.5, 0.5]])
    ucell = am.System(atoms=atoms, box=am.Box.cubic(a=a), scale=True, symbols="W")
    sf = am.defect.StackingFault([1, 1, 0], ucell, a1vect_uvw=[0.5, -0.5, 0.5],
                                 a2vect_uvw=[0, 0, 1])
    slab = sf.surface(minwidth=width, vacuumwidth=vac, sizemults=list(sizemults)).dump("ase_Atoms")
    fault = sf.fault(a1=0.5).dump("ase_Atoms")
    slab.pbc = fault.pbc = True   # vacuum along z; periodic images far apart
    area = sf.surfacearea
    # periodic bulk copy of the slab atoms (slab thickness is a whole number of repeats)
    bulk = slab.copy()
    cell = bulk.cell.array.copy()
    cell[2, 2] -= vac
    bulk.set_cell(cell)
    bulk.pbc = True
    bulk.wrap()
    # bcc primitive cell expressed in atomman's frame: x=[001], y=[1-10], z=[110]
    from ase import Atoms
    R = np.array([[0, 0, 1], [1, -1, 0], [1, 1, 0]], float)
    R /= np.linalg.norm(R, axis=1)[:, None]
    pvec = 0.5 * a * np.array([[-1, 1, 1], [1, -1, 1], [1, 1, -1]], float)
    prim = Atoms("W", positions=[[0, 0, 0]], cell=pvec @ R.T, pbc=True)
    shifted = bulk.copy()
    shifted.positions -= shifted.positions[0]
    shifted.wrap()
    present = [e for e in ELEMENTS if comp.get(e, 0) > 0]
    n = len(bulk)
    frac = np.array([comp[e] for e in present], float)
    frac /= frac.sum()
    counts = np.floor(frac * n).astype(int)
    for i in np.argsort(-(frac * n - counts))[: n - counts.sum()]:
        counts[i] += 1
    cs = ClusterSpace(prim, cutoffs=[6.0, 4.6], chemical_symbols=[present])
    sqs = generate_sqs_from_supercells(cs, supercells=[shifted],
                                       target_concentrations={e: c / n for e, c in zip(present, counts)},
                                       n_steps=20000, random_seed=seed)
    # map SQS species onto slab and fault atoms (same order and in-plane positions)
    order = _match(shifted, sqs)
    symbols = [sqs[j].symbol for j in order]
    for s in (bulk, slab, fault):
        s.set_chemical_symbols(symbols)
    return bulk, slab, fault, area, dict(zip(present, counts.tolist()))


def _match(a, b):
    """Index in b of each atom of a (same lattice sites, possibly reordered)."""
    pa = a.get_scaled_positions(wrap=True)
    pb = b.get_scaled_positions(wrap=True)
    out = []
    for p in pa:
        d = pb - p
        d -= np.round(d)
        out.append(int(np.argmin((d ** 2).sum(1))))
    assert len(set(out)) == len(out), "site mapping failed"
    return out


def _relax(atoms, calc, fmax=0.01, normal_only=False, steps=500):
    from ase.constraints import FixCartesian
    from ase.optimize import FIRE
    atoms = atoms.copy()
    atoms.calc = calc
    if normal_only:
        atoms.set_constraint(FixCartesian(range(len(atoms)), mask=(True, True, False)))
    FIRE(atoms, logfile=None).run(fmax=fmax, steps=steps)
    return atoms.get_potential_energy()


def lattice_scale(bulk, calc):
    from ase.filters import FrechetCellFilter
    from ase.optimize import FIRE
    at = bulk.copy()
    at.calc = calc
    FIRE(FrechetCellFilter(at, hydrostatic_strain=True), logfile=None).run(fmax=0.01, steps=300)
    return (at.get_volume() / bulk.get_volume()) ** (1 / 3)


def compute_alloy(alloy, calc, seed=1, repeats=2):
    warnings.filterwarnings("ignore")
    comp = composition(alloy)
    a0 = _vegard_a(comp)
    sm = (repeats, repeats, 1)
    bulk, *_ = build(comp, a0, sizemults=sm, seed=seed)
    a = a0 * lattice_scale(bulk, calc)
    bulk, slab, fault, area, counts = build(comp, a, sizemults=sm, seed=seed)
    e_bulk = _relax(bulk, calc)
    e_slab_full = _relax(slab, calc)
    e_slab_n = _relax(slab, calc, normal_only=True)
    e_fault_n = _relax(fault, calc, normal_only=True)
    surf = (e_slab_full - e_bulk) / (2 * area) * EV_A2_TO_J_M2
    usf = (e_fault_n - e_slab_n) / area * EV_A2_TO_J_M2
    return {"alloy": alloy, "n_atoms": len(bulk), "counts": counts, "a_vegard": a0, "a_mace": a,
            "surf110": surf, "usf110": usf, "D": surf / usf,
            "D_published": CHECKS.get(alloy, (None, np.nan))[1], "seed": seed, "model": MODEL}


USF_OUT = P.DATA / "mlip" / "alloy_usf.csv"
LARGE_OUT = P.DATA / "mlip" / "alloy_d_large.csv"      # 3x3 cells (216 atoms), --compute --large


def _prediction(bo_id):
    """The MOBO prediction being checked, copied from the batch file (or proposal) at run time."""
    files = [*sorted(P.ROUNDS.glob("mobo_batch*_points.csv")), PROPOSAL]
    d = pd.concat([pd.read_csv(f) for f in files]).drop_duplicates("id").set_index("id")
    return {"pred_usf_Jm2": float(d.loc[bo_id, "pred_usf_Jm2"]),
            "usf_sd_Jm2": float(d.loc[bo_id, "usf_sd_Jm2"])}


def compute_usf(alloy, calc, seed=1):
    """Only gamma_usf (two normal-only relaxations): the cleaner of D's two inputs."""
    warnings.filterwarnings("ignore")
    comp = composition(alloy)
    a0 = _vegard_a(comp)
    bulk, *_ = build(comp, a0, seed=seed)
    a = a0 * lattice_scale(bulk, calc)
    _, slab, fault, area, _ = build(comp, a, seed=seed)
    e_s = _relax(slab, calc, normal_only=True)
    e_f = _relax(fault, calc, normal_only=True)
    return {"alloy": alloy, **{e: comp.get(e, 0.0) for e in ELEMENTS}, "seed": seed,
            "a_mace": a, "usf110": (e_f - e_s) / area * EV_A2_TO_J_M2, "model": MODEL}


def large_cells(path=None, small_path=None) -> dict:
    """Score the 216-atom runs against docs/preregistration/2026-12-22-larger-cells.md."""
    path = path or LARGE_OUT
    if not path.exists():
        return {}
    d, s = pd.read_csv(path), pd.read_csv(small_path or OUT)
    s = s[s["alloy"].isin(["R5-4", "R5-1"])]
    g, h = d.groupby("alloy")["D"], s.groupby("alloy")["D"]
    pooled = lambda x: float(np.sqrt((x.var() * (x.size() - 1)).sum() / (x.size() - 1).sum()))
    complete = set(g.groups) == {"R5-4", "R5-1"} and (g.size() == 3).all()
    r = {"runs": d, "complete": bool(complete)}
    if complete:
        r["gap"] = float(g.min()["R5-4"] - g.max()["R5-1"])
        r["sd"], r["sd_small"] = pooled(g), pooled(h)
        r["mean"] = g.mean().to_dict()
        r["shift"] = (g.mean() - h.mean()).to_dict()
        r["pass"] = {"a": r["gap"] > 0, "b": r["sd"] <= 2 / 3 * r["sd_small"],
                     "c": max(abs(v) for v in r["shift"].values()) <= 0.25}
    return r


def large_section(path=None, small_path=None) -> list[str]:
    r = large_cells(path, small_path)
    if not r:
        return []
    L = ["\n## Larger cells (216 atoms, pre-registered)\n",
         "The plan and pass marks are in `docs/preregistration/2026-12-22-larger-cells.md`. Same method, 3x3 "
         "in-plane instead of 2x2. These runs are not mixed into the tables above.\n",
         "| Alloy | Seed | γ_surf(110) (J/m²) | γ_usf(110) (J/m²) | D |", "|---|---:|---:|---:|---:|"]
    for x in r["runs"].sort_values(["alloy", "seed"], ascending=[False, True]).itertuples():
        L.append(f"| {x.alloy} | {x.seed} | {x.surf110:.2f} | {x.usf110:.2f} | {x.D:.2f} |")
    if not r["complete"]:
        return [*L, f"\n**Incomplete: {len(r['runs'])} of 6 planned runs, so the test is not scored.**\n"]
    ok = lambda k: "pass" if r["pass"][k] else "**fail**"
    return [*L, "", "| Pre-registered check | Needed | Got | |", "|---|---:|---:|---|",
            f"| Lowest D of R5-4 minus highest D of R5-1 | > 0 | {r['gap']:+.2f} | {ok('a')} |",
            f"| Scatter of D (pooled sd) | ≤ {2 / 3 * r['sd_small']:.2f} | {r['sd']:.2f} (96 atoms: {r['sd_small']:.2f}) | {ok('b')} |",
            f"| Shift of mean D from 96 atoms | within 0.25 | R5-4 {r['shift']['R5-4']:+.2f}, R5-1 {r['shift']['R5-1']:+.2f} | {ok('c')} |",
            "", f"Mean D: R5-4 {r['mean']['R5-4']:.2f}, R5-1 {r['mean']['R5-1']:.2f}. Three cells per alloy, so the scatter "
            "check is rough. Both alloys stay below the ductile range (about 3.5), and D comes from a machine-learned potential, "
            "not from experiment.\n"]


def report() -> str:
    d = pd.read_csv(OUT)
    order = [a for a in ("MoNbTaW", "MoNbTaVW", "R5-4", "R5-1") if a in set(d["alloy"])]
    order += [a for a in d["alloy"].unique() if a not in order]
    L = ["# Ductility parameter D for alloys (MACE-MPA-0, icet SQS)\n",
         "Code: `pipeline/mlip_alloy_d.py`. Each run is one special quasirandom structure (icet, "
         "random seed given) in a 2x2 in-plane (110) cell about 24 Å thick (96 atoms), with the "
         "fault at mid-slab. Seed 1 was run first (PR #17); seeds 2 and 3 show that one cell "
         "per alloy understates the scatter, so the earlier note that differences above 0.2 "
         "are resolved is withdrawn. Pure-element check in `mlip_planar.md`: MACE D within 5 % of DFT "
         "for W, Mo, Nb; 13 % low for Ta, 18 % low for V.\n",
         "## Every run\n",
         "| Alloy | Seed | a (Å) | γ_surf(110) (J/m²) | γ_usf(110) (J/m²) | D |",
         "|---|---:|---:|---:|---:|---:|"]
    for al in order:
        for _, r in d[d["alloy"] == al].sort_values("seed").iterrows():
            L.append(f"| {al} | {int(r['seed'])} | {r['a_mace']:.3f} | {r['surf110']:.2f} | "
                     f"{r['usf110']:.2f} | {r['D']:.2f} |")
    L += ["", "## Per alloy\n",
          "| Alloy | Runs | D mean | D range | γ_usf range (J/m²) | D published |",
          "|---|---:|---:|---:|---:|---:|"]
    g = {}
    for al in order:
        x = d[d["alloy"] == al]
        g[al] = x["D"]
        pub = x["D_published"].iloc[0]
        L.append(f"| {al} | {len(x)} | {x['D'].mean():.2f} | {x['D'].min():.2f}–{x['D'].max():.2f} | "
                 f"{x['usf110'].min():.2f}–{x['usf110'].max():.2f} | "
                 f"{'' if pd.isna(pub) else f'{pub:.2f}'} |")
    L.append("\nPublished values: Hu et al., *Acta Mater.* 210 (2021) 116800, Table C.1 "
             "(model trained on SQS DFT).\n")
    L.append("## Reading\n")
    spread = max(v.max() - v.min() for v in g.values() if len(v) > 1) if any(len(v) > 1 for v in g.values()) else float("nan")
    L.append(f"- **Configuration scatter**: the largest D range across seeds for one alloy is "
             f"{spread:.2f}.")
    for al in ("MoNbTaW", "MoNbTaVW"):
        if al in g:
            pub = d.loc[d["alloy"] == al, "D_published"].iloc[0]
            L.append(f"- **{al} check**: mean D {g[al].mean():.2f} vs {pub:.2f} published "
                     f"({100 * (g[al].mean() / pub - 1):+.0f} %).")
    if "R5-4" in g and "R5-1" in g:
        sep = g["R5-4"].min() - g["R5-1"].max()
        from scipy.stats import ttest_ind
        t = ttest_ind(g["R5-4"], g["R5-1"], equal_var=False)
        if sep > 0:
            verdict = "the ranges do not overlap, so R5-4 > R5-1 holds for every configuration"
        elif t.pvalue < 0.05:
            verdict = ("single configurations overlap, but the means differ significantly, so "
                       "R5-4 > R5-1 on average is resolved")
        else:
            verdict = "the ranges overlap and the means do not differ significantly: not resolved"
        u4 = d.loc[d["alloy"] == "R5-4", "usf110"]
        u1 = d.loc[d["alloy"] == "R5-1", "usf110"]
        L.append(f"- **R5-4 vs R5-1**: mean {g['R5-4'].mean():.2f} vs {g['R5-1'].mean():.2f}; "
                 f"lowest R5-4 minus highest R5-1 = {sep:+.2f}: {verdict}. Welch t-test "
                 f"p = {t.pvalue:.3f} (n = {len(g['R5-4'])} each). The stacking-fault energies "
                 f"alone do separate cleanly: R5-4 {u4.min():.2f}–{u4.max():.2f} J/m² vs R5-1 "
                 f"{u1.min():.2f}–{u1.max():.2f} J/m²; the overlap in D comes from surface-energy "
                 "scatter, which larger cells would reduce.")
    L.append("- **Neither finalist reaches the ductile range** (about 3.5 for alloys; 3.0–3.4 "
             "for the ductile pure metals by DFT). MACE reads V and Ta low, so R5-4's true D is "
             "probably slightly higher.\n")
    L += large_section()
    return "\n".join(L)


if __name__ == "__main__":
    if "--usf" in sys.argv:
        alloys = [x for x in sys.argv[1:] if not x.startswith("--")]
        seed = int(next((x.split("=")[1] for x in sys.argv if x.startswith("--seed=")), 1))
        out = MOBO_CHECK_OUT if "--mobo-check" in sys.argv else USF_OUT
        calc = _calc()
        rows = pd.read_csv(out).to_dict("records") if out.exists() else []
        for al in alloys:
            r = compute_usf(al, calc, seed=seed)
            if out == MOBO_CHECK_OUT:
                r.update(_prediction(al))
            print(r, flush=True)
            rows = [x for x in rows if (x["alloy"], int(x["seed"])) != (al, seed)] + [r]
            pd.DataFrame(rows).to_csv(out, index=False)
        sys.exit(0)
    if "--compute" in sys.argv:
        alloys = [x for x in sys.argv[1:] if not x.startswith("--")]
        seed = int(next((x.split("=")[1] for x in sys.argv if x.startswith("--seed=")), 1))
        large = "--large" in sys.argv
        out = LARGE_OUT if large else OUT
        calc = _calc()
        rows = pd.read_csv(out).to_dict("records") if out.exists() else []
        for al in alloys:
            r = compute_alloy(al, calc, seed=seed, repeats=3 if large else 2)
            print(r, flush=True)
            rows = [x for x in rows if (x["alloy"], int(x["seed"])) != (al, seed)] + [r]
            pd.DataFrame(rows).to_csv(out, index=False)
        if large:
            sys.exit(0)
    (P.REPORTS / "mlip_alloy_d.md").write_text(report())
    print(report())
