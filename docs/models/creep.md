# Creep ranking (power-law creep)

**Code:** `pipeline/creep.py`. **Report:** `reports/creep.md`.

## What it predicts
Creep **strength** (stress for a fixed creep rate) and creep **rate** (at 100 MPa)
relative to alloy R5-1, at 1100, 1300 and 1500 °C. Absolute values cannot be given because
the pre-factors A and D0 are unknown for these alloys.

## Model
Mukherjee-Bird-Dorn: ε̇ = A·D·G·b/(kT)·(σ/G)^n, D = D0·exp(−Q/RT), with
Q = 17·R·Tm (Cahoon & Sherby 1992), G = √(C44·(C11 − C12)/2) from rule-of-mixtures elastic
constants (within 2 % of the Hill average for the finalists), softened as
G0[1 − 0.5(T − 300)/Tm], b from Vegard's law, n = 4.
Tm is the Thermo-Calc solidus for the 50 calculated alloys and the solidus GP mean for any
other composition (the API reports which in `creep.solidus_source`).

## Validation
**No creep rates to check against.** One partial check: the model's Q for equiatomic WMoTaNbV
(386 kJ/mol) is 3-26 % above the 307-373 kJ/mol measured for that alloy at high temperature.
Sensitivity: the ranking at 1300 °C barely moves for
n = 1-5 and κ = 0.3-0.7 (lowest ρ 0.981, `reports/creep.md`). At n = 1, seen in the one
W-Mo-Ta-Nb-V creep study, the differences between alloys become far larger. Creep strength tracks the solidus almost
exactly (ρ 0.98 across the 28 single-phase alloys), so within this model it largely
duplicates the solidus objective.

## Limitations
- Ranking only; no creep lives or absolute rates.
- Power-law (climb) regime only, roughly above half the melting point.
- No sluggish diffusion, solute drag, grain size or oxidation.
- For new compositions the GP solidus uncertainty (sd in `solidus`) propagates
  exponentially: 100 °C of solidus is roughly 3× in creep rate at 1300 °C.
