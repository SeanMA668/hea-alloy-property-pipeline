# Composition trends against film hardness

**Mixed, and weaker evidence than it looks.** The strength model orders one large set of films well and a small one poorly, so it failed the test as planned.

Code: `pipeline/film_hardness.py`. Plan: `docs/preregistration/2026-12-22-film-hardness.md`. Set A: 311 Mo-Nb-Ta-W films (doi 10.1007/s44210-022-00007-3). Set B: 28 Mo-Nb-Ta-V-W films (doi 10.1016/j.jmrt.2025.02.011). Both were transcribed for the ULTERA database; the values were not checked against the papers.

| Check | Needed | Got | |
|---|---:|---:|---|
| (a) Strength model vs hardness, set A | ρ ≥ 0.50 | 0.83 | pass |
| (b) Strength model vs hardness, set B | ρ ≥ 0.50 | 0.37 | **fail** |
| (c) Rule-of-mixtures modulus vs measured, set A | ρ ≥ 0.50 | 0.87 | pass |

The model needed both (a) and (b).

## Why set A is not strong support

- **It cannot tell the strength model from simple stiffness.** In set A the strength model orders the films almost exactly as the rule-of-mixtures modulus does (ρ = 0.995), so either would score the same.
- The films in set A are far too soft elastically: reduced modulus 140 GPa on average, where the compositions should give about 212. Set B matches (211 vs 215). Porosity or oxygen could explain that. It does not explain the trend, though: allowing for each film's softness, ρ is still 0.74.
- Hardness and measured modulus rise together in set A (ρ = 0.93). With the modulus trend removed, the model's correlation with hardness is 0.19: little is left that stiffness does not already carry.
- One element alone does nearly as well in set A: W content gives ρ = 0.75.

These points were looked at after the result.

## Reading

This does not rescue the strength model, which failed on bulk alloys (`strength_new_data.md`).
