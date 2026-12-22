# The strength model on nine alloys it had never seen

**The model failed at room temperature.** Its mean error is 346 MPa, against 154 on the four alloys used before, and it does not beat guessing 1340 MPa for every alloy (319 MPa). The good four-alloy result did not generalise.

Code: `pipeline/strength_new_data.py`. Data: `data/validation/ultera_in_system.csv`, transcribed by Adam Krajewski (Penn State) for the ULTERA database, with each paper's DOI ([source](https://github.com/amkrajewski/ULTERA-contribute-amkrajewski)). The plan and pass marks (`docs/preregistration/2026-12-22-new-strength-data.md`) were pushed to GitHub before any value was read. Nothing was fitted.

**How far the data are checked.** Eight of the 27 main values were seen in excerpts of the papers themselves, and none was contradicted. The other 19, including the whole W25Mo19Ta34Nb17V5 series, rest on the transcription (`docs/research/run-2026-12-22/factcheck-strength-data.md`). The main verdict does not depend on them: the three room-temperature values confirmed by an abstract alone carry 1507 MPa of error, and check (a) allows 1386 MPa for all 9 alloys together. The comparison with a constant guess does depend on them.

**Two corrections to the plan's wording.** NbMoTa was new as a cast alloy, but the model had already been compared with a laser-clad NbMoTa (`validation.md`). And the 811 MPa of MoNbTaV at 1000 °C was already noted in research run 2026-11-09, so not every value was unknown. Neither changes a verdict.

## Pre-registered checks

| Check | Needed | Got | |
|---|---:|---:|---|
| (a) Mean error at 25 °C, 9 alloys | ≤ 154 MPa | 346 MPa | **fail** |
| (b) Rank correlation at 25 °C | ≥ 0.60 | 0.28 | **fail** |
| (c) Beats one constant guess | < 319 MPa | 346 MPa | **fail** |
| (d) Reads low for every alloy at 1200–1600 °C | measured/model > 1 | 0.57 to 1.76 | **fail** |
| (e) Correction from the two Senkov alloys, 1000 °C and up | ≤ 133 MPa | 203 MPa (model alone 199) | **fail** |

![Strength on new data](figures/strength_new_data.png)

## Room temperature

| Alloy (at.%) | Measured (MPa) | Model (MPa) | Error | Paper |
|---|---:|---:|---:|---|
| W7Mo7Ta26Nb15V45 | 1720 | 1446 | -274 | 10.1016/j.jmrt.2026.05.105 |
| W20Mo20Ta20Nb40 | 1251 | 773 | -478 | 10.1016/j.intermet.2024.108379 |
| W25Mo19Ta34Nb17V5 | 1231 | 1057 | -174 | 10.1016/j.msea.2025.149507 |
| W15Mo15Ta15Nb55 | 1055 | 587 | -468 | 10.1016/j.intermet.2024.108379 |
| W5Mo30Ta5Nb35V25 | 1053 | 1311 | +258 | 10.1016/j.actamat.2023.118784 |
| W5Mo25Nb50V20 | 974 | 1164 | +190 | 10.1016/j.actamat.2023.118784 |
| Mo33Ta33Nb33 | 963 | 708 | -255 | 10.1016/j.ijrmhm.2026.107677 |
| W10Mo10Ta10Nb70 | 945 | 384 | -561 | 10.1016/j.intermet.2024.108379 |
| Mo45Ta5Nb35V15 | 752 | 1204 | +452 | 10.1016/j.actamat.2023.118784 |

The errors go both ways, so no single factor fixes them. The three alloys from one paper (10.1016/j.actamat.2023.118784: little or no W, much Mo and Nb) are weaker than the model says; the other six are stronger. The Nb-rich, V-free alloys are missed most.

**The measurements scatter too.** Different laboratories give 1010, 1058, 1196 MPa for MoNbTaW and 1256 and 1525 MPa for MoNbTaV. That is up to about 269 MPa, large but smaller than the worst model errors.

## The alloy closest to a finalist

W25Mo19Ta34Nb17V5 is the nearest measured alloy to R5-1 (W35Mo21Ta29Nb8V6). The model is 14 % low at 25 °C (1057 vs 1231 MPa), 1.8× low at 1000 °C (401 vs 706) and 2.0× low at 1300 °C (292 vs 591). For W-rich, low-V alloys like R5-1, R5-2 and R5-13 the model is therefore probably an underestimate. One alloy cannot prove that.

## Does it still rank alloys? (exploratory, not pre-registered)

All alloys together, earlier ones included, one value per alloy:

| Temperature (°C) | Alloys | Rank correlation | Typical measured/model |
|---:|---:|---:|---:|
| 25 | 14 | 0.59 | 1.16 |
| 600 | 6 | 1.00 | 1.38 |
| 800 | 6 | 0.94 | 1.66 |
| 1000 | 8 | 0.98 | 1.96 |
| 1300 | 6 | 0.26 | 1.08 |

The ranking looks good at 600–1000 °C, on few alloys (three of the new ones differ only in Nb content), and is poor at 1300 °C (ρ = 0.26), which is the temperature the optimizer uses. Two of the alloys that break it at 1300 °C, Mo45Ta5Nb35V15 and W5Mo25Nb50V20, are Mo- and Nb-rich with little W; the model has no softening mechanism other than thermally activated glide. This was looked at after the result was known, so treat it as a lead, not a finding.

**V-rich alloys.** The project once tested a MACE volume correction that weakens V-containing alloys and did not adopt it (`mlip_strength.md`). On these nine alloys it lowers the mean error from 346 to 295 MPa. It fixes most of the three that were too strong, not the six that were too weak. So it may be right about V, but something else is missing in alloys with little V.

## The two proposed high-temperature fixes

| Mean error (MPa), averaged per alloy | Model | Corrected by Senkov ratio | Strength-retention model |
|---|---:|---:|---:|
| 600–1000 °C | 234 | 158 | 158 |
| 1000 °C and up | 199 | 203 | 176 |

Neither is adopted. The retention model had already failed its own test (`strength_retention.md`); its fitted numbers are unchanged here.

## The random forest does better when hot

`hea_properties.py` has a second strength model, a random forest trained on 295 tests of many BCC alloy families. It was put through its own pre-registered test on the same alloys (`docs/preregistration/2026-12-22-ml-strength-new-data.md`).

| Check | Needed | Got | |
|---|---:|---:|---|
| Mean error at 25 °C | ≤ 196 MPa | 278 MPa | **fail** |
| Beats the physics model and one guess at 25 °C | < 319 MPa | 278 MPa | pass |
| Rank correlation at 25 °C | ≥ 0.60 | -0.07 | **fail** |
| Mean error at 1000 °C and up | < 199 MPa | 108 MPa | pass |

**As a whole the forest failed too:** the plan asked for all four, so it is not adopted. At room temperature neither model is reliable for a new composition. At 1000 °C and above the forest has a lower average error (108 vs 199 MPa), and at 600–1000 °C too (81 vs 234). Guessing the average of the two Senkov alloys at each temperature gives 208 MPa, so the forest does add information. Its training data include MoNbTaW (25–1600 °C) and MoNbTaV (25 °C) from other laboratories; on the new alloys only, the errors at 1000 °C and up are 115 and 190 MPa. At 1300 °C it misses two of the four new alloys by over 200 MPa, worse than the physics model does. It averages over what it has seen, so it squeezes differences between alloys.

Finalists, in MPa:

| Alloy | Forest, 1000 °C | Forest, 1300 °C | Physics model, 1000 °C | Physics model, 1300 °C |
|---|---:|---:|---:|---:|
| R5-1 | 576 | 550 | 579 | 450 |
| R5-2 | 576 | 550 | 537 | 414 |
| R5-13 | 576 | 550 | 519 | 399 |
| R5-4 | 754 | 644 | 424 | 312 |
| T6 | 575 | 548 | 492 | 375 |

At 1300 °C the forest puts the finalists within 96 MPa of each other, less than its own error, so it does not support picking a finalist by strength. Its highest is R5-4, which the physics model ranks lowest, so the finalist strength order is open.

## What changes

- Six of the optimizer's eight picks rested on this strength model; `mobo_robust.md` has a batch that does not.
- Do not quote 154 MPa as the model's accuracy without this result beside it.
- The finalist strength order (R5-1 > R5-2 > R5-13 > T6 > R5-4) is a model output with weak support at 25 and 1300 °C.
- The model stays in the pipeline as an input-only estimate until Sean decides; no default was changed.
- These measurements could now train a better model. That needs its own plan and held-out test.

## Limits

- Mo45Ta5Nb35V15 broke at about 1 % strain at 25 °C, so its 752 MPa may be limited by fracture, not yielding.
- Nominal compositions. Grain size, impurities and early fracture differ between papers and are not in the model.
- The values for W25Mo19Ta34Nb17V5 were read off a figure by the transcriber.
- Strain rates are as listed (10⁻⁴ to 10⁻² s⁻¹), 10⁻³ where none is given.
