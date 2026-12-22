# Pre-registration: rule-of-mixtures moduli against DFT

Written, committed and pushed 2026-12-22 before any modulus in the source was read (compositions and
method were listed with the values hidden).

Data: `Jang2024_DFT_RCCA.csv` in github.com/amkrajewski/ULTERA-contribute-amkrajewski (Calphad 2024,
doi 10.1016/j.calphad.2024.102769): bulk and shear moduli at 0 K from EMTO-CPA for 160 ternary
alloys of Mo, Nb, V, W. No alloy contains Ta.

Tested: `ductility.elastic` (rule-of-mixtures Cij from room-temperature experiments, then
Voigt-Reuss-Hill). Its shear modulus sets the scale of the strength, creep and ductility models.

PASS needs all of:
- (a) Spearman correlation of G with DFT >= 0.90;
- (b) mean absolute difference in G <= 10 %;
- (c) mean absolute difference in B <= 5 %.
DFT (0 K) and room-temperature experiment differ for the pure elements too, so a failure of (b) or
(c) alone shows disagreement, not which side is right.
