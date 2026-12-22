# Can today's measurements repair the strength model?

**No, but the random forest was already usable when hot.** At 1000 °C and above the retrained forest is off by 114 MPa, against 231 for guessing the average of the other papers. Without the added measurements it does as well (108 MPa). At 25 °C no planned model beats that guess.

Code: `pipeline/strength_refit.py`. Plan: `docs/preregistration/2026-12-22-strength-refit.md`. The forest of `hea_properties.py` was retrained with the W-Mo-Ta-Nb-V measurements added, and each paper was predicted without using that paper (10 papers, 13 alloys at 25 °C, 10 when hot).

| Pre-registered check | Needed | Got | |
|---|---:|---:|---|
| Forest error at 25 °C | ≤ 179 MPa | 258 MPa | **fail** |
| Rank correlation at 25 °C | ≥ 0.50 | 0.14 | **fail** |
| Forest error at 1000 °C and up | ≤ 173 MPa | 114 MPa | pass |

By the plan, that makes the forest **usable for hot strength only**. No default was changed.

| Mean error (MPa) | 25 °C | 1000 °C and up |
|---|---:|---:|
| Retrained forest | 258 | 114 |
| Average of the other papers | 239 | 231 |
| Maresca–Curtin, rescaled on the other papers | 265 | 175 |
| Maresca–Curtin as it is | 280 | 198 |
| Forest without the added data (looked at afterwards) | 275 | 108 |
| Retrained forest without three odd values (looked at afterwards) | 206 | 108 |

The three odd values are two powder-processed samples (WMoTaNbV 2612 MPa, MoNbTaW 1217 MPa) and a second report of MoNbTaW (996 MPa). They are in the forest's own data, so the plan kept them. Removing them helps at 25 °C (206 MPa, against 239 for the average), but not enough to pass, and that was found after the result.

## Finalists when hot

Forest trained on all the data, in MPa. The typical miss is about 114 MPa, and single alloys have been missed by over 200.

| Alloy | 1000 °C | 1300 °C |
|---|---:|---:|
| R5-1 | 692 | 552 |
| R5-2 | 689 | 549 |
| R5-13 | 652 | 545 |
| R5-4 | 762 | 581 |
| T6 | 612 | 520 |

The finalists differ by 61 MPa at 1300 °C, less than the error, so this does not rank them.

## Limits

- Most of the added values are transcribed and not yet checked against their papers (`docs/research/run-2026-12-22/factcheck-strength-data.md`).
- Room-temperature strength depends on processing, grain size and impurities, which none of these models sees. Two laboratories differ by up to 269 MPa on the same nominal cast alloy. A compression test of a finalist would settle more than another model.
- Few alloys and papers, so the error itself is uncertain.
