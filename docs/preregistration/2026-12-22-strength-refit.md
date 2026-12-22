# Pre-registration: can the measured in-system alloys repair the strength model?

Written, committed and pushed 2026-12-22 before any of these models was fitted. Known: every measured
value, and how the unrefitted models scored (`reports/strength_new_data.md`).

## Data
All rows of `data/validation/ultera_in_system.csv` used in that report (compression, 25 C and hot; the
additively manufactured MoNbTaW is left out here because its grains are fine), plus the four earlier
alloys at 25 C and the two Senkov et al. series when hot. NbTaVW's value appears in both sources and
counts once. Papers are the groups: every prediction is for a paper that was left out of the fit.

## Models
- **Primary:** the random forest of `hea_properties.py`, retrained with the other papers' in-system
  rows added to its data. Rows from the left-out paper are removed from the MPEA data too (same
  composition, temperature and strength).
- Reference: one constant, the mean of the other papers' values at the same condition.
- Also reported, not candidates: a + b x (Maresca-Curtin), a and b fitted on the other papers.

## Pass marks, primary model
- (a) 25 C: mean error, averaged per alloy, at most 75 % of the constant's;
- (b) 25 C: Spearman >= 0.50 over alloys;
- (c) 1000 C and above: mean error at most 75 % of the constant's.
All three pass: recommend it to the owner as the strength model, with this error. Only (c) passes:
usable for hot strength only, labelled so. Otherwise: the data do not support a better model yet.
The constant when hot is the mean over the other papers of rows within 150 C of the test temperature.
