# Room-temperature ductility screen

Code: `pipeline/ductility.py`. Elemental inputs only; nothing fitted. Elastic constants are the rule-of-mixtures single-crystal constants from `pipeline/strength_model.py` (sources there), averaged to polycrystal moduli with the Voigt-Reuss-Hill scheme for cubic crystals.

## Criteria

| Criterion | Read as ductile when | Source |
|---|---|---|
| Pugh ratio B/G | > 1.75 | Pugh, *Philos. Mag.* 45 (1954) 823 |
| Cauchy pressure C12 − C44 | > 0 | Pettifor, *Mater. Sci. Technol.* 8 (1992) 345 |
| Valence electron concentration | < 4.5 (tensile elongation > 5 %) | Sheikh et al., *J. Appl. Phys.* 120 (2016) 164902; proposed tentatively from nine alloys |
| Rice D = γ_surf/γ_usf (110) | > 3.5 | Not computed (needs alloy DFT); published values quoted in §4 |

## 1. Check on the pure elements

| Element | B/G | Cauchy (GPa) | VEC | Observed at 25 °C | Pugh | Cauchy | VEC |
|---|---:|---:|---:|---|---|---|---|
| W | 1.94 | 44 | 6 | brittle | **wrong** | **wrong** | right |
| Mo | 2.12 | 54 | 6 | brittle to marginal | **wrong** | **wrong** | right |
| Ta | 2.82 | 76 | 5 | ductile | right | right | **wrong** |
| Nb | 4.57 | 106 | 5 | ductile | right | right | **wrong** |
| V | 3.29 | 77 | 5 | ductile | right | right | **wrong** |

Pugh and Cauchy call every element ductile, tungsten included; VEC calls every element brittle, the ductile group-V metals included. No criterion gets all five right. Each one can only be used to say which way composition pushes, not where the line is.

## 2. Check on measured W-Mo-Ta-Nb-V alloys

Room-temperature compressive strain to failure from the MPEA dataset (Borg et al. 2020); the four alloys are the strength-validation set.

| Alloy | Fracture strain (%) | Route | B/G | Poisson | Cauchy (GPa) | VEC |
|---|---:|---|---:|---:|---:|---:|
| WMoTaNbV | 2 | cast | 2.47 | 0.322 | 71 | 5.40 |
| MoNbTaW | 2 | cast | 2.38 | 0.315 | 70 | 5.50 |
| NbTaVW | 12 | cast | 2.62 | 0.331 | 76 | 5.25 |
| MoNbTaV | 21 | anneal | 2.78 | 0.339 | 78 | 5.25 |

Spearman ρ with fracture strain (n = 4, two tied at 2 %): B/G +0.95, Poisson +0.95, Cauchy +0.95, VEC -0.89. Inside this system all three criteria put the four alloys in the order of their fracture strain, so they work as a relative ranking here even though their absolute cut-offs fail (§1): all four lie on the 'ductile' side of Pugh and Cauchy and the 'brittle' side of VEC. The two alloys with both W and Mo fail at 2 %; dropping either W (MoNbTaV, 21 %) or Mo (NbTaVW, 12 %) gives far more strain. Four points is too few for significance.

## 3. VEC across all refractory BCC alloys in the dataset

Single-phase BCC entries made only of Ti, Zr, Hf, V, Nb, Ta, Cr, Mo, W and Re, tested at room temperature. Compression entries listed at 50 % did not fracture.

- **Tension** (12 entries, 'ductile' = strain > 5 %): of the alloys with VEC < 4.5, 9 were ductile and 1 not; of those with VEC ≥ 4.5, 2 were ductile and 0 not. Spearman ρ (VEC, strain) = -0.31.
- **Compression** (41 entries, 'ductile' = strain > 20 %): of the alloys with VEC < 4.5, 10 were ductile and 0 not; of those with VEC ≥ 4.5, 18 were ductile and 13 not. Spearman ρ (VEC, strain) = -0.72.

Low VEC reliably goes with ductility, but VEC ≥ 4.5 does not imply brittleness: many Mo- and V-containing alloys between 4.5 and 5.25 deform 20–30 % in compression. Tensile data stop at VEC 4.67, because brittle alloys are rarely tension-tested, so the tension check says nothing about our range. The relevant slice is compression at VEC ≥ 5.18 (our study spans 5.18–5.68): 6 entries, strain 2–21 %; above VEC 5.3, 4 entries, none above 10.4 %.

### Checks on data added on 2026-12-22

**GE Research screening (pre-registered: failed).** Detor et al. (*Data in Brief* 45 (2022) 108582) squeezed 82 arc-melted Hf-Mo-Nb-Re-Ru-Ta-Ti-W-Zr alloys and ranked them 0 (brittle) to 5 (ductile). Plan: `docs/preregistration/2026-12-22-vec-ductility.md`.

| Check | Needed | Got | |
|---|---:|---:|---|
| VEC vs rank, all 82 alloys | ρ ≤ −0.50 | -0.18 | **fail** |
| Without Re and Ru, 15 alloys | ρ ≤ −0.50 | -0.48 | **fail** |
| Alloys with VEC ≥ 5.5 ranked 4 or 5 | ≤ 10 % | 3 of 65 | pass |

So VEC does not order these alloys well. High-VEC alloys were rarely ductile, but most alloys in the set were not. Ranked 4 or 5, by VEC: below 4.5 2 of 4; 4.5 to 5 0 of 2; 5 to 5.5 1 of 11; 5.5 and above 3 of 65. Most of the set contains Re or Ru, where second phases can decide the outcome.

**Inside our system (exploratory).** With measurements found the same day (`strength_new_data.md`), 13 W-Mo-Ta-Nb-V alloys now have a room-temperature compressive strain. Rank correlation with strain: B/G +0.52, Cauchy +0.35, VEC -0.81, against +0.95, +0.95 and −0.89 on the first four alloys. On the nine added alloys alone, VEC gives -0.64. MoNbTaV's strain is partly a minimum value (one sample did not break).

| Alloy | Strain (%) | B/G | Cauchy (GPa) | VEC |
|---|---:|---:|---:|---:|
| Mo45Ta5Nb35V15 | 1 | 2.65 | 77 | 5.45 |
| WMoTaNbV | 2 | 2.47 | 71 | 5.40 |
| MoNbTaW | 3 | 2.38 | 70 | 5.50 |
| W5Mo25Nb50V20 | 4 | 2.93 | 84 | 5.30 |
| W5Mo30Ta5Nb35V25 | 5 | 2.74 | 78 | 5.35 |
| Mo33Ta33Nb33 | 6 | 2.68 | 78 | 5.33 |
| W20Mo20Ta20Nb40 | 10 | 2.56 | 77 | 5.40 |
| W25Mo19Ta34Nb17V5 | 11 | 2.38 | 69 | 5.44 |
| NbTaVW | 12 | 2.62 | 76 | 5.25 |
| W15Mo15Ta15Nb55 | 22 | 2.80 | 84 | 5.30 |
| MoNbTaV | 23 | 2.78 | 78 | 5.25 |
| W10Mo10Ta10Nb70 | 33 | 3.15 | 91 | 5.20 |
| W7Mo7Ta26Nb15V45 | 42 | 2.84 | 77 | 5.14 |

## 4. Published D parameter for the nearest alloys

Hu et al., *Acta Mater.* 210 (2021) 116800, Table C.1 (D predicted by their model trained on 106 SQS DFT calculations):

| Alloy | D | Their listed fracture strain (%) |
|---|---:|---:|
| MoNbTaW | 2.113 | 2.1 |
| MoNbTaVW | 2.280 | 1.7 |

Both sit well below the D > 3.5 associated with ductility (Borges, Ritchie & Asta, *Sci. Adv.* 10 (2024) eadp7670), while their ductile Ti-Zr-Hf-Nb-Ta alloys reach about 3.5–3.8. Borges et al. also report that rule-of-mixtures D gives trends that disagree with experiment, which is why it is not computed here.

## 5. The 50 study alloys and finalists

![Ductility map](figures/ductility_map.png)

All 50 alloys: B/G 2.18–2.90, Cauchy 59–82 GPa, VEC 5.18–5.68. The 28 single-phase alloys: B/G 2.24–2.76.

| Alloy | W | Mo | Ta | Nb | V | B/G | Poisson | Cauchy (GPa) | Zener A | VEC |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| R5-1 | 35.0 | 21.4 | 28.8 | 8.4 | 6.4 | 2.24 | 0.305 | 62 | 0.97 | 5.56 |
| R5-2 | 35.0 | 23.8 | 16.6 | 18.9 | 5.7 | 2.27 | 0.308 | 65 | 0.91 | 5.59 |
| R5-13 | 31.9 | 29.3 | 10.0 | 22.9 | 5.9 | 2.29 | 0.309 | 66 | 0.86 | 5.61 |
| R5-4 | 11.3 | 17.2 | 24.4 | 35.0 | 12.1 | 2.71 | 0.336 | 79 | 0.87 | 5.29 |
| T6 | 32.2 | 26.9 | 5.5 | 30.2 | 5.2 | 2.34 | 0.313 | 69 | 0.84 | 5.59 |

**Composition levers** (R5-1, +1 at.% taken proportionally from the others):

| Element | ΔB/G | ΔCauchy (GPa) | ΔVEC |
|---|---:|---:|---:|
| W | -0.0066 | -0.29 | +0.0067 |
| Mo | -0.0020 | -0.11 | +0.0055 |
| Ta | +0.0046 | +0.18 | -0.0079 |
| Nb | +0.0084 | +0.47 | -0.0062 |
| V | +0.0049 | +0.15 | -0.0060 |

Nb is the strongest lever on both elastic criteria and W the weakest. This matches the thin-film VNbMoTaW result that replacing Mo with Nb raised ductility most (Tuhser et al. 2025, literature notes C23). Among the finalists R5-4 (35 % Nb, least W) ranks first on Cauchy pressure and Pugh ratio, and the W-rich R5-1 and R5-2 last.

## Conclusions

- **Expect the finalists to be brittle at room temperature, R5-1, R5-2, R5-13 and T6 most of all.** Their VEC (5.56–5.61) is above both measured W+Mo alloys (5.40–5.50, 2 % compressive strain), and the published D values for those two alloys are far below the ductile range. No dataset alloy above VEC 5.3 exceeds 10.4 % compressive strain.
- **R5-4 is the exception worth testing.** At VEC 5.29 and B/G 2.71 it sits next to NbTaVW and MoNbTaV (VEC 5.25, 12–21 %), the most deformable measured alloys in the system; it also has the least W.
- **Pugh and Cauchy carry no absolute information here** (they call pure tungsten ductile); they and VEC are used only as relative rankings, which do order the four measured alloys correctly.
- **Trade-off:** Nb raises the ductility indicators most and W lowers them most, while W and Ta raise solidus and strength (sensitivity.md, strength_model.md). R5-1, strongest and highest-melting, is the worst on ductility.
- **What would settle it:** DFT (SQS) D for R5-4 and R5-1, or compression tests.

## Caveats

- Rule-of-mixtures elastic constants ignore alloying effects (see strength_model.md caveats); DFT C44 for MoNbTaVW is much lower than the rule of mixtures.
- Measured strains are compressive, mostly as-cast, and sensitive to oxygen, grain size and casting defects; the MPEA 'Elongation' column mixes fracture and total strain.
- The element verdicts are for ordinary-purity recrystallised metal; Mo is borderline at room temperature.
