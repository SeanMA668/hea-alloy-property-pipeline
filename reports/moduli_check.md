# Rule-of-mixtures moduli against DFT

**The order is right; the size is off by about 11 %.** The shear modulus used in the strength, creep and ductility models ranks 160 alloys almost exactly as DFT does, but is lower for every one.

Code: `pipeline/moduli_check.py`. DFT: EMTO-CPA at 0 K, ternary Mo-Nb-V-W alloys, no Ta (doi 10.1016/j.calphad.2024.102769, transcribed for the ULTERA database). Plan: `docs/preregistration/2026-12-22-dft-moduli.md`.

| Pre-registered check | Needed | Got | |
|---|---:|---:|---|
| Rank correlation of G | ≥ 0.90 | 0.99 | pass |
| Mean difference in G | ≤ 10 % | 11.5 % | **fail** |
| Mean difference in B | ≤ 5 % | 5.1 % | **fail** |

As a whole the check **failed**: two limits were missed narrowly. The project's G is 1–20 % below DFT. Part of that is expected, because the project uses room-temperature measurements and the DFT is for 0 K; this check cannot say which side is closer to a real alloy. The Pugh ratio B/G also keeps its order (ρ = 0.92, not pre-registered).

The strength model's errors on unseen alloys (`strength_new_data.md`) reach about 60 %, and go both ways. A modulus that is 1–20 % low does not explain them. This set has no Ta, which most of those alloys contain.
