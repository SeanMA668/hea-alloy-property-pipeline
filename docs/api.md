# Python API

```python
from pipeline.api import predict, validate_composition, CompositionError

r = predict({"W": 31.9, "Mo": 29.3, "Ta": 10.0, "Nb": 22.9, "V": 5.9})   # R5-13
r["solidus"]          # {'mean_C': ..., 'sd_C': ..., 'loo_mae_C': 10.1, 'calibration_factor': ...}
r["creep"]["strength_rel_1300C"]   # 0.72, same as data/calphad/creep_ranking.csv
```

## `predict(composition, temperatures_C=(25, 1000, 1300), surrogates=True) -> dict`

**Input.** A mapping of element to **mole percent**. Allowed keys: W, Mo, Ta, Nb, V;
missing elements count as 0. Values must be finite, non-negative and sum to 100 ± 0.1.
Fractions that sum to 1 are rejected with a hint rather than rescaled, because a unit
mix-up (mass % entered as mole %) is a mistake this project has already made once.
Invalid input raises `CompositionError` (a `ValueError`).

**Output.** A JSON-serialisable dict:

| Key | Content | Model card |
|---|---|---|
| `composition_mol_pct` | validated input, all five elements | |
| `thermocalc` | present only if the composition is one of the 50 calculated alloys (within 0.05 at.%): its Thermo-Calc solidus, split temperature, single-phase flag | |
| `solidus` | GP mean and calibrated sd (°C), leave-one-out MAE, calibration factor | [surrogates](models/surrogates.md) |
| `split` | same, for the two-BCC split temperature, plus `p_single_phase_to_550C` | [surrogates](models/surrogates.md) |
| `domain` | distance to the nearest calculated alloy, `in_domain` (≤ 0.12 and solidus sd ≤ 60 °C, same rule as the dashboard), whether every element is within 5–35 % | [surrogates](models/surrogates.md) |
| `gamma_usf_Jm2` | mean and sd of the (110)[111] unstable stacking-fault energy | [γ_usf](models/gamma_usf.md) |
| `density_gcc` | rule-of-mixtures density | [density](models/density_cost.md) |
| `yield_strength_MPa` | `{"25C": ..., "1000C": ..., "1300C": ...}` | [strength](models/strength.md) |
| `ductility` | Pugh B/G, Cauchy pressure, VEC, Poisson ratio, B, G and the three threshold flags | [ductility](models/ductility.md) |
| `creep` | creep strength and creep rate relative to R5-1 at 1100/1300/1500 °C, Q, and whether the solidus came from Thermo-Calc or the GP | [creep](models/creep.md) |
| `cost` | $/kg raw material at 2025 prices and with the October 2026 W price; EU supply-risk score | [cost](models/density_cost.md) |

With `surrogates=False` the GP blocks (`solidus`, `split`, `domain`, `gamma_usf_Jm2`) are
skipped, and `creep` is returned only for the calculated alloys (it needs a solidus).

**Consistency with the reports.** `predict` reuses the report code and fits the GPs the
same way (`seed=0`, all 50 alloys), so a study alloy gets the numbers in `data/calphad/`;
`tests/test_api.py` checks this for R5-13 against the creep, cost, ductility and study
tables.

**Speed.** The first call fits three GPs including leave-one-out calibration (about 15 s
on one core); they are cached for the rest of the process.
