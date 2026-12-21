# Unstable stacking-fault energy γ_usf (110)[111]

**Code:** `pipeline/mobo.py` (`UsfModel`), data `data/mlip/`. **Reports:**
`reports/mobo.md`, `reports/mlip_planar.md`, `reports/mlip_alloy_d.md`.

## What it predicts
γ_usf (J/m²) for the (110)[111] fault, a ductility-related input (lower is more
deformable) used as an objective in the multi-objective optimizer.

## Model
Δ-learning: rule of mixtures of the MACE-MPA-0 elemental values plus a GP on the residuals
of alloy SQS calculations (14 alloys, 26 SQS cells). GP noise per alloy is the single-cell
scatter (0.13 J/m²) divided by the number of cells.

## Validation (from the reports)
- Leave-one-out MAE: rule of mixtures alone 0.207 J/m², Δ-learning 0.076 J/m²
  (Spearman ρ 0.95 vs 0.91). Least accurate for W-rich alloys (T6, R5-8).
- The potential vs DFT for the pure metals: γ_usf within 2-7 % for W, Mo, Ta, Nb; **V is
  26 % too high**.

## Limitations
- Targets are MACE calculations, not DFT or experiment; the V error biases V-rich alloys.
- Each SQS cell carries about ±0.13 J/m² configuration scatter; most alloys have one cell.
- 14 training alloys: extrapolation away from them is uncertain even when sd looks small.
