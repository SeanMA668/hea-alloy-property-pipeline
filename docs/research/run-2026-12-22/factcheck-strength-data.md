# Fact-check: transcribed strength data (run 2026-12-22)

File checked: `data/validation/ultera_in_system.csv`.

## Result

**None of the 27 yield strengths was verified. All are NOT CHECKED.** No value was
contradicted either.

Method: WebSearch only, "extended" mode, 16 searches (the limit). WebFetch was not used, as
instructed. Every search returned page titles and URLs only, with no abstract, table or body
text. No paper, abstract or excerpt was read. The access label for every item is
**title-only**, which is weaker than abstract-only.

A search query that contained a number and returned the right paper is not evidence for that
number. The queries included the claimed values, and no value came back in any result.

## Verdicts

"Matches CSV" means only that the value in the request equals the value in the file.

| # | DOI | Values (MPa) | Matches CSV | Paper identified by title | Verdict |
|---|---|---|---|---|---|
| 1 | 10.1016/j.intermet.2024.108379 | Nb40/55/70 at 25 C: 1251/1055/945 | yes | yes | NOT CHECKED (3) |
| 1 | same | Nb40: 514/478/456 at 600/800/1000 C | yes | yes | NOT CHECKED (3) |
| 1 | same | Nb55: 488/437/414 at 600/800/1000 C | yes | yes | NOT CHECKED (3) |
| 1 | same | Nb70: 465/447/383 at 600/800/1000 C | yes | yes | NOT CHECKED (3) |
| 2 | 10.1016/j.actamat.2023.118784 | Mo45Nb35Ta5V15: 752 (25 C), 263 (1300 C) | yes | yes | NOT CHECKED (2) |
| 2 | same | Mo25Nb50V20W5: 974, 253 | yes | yes | NOT CHECKED (2) |
| 2 | same | Mo30Nb35Ta5V25W5: 1053, 480 | yes | yes | NOT CHECKED (2) |
| 3 | 10.1016/j.msea.2025.149507 | 1231 (25 C), 706 (1000 C), 591 (1300 C) | only as means of two rows | no | NOT CHECKED (3) |
| 4 | 10.1016/j.jmrt.2026.05.105 | 1720 | yes | probable | NOT CHECKED (1) |
| 5 | 10.1016/j.ijrmhm.2026.107677 | 963 | yes | no | NOT CHECKED (1) |
| 6 | 10.1016/j.scriptamat.2020.09.027 | 1256 (25 C), 811 (1000 C) | yes | yes | NOT CHECKED (2) |
| 7 | 10.1038/s41524-023-01095-4 | 1010 (25 C), 460 (1300 C) | yes | yes | NOT CHECKED (2) |

Also NOT CHECKED: the 1673 K / 24 h anneal (item 1), the authors' Maresca-Curtin predictions at
1300 C (item 2), and whether room-temperature specimens fractured early (item 2).

## What the searches returned (titles only)

1. "Effect of Nb content on the mechanical properties of Nbx(MoTaW)(1-x) (x = 0.4, 0.55, and
   0.7) refractory multicomponent alloys".
   https://www.sciencedirect.com/science/article/abs/pii/S0966979524001985
   The title confirms the three compositions, and nothing else.
2. "High-throughput exploration of the WMoVTaNbAl refractory multi-principal-element alloys under
   multiple-property constraints". https://www.osti.gov/biblio/1960541 ; accepted manuscript
   https://www.osti.gov/pages/servlets/purl/1960541 ("Accepted to Acta Materialia, Feb 2023") ;
   https://www.sciencedirect.com/science/article/abs/pii/S1359645423001155
3. No result could be tied to this DOI in three searches. A different paper with a similar topic
   came up: "Homogenization of Dendritic Structures and the High-Temperature Strength of the
   Refractory High-Entropy Alloy MoNbTaVW",
   https://www.osti.gov/pages/biblio/2998489-homogenization-dendritic-structures-high-temperature-strength-refractory-high-entropy-alloy-monbtavw
   (journal page https://link.springer.com/article/10.1007/s11661-025-07959-2). It has a
   different DOI and must not be used as a check on item 3.
4. "Achieving dynamic strength-plasticity synergy in refractory high-entropy alloys via machine
   learning". https://www.sciencedirect.com/science/article/pii/S2238785426021848
   Matched by topic, not confirmed: neither the DOI nor the alloy formula appeared in the result.
5. No result could be tied to this DOI in two searches.
6. "Designing VxNbMoTa refractory high-entropy alloys with improved properties for
   high-temperature applications".
   https://www.sciencedirect.com/science/article/abs/pii/S1359646220306266 ;
   https://pure.bit.edu.cn/en/publications/designing-vsubxsubnbmota-refractory-high-entropy-alloys-with-impr/
7. "Design of refractory multi-principal-element alloys for high-temperature applications".
   https://www.nature.com/articles/s41524-023-01095-4 (URL contains the DOI suffix) ;
   https://www.osti.gov/pages/biblio/1994592

## Cautions for comparing with a solid-solution model

These come from the CSV itself or from titles, not from the papers. Grain size, porosity and
impurity content are unknown for all seven items: the CSV has no such columns and no text was seen.

- **Item 2, early fracture (CSV only).** Room-temperature fracture strains are listed as 1.09 %
  (Mo45Nb35Ta5V15), 3.73 % (Mo25Nb50V20W5) and 5.30 % (Mo30Nb35Ta5V25W5). At 1.09 %, the 752 MPa
  value may be limited by fracture rather than being a true 0.2 % offset yield. Check the curve.
- **Item 2, duplicates.** Each of the six yields appears twice (from `MiscSmallUploads_Dec2024.csv`
  and `MiscSmallUploads_Jan2025.csv`). Deduplicate before computing any error statistic. The Jan2025 rows
  omit strain rate and heat treatment.
- **Item 2, strain rate.** 1e-3 /s at 25 C but 1e-2 /s at 1300 C.
- **Item 3, read from a figure.** The pointer is F3c and the values carry spurious decimals, so
  they look digitised, not tabulated. The request's figures are means of two microstructures:
  1230.4 and 1232.4 at 25 C; 717.5 and 695.5 at 1000 C; 629.7 (dendritic) and 551.8 (equiaxed) at
  1300 C. The 78 MPa gap at 1300 C is hidden by the mean. Keep the two series separate.
- **Item 3, strain rate and atmosphere.** 1e-4 /s, ten times slower than most other rows. The 25 C
  tests are marked as in air, the hot ones as in vacuum.
- **Item 4, strain rate missing.** The probable paper's title says "dynamic", and the CSV strain
  rate is blank. Confirm that 1720 MPa is quasi-static before using it.
- **Items 4, 5, 6 and 7, state.** The CSV labels them as cast or arc-melted with no homogenisation,
  so segregation may matter. Item 6 has a comment about stability after heat treatment, which does
  not say the tested specimens were heat treated.
- **Item 7, provenance.** The CSV cites figure 3 and gives no strain rate. Confirm that the values were
  measured in that paper and not replotted from earlier work before counting them as independent.

## To close this

Open the item 2 accepted manuscript on OSTI (Table 2) and the item 7 article on nature.com first.
Both have free full-text pages in the results and cover all the 1300 C values except item 3.

## Addendum by the run coordinator (not the fact-checker), 2026-12-22

The checker's searches returned no excerpts. Other searches by the coordinator did, and they show eight
of the 27 values. These are search excerpts of the named papers, not a reading of the papers:

| Value | Where it was seen |
|---|---|
| Nb40/55/70 with equal Mo, Ta, W: 1251, 1055, 945 MPa at 25 C | abstract, sciencedirect.com S0966979524001985 |
| Mo30Nb35Ta5V25W5: 480 MPa at 1300 C; Mo45Nb35Ta5V15: 263 MPa at 1300 C | accepted manuscript, OSTI 1960541 |
| VNbMoTa: 811 MPa at 1000 C | abstract, pure.bit.edu.cn |
| MoNbTaW: 1010 MPa at 25 C, 460 MPa at 1300 C | article text and table, nature.com s41524-023-01095-4 |

No excerpt contradicted a value. The other 19 are unverified, including every value for
V5Nb17Mo19Ta34W25. The "dynamic" test paper that the checker found (10.1016/j.jmrt.2026.08.133) is not
the paper cited for Mo7Nb15Ta26V45W7 (10.1016/j.jmrt.2026.05.105), so that concern does not follow; the
strain rate of the 1720 MPa value is still unknown. The OSTI excerpt also says the authors' own
Maresca-Curtin calculation, with DFT inputs, gave lower 1300 C values than this project's.
