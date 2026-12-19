# Multi-objective Bayesian optimization

Code: `pipeline/mobo.py`. Picks the next compositions to calculate by how much they are expected to grow the four-objective Pareto front, rather than by one goal at a time (`active_learning.py`) or by spreading along a predicted front (`study_design.py`).

## Objectives and models

| Objective | Direction | Model | Check |
|---|---|---|---|
| Solidus | max | Gaussian process on 50 Thermo-Calc results | leave-one-out MAE 10 °C |
| Yield strength at 1300 °C | max | Maresca–Curtin, elemental inputs (`strength_model.py`) | mean error 154 MPa at room temperature (n = 4) |
| Density | min | rule of mixtures | 0.3 % median error on measured alloys |
| γ_usf (110)[111] | min | Δ-learning: rule of mixtures of MACE elemental values + GP on SQS residuals (14 alloys, 36 SQS cells) | leave-one-out below |
| Constraint: single-phase BCC to 500 °C | P ≥ 0.9 | split-temperature GP, calibrated | leave-one-out MAE 26 °C |

γ_usf stands in for ductility because it separated R5-4 from R5-1 with no overlap across six random cells each, while D's surface-energy half added scatter (`mlip_alloy_d.md`).

## Δ-learning check for γ_usf (leave-one-alloy-out)

| Alloy | SQS mean | Rule of mixtures | Δ-learning GP (± sd) |
|---|---:|---:|---:|
| #1 | 1.18 | 1.04 | 1.16 ± 0.04 |
| MoNbTaVW | 1.30 | 1.11 | 1.37 ± 0.03 |
| MoNbTaW | 1.40 | 1.16 | 1.41 ± 0.03 |
| R2-3 | 1.01 | 0.94 | 1.07 ± 0.03 |
| R2-5 | 1.17 | 1.13 | 1.28 ± 0.05 |
| R2-5m | 1.13 | 1.02 | 1.03 ± 0.05 |
| R5-1 | 1.60 | 1.25 | 1.56 ± 0.04 |
| R5-12 | 1.20 | 1.08 | 1.26 ± 0.03 |
| R5-15 | 1.42 | 1.12 | 1.44 ± 0.06 |
| R5-2 | 1.48 | 1.26 | 1.57 ± 0.03 |
| R5-4 | 1.08 | 0.99 | 1.12 ± 0.04 |
| R5-8 | 1.56 | 1.17 | 1.43 ± 0.02 |
| T2 | 1.43 | 1.15 | 1.39 ± 0.06 |
| T6 | 1.55 | 1.24 | 1.42 ± 0.04 |

Mean absolute error: rule of mixtures 0.205 J/m², Δ-learning 0.068 J/m². Spearman ρ: 0.91 vs 0.90. The rule of mixtures underestimates γ_usf for every alloy (chemical disorder raises the fault energy) but already ranks them well; the GP removes most of the offset at the cost of slightly noisier ranking, and is least accurate for the W-rich alloys (T6, R5-8). Every training alloy except MoNbTaVW now has at least two SQS cells; the pooled single-cell scatter is 0.104 J/m² (22 degrees of freedom), which sets the GP noise (divided by the number of cells per alloy). Model uncertainty is inflated by a leave-one-out calibration factor of 1.00.

### Seed-to-seed scatter (second SQS cell)

| Alloy | Seed 1 | Seed 2 | Difference |
|---|---:|---:|---:|
| #1 | 1.12 | 1.24 | +0.13 |
| MoNbTaW | 1.40 | 1.53 | +0.13 |
| R2-3 | 0.99 | 1.03 | +0.04 |
| R2-5 | 1.26 | 1.09 | -0.16 |
| R2-5m | 1.09 | 1.18 | +0.09 |
| R5-1 | 1.52 | 1.68 | +0.16 |
| R5-12 | 1.18 | 1.21 | +0.04 |
| R5-15 | 1.37 | 1.47 | +0.09 |
| R5-2 | 1.48 | 1.49 | +0.01 |
| R5-4 | 0.98 | 1.16 | +0.18 |
| R5-8 | 1.60 | 1.53 | -0.07 |
| T2 | 1.45 | 1.41 | -0.04 |
| T6 | 1.64 | 1.46 | -0.18 |

Mean |difference| 0.103 J/m², largest 0.18 (T6); mean signed difference +0.032 (no systematic shift between seeds). A single cell is therefore good to about ±0.1 J/m², comparable to the Δ-learning error, so further gains in the model need more alloys rather than more seeds of the same alloys.

**Trade-off found:** across the feasible pool, predicted solidus and γ_usf are strongly correlated (Spearman ρ = 0.79): compositions that melt higher also resist dislocation nucleation more. No composition is best on both, which is why the batch spans the front instead of converging on one alloy.

## Acquisition

1075 of 6000 random compositions (each element 5–35 %) pass the single-phase constraint. The current front is the 28 non-dominated alloys among the 28 Thermo-Calc single-phase alloys (with four objectives almost every alloy is non-dominated, which is why hypervolume, not front membership, is the measure used). Expected hypervolume improvement is estimated by Monte Carlo, sampling solidus and γ_usf from their posteriors and weighting by the probability of staying single-phase.

- Normalised hypervolume of the current front: 0.223
- After the proposed batch (at predicted means): 0.272 (+0.049)
- Same-size random feasible batch: +0.013 ± 0.005 (20 draws)

## Proposed batch

Order for Thermo-Calc entry is Mo, Ta, Nb, V with W as balance, mole percent.

| ID | Mo | Ta | Nb | V | W | P(single) | Solidus (°C) | YS 1300 °C (MPa) | Density | γ_usf (J/m²) | EHVI |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| BO-1 | 33.6 | 10.2 | 33.3 | 6.7 | 16.2 | 0.94 | 2602 ± 35 | 353 | 11.52 | 1.36 ± 0.05 | 0.0142 |
| BO-2 | 6.1 | 26.9 | 16.6 | 22.8 | 27.6 | 0.91 | 2487 ± 39 | 522 | 13.46 | 1.26 ± 0.04 | 0.0128 |
| BO-3 | 8.2 | 13.6 | 34.7 | 19.2 | 24.3 | 0.98 | 2420 ± 23 | 429 | 12.01 | 1.13 ± 0.03 | 0.0073 |
| BO-4 | 9.7 | 32.2 | 5.3 | 22.2 | 30.6 | 0.92 | 2571 ± 27 | 576 | 14.36 | 1.41 ± 0.05 | 0.005 |
| BO-5 | 6.4 | 16.9 | 29.9 | 19.4 | 27.4 | 0.94 | 2459 ± 38 | 458 | 12.59 | 1.17 ± 0.04 | 0.0047 |
| BO-6 | 33.7 | 5.5 | 32.5 | 6.2 | 22.1 | 0.93 | 2632 ± 52 | 366 | 11.76 | 1.44 ± 0.05 | 0.0043 |
| BO-7 | 5.9 | 33.1 | 26.0 | 19.6 | 15.4 | 0.95 | 2452 ± 24 | 378 | 12.71 | 1.06 ± 0.04 | 0.0041 |
| BO-8 | 9.6 | 20.8 | 23.5 | 18.3 | 27.8 | 0.9 | 2512 ± 28 | 482 | 13.06 | 1.26 ± 0.03 | 0.004 |

![Pareto front and proposal](figures/mobo_front.png)

## Current front (Thermo-Calc alloys)

| Alloy | Solidus | YS 1300 °C | Density | γ_usf (model) |
|---|---:|---:|---:|---:|
| R5-1 | 2822 | 450 | 14.93 | 1.58 |
| R5-10 | 2774 | 427 | 14.40 | 1.47 |
| R5-6 | 2765 | 427 | 14.67 | 1.38 |
| R5-2 | 2760 | 414 | 13.92 | 1.55 |
| R5-11 | 2742 | 385 | 13.66 | 1.43 |
| R5-5 | 2742 | 455 | 14.42 | 1.48 |
| R5-8 | 2739 | 388 | 13.79 | 1.45 |
| R5-9 | 2719 | 315 | 13.46 | 1.24 |
| R5-13 | 2707 | 399 | 13.12 | 1.56 |
| R5-12 | 2705 | 368 | 14.02 | 1.25 |
| R4-3 | 2701 | 338 | 13.52 | 1.28 |
| R5-15 | 2701 | 369 | 13.39 | 1.43 |
| T6 | 2688 | 375 | 12.70 | 1.49 |
| R5-7 | 2683 | 373 | 12.97 | 1.40 |
| R5-3 | 2682 | 349 | 12.90 | 1.32 |
| R4-1 | 2678 | 419 | 13.79 | 1.33 |
| R2-5 | 2663 | 378 | 13.46 | 1.23 |
| R4-4 | 2634 | 275 | 12.93 | 1.12 |
| T2 | 2631 | 556 | 14.59 | 1.41 |
| R2-2 | 2614 | 349 | 12.70 | 1.24 |
| R2-1 | 2607 | 466 | 13.73 | 1.32 |
| R4-2 | 2558 | 373 | 12.88 | 1.14 |
| R2-3 | 2529 | 270 | 12.24 | 1.05 |
| R2-4 | 2524 | 366 | 13.04 | 1.09 |
| #3 | 2521 | 383 | 12.58 | 1.18 |
| R5-4 | 2499 | 312 | 11.85 | 1.10 |
| #1 | 2474 | 444 | 12.90 | 1.16 |
| R2-5m | 2371 | 391 | 11.42 | 1.06 |

## Caveats

- Only solidus and γ_usf carry uncertainty; strength and density are deterministic model outputs, so EHVI cannot account for their model error.
- Maresca–Curtin underpredicts measured strength at high temperature (literature notes, C40), so the 1300 °C values rank alloys rather than predict them.
- γ_usf is an MLIP quantity (V, Ta biased) and a ductility proxy, not a ductility prediction; the GP is trained on few alloys and its uncertainty grows away from them.
- The batch is a proposal for Thermo-Calc (and MACE γ_usf) runs; nothing here is experimentally verified.
