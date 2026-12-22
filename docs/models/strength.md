# Yield strength: Maresca-Curtin edge-dislocation model

**Code:** `pipeline/strength_model.py` (`yield_strength`). **Report:**
`reports/strength_model.md`; literature check `docs/research/run-2026-11-13`.

## What it predicts
Compressive yield strength σ_y (MPa) at temperature T and strain rate (default 10⁻³ s⁻¹),
from the reduced analytic model of Maresca & Curtin, *Acta Mater.* 182 (2020) 235, with
equations as in arXiv:1901.02100v3. Taylor factor 3.067, α = 1/12, ε̇₀ = 10⁴ s⁻¹.

## Inputs
Elemental room-temperature lattice parameters (Vegard's law misfit volumes) and
single-crystal elastic constants averaged by rule of mixtures. **Nothing is fitted to
measured strengths.**

## Validation (room temperature, n = 4, from the report)
| Alloy | Measured (MPa) | Model (MPa) | Thermo-Calc (MPa) |
|---|---:|---:|---:|
| WMoTaNbV | 1246 | 1413 | 1691 |
| MoNbTaW | 1058 | 928 | 1482 |
| NbTaVW | 1530 | 1422 | 787 |
| MoNbTaV | 1525 | 1312 | 1734 |

Mean absolute error 154 MPa (Thermo-Calc's model 455 MPa); Spearman ρ 0.80 vs −0.20.
At NbTaVW's measured (non-equiatomic) composition and test rate the model gives 1259 MPa.

**Unseen alloys (2026-12-22, pre-registered, failed):** on nine further W-Mo-Ta-Nb-V alloys the mean
error is 346 MPa and Spearman ρ 0.28, no better than guessing one value for all. Details:
`reports/strength_new_data.md`.

## Limitations
- **The four-alloy accuracy does not generalise** (see above). Do not quote 154 MPa on its own.
- Four as-cast alloys at room temperature; ρ = 0.80 with n = 4 is not significant alone.
- The finalists' room-temperature spread (155 MPa) is about the model's error, so it cannot
  separate them confidently at 25 °C.
- High-temperature values are **too low**: 1.3-1.9× below the two alloys measured at
  1200-1600 °C (`reports/validation.md`). On further alloys the
  ranking looked good at 600-1000 °C (only four new alloys, exploratory) and poor at 1300 °C.
- Edge dislocations only; screw-controlled behaviour at low T is not modelled.
- The published paper's temperature law is unresolved; the alternative form changes
  predictions by +7 to +37 MPa with the same ranking.
- An ML-potential test (`reports/mlip_strength.md`) suggests V-containing alloys may be
  ~20 % weaker than Vegard's law implies; measured lattice parameters did not support the
  correction, so it is not applied.
