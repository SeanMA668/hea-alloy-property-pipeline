# Pre-registration: ductility parameter D in larger cells

Written and committed 2026-12-22, before any larger cell was computed.

## Why
In 96-atom cells the ranges of D for R5-4 (1.91-2.74) and R5-1 (1.57-2.15) overlap, although the
means differ (six cells each, `reports/mlip_alloy_d.md`). The report says larger cells would reduce
the scatter that causes the overlap. This tests that statement.

## Method
Same code and settings (`pipeline/mlip_alloy_d.py`, MACE-MPA-0, icet SQS, about 24 A thick), with
3x3 instead of 2x2 in-plane repeats: 216 atoms. Three random seeds (1, 2, 3) for each alloy, run in
the order R5-4, R5-1 seed by seed. Every completed run is reported, whatever it gives.

## Criteria
- (a) Separation: the lowest D of R5-4 is above the highest D of R5-1.
- (b) Less scatter: the pooled standard deviation of D is at most 2/3 of the 96-atom value (cell
  area is 2.25x larger, so random scatter alone should fall to about 1/1.5).
- (c) No size bias: each alloy's mean D is within 0.25 of its 96-atom mean.
With only three cells each, (b) is a rough check. If time runs out before all six are done, the
result is reported as incomplete, not as a pass.

## Also computed
gamma_usf of R5-13, two 96-atom cells. It is a finalist with no MACE value; the surrogate's
prediction for it (`reports/mobo.md`: 1.56 J/m2) is checked with the same 2-sigma rule used before.
