# Ductility parameter D for alloys (MACE-MPA-0, icet SQS)

Code: `pipeline/mlip_alloy_d.py`. Each run is one special quasirandom structure (icet, random seed given) in a 2x2 in-plane (110) cell about 24 Å thick (96 atoms), with the fault at mid-slab. Seed 1 was run first (PR #17); seeds 2 and 3 show that one cell per alloy understates the scatter, so the earlier note that differences above 0.2 are resolved is withdrawn. Pure-element check in `mlip_planar.md`: MACE D within 5 % of DFT for W, Mo, Nb; 13 % low for Ta, 18 % low for V.

## Every run

| Alloy | Seed | a (Å) | γ_surf(110) (J/m²) | γ_usf(110) (J/m²) | D |
|---|---:|---:|---:|---:|---:|
| MoNbTaW | 1 | 3.236 | 2.82 | 1.40 | 2.01 |
| MoNbTaW | 2 | 3.236 | 2.67 | 1.53 | 1.74 |
| MoNbTaW | 3 | 3.235 | 2.62 | 1.26 | 2.08 |
| MoNbTaVW | 1 | 3.199 | 2.63 | 1.30 | 2.02 |
| R5-4 | 1 | 3.237 | 2.40 | 0.98 | 2.45 |
| R5-4 | 2 | 3.237 | 2.47 | 1.16 | 2.13 |
| R5-4 | 3 | 3.238 | 2.57 | 1.08 | 2.37 |
| R5-4 | 4 | 3.238 | 2.49 | 0.91 | 2.74 |
| R5-4 | 5 | 3.237 | 2.29 | 1.20 | 1.91 |
| R5-4 | 6 | 3.237 | 2.64 | 1.14 | 2.32 |
| R5-1 | 1 | 3.213 | 2.77 | 1.52 | 1.82 |
| R5-1 | 2 | 3.214 | 2.90 | 1.68 | 1.73 |
| R5-1 | 3 | 3.213 | 2.98 | 1.39 | 2.15 |
| R5-1 | 4 | 3.213 | 2.82 | 1.74 | 1.62 |
| R5-1 | 5 | 3.214 | 2.65 | 1.69 | 1.57 |
| R5-1 | 6 | 3.214 | 2.65 | 1.59 | 1.67 |

## Per alloy

| Alloy | Runs | D mean | D range | γ_usf range (J/m²) | D published |
|---|---:|---:|---:|---:|---:|
| MoNbTaW | 3 | 1.95 | 1.74–2.08 | 1.26–1.53 | 2.11 |
| MoNbTaVW | 1 | 2.02 | 2.02–2.02 | 1.30–1.30 | 2.28 |
| R5-4 | 6 | 2.32 | 1.91–2.74 | 0.91–1.20 |  |
| R5-1 | 6 | 1.76 | 1.57–2.15 | 1.39–1.74 |  |

Published values: Hu et al., *Acta Mater.* 210 (2021) 116800, Table C.1 (model trained on SQS DFT).

## Reading

- **Configuration scatter**: the largest D range across seeds for one alloy is 0.83.
- **MoNbTaW check**: mean D 1.95 vs 2.11 published (-8 %).
- **MoNbTaVW check**: mean D 2.02 vs 2.28 published (-11 %).
- **R5-4 vs R5-1**: mean 2.32 vs 1.76; lowest R5-4 minus highest R5-1 = -0.24: single configurations overlap, but the means differ significantly, so R5-4 > R5-1 on average is resolved. Welch t-test p = 0.003 (n = 6 each). The stacking-fault energies alone do separate cleanly: R5-4 0.91–1.20 J/m² vs R5-1 1.39–1.74 J/m²; the overlap in D comes from surface-energy scatter, which larger cells would reduce.
- **Neither finalist reaches the ductile range** (about 3.5 for alloys; 3.0–3.4 for the ductile pure metals by DFT). MACE reads V and Ta low, so R5-4's true D is probably slightly higher.


## Larger cells (216 atoms, pre-registered)

The plan and pass marks are in `docs/preregistration/2026-12-22-larger-cells.md`. Same method, 3x3 in-plane instead of 2x2. These runs are not mixed into the tables above.

| Alloy | Seed | γ_surf(110) (J/m²) | γ_usf(110) (J/m²) | D |
|---|---:|---:|---:|---:|
| R5-4 | 1 | 2.49 | 1.13 | 2.20 |
| R5-4 | 2 | 2.49 | 1.05 | 2.37 |
| R5-4 | 3 | 2.43 | 1.13 | 2.15 |
| R5-1 | 1 | 2.89 | 1.63 | 1.78 |
| R5-1 | 2 | 2.75 | 1.47 | 1.87 |
| R5-1 | 3 | 2.75 | 1.65 | 1.67 |

| Pre-registered check | Needed | Got | |
|---|---:|---:|---|
| Lowest D of R5-4 minus highest D of R5-1 | > 0 | +0.28 | pass |
| Scatter of D (pooled sd) | ≤ 0.17 | 0.11 (96 atoms: 0.25) | pass |
| Shift of mean D from 96 atoms | within 0.25 | R5-4 -0.08, R5-1 +0.01 | pass |

Mean D: R5-4 2.24, R5-1 1.77. Three cells per alloy, so the scatter check is rough. Both alloys stay below the ductile range (about 3.5), and D comes from a machine-learned potential, not from experiment.
