# A Thermo-Calc batch that does not need the strength model

**7 of the 10 proposed alloys (BO-1 to BO-10) add nothing on solidus, density and γ_usf.** They were picked for strength, using a model that failed its test on new alloys. This page proposes 8 others that need neither the strength model nor an answer on T3.

Code: `pipeline/mobo_robust.py`. Same method as `mobo.md` with three changes: strength is not an objective (solidus, density and γ_usf remain); the split limit must hold with P ≥ 0.9 both with T3 as recorded and with T3 read as mass %; and picks must be at least 7 at.% from each other and from every calculated alloy.

## The proposed batch

| ID | Mo | Ta | Nb | V | W | Solidus (°C) | Density (g/cm³) | γ_usf (J/m²) | P(split < 550 °C), lower case | Adds alone |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| BO-11 | 28.2 | 12.1 | 33.2 | 5.6 | 20.9 | 2627 | 12.09 | 1.43 ± 0.03 | 0.98 | +0.012 |
| BO-12 | 10.7 | 31.9 | 30.5 | 5.7 | 21.2 | 2703 | 13.45 | 1.16 ± 0.04 | 0.90 | +0.009 |
| BO-13 | 9.4 | 33.1 | 33.6 | 13.8 | 10.1 | 2497 | 12.28 | 0.98 ± 0.04 | 0.91 | +0.012 |
| BO-14 | 20.5 | 24.3 | 34.0 | 5.1 | 16.1 | 2645 | 12.49 | 1.23 ± 0.03 | 0.90 | +0.012 |
| BO-15 | 9.2 | 30.3 | 22.7 | 5.2 | 32.6 | 2797 | 14.51 | 1.31 ± 0.04 | 0.93 | +0.006 |
| BO-16 | 6.8 | 28.6 | 34.0 | 10.9 | 19.7 | 2583 | 12.88 | 1.09 ± 0.04 | 0.92 | +0.004 |
| BO-17 | 8.1 | 25.5 | 33.7 | 19.3 | 13.4 | 2395 | 11.89 | 1.03 ± 0.04 | 0.93 | +0.001 |
| BO-18 | 12.8 | 24.6 | 33.9 | 10.2 | 18.5 | 2574 | 12.55 | 1.16 ± 0.03 | 1.00 | +0.003 |

"Adds alone" is the gain in three-objective hypervolume from that alloy by itself.

## Compared with the earlier batch

| Batch of 8 | Gain on solidus, density and γ_usf |
|---|---:|
| This one | +0.052 |
| BO-1 to BO-8 | +0.026 |
| BO-1 to BO-8 with BO-9 and BO-10 for BO-1 and BO-6 | +0.012 |
| Random feasible picks (20 draws) | +0.007 ± 0.007 |

Alone, BO-2, BO-3, BO-4, BO-5, BO-7, BO-8, BO-10 add nothing: an alloy already calculated is at least as good on all three counts. They were picked for their predicted strength at 1300 °C. They would still teach the solidus and split models something in the V-rich region.

This comparison favours the new batch, because it was chosen on these three objectives and all batches are scored with the same surrogates. The independent test is the Thermo-Calc run.

## The γ_usf model used here

It is trained on 25 alloys instead of 14: the MACE cells for BO-1 to BO-10 and R5-13 are added. Leave-one-out error 0.073 J/m² (rule of mixtures 0.218). `mobo.md` keeps the 14-alloy model, because those cells are its test.

## MACE check of the batch

Calculated after the batch was frozen and not used for training.

| ID | Predicted (J/m²) | MACE (J/m²) | Cells | Error | z |
|---|---:|---:|---:|---:|---:|
| BO-11 | 1.43 ± 0.03 | 1.39 | 2 | +0.04 | +0.5 |
| BO-12 | 1.16 ± 0.04 | 1.29 | 2 | -0.13 | -1.6 |
| BO-13 | 0.98 ± 0.04 | 1.00 | 2 | -0.02 | -0.2 |
| BO-14 | 1.23 ± 0.03 | 1.24 | 2 | -0.01 | -0.1 |
| BO-15 | 1.31 ± 0.04 | 1.30 | 2 | +0.01 | +0.2 |
| BO-16 | 1.09 ± 0.04 | 1.09 | 2 | -0.00 | -0.0 |
| BO-17 | 1.03 ± 0.04 | 1.06 | 2 | -0.03 | -0.3 |
| BO-18 | 1.16 ± 0.03 | 1.22 | 2 | -0.06 | -0.8 |

8 of 8 alloys: mean error 0.038 J/m², 8 of 8 within 2σ, mean signed error -0.025. The scatter between cells alone would give about 0.059 J/m², so part of this agreement is luck. Do not quote it as the model's accuracy.

## Limits

- The chances were filtered at 0.9 before the compositions were rounded to 0.1 at.%, so one or two sit just under it (0.897).
- Every pick is within 2 at.% of the 5 % or 35 % bound, where the surrogates have fewer neighbours to learn from.
- It is a good batch, not the only one. Another random seed or pool gives different compositions; every variant tried still beat random picks.
- BO-16, BO-17 and BO-18 add little; stop after BO-15 if time is short.
- These alloys have no strength case at all. A strength requirement could rule them out later.
- γ_usf is a stand-in for ductility: ρ = −0.66 with measured strain on 13 alloys, and VEC does as well.
- The earlier batch is not deleted. Which one to run is Sean's choice.
