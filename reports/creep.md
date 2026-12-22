# Creep-resistance ranking (power-law creep)

Code: `pipeline/creep.py`. Mukherjee–Bird–Dorn power law, ε̇ = A·D·G·b/(kT)·(σ/G)^n with D = D0·exp(−Q/RT). Inputs are physical, none fitted to creep data:

- **Tm**: Thermo-Calc solidus.
- **Q = R·Tm·(16 + V)**, Engel–Brewer valence V = 1 for bcc, so Q = 17·R·Tm (Cahoon & Sherby, *Metall. Trans. A* 23 (1992) 2491, doi:10.1007/BF02658053).
- **G, b**: shear modulus √(C44·(C11 − C12)/2) from rule-of-mixtures elastic constants (within 2 % of the Hill average for the finalists) and Vegard Burgers vector (`strength_model.py`); G(T) = G0[1 − κ(T − 300)/Tm], κ = 0.5 (assumption).
- **n = 4**: Nb45Ta25Ti15Hf15 measured n = 4.1 in vacuum tensile creep (Sahragard-Monfared et al.). The only W-Mo-Ta-Nb-V creep study (equiatomic VNbMoTaW, Shen et al., *J. Mater. Res. Technol.* 24 (2023) 4796; abstract only) found n ≈ 1 at 130–390 MPa (lowest stress tested; 100 MPa is slightly below it) and n ≈ 4 only at 390–520 MPa and 1123–1173 K, so n = 1 is in the sensitivity table below.

A and D0 are unknown for these alloys, so everything is relative to R5-1: the creep **rate** at the same stress (100 MPa) and the **creep strength**, the stress that gives the same rate. Diffusion is treated as a function of the solidus only; composition-specific (sluggish) diffusion is not modelled, because no HEA mobility database is available.

## Finalists

| Alloy | Solidus (°C) | Q (kJ/mol) | G (GPa) | Creep strength vs R5-1, 1100 / 1300 / 1500 °C | Creep rate vs R5-1 at 1300 °C, 100 MPa |
|---|---:|---:|---:|---|---:|
| R5-1 | 2822 | 438 | 110 | 1.00 / 1.00 / 1.00 | 1.0× |
| R5-2 | 2760 | 429 | 109 | 0.82 / 0.84 / 0.85 | 2.0× |
| R5-13 | 2707 | 421 | 108 | 0.69 / 0.72 / 0.74 | 3.7× |
| T6 | 2688 | 418 | 105 | 0.63 / 0.67 / 0.69 | 5.1× |
| R5-4 | 2499 | 392 | 77 | 0.28 / 0.31 / 0.34 | 104.6× |

## Top 5 of the 28 single-phase alloys at 1300 °C

| Alloy | W | Mo | Ta | Nb | V | Solidus (°C) | Creep strength vs R5-1 |
|---|---:|---:|---:|---:|---:|---:|---:|
| R5-1 | 35.0 | 21.4 | 28.8 | 8.4 | 6.4 | 2822 | 1.00 |
| R5-10 | 34.4 | 17.4 | 24.7 | 16.7 | 6.8 | 2774 | 0.84 |
| R5-2 | 35.0 | 23.8 | 16.6 | 18.9 | 5.7 | 2760 | 0.84 |
| R5-6 | 32.0 | 11.5 | 32.5 | 15.4 | 8.6 | 2765 | 0.79 |
| R5-11 | 34.8 | 18.3 | 15.4 | 26.2 | 5.3 | 2742 | 0.76 |

![Creep ranking](figures/creep_ranking.png)

## What drives the ranking

- Creep strength follows the solidus almost exactly (Spearman ρ = 0.98 across the 28 alloys), because Q scales with Tm and enters an exponential: 100 °C of solidus changes the creep rate at 1300 °C by about 3×.
- After removing the solidus trend, the remainder tracks the shear modulus (ρ = 0.54): at equal solidus, stiffer alloys creep slower.
- So, within this model, adding creep to the optimizer would mostly duplicate the solidus objective. Real creep differences beyond this (sluggish diffusion, solute drag, grain size, oxidation) need experiments or diffusion data.

## Sensitivity (ranking at 1300 °C)

| n | κ | Spearman ρ vs base case | Max/min creep strength |
|---:|---:|---:|---:|
| 1 | 0.3 | 0.981 | 131.17 |
| 1 | 0.5 | 0.981 | 131.17 |
| 1 | 0.7 | 0.981 | 131.17 |
| 3 | 0.3 | 0.996 | 6.47 |
| 3 | 0.5 | 0.996 | 6.57 |
| 3 | 0.7 | 0.996 | 6.68 |
| 4 | 0.3 | 1.000 | 4.45 |
| 4 | 0.5 | 1.000 | 4.52 |
| 4 | 0.7 | 1.000 | 4.61 |
| 5 | 0.3 | 0.997 | 3.55 |
| 5 | 0.5 | 0.997 | 3.61 |
| 5 | 0.7 | 0.997 | 3.68 |

The ranking barely moves with n or κ (lowest ρ = 0.981); only the size of the differences changes. With n = 1 (diffusional or viscous creep, the low-stress regime seen in VNbMoTaW) ρ ≥ 0.981, but the max/min spread grows to 131×, because the stress no longer absorbs the diffusion difference. The n = 1 case is still a power-law-form ranking; true Coble/Nabarro-Herring creep would also depend on grain size, which is not modelled.

## Caveats

- Ranking only; no absolute creep rates or rupture lives (A and D0 unknown).
- The one like-for-like check of Q: 17·R·Tm gives 386 kJ/mol for equiatomic WMoTaNbV, 3–26 % above the 307–373 kJ/mol measured for VNbMoTaW at high temperature (Shen et al. 2023, abstract only; `docs/research/run-2026-12-19`).
- The study behind n = 4.1 attributes it to screw dislocations and cross-kinks, not climb, so it supports the exponent used here but not the climb picture.
- Power-law creep applies above roughly half the melting point; at lower temperatures glide-controlled creep (for example the Rao–Suzuki screw-dislocation model, Scripta Mater. 265 (2025)) would be the right physics and is not included.
- Uses the solidus, so it inherits the Thermo-Calc (TCHEA6) solidus uncertainty; grain size, oxidation and microstructure are ignored.
- Composition-resolved vacancy energetics were attempted with MACE-MPA-0 and dropped: the potential failed its pre-registered pure-metal check (V +0.68 eV vs PBE; `mlip_vacancy.md`), so Q stays tied to the solidus.
