# Solidus and split-temperature surrogates

**Code:** `pipeline/active_learning.py` (`gp`, `loo`); used by `api.py`, `mobo.py`,
`dashboard.py`, `study_design.py`. **Report:** `reports/study_results.md`,
`reports/active_learning.md`.

## What it predicts
- **Solidus** (°C), equilibrium, from Thermo-Calc 2026a with TCHEA6 v6.1.
- **Split temperature** (°C): highest temperature at which two BCC phases coexist. 500 °C
  means single-phase over the whole calculated range (500-3000 °C); the data cannot
  resolve anything lower.
- **P(single phase to 550 °C)** = Φ((550 − mean)/sd) from the split model.

## Inputs and training data
Five mole fractions. Training set: the 50 alloys in `data/calphad/calphad_vs_ml.csv`,
chosen over five active-learning rounds (not a random sample of the system).
Kernel: constant × anisotropic RBF + white noise, `normalize_y=True`, 5 optimizer restarts,
seed 0.

## Uncertainty
The GP's own sd is multiplied by a calibration factor so that leave-one-out errors are one
sd on average (`loo`'s `calib`; never below 1). The API returns the factor it used.

**One suspect alloy dominates that factor.** T3 looks like a mass-% entry error
(`reports/validation.md`). With it the factor is 6.3 for the solidus and 2.47 for the split;
without it, 1.0 and 1.33. Until T3 is rerun, solidus ± values from the API, the dashboard and
the optimizer are about six times too wide.

## Validation (from the reports)
| Check | Solidus | Split temperature |
|---|---:|---:|
| Leave-one-out MAE, all 50 alloys | 10 °C (ρ 0.99) | 26 °C (ρ 0.85) |
| Guessing the mean | 154 °C | 113 °C |
| Prospective, each round predicted from earlier rounds only | 8-28 °C per round (mean guess: 148-241 °C) | see `reports/figures/prediction_by_round.png` |

Thermo-Calc itself: TCHEA6 predicts single-phase BCC for all four alloys in this family
with experimentally reported phases (MoNbTaW, NbTaVW, MoNbTaV, WMoTaNbV), which is a test of
agreement, not of predicted failures (`reports/finalists.md`).

## Limitations
- It reproduces **Thermo-Calc**, not experiment. Database errors propagate.
- Reliable only near the calculated alloys. The API's `domain.in_domain` flag uses the
  dashboard's rule: nearest calculated alloy within 0.12 (mole-fraction distance) and solidus
  sd ≤ 60 °C. Most training alloys have every element between 5 and 35 %.
- Probabilities assume the GP's smooth shape is right; treat them as a ranking.
- Ten alloys were calculated at compositions other than planned (input errors); they are
  used at the compositions actually calculated.
