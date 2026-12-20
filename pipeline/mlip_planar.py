#!/usr/bin/env python3
"""
mlip_planar.py - Can the MACE-MPA-0 ML potential be trusted for the Rice D parameter?

D = gamma_surf(110) / gamma_usf(110)[111] needs a surface energy and an unstable
stacking-fault energy. Before computing D for any alloy, this script checks the potential on
the five pure metals against published DFT (VASP, GGA):

  gamma_usf (110)[111]: Xu, Su, Smith & Beyerlein, J. Mech. Phys. Solids 141 (2020) 104017,
                        Table 4 (dataset doi:10.24435/materialscloud:2020.0001/v1).
  gamma_surf (110), (100): Lee et al., "The surface energy and stress of metals"
                        (VASP-PAW, GGA), Tables 2-4.

Method (same as those papers): lattice parameter relaxed with the potential; slabs built
with atomman (NIST); generalized stacking fault along 1/2[1-11] on (110), atoms relaxed
only normal to the fault plane, maximum of the curve taken as gamma_usf; surfaces from a
symmetric slab with vacuum, positions relaxed.

Needs `pip install mace-torch atomman` (not in requirements.txt; results are committed to
data/mlip/elemental_planar.csv so the report rebuilds without them).
Usage: python -m pipeline.mlip_planar [--compute]
"""
from __future__ import annotations

import sys
import warnings

import numpy as np
import pandas as pd

from pipeline import paths as P

MODEL = "medium-mpa-0"
ELEMENTS = ["W", "Mo", "Ta", "Nb", "V"]
OUT = P.DATA / "mlip" / "elemental_planar.csv"

DFT_USF = {"Mo": 1.443, "Nb": 0.677, "Ta": 0.724, "V": 0.701, "W": 1.773}     # Xu 2020
DFT_SURF110 = {"V": 2.41, "Nb": 2.06, "Ta": 2.37, "Mo": 2.73, "W": 3.28}       # Lee et al.
DFT_SURF100 = {"V": 2.40, "Nb": 2.32, "Ta": 2.47, "Mo": 3.15, "W": 4.02}       # Lee et al.
DFT_A = {"Mo": 3.160, "Nb": 3.324, "Ta": 3.320, "V": 2.999, "W": 3.184}        # Xu 2020
EV_A2_TO_J_M2 = 16.0217663


def _calc():
    warnings.filterwarnings("ignore")
    from mace.calculators import mace_mp
    return mace_mp(model=MODEL, default_dtype="float64", device="cpu")


def _relax(atoms, calc, fmax=1e-3, normal_only=False, steps=400):
    from ase.constraints import FixCartesian
    from ase.optimize import BFGS
    atoms.calc = calc
    if normal_only:
        atoms.set_constraint(FixCartesian(range(len(atoms)), mask=(True, True, False)))
    BFGS(atoms, logfile=None).run(fmax=fmax, steps=steps)
    return atoms.get_potential_energy()


def lattice(el, calc):
    from ase.build import bulk
    from ase.filters import FrechetCellFilter
    from ase.optimize import BFGS
    at = bulk(el, "bcc", a=DFT_A[el], cubic=True)
    at.calc = calc
    BFGS(FrechetCellFilter(at), logfile=None).run(fmax=1e-4, steps=200)
    return at.cell.lengths()[0], at.get_potential_energy() / len(at)


def _ucell(el, a):
    import atomman as am
    atoms = am.Atoms(atype=[1, 1], pos=[[0, 0, 0], [0.5, 0.5, 0.5]])
    return am.System(atoms=atoms, box=am.Box.cubic(a=a), scale=True, symbols=el)


def gsf_curve(el, a, calc, width=30.0, shifts=np.linspace(0, 0.5, 11)):  # noqa: B008 (read-only)
    import atomman as am
    sf = am.defect.StackingFault([1, 1, 0], _ucell(el, a), a1vect_uvw=[0.5, -0.5, 0.5],
                                 a2vect_uvw=[0, 0, 1])
    sf.surface(minwidth=width, vacuumwidth=12.0)
    area = sf.surfacearea
    e = []
    for s in shifts:
        at = sf.fault(a1=float(s)).dump("ase_Atoms")
        e.append(_relax(at, calc, normal_only=True))
    e = np.array(e)
    return shifts, (e - e[0]) / area * EV_A2_TO_J_M2


def surface_energy(el, a, e_bulk, calc, hkl, width=30.0):
    import atomman as am
    fs = am.defect.FreeSurface(hkl, _ucell(el, a))
    at = fs.surface(minwidth=width, vacuumwidth=12.0).dump("ase_Atoms")
    e = _relax(at, calc)
    return (e - len(at) * e_bulk) / (2 * fs.surfacearea) * EV_A2_TO_J_M2


def compute(width=30.0):
    calc = _calc()
    rows = []
    for el in ELEMENTS:
        a, eb = lattice(el, calc)
        sh, g = gsf_curve(el, a, calc, width)
        rows.append({"element": el, "a_mace": a, "a_dft": DFT_A[el],
                     "usf_mace": float(g.max()), "usf_shift": float(sh[g.argmax()]),
                     "usf_dft": DFT_USF[el],
                     "surf110_mace": surface_energy(el, a, eb, calc, [1, 1, 0], width),
                     "surf110_dft": DFT_SURF110[el],
                     "surf100_mace": surface_energy(el, a, eb, calc, [1, 0, 0], width),
                     "surf100_dft": DFT_SURF100[el],
                     "slab_width_A": width, "model": MODEL})
        print(rows[-1], flush=True)
    d = pd.DataFrame(rows)
    d["D_mace"] = d["surf110_mace"] / d["usf_mace"]
    d["D_dft"] = d["surf110_dft"] / d["usf_dft"]
    return d


def report() -> str:
    d = pd.read_csv(OUT)
    for q in ("usf", "surf110", "surf100", "D"):
        d[f"{q}_err"] = 100 * (d[f"{q}_mace"] / d[f"{q}_dft"] - 1)
    L = ["# Can the ML potential compute the ductility parameter D?\n",
         "Code: `pipeline/mlip_planar.py`. Potential: MACE-MPA-0 (medium), the same one used in "
         "`mlip_strength.md`. Slabs built with atomman (NIST); D = γ_surf(110) / γ_usf(110)[111].\n",
         "References (DFT, VASP-PAW, GGA): γ_usf from Xu, Su, Smith & Beyerlein, *J. Mech. Phys. "
         "Solids* 141 (2020) 104017, Table 4; γ_surf from Lee et al., \"The surface energy and "
         "stress of metals\", Tables 2–4.\n",
         "Method as in those papers: lattice parameter relaxed with the potential; stacking fault "
         "shifted along ½[1̄11] on (110) in steps of 0.05 b, atoms relaxed only normal to the "
         "plane, maximum taken as γ_usf (always at ½ b); surfaces from symmetric slabs (≥ 30 Å "
         "thick, 12 Å vacuum), positions relaxed. Thickening the slabs to 45 Å changed nothing "
         "at three decimals (checked for V and W).\n",
         "## Results (J/m²)\n",
         "| Element | γ_usf MACE | DFT | error | γ_surf(110) MACE | DFT | error | γ_surf(100) error | D MACE | D DFT | error |",
         "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for _, r in d.iterrows():
        L.append(f"| {r['element']} | {r['usf_mace']:.3f} | {r['usf_dft']:.3f} | {r['usf_err']:+.0f} % | "
                 f"{r['surf110_mace']:.2f} | {r['surf110_dft']:.2f} | {r['surf110_err']:+.0f} % | "
                 f"{r['surf100_err']:+.0f} % | {r['D_mace']:.2f} | {r['D_dft']:.2f} | {r['D_err']:+.0f} % |")
    good = d[d["D_err"].abs() <= 5]["element"].tolist()
    L += ["",
          "## Reading\n",
          f"- **W, Mo and Nb pass**: D within 5 % of DFT ({', '.join(good)}), with both energies "
          "within about 4 % except Nb(100) (−6 %).",
          "- **V fails on the stacking fault**: γ_usf is 26 % too high, so D is 18 % too low. "
          "Its surface energies are also high, (100) by 14 %. **Ta is borderline**: γ_usf +7 % and "
          "γ_surf(110) −7 % compound to D −13 %.",
          "- **The split that matters survives**: MACE puts W and Mo at D ≈ 1.9 and Ta, Nb, V at "
          "2.8–3.0, against 1.85–1.89 and 3.04–3.44 from DFT. Within the group-V metals the order "
          "is wrong (DFT: V > Ta > Nb; MACE: Nb > V ≈ Ta).",
          "- **Bias direction for alloys**: the errors push D down for V and Ta, so MACE alloy D "
          "values should read low (pessimistic) in proportion to V and Ta content. That matters "
          "most for R5-4 (12 % V, 24 % Ta), the finalist the ductility screen flagged as worth "
          "testing.",
          "- **The 3.5 threshold is not sharp either**: even DFT puts the ductile pure metals "
          "Nb, Ta and V at D = 3.0–3.4, below the 3.5 cut-off used for alloys. D is safer used "
          "as a relative ranking, as in `ductility.md`.\n",
          "## Verdict\n",
          "MACE-MPA-0 is good enough to rank alloys by D if the V and Ta bias is reported with "
          "the result, and not good enough to quote absolute D values. Next step: SQS cells (icet) "
          "for R5-1 and R5-4, with the same calculations, plus MoNbTaW and MoNbTaVW as checks "
          "against the D values Hu et al. (2021) list for them (2.11 and 2.28, from their DFT-trained model).\n"]
    return "\n".join(L).replace("| -0 % |", "| 0 % |").replace("| +0 % |", "| 0 % |")


if __name__ == "__main__":
    if "--compute" in sys.argv:
        width = 30.0
        for arg in sys.argv:
            if arg.startswith("--width="):
                width = float(arg.split("=")[1])
        d = compute(width)
        out = OUT if width == 30.0 else OUT.with_name(f"elemental_planar_w{int(width)}.csv")
        out.parent.mkdir(exist_ok=True)
        d.to_csv(out, index=False)
    (P.REPORTS / "mlip_planar.md").write_text(report())
    print(report())
