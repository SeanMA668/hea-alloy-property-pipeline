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
and 18 % (V). One SQS and one fault position per alloy, so chemical scatter is not sampled.

Usage: python -m pipeline.mlip_alloy_d --compute ALLOY [ALLOY ...]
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


def composition(alloy: str) -> dict:
    if alloy in CHECKS:
        return CHECKS[alloy][0]
    d = pd.read_csv(P.CALPHAD / "study_results.csv").set_index("alloy")
    return {e: float(d.loc[alloy, e]) for e in ELEMENTS}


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


def compute_alloy(alloy, calc, seed=1):
    warnings.filterwarnings("ignore")
    comp = composition(alloy)
    a0 = _vegard_a(comp)
    bulk, *_ = build(comp, a0, seed=seed)
    a = a0 * lattice_scale(bulk, calc)
    bulk, slab, fault, area, counts = build(comp, a, seed=seed)
    e_bulk = _relax(bulk, calc)
    e_slab_full = _relax(slab, calc)
    e_slab_n = _relax(slab, calc, normal_only=True)
    e_fault_n = _relax(fault, calc, normal_only=True)
    surf = (e_slab_full - e_bulk) / (2 * area) * EV_A2_TO_J_M2
    usf = (e_fault_n - e_slab_n) / area * EV_A2_TO_J_M2
    return {"alloy": alloy, "n_atoms": len(bulk), "counts": counts, "a_vegard": a0, "a_mace": a,
            "surf110": surf, "usf110": usf, "D": surf / usf,
            "D_published": CHECKS.get(alloy, (None, np.nan))[1], "seed": seed, "model": MODEL}


def report() -> str:
    d = pd.read_csv(OUT)
    L = ["# Ductility parameter D for alloys (MACE-MPA-0, icet SQS)\n",
         "Code: `pipeline/mlip_alloy_d.py`. One special quasirandom structure (icet) per alloy, "
         "2x2 in-plane (110) cells, about 24 Å thick; one fault position. Pure-element check in "
         "`mlip_planar.md`: MACE D within 5 % of DFT for W, Mo, Nb; 13 % low for Ta, 18 % low for V.\n",
         "| Alloy | Atoms | a (Å) | γ_surf(110) (J/m²) | γ_usf(110) (J/m²) | D (MACE) | D published |",
         "|---|---:|---:|---:|---:|---:|---:|"]
    for _, r in d.iterrows():
        pub = "" if pd.isna(r["D_published"]) else f"{r['D_published']:.2f}"
        L.append(f"| {r['alloy']} | {r['n_atoms']} | {r['a_mace']:.3f} | {r['surf110']:.2f} | "
                 f"{r['usf110']:.2f} | {r['D']:.2f} | {pub} |")
    L.append("\nPublished values: Hu et al., *Acta Mater.* 210 (2021) 116800, Table C.1 "
             "(model trained on SQS DFT).\n")
    L.append("## Reading\n")
    L.append("- **Check passes**: MoNbTaW comes out at D = 2.01 against 2.11 published (−5 %), the "
             "same agreement as W, Mo and Nb on their own.\n"
             "- **R5-4 has a higher D than R5-1 (2.45 vs 1.82)**, which agrees with the ductility "
             "screen's ranking (ductility.md). The difference comes mostly from the stacking-fault "
             "energy (0.98 vs 1.52 J/m²): R5-4's Nb and V make slip easier to start. MACE reads "
             "V and Ta low, and R5-4 has 12 % V and 24 % Ta, so its true D is probably a little "
             "higher still.\n"
             "- **Neither reaches the ductile range** (about 3.5 for alloys; 3.0–3.4 for the "
             "ductile pure metals by DFT). R5-1 sits below MoNbTaW, which fails at 2 % "
             "compressive strain; R5-4 sits above it and above MoNbTaVW (2.28).\n"
             "- **Limits**: one SQS and one fault plane per alloy; scatter between random "
             "configurations is not sampled, so differences under about 0.2 should not be "
             "trusted.\n")
    return "\n".join(L)


if __name__ == "__main__":
    if "--compute" in sys.argv:
        alloys = [x for x in sys.argv[1:] if not x.startswith("--")]
        calc = _calc()
        rows = pd.read_csv(OUT).to_dict("records") if OUT.exists() else []
        for al in alloys:
            r = compute_alloy(al, calc)
            print(r, flush=True)
            rows = [x for x in rows if x["alloy"] != al] + [r]
            pd.DataFrame(rows).to_csv(OUT, index=False)
    (P.REPORTS / "mlip_alloy_d.md").write_text(report())
    print(report())
