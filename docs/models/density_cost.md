# Density, raw-material cost and supply risk

**Code:** `pipeline/hea_properties.py` (`density`), `pipeline/cost_supply.py`
(`alloy_metrics`). **Reports:** `reports/properties_results.md`, `reports/cost_supply.md`.

## Density
Rule of mixtures on molar volumes of the pure elements (pymatgen data). Against 31
measured densities in the MPEA dataset the median error is 0.3 %; WMoTaNbV 12.36 vs
12.29 g/cm³ measured, MoNbTaW 13.64 vs 13.60. Ignores lattice distortion and porosity.

## Cost
Mass-fraction-weighted price of the elements as traded raw materials (concentrate, oxide or
ferroalloy) at 2025 USGS prices, converted to $ per kg of contained element; a second
figure uses the October 2026 tungsten price. These rank alloys by the cost of their
contents. **They are not the price of high-purity metal or of a part**, which is several
times higher with element-dependent mark-ups. The Nb ferroniobium grade (65 %) is an
assumption.

## Supply risk
Mass-weighted EU 2023 Critical Raw Materials supply-risk score. W, Ta, Nb and V meet the EU
criticality rule; Mo does not. An EU-centred indicator used as a general one.
