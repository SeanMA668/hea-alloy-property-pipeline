# Multi-objective Bayesian optimization

Code: `pipeline/mobo.py`. Picks the next compositions to calculate by how much they are expected to grow the four-objective Pareto front, rather than by one goal at a time (`active_learning.py`) or by spreading along a predicted front (`study_design.py`).

## Objectives and models

| Objective | Direction | Model | Check |
|---|---|---|---|
| Solidus | max | Gaussian process on 50 Thermo-Calc results | leave-one-out MAE 10 °C |
| Yield strength at 1300 °C | max | Maresca–Curtin, elemental inputs (`strength_model.py`) | mean error 154 MPa at room temperature (n = 4) |
| Density | min | rule of mixtures | 0.3 % median error on measured alloys |
| γ_usf (110)[111] | min | Δ-learning: rule of mixtures of MACE elemental values + GP on SQS residuals (14 alloys, 26 SQS cells) | leave-one-out below |
| Constraint: single-phase BCC to 500 °C | P ≥ 0.9 | split-temperature GP, calibrated | leave-one-out MAE 26 °C |

γ_usf stands in for ductility because it separated R5-4 from R5-1 with no overlap across six random cells each, while D's surface-energy half added scatter (`mlip_alloy_d.md`).

## Δ-learning check for γ_usf (leave-one-alloy-out)

| Alloy | SQS mean | Rule of mixtures | Δ-learning GP (± sd) |
|---|---:|---:|---:|
| #1 | 1.12 | 1.04 | 1.18 ± 0.06 |
| MoNbTaVW | 1.30 | 1.11 | 1.33 ± 0.04 |
| MoNbTaW | 1.40 | 1.16 | 1.45 ± 0.05 |
| R2-3 | 0.99 | 0.94 | 1.02 ± 0.05 |
| R2-5 | 1.26 | 1.13 | 1.30 ± 0.08 |
| R2-5m | 1.09 | 1.02 | 1.10 ± 0.06 |
| R5-1 | 1.60 | 1.25 | 1.52 ± 0.06 |
| R5-12 | 1.18 | 1.08 | 1.26 ± 0.05 |
| R5-15 | 1.37 | 1.12 | 1.36 ± 0.09 |
| R5-2 | 1.48 | 1.26 | 1.59 ± 0.04 |
| R5-4 | 1.08 | 0.99 | 1.11 ± 0.06 |
| R5-8 | 1.60 | 1.17 | 1.43 ± 0.03 |
| T2 | 1.45 | 1.15 | 1.33 ± 0.06 |
| T6 | 1.64 | 1.24 | 1.40 ± 0.04 |

Mean absolute error: rule of mixtures 0.207 J/m², Δ-learning 0.076 J/m². Spearman ρ: 0.95 vs 0.91. The rule of mixtures underestimates γ_usf for every alloy (chemical disorder raises the fault energy) but already ranks them well; the GP removes most of the offset at the cost of slightly noisier ranking, and is least accurate for the W-rich alloys (T6, R5-8). Training cells are single SQS cells for most alloys, so each value carries about ±0.13 J/m² of configuration scatter. Model uncertainty is inflated by a leave-one-out calibration factor of 1.00.

**Trade-off found:** across the feasible pool, predicted solidus and γ_usf are strongly correlated (Spearman ρ = 0.81): compositions that melt higher also resist dislocation nucleation more. No composition is best on both, which is why the batch spans the front instead of converging on one alloy.

## Acquisition

1075 of 6000 random compositions (each element 5–35 %) pass the single-phase constraint. The current front is the 28 non-dominated alloys among the 28 Thermo-Calc single-phase alloys (with four objectives almost every alloy is non-dominated, which is why hypervolume, not front membership, is the measure used). Expected hypervolume improvement is estimated by Monte Carlo, sampling solidus and γ_usf from their posteriors and weighting by the probability of staying single-phase.

- Normalised hypervolume of the current front: 0.222
- After the proposed batch (at predicted means): 0.268 (+0.046)
- Same-size random feasible batch: +0.013 ± 0.005 (20 draws)

## Proposed batch

Order for Thermo-Calc entry is Mo, Ta, Nb, V with W as balance, mole percent.

| ID | Mo | Ta | Nb | V | W | P(single) | Solidus (°C) | YS 1300 °C (MPa) | Density | γ_usf (J/m²) | EHVI |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| BO-1 | 33.6 | 10.2 | 33.3 | 6.7 | 16.2 | 0.94 | 2602 ± 35 | 353 | 11.52 | 1.37 ± 0.07 | 0.0143 |
| BO-2 | 6.1 | 26.9 | 16.6 | 22.8 | 27.6 | 0.91 | 2487 ± 39 | 522 | 13.46 | 1.24 ± 0.06 | 0.0123 |
| BO-3 | 9.7 | 32.2 | 5.3 | 22.2 | 30.6 | 0.92 | 2571 ± 27 | 576 | 14.36 | 1.38 ± 0.06 | 0.006 |
| BO-4 | 8.2 | 13.6 | 34.7 | 19.2 | 24.3 | 0.98 | 2420 ± 23 | 429 | 12.01 | 1.16 ± 0.05 | 0.006 |
| BO-5 | 5.0 | 25.3 | 21.4 | 21.8 | 26.5 | 0.93 | 2472 ± 34 | 491 | 13.18 | 1.2 ± 0.06 | 0.0048 |
| BO-6 | 33.7 | 5.5 | 32.5 | 6.2 | 22.1 | 0.93 | 2632 ± 52 | 366 | 11.76 | 1.46 ± 0.07 | 0.0043 |
| BO-7 | 9.2 | 34.4 | 20.8 | 20.8 | 14.8 | 0.91 | 2458 ± 29 | 417 | 12.82 | 1.09 ± 0.06 | 0.0043 |
| BO-8 | 9.2 | 35.0 | 7.9 | 20.7 | 27.2 | 0.98 | 2579 ± 29 | 544 | 14.23 | 1.31 ± 0.06 | 0.0041 |

![Pareto front and proposal](figures/mobo_front.png)

## Current front (Thermo-Calc alloys)

| Alloy | Solidus | YS 1300 °C | Density | γ_usf (model) |
|---|---:|---:|---:|---:|
| R5-1 | 2822 | 450 | 14.93 | 1.58 |
| R5-10 | 2774 | 427 | 14.40 | 1.49 |
| R5-6 | 2765 | 427 | 14.67 | 1.38 |
| R5-2 | 2760 | 414 | 13.92 | 1.57 |
| R5-11 | 2742 | 385 | 13.66 | 1.47 |
| R5-5 | 2742 | 455 | 14.42 | 1.45 |
| R5-8 | 2739 | 388 | 13.79 | 1.44 |
| R5-9 | 2719 | 315 | 13.46 | 1.28 |
| R5-13 | 2707 | 399 | 13.12 | 1.58 |
| R5-12 | 2705 | 368 | 14.02 | 1.25 |
| R4-3 | 2701 | 338 | 13.52 | 1.28 |
| R5-15 | 2701 | 369 | 13.39 | 1.37 |
| T6 | 2688 | 375 | 12.70 | 1.53 |
| R5-7 | 2683 | 373 | 12.97 | 1.43 |
| R5-3 | 2682 | 349 | 12.90 | 1.38 |
| R4-1 | 2678 | 419 | 13.79 | 1.35 |
| R2-5 | 2663 | 378 | 13.46 | 1.28 |
| R4-4 | 2634 | 275 | 12.93 | 1.11 |
| T2 | 2631 | 556 | 14.59 | 1.38 |
| R2-2 | 2614 | 349 | 12.70 | 1.25 |
| R2-1 | 2607 | 466 | 13.73 | 1.30 |
| R4-2 | 2558 | 373 | 12.88 | 1.16 |
| R2-3 | 2529 | 270 | 12.24 | 1.01 |
| R2-4 | 2524 | 366 | 13.04 | 1.07 |
| #3 | 2521 | 383 | 12.58 | 1.16 |
| R5-4 | 2499 | 312 | 11.85 | 1.09 |
| #1 | 2474 | 444 | 12.90 | 1.16 |
| R2-5m | 2371 | 391 | 11.42 | 1.10 |

## Caveats

- Only solidus and γ_usf carry uncertainty; strength and density are deterministic model outputs, so EHVI cannot account for their model error.
- Maresca–Curtin underpredicts measured strength at high temperature (literature notes, C40), so the 1300 °C values rank alloys rather than predict them.
- γ_usf is an MLIP quantity (V, Ta biased) and a ductility proxy, not a ductility prediction; the GP is trained on few alloys and its uncertainty grows away from them.
- The batch is a proposal for Thermo-Calc (and MACE γ_usf) runs; nothing here is experimentally verified.
