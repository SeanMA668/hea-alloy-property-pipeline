# Pre-registration: does VEC predict room-temperature ductility in the GE screening data?

Written, committed and pushed 2026-12-22 before the ductility column was analysed. Known: the
compositions; the paper's method; and five scores seen while finding the file (Nb25Re25Ru25W25 and
MoNbTaW near the bottom, HfNbTaTiZr twice and Nb41Ta43W15 near the top). Not known: the rest.

## Data
Detor et al., Data in Brief 45 (2022) 108582 (GE Research): arc-melted refractory alloys of Hf, Mo, Nb,
Re, Ru, Ta, Ti, W, Zr, squeezed at room temperature and ranked by eye from 0 (brittle) to 5 (ductile).
The copy used is in github.com/amkrajewski/ULTERA-contribute-amkrajewski (`assets/`). Repeat rows of one
composition are averaged.

## What is tested
`reports/ductility.md` says lower valence electron concentration (VEC) goes with more ductility, and
expects R5-1, R5-2, R5-13 and T6 (VEC 5.56 to 5.61; first pushed as 5.67, a typing error fixed before the test was run) to be brittle. VEC uses Ti, Zr, Hf 4; Nb, Ta 5;
Mo, W 6; Re 7; Ru 8. Pugh ratio and Cauchy pressure are not tested: the project has no elastic
constants for Hf, Zr, Ti, Re, Ru.

PASS needs all of:
- (a) Spearman correlation of VEC with rank <= -0.50 over all alloys;
- (b) the same correlation <= -0.50 without the alloys that contain Re or Ru, which stretch VEC;
- (c) of the alloys with VEC >= 5.5, at most 10 % rank 4 or higher.

Also reported, not scored: the share ranking 4 or higher below VEC 4.5, from 4.5 to 5, from 5 to 5.5, and above.
