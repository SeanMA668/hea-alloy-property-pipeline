# Can other alloys' loss of strength predict ours at high temperature?

**No: the test failed.** Code: `pipeline/strength_retention.py`. The method and pass marks were committed before fitting (`docs/preregistration/2026-12-22-strength-retention.md`).

## Idea

The Maresca–Curtin (MC) model is about right at room temperature and 1.3–1.9× too low at 1200–1600 °C (`validation.md`). This test keeps its room-temperature value and takes the loss of strength on heating from 22 other refractory BCC alloys (65 hot tests), scaled by melting point. No W-Mo-Ta-Nb-V alloy was used in the fit.

## Result

| Pre-registered check | Needed | Got | |
|---|---:|---:|---|
| Error at 1200–1600 °C, two in-system alloys | ≤ 89 MPa | 288 MPa (MC: 178) | **fail** |
| Error at 600–1000 °C | ≤ 100 MPa | 124 MPa (MC: 100) | **fail** |
| WMoTaNbV stronger than MoNbTaW | 6 of 6 temperatures | 6 of 6 | pass |
| Error of ln(ratio), each training alloy held out | ≤ 0.35 | 0.52 | **fail** |
| Scaling by melting point beats plain temperature | < 0.65 | 0.52 | pass |

![Strength retention](figures/strength_retention.png)

| Alloy | T (°C) | Measured (MPa) | MC (MPa) | This model (MPa) |
|---|---:|---:|---:|---:|
| WMoTaNbV | 600 | 862 | 902 | 1051 |
| WMoTaNbV | 800 | 846 | 757 | 824 |
| WMoTaNbV | 1000 | 842 | 635 | 600 |
| WMoTaNbV | 1200 | 735 | 532 | 407 |
| WMoTaNbV | 1400 | 656 | 446 | 256 |
| WMoTaNbV | 1600 | 477 | 374 | 150 |
| MoNbTaW | 600 | 561 | 559 | 717 |
| MoNbTaW | 800 | 552 | 460 | 581 |
| MoNbTaW | 1000 | 548 | 378 | 442 |
| MoNbTaW | 1200 | 506 | 311 | 315 |
| MoNbTaW | 1400 | 421 | 256 | 211 |
| MoNbTaW | 1600 | 405 | 210 | 132 |

Fit: θ₀ = 0.396, m = 2.01.

**Extra alloy.** The plan was to also score any further W-Mo-Ta-Nb-V alloy found by research run 2026-12-22. One was found: laser-clad NbMoTa, 530 MPa at 1000 °C, about 12 % below full density. This model gives 307 MPa and MC gives 234. Both are far too low; this model is closer. One point does not change the verdict.

**Detail not in the plan.** Hot and room-temperature values were also matched by processing method. Without that step the results are 289, 124 and 0.52, so the verdict is the same.

## What it shows

- Melting point explains part of the loss of strength, but not enough.
- From 1000 °C up, MoNbTaW and WMoTaNbV keep more of their strength than the law allows. At 600 °C they keep less. So the measured curves are flatter than the law.
- At 1200–1600 °C the error comes from the temperature law, not the MC starting value: starting from the measured room-temperature strength still leaves 289 MPa error.
- Most training alloys contain Zr or Hf, and many of those soften quickly. That is a possible reason, seen after the fact and not tested here.

## Decision

Nothing in the pipeline changes. MC stays the high-temperature estimate, to be read as a ranking and a low estimate. No second form was tried on the same data, because choosing among forms after seeing the answer would make a pass meaningless.
