# Pre-registration: strength model against nine alloys it has never seen

Written, committed and pushed 2026-12-22 before any strength value was read. Known at this point:
which alloys, temperatures, processing routes, strain rates and DOIs the source files list. The
listing was printed with the value column left out. Not known: any yield strength or strain.

## Data
Adam Krajewski's (Penn State, Phases Research Lab) public contribution to the ULTERA database,
`github.com/amkrajewski/ULTERA-contribute-amkrajewski`. It gives one row per measurement with the
paper's DOI. Used here: compressive yield strength ("EXP") of alloys made only of W, Mo, Ta, Nb, V.
These are transcriptions; the papers are to be checked afterwards where they can be opened.

- **New compositions with a room-temperature value (9):** Mo45Nb35Ta5V15, Mo25Nb50V20W5,
  Mo30Nb35Ta5V25W5, Nb40(MoTaW)60, Nb55(MoTaW)45, Nb70(MoTaW)30 (equal parts Mo, Ta, W),
  V5Nb17Mo19Ta34W25, NbMoTa, Mo7Nb15Ta26V45W7.
- **New hot tests (600 C and above):** the first three at 1300 C; the three Nb alloys at 600, 800 and
  1000 C; V5Nb17Mo19Ta34W25 from 600 to 1500 C; MoNbTaW at 1300 C and NbMoTaV at 1000 C from
  laboratories not used before.
- Repeats of MoNbTaW, MoNbTaV and NbTaVW at room temperature are listed as lab-to-lab scatter,
  not scored.

Rules: a paper entered twice counts once (the entry with a strain rate is kept). The two
microstructures of V5Nb17Mo19Ta34W25 are averaged at each temperature. Nominal compositions. The
listed strain rate is used, 1e-3 /s if none. Within a temperature band, errors are averaged per
alloy first, then over alloys, so that one long series does not dominate.

## Model
Maresca-Curtin exactly as in `pipeline/strength_model.py`. Nothing is refitted.

## Room temperature: passes if all hold
- (a) mean absolute error <= 154 MPa, its error on the four alloys used so far;
- (b) Spearman rank correlation with measurement >= 0.60 (n = 9);
- (c) smaller error than guessing the mean of the four earlier alloys for every new alloy.

## Hot
- (d) The project says the model reads low when hot. This generalises if measured/model, averaged
  per alloy over 1200-1600 C, is above 1 for every alloy with data there.
- (e) A correction with nothing fitted to the new data: multiply the model by the geometric mean of
  measured/model for WMoTaNbV and MoNbTaW (Senkov et al. 2011) at 600, 800, 1000, 1200, 1400 and
  1600 C, linear in temperature between those points. It is useful if the error on the new alloys at
  1000 C and above is at most 2/3 of the uncorrected error.

## What follows
- (a)-(c) pass: the README may say the model was tested on nine unseen alloys, with the numbers.
- Any of them fails: say so in the README next to the four-alloy result.
- (e) passes: offer the corrected value as an estimate beside the model value. The optimizer keeps
  the plain model until the owner decides. (e) fails: nothing changes.
- The strength-retention model that failed on 2026-12-22 is also scored on the hot points with its
  fitted numbers unchanged, as its own plan promised.

## Note added after the result, 2026-12-22 (text above unchanged)
Two statements above were not strictly true. The model had already been compared with a laser-clad
NbMoTa in `reports/validation.md` (the NbMoTa here is a different, cast material), and the 811 MPa of
NbMoTaV at 1000 C was already in the notes of research run 2026-11-09. Neither affects a verdict.
