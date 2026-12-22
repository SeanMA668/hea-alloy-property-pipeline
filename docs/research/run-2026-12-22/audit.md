# Integrity audit: run 2026-12-22

Written 2026-12-22 by the integrity-auditor stage. **This is an in-project AI audit, not peer
review. Agents checking agents can share blind spots**: every stage read pages through the same
fetch tool, which returns a model-extracted reading, often from a stored copy.

## Scope

About 105 statements in the body of `notes.md` (sentences and table rows, hand count) were traced
to `claims.md`, `factcheck.md` and the cited project files. Open leads, open questions and
references were checked for consistency with those files. No code was run: this stage has no shell.

## Defects fixed in notes.md

All changes delete or narrow.

1. Q1, C6: "does not analyse MoNbTaW or MoNbTaVW" is now "does not list ... among the alloys it
   analyses individually". The paper also applies the edge theory to 63 alloys from another study
   through hardness data, and they were not listed in the reading.
2. Q1, C10: deleted the claim that the dislocation density was chosen within a stated range. The
   reading confirms this only for the prefactor (18.3, range 17.9-20.1).
3. Q1: "it is not evidence of a coding error" is now "the shortfall alone is not evidence".
4. Q1: "One setting differs" is now "One setting that differs"; others differ too (see R1).
5. Q1 next step: deleted the recommended line-tension run. It is already in `validation.md`.
6. Q2 table, NbMoTa: "no heat treatment" is now "no heat treatment described".
7. Q2: "no alloy with 30-35 % W and little V has been tested at any temperature" now refers only to
   the strength data used in `validation.md`. Absence from our data does not show absence of tests.
8. Q3: deleted "of about 12 % by 677 °C" (V polycrystal fit). The number is second-hand and its
   source was not re-opened here. The direction remains, labelled second-hand.
9. Q4: "The one directly relevant study" is now "... study found".
10. Q4, Gorsse et al.: "mass gain does not capture spallation or vaporisation" is now "spallation
    and vaporisation also affect the single mass-gain value", closer to the paper; "its new
    validation" is now "the new alloys made to validate it".
11. Corrections, item 1: removed an outdated line number and the request to add correction notes.
    Dated notes are now in all three run-2026-11-09 files.
12. Corrections: deleted the status paragraph. `reports/validation.md` now has the new wording, with
    both plateau ranges, so the paragraph was out of date.

## Sources re-opened

"Full text" means the document loaded and the passage was read through the extraction tool.

| Source | Access | Result |
|---|---|---|
| Li et al. 2019, PMC6385082 [C17] | full text | 530 MPa at 1000 °C, 0.001 /s, Nb31.26 Mo32.90 Ta35.84, 10.486 against 11.913 g/cm3 (12 % low, gas porosity): confirmed. Also 874 MPa at 25 °C |
| Tseng et al. 2022, PMC9586648 [C18] | full text | All eight homogenised values, 2100 °C for 2 h, 1e-3 /s: confirmed |
| Baruffi et al. 2022 [C4-C6] | full text | Coefficient 1/6, fitted E_p, W-Ta exception, element table: confirmed |
| arXiv:2511.01095 [C28, C29] | full text | 77 alloys, error 11.08 mg/cm2, magnitude target: confirmed |
| Senkov et al. 2011, ADA550865 [C32, D6] | full text | Specimens cut from cast buttons, 0.001 /s, all 14 strengths: confirmed |
| arXiv:1901.02100 [C1-C3] | full text, two readings | 1/12; 10-15 % decrease; predictions below experiment; both plateau ranges: confirmed |
| Lee et al. 2021, PMC8446014 [C14] | full text | Confirmed |
| Wen & Titus 2023 [C8] | full text | Solute inputs for Nb, Ti, Zr, Mo only: confirmed |
| Wang et al. 2026 [C9] | full text | Confirmed |
| Rao et al. 2025 [C10, C11] | full text | Confirmed, except the density wording (item 2) |
| Wan et al. 2021 [C19] | full text | 172 MPa at 1600 °C: confirmed |
| Alvi et al. 2020 [C20] | full text | 1136 / 830 / 425 MPa: confirmed |
| Cook et al. 2024 [C21] | full text | 380 / 341 / 140 MPa, tension; no strain rate in the text: confirmed |
| Featherston & Neighbours 1963 [C22] | full text | Percentages recomputed as 6.3, 1.5 and 2.7: confirmed |
| Tungsten to 1800 °C, 1967 [C23] | abstract only | Range confirmed; no values shown |
| Dickinson & Armstrong 1967 [C24] | abstract only | Confirmed |
| NbTaTiV manuscript [C25] | full text | Table 1: confirmed |
| Epishin & Lisovenko 2025 [C26] | abstract only | Confirmed |
| Wang et al. 2022, Crystals [C27] | first 100000 of 136811 characters | Minimum near 500 K, calculated: confirmed |
| arXiv:2512.15958 [C30] | full text | 2.4 predicted, 70.8 measured: confirmed. The same alloy appears in a later batch as 1.2 and 70.3. Best value 0.6 confirmed; 0.9 not returned by this reading |
| Lu et al. 2022 [C31] | full text | Curves only, and the ranking: confirmed |
| Gorsse et al. 2025 | full text (UCLouvain repository) | 886 observations and three new alloys: confirmed. One figure refers to 861 unique observations |

## Not verified

- **PMC13452336** (oxidation dataset): two more tries here, both rate-limited, after the four
  recorded in the notes. The Q4 answer stays provisional.
- Not re-opened: Ghafarollahi & Curtin 2022 [C12] and Maresca & Curtin 2020, screw paper [C13]
  (both abstract only at fact-check), and the secondary page quoting the V polycrystal fit.
- No equation is certified for coding.
- The 0.9 mg/cm2 in C30 rests on `claims.md` and `factcheck.md` only.
- Report numbers were compared with the reports, not regenerated. Two were checked by hand: the
  243 MPa estimate (244 obtained) and the NbMoTa prediction of 234 MPa (234 obtained).

## Problems in reports (not edited)

**`reports/validation.md`**

- **R1. "Does another published constant fix it?"** Only the coefficient is changed. Baruffi et al.
  also use a Taylor factor of 3.06 and an exponent of 0.91, so this is a sensitivity test of our
  model, not a test of theirs. They also say 1/6 gives better overall predictions for their alloys,
  which the section omits.
- **R2. Same section:** "helps a little when hot" holds only at 1200-1600 °C (178 to 148 MPa). At
  600-1000 °C the error rises from 100 to 113 MPa.
- **R3. "A third alloy":** source values and caveats are right. The section omits the same paper's
  25 °C strength of 874 MPa; the model gives about 708 MPa there (hand calculation).
- **R4.** "Only two alloys have high-temperature data" and the limitation "rests on two alloys from
  one study" now conflict with the third-alloy section. They should say "the averages".
- **R5. Limitations:** the elastic-constants item matches P2. "No finalist-like composition ... has
  been tested at any temperature" should be limited to the dataset.
- **R6.** "Lower bounds" in the summary table is too strong for two alloys; "low estimates" fits.

**`reports/strength_retention.md`**

- **R7.** "MoNbTaW and WMoTaNbV keep more of their strength when hot than the law allows" is not true
  at every temperature. As a fraction of room-temperature strength, WMoTaNbV keeps less than the law
  at 600 °C (0.69 against 0.74), and MoNbTaW keeps less at 600 and 800 °C (0.53 against 0.77, 0.52
  against 0.63).
- **R8.** "The error is in the temperature law, not the MC starting value" is shown only for
  1200-1600 °C (289 against 288 MPa).
- **R9.** The pre-registration says further W-Mo-Ta-Nb-V values found in this run will be scored and
  reported whatever they show. NbMoTa (530 MPa at 1000 °C) was found, but the report does not score
  it. By hand the law gives about 307 MPa.

The failed verdict, the pass marks and the training counts (22 alloys, 65 tests, 15 alloys with Zr
or Hf) agree with the pre-registration and the training table.

## Result

No unsupported statement known to this audit remains in `notes.md`. The sign-off covers `notes.md`
only; R1-R9 are open.

SIGN-OFF: PASS
