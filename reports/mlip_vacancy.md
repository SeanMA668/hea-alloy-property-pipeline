# Vacancy formation energies (MACE-MPA-0)

Code: `pipeline/mlip_vacancy.py`. Purpose: test whether composition-resolved vacancy energetics would change the creep ranking in `creep.md`, which sets the diffusion activation energy from the solidus alone (Q = 17·R·Tm).

## Step 1: pure-metal check

Method: 4×4×4 cubic cell (128 sites), lattice relaxed with MACE, one vacancy, positions relaxed at fixed cell (FIRE, fmax 0.005 eV/Å); E_v = E(N−1) − (N−1)/N·E(N). Reference: Ma & Dudarev, *Phys. Rev. Materials* 3, 013605 (2019), Table IV (VASP-PBE, same cell size). MACE-MPA-0 is fitted to PBE data, so PBE is the like-for-like comparison; experiment (Schultz & Ehrhart, Landolt–Börnstein III/25, as listed by Korhonen et al., *PRB* 51, 9526 (1995)) is shown for context.

**Pass criterion, fixed before computing:** |MACE − PBE| ≤ 0.30 eV for every element, and spread of the signed errors ≤ 0.30 eV (a uniform offset cancels in an alloy ranking; an element-dependent one does not).

| Element | a MACE (Å) | E_v MACE (eV) | E_v PBE (eV) | Error (eV) | Error (%) | E_v exp. (eV) |
|---|---:|---:|---:|---:|---:|---|
| W | 3.175 | 3.39 | 3.22 | +0.17 | +5 | 3.6-4.1 |
| Mo | 3.151 | 2.92 | 2.79 | +0.13 | +5 | ~3.0 |
| Ta | 3.319 | 2.72 | 2.86 | -0.14 | -5 | 2.8 |
| Nb | 3.317 | 2.55 | 2.65 | -0.09 | -4 | 2.6 |
| V | 2.979 | 2.72 | 2.04 | +0.68 | +34 | 2.2 |

Largest |error| 0.68 eV; spread of signed errors 0.82 eV; Spearman ρ with PBE 0.80. **Verdict: FAIL.**

Elements outside ±0.30 eV: V (+0.68 eV). Without them the spread of signed errors is 0.31 eV (W +0.17, Ta -0.14). The sign pattern matters for the intended use: MACE raises E_v for the group-6 metals (W, Mo) and lowers it for Ta and Nb, which would exaggerate exactly the W-rich (R5-1) versus Nb/Ta-rich (R5-4) difference the creep check is about.

V is the largest miss, and MACE's V value is also about 0.5 eV above the experimental ~2.2 eV, so the failure is not an artefact of the choice of reference. The criterion was fixed in advance and is applied as stated.

The potential does not meet the criterion, so alloy vacancy energies were not computed and the creep model is left as it is (Q from the solidus). A composition-resolved diffusion model needs DFT vacancy data or a potential validated on defects.
