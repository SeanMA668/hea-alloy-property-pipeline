# Ductility indicators

**Code:** `pipeline/ductility.py` (`metrics`). **Report:** `reports/ductility.md`.

## What it predicts
Three room-temperature indicators from rule-of-mixtures elastic constants (Voigt-Reuss-Hill
polycrystal averages): Pugh ratio B/G (ductile if > 1.75), Cauchy pressure C12 − C44
(ductile if > 0), and valence electron concentration (VEC < 4.5 proposed for tensile
ductility). The API also returns B, G and Poisson's ratio.

## Validation (from the report)
- **Pure elements:** no criterion gets all five right. Pugh and Cauchy call tungsten
  ductile; VEC calls Nb, Ta and V brittle.
- **Four measured W-Mo-Ta-Nb-V alloys:** all three order them by compressive fracture
  strain (Spearman ρ +0.95 for B/G and Cauchy, −0.89 for VEC; n = 4, two tied).
  On 13 measured alloys (2026-12-22): +0.52, +0.35 and −0.81.
- **MPEA dataset, VEC only:** compression ρ(VEC, strain) = −0.72 (41 entries); tension −0.31
  (12 entries).

## Limitations
- **Use the direction only**, not the thresholds: within this system higher B/G and
  Cauchy and lower VEC point towards more deformable alloys.
- No interstitials, grain size or processing; ordinary-purity behaviour assumed.
- The Rice D parameter is not computed here (needs alloy DFT); see the γ_usf card and
  `reports/mlip_alloy_d.md`.
