# Creep ranking (power-law creep)

**Code:** `pipeline/creep.py`. **Report:** `reports/creep.md`.

## What it predicts
Creep **strength** (stress for a fixed creep rate) and creep **rate** (at 100 MPa)
relative to alloy R5-1, at 1100, 1300 and 1500 °C. Absolute values cannot be given because
the pre-factors A and D0 are unknown for these alloys.

## Model
Mukherjee-Bird-Dorn: ε̇ = A·D·G·b/(kT)·(σ/G)^n, D = D0·exp(−Q/RT), with
Q = 17·R·Tm (Brown-Ashby correlation), G from rule-of-mixtures Hill modulus softened as
G0[1 − 0.5(T − 300)/Tm], b from Vegard's law, n = 4.
Tm is the Thermo-Calc solidus for the 50 calculated alloys and the solidus GP mean for any
other composition (the API reports which in `creep.solidus_source`).

## Validation
**None against creep data.** Sensitivity only: the ranking at 1300 °C barely moves for
n = 3-5 and κ = 0.3-0.7 (`reports/creep.md`). Creep strength tracks the solidus almost
exactly (ρ 0.98 across the 28 single-phase alloys), so within this model it largely
duplicates the solidus objective.

## Limitations
- Ranking only; no creep lives or absolute rates.
- Power-law (climb) regime only, roughly above half the melting point.
- No sluggish diffusion, solute drag, grain size or oxidation.
- For new compositions the GP solidus uncertainty (sd in `solidus`) propagates
  exponentially: 100 °C of solidus is roughly 3× in creep rate at 1300 °C.
