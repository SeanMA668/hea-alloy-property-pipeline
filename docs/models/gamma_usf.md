# Unstable stacking-fault energy γ_usf (110)[111]

**Code:** `pipeline/mobo.py` (`UsfModel`), data `data/mlip/`. **Reports:**
`reports/mobo.md`, `reports/mlip_planar.md`, `reports/mlip_alloy_d.md`.

## What it predicts
γ_usf (J/m²) for the (110)[111] fault, a ductility-related input (lower is more
deformable) used as an objective in the multi-objective optimizer.

## Model
Δ-learning: rule of mixtures of the MACE-MPA-0 elemental values plus a GP on the residuals
of alloy SQS calculations (14 alloys, 36 SQS cells). GP noise variance per alloy is the
pooled single-cell scatter (0.104 J/m²) squared, divided by the number of cells.

## Validation (from the reports)
- Leave-one-out MAE: rule of mixtures alone 0.205 J/m², Δ-learning 0.068 J/m²
  (Spearman ρ 0.91 vs 0.90). Least accurate for W-rich alloys (T6, R5-8).
- Ten proposed alloys the model had not seen (two cells each): MAE 0.090 J/m² (rule of mixtures 0.224),
  9 of 10 within 2σ; BO-9 is outside, and MACE is higher than predicted for 9 of 10.
- Against experiment: predicted γ_usf vs measured room-temperature strain, ρ = −0.66 (13 alloys,
  exploratory). VEC alone does as well (−0.81).
- The potential vs DFT for the pure metals: γ_usf within 2-7 % for W, Mo, Ta, Nb; **V is
  26 % too high**.

## Limitations
- Targets are MACE calculations, not DFT or experiment; the V error biases V-rich alloys.
- Each SQS cell carries about ±0.1 J/m² configuration scatter. MoNbTaVW has one cell; the rest
  have two or more.
- 14 training alloys: extrapolation away from them is uncertain even when sd looks small.
