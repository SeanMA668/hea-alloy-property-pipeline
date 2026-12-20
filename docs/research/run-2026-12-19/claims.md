# Claims: run 2026-12-19 (literature-reviewer stage)

Written 2026-12-19. Pages were opened with WebFetch, which returns a model-extracted reading
of the page, not raw text; evidence lines are as returned by that reading. `read-directly` =
the relevant passage of the full text loaded; `abstract-only` = only an abstract or catalogue
record loaded; `search-summary` = snippet only (lead, not finding).

**Process note (applies to the whole run).** The session that ran this pipeline had no tool
for spawning separate agents. All four stages (reviewer, fact-checker, note-writer, auditor)
were therefore carried out in sequence by one agent following each stage's definition in
`.claude/agents/`. The fact-check and audit re-opened sources with fresh fetches, but they are
not independent of this file. See `audit.md`.

Disagreements and inconsistencies noticed while reading (recorded, not resolved):

- D1. Lu et al. (Metals 2022) give the passivation duration of WMoTaNbV as 10 h in one
  passage, while elsewhere saying V shortens passivation and Ti lengthens it from 8 h to 10 h.
  Their 0.5 h scale thickness for WMoTaNbV (346 um vs 15.4 um for WMoTaNb) may be a typo.
- D2. Mireles et al. (AM C-103, NTRS 20205003679) Table 3 lists yield strengths above the
  ultimate tensile strengths (e.g. 560.43 vs 410.94 MPa as-built); the columns may be swapped.
  No number from that table is used.
- D3. Romero et al. (CrMoNbTaW, 2023): Results say parabolic mass gain up to 1100 C;
  Conclusions say up to 1200 C.
- D4. Zhang et al. (arXiv:2508.15558) give the Co crossover temperature as ~1190 K (Sec. V B)
  and ~1125 K (Conclusions); Zr D0 in TiZrHfNbV as 4.8e-9 (Table III) and 4.77e-9 (text).
- D5. Project statement P1 attributes Q = R Tm (16 + V) to Brown & Ashby (1980). The paper
  at the DOI the code cites for the formula (10.1007/BF02658053) is Cahoon & Sherby (1992),
  and its abstract states the formula itself (see C24). Recorded for the fact-checker.
- D6. Korpe et al. (arXiv:2503.03875) say 33 HEAs (Sec. 4.2) and 35 (Conclusions).

---

## Q1. Measured creep data

### C1
Claim: Nb45Ta25Ti15Hf15 tested in tension at 1173 K in high vacuum over 50-300 MPa shows a stress exponent of 4.1 and an apparent activation energy of 253 kJ/mol (Q measured on vacuum tests at 1123-1223 K).
Answers: Q1 (P2)
Access: read-directly
Source: G. Sahragard-Monfared et al., "Tensile creep behavior of the Nb45Ta25Ti15Hf15 refractory high entropy alloy", Acta Materialia 272 (2024) 119940, doi:10.1016/j.actamat.2024.119940; accepted manuscript https://par.nsf.gov/servlets/purl/10507017
Where: Section 2; Section 3.2; Fig. 2a-b
Evidence: n = 4.1 (vacuum); Q = 253 kJ/mol
Not claimed: any value for W-, Mo- or V-containing alloys.

### C2
Claim: In the same study, tests in ultrahigh-purity argon gave n = 1.2 at 50-150 MPa and n = 5.7 at 200-300 MPa, which the authors attribute to oxidation and embrittlement.
Answers: Q1, Q2
Access: read-directly
Source: as C1
Where: Section 3.2-3.3
Evidence: Ar: n = 1.2 (50-150 MPa), n = 5.7 (200-300 MPa)
Not claimed: oxidation rates.

### C3
Claim: Sahragard-Monfared et al. conclude that creep of Nb45Ta25Ti15Hf15 is controlled by screw-dislocation motion with cross-kinks (vacancy/interstitial dipole drag at low rates, jog drag at higher rates), and they considered and rejected edge-dislocation climb.
Answers: Q1
Access: read-directly
Source: as C1
Where: Section 3.4; Conclusions item 1
Evidence: mechanism is screw-dislocation/cross-kink controlled; climb rejected
Not claimed: that this applies to W-Mo-Ta-Nb-V alloys.

### C4
Claim: Equiatomic VNbMoTaW in compressive creep at 973-1173 K and 130-520 MPa shows n of about 1 at 973-1073 K; at 1123-1173 K n is about 1 at 130-390 MPa and about 4 at 390-520 MPa.
Answers: Q1
Access: abstract-only
Source: X. Shen, S. Xin, S. Ding, Y. He, W. Dong, B. Sun, X. Cai, T. Shen, "Intermediate-temperature creep behaviors of an equiatomic VNbMoTaW refractory high-entropy alloy", J. Mater. Res. Technol. 24 (2023) 4796-4807; DOAJ record https://doaj.org/article/5792ae6421c643a584a60e769b389f3a
Where: abstract
Evidence: n ~1 (973-1073 K); n ~4 at 390-520 MPa, 1123-1173 K
Not claimed: processing state, grain size; DOI not shown on the record.

### C5
Claim: The same abstract reports apparent activation energies of 139-156 kJ/mol at the lower temperatures and 307-373 kJ/mol at the higher temperatures, and assigns pipe diffusion at low T, lattice diffusion at high T / low stress, and lattice-diffusion-controlled climb at high T / high stress.
Answers: Q1, Q5
Access: abstract-only
Source: as C4
Where: abstract
Evidence: Q = 139-156 and 307-373 kJ/mol
Not claimed: which Q belongs to which stress regime in detail.

### C6
Claim: A 2026 critical review of HEA creep lists only three single-phase BCC refractory HEA tensile creep data sets (HfNbTaTiZr twice, Nb45Ta25Ti15Hf15), with n = 2-4.2 and Q = 253-288 kJ/mol, and states that MoNbTaWV has been creep-tested only up to 900 C and that MoNbTaW has no creep data.
Answers: Q1
Access: read-directly
Source: M. Zhang, U. Glatzel, M. Heilmaier, E.P. George, "Creep behavior of high-entropy alloys: A critical review", Intermetallics 192 (2026) 109242, doi:10.1016/j.intermet.2026.109242; open versions arXiv:2512.11088 and https://publikationen.bibliothek.kit.edu/1000191340/176810666
Where: Table 5; Section 3.1
Evidence: HfNbTaTiZr n 4.2/2, Q 273; n 2.5-2.8, Q 258-288; Nb45Ta25Ti15Hf15 n 4.1, Q 253
Not claimed: that no other data exist; the review excludes nanoindentation creep.

### C7
Claim: The same review lists a precipitation-strengthened Ta27.3Mo27.3Ti27.3Cr8Al10 (BCC + B2) tested in compression at 1030 C with n = 18.7 at high stress and 4.3 at low stress and Q = 390 kJ/mol, comparable to CMSX-4 below about 125 MPa.
Answers: Q1, Q4
Access: read-directly
Source: as C6 (citing Yang et al., Acta Mater. 288 (2025) 120827)
Where: Table 6; Section 3.2
Evidence: n 18.7 / 4.3; Q 390 kJ/mol
Not claimed: oxidation behaviour; primary paper not opened.

### C8
Claim: The review states that single-phase HEA creep studies have largely negated the hypothesised benefit of sluggish diffusion, and cites Mo creep activation energy of about 405 kJ/mol against about 250 kJ/mol for HfNbTaTiZr.
Answers: Q1, Q5
Access: read-directly
Source: as C6
Where: Section 4; Section 5
Evidence: hypothesised benefits "extensive creep studies have largely negated"
Not claimed: data on W-Mo-Ta-Nb-V diffusion.

## Q2. Oxidation and protection

### C9
Claim: In dry air at 1000 C, WMoTaNb, WMoTaNbV and WMoTaNbTi all oxidised to completion; after 0.5 h the oxide scales were 15.4, 346 and 43 um thick respectively.
Answers: Q2, Q4
Access: read-directly
Source: S. Lu, X. Li, X. Liang, W. Yang, J. Chen, "Effect of V and Ti on the Oxidation Resistance of WMoTaNb Refractory High-Entropy Alloy at High Temperatures", Metals 12 (2022) 41, doi:10.3390/met12010041
Where: Sections 2-3
Evidence: 15.4 um, 346 um, 43 um (0.5 h, 1000 C)
Not claimed: absolute mass-gain values (not given); see D1.

### C10
Claim: Lu et al. report that V aggravates volatilisation of V2O5, MoO3 and WO3 and leads to severe internal oxidation, the WMoTaNbV scale being mainly Ta18V4O55, while Ti formed a mixed Nb2O5/TiO2/Ta2O5 scale and reduced mass gain.
Answers: Q2, Q4
Access: read-directly
Source: as C9
Where: Sections 1, 3, 4
Evidence: V leads to "disastrous internal oxidation"
Not claimed: Cr, Al or Si effects (not tested).

### C11
Claim: An Al-Cr-Mo-Nb-Si-Ta-Ti RHEA (at.%: Al 17.6, Si 2.9, Ti 5.4, Cr 25.2, Nb 15.2, Mo 20.3, Ta 13.4) gained 4.03 mg/cm2 after 200 h at 1100 C and 6.53 mg/cm2 after 200 h at 1000 C in dry air, protected mainly by a CrTaO4-based oxide rather than continuous Al2O3 or Cr2O3.
Answers: Q2, Q4
Access: read-directly
Source: K.-C. Lo, Y.-J. Chang, H. Murakami, J.-W. Yeh, A.-C. Yeh, "An oxidation resistant refractory high entropy alloy protected by CrTaO4-based oxide", Sci. Rep. 9 (2019) 7266, doi:10.1038/s41598-019-43819-x
Where: Table 1; Results; Conclusions
Evidence: 4.03 mg/cm2 (1100 C, 200 h)
Not claimed: W-containing alloys (no W in this alloy); mechanical properties.

### C12
Claim: Lo et al. argue that reducing Ti promoted the CrTaO4 layer, and that Ti also forms TiN in an internal nitridation zone.
Answers: Q2, Q4
Access: read-directly
Source: as C11
Where: Discussion
Evidence: reduced Ti "promoted the formation of CrTaO4 layer"
Not claimed: a general rule for all RHEAs.

### C13
Claim: Equiatomic Ta-Mo-Cr-Ti-Al (homogenised 1500 C / 20 h) forms a continuous CrTaO4-based layer under an outer TiO2 layer at 1000-1500 C in air, shows no pesting at 500 C, and is brittle below 1000 C.
Answers: Q2, Q4
Access: read-directly
Source: B. Gorr, F. Mueller, S. Schellert, H.-J. Christ, H. Chen, A. Kauffmann, M. Heilmaier, "A new strategy to intrinsically protect refractory metal based alloys at ultra high temperatures", KIT repository https://publikationen.bibliothek.kit.edu/1000105177/56352840 (journal and DOI not shown on the loaded copy)
Where: Sections 2-4
Evidence: CrTaO4 forms over 500-1500 C with good adhesion
Not claimed: numeric mass gains (not given in text); W-containing alloys.

### C14
Claim: Equiatomic as-cast CrMoNbTaW showed parabolic mass gain in air up to 1100 C (Results; 1200 C in Conclusions), decreasing mass gain at 1200 C and mass loss at 1300-1400 C, with no protective oxide identified.
Answers: Q2, Q4
Access: read-directly
Source: R. Romero, I.J. Beyerlein, C.V. Ramana, "Microstructure and Oxidation Behavior of a CrMoNbTaW Refractory High Entropy Alloy", ACS Appl. Eng. Mater. 1 (2023) 132-139, doi:10.1021/acsaenm.2c00025; https://par.nsf.gov/servlets/purl/10420066
Where: Results (Fig. 3); Conclusions
Evidence: mass loss at 1300 and 1400 C
Not claimed: numeric mass changes; see D3.

### C15
Claim: The as-cast CrMoNbTaW is BCC by XRD but shows W-rich and Mo-rich phases plus a near-equiatomic matrix by SEM/EDS; no B2 or Laves phase is reported.
Answers: Q4
Access: read-directly
Source: as C14
Where: Results (XRD, SEM/EDS)
Evidence: W-rich (43.0 at.% W), Mo-rich (30.2 at.% Mo) phases
Not claimed: equilibrium phases after long anneals.

### C16
Claim: A fused-slurry Si-20Cr-20Fe (wt.%) silicide coating on spark-plasma-sintered MoNbTaTiW protected it during 1 h at 1000 and 1300 C, but developed holes and cracks, and at 1000 C a gap between oxide and silicide layers; the coating thickened from 113 um to about 397 um after 1300 C by interdiffusion.
Answers: Q2
Access: read-directly
Source: J. Han, B. Su, J. Meng, A. Zhang, Y. Wu, "Microstructure and Composition Evolution of a Fused Slurry Silicide Coating on MoNbTaTiW Refractory High-Entropy Alloy in High-Temperature Oxidation Environment", Materials 13 (2020) 3592, doi:10.3390/ma13163592
Where: Sections 2, 3.2; Conclusions
Evidence: 113 um initial; ~397 um after 1300 C
Not claimed: mass-change data or coating life (not reported).

### C17
Claim: A graded PVD Mo-Si interlayer plus Si coating protected a Mo-9Si-8B alloy for up to 300 h at 1200 C and 100 h at 800 C (pest regime), while uncoated alloy lost about 62 % of its mass within 10 h at 1200 C.
Answers: Q2
Access: read-directly
Source: R. Anton et al., "Graded PVD Mo-Si interlayer between Si coating and Mo-Si-B alloys: investigation of oxidation behaviour", Corros. Sci. (2021), doi:10.1016/j.corsci.2021.109843; author version https://elib.dlr.de/145765/1/AuthorsVersion_CorSc2021_ant.pdf
Where: Sections 3.2, 4.1, 5
Evidence: uncoated ~62 % loss in 10 h; coated ~21 % after 300 h
Not claimed: applicability to HEAs (Mo-Si-B only).

## Q3. Industry requirements and incumbents

### C18
Claim: ARPA-E's ULTIMATE programme (announced 21 April 2020) targets turbine blade materials that operate continuously at 1300 C in a material test environment, or with coatings at turbine inlet temperatures of 1800 C or higher, against about 1100 C for current blade materials.
Answers: Q3
Access: read-directly
Source: US DOE, "Department of Energy Announces $28 Million to Develop Ultrahigh Temperature Materials for Gas Turbine Applications", https://www.energy.gov/node/4440886
Where: press release text
Evidence: "operate continuously at 1300 C in a material test environment"
Not claimed: a creep stress or life target (none given on the page).

### C19
Claim: A 2024 review of hypersonic materials states that refractory metals are used at about 800-1200 C in oxidising atmospheres, that only a few legacy refractory alloys (C103, TZM, W25Re) are in use, and that oxidation is the main limit on their service temperature.
Answers: Q3
Access: read-directly
Source: A.B. Peters et al., "Materials design for hypersonics", Nat. Commun. 15 (2024) 3328, doi:10.1038/s41467-024-46753-3
Where: Introduction/Box 1; Metallic materials section
Evidence: refractory metals ~800-1200 C in oxidising atmospheres
Not claimed: a numeric property target table (Box 1 values are in an image).

### C20
Claim: The same review notes leading-edge thermal gradients as large as 1000 K across 4 mm with stresses of order 100 MPa, lists MoNbTaVW at 1246 MPa yield and 12.4 g/cm3 among RHEAs, and presents RHEAs as prospective (many properties unmeasured).
Answers: Q3
Access: read-directly
Source: as C19
Where: materials-class section, Fig. 2; RHEA section
Evidence: "as large as 1000 K across 4 mm"
Not claimed: that any RHEA is qualified.

### C21
Claim: In NASA TM-20260007877, legacy C-103 is the baseline in rapid stress-rupture at 1093 C and 20.7 MPa: an AM ODS low-density Nb alloy lasted 21.4 h uncoated (described as a tenfold increase over C-103) and 84.8 h with an R512E silicide coating, which the authors take to show that oxidation accelerates low-stress failure.
Answers: Q3, Q2
Access: abstract-only
Source: E. Brizes et al., "A Dispersion-Strengthened Low-Density Niobium Alloy and Its Elevated Temperature Mechanical Performance", NASA/TM-20260007877 (2026), https://ntrs.nasa.gov/citations/20260007877
Where: abstract
Evidence: 21.4 h uncoated; 84.8 h with R512E; 1093 C, 20.7 MPa
Not claimed: C-103's own rupture life in hours (only "tenfold").

### C22
Claim: C-103 is Nb-10Hf-1Ti, used in reaction-control thrusters, throat sections, radiatively cooled nozzles and small main propulsion systems, and R512E is the protective silicide coating considered for it.
Answers: Q3
Access: read-directly
Source: O.R. Mireles, O. Rodriguez, Y. Gao, N. Philips, "Additive Manufacture of Refractory Alloy C103 for Propulsion Applications", NTRS 20205003679 (JANNAF 2020), https://ntrs.nasa.gov/api/citations/20205003679/downloads/AM_C103_(AIAA)_26May2020.pdf
Where: Section II p. 2; Section F p. 9; Section H p. 12
Evidence: Nb-10Hf-1Ti
Not claimed: maximum service temperature (not given); see D2.

### C23
Claim: A plasma-facing-material screening paper states that ITER moved to a full-W divertor in 2013, uses steady heat loads of 10 MW/m2 (up to 20 MW/m2 transients), and lists W's drawbacks as recrystallisation around 1300 C, a DBTT of 200-600 C, neutron embrittlement and transmutation to Re and Os, and poor oxidation resistance.
Answers: Q3
Access: read-directly
Source: A. Fedrigucci, N. Marzari, P. Ricci, "A comprehensive screening of plasma-facing materials for nuclear fusion", arXiv:2407.00858
Where: Section I; Section IV C; Table I
Evidence: recrystallisation ~1,300 C; DBTT 200-600 C
Not claimed: measured data of its own (screening study).

### C30
Claim: Thin-film (magnetron-sputtered, ~100 nm-3 um) W38Ta36Cr15V11 showed no dislocation loops under 1 MeV Kr ion irradiation at 1073 K to 8 dpa and small irradiation hardening, with Cr- and V-rich precipitates forming above 1023 K and under irradiation.
Answers: Q3, Q4
Access: read-directly
Source: O. El-Atwani et al., "Outstanding radiation resistance of tungsten-based high-entropy alloys", arXiv:1811.01915 (published Sci. Adv. 5 (2019) eaav2002 per search listings; published version not opened)
Where: Sections 2.1, 2.2, 3.1, 3.2
Evidence: no loops at 1073 K to 8 dpa; W 38, Ta 36, Cr 15, V 11 at.%
Not claimed: bulk behaviour (thin films only).

## Q4. Ti and Cr additions; TCHEA coverage

### C25
Claim: TCHEA8 covers 27 elements including Cr, Ti, W, Mo, Nb, Ta and V, with 342 binaries (almost all assessed over full composition and temperature) and 643 assessed ternaries, of which 218 are full-range; B2 is modelled with a partitioning model.
Answers: Q4
Access: read-directly
Source: Thermo-Calc, "TCHEA8 Elements, Systems, and Phases", https://help.thermocalc.com/2025b/content/databases/tchea/tchea_ele-sys-pha.htm
Where: page text
Evidence: 643 ternary systems assessed, 218 full range
Not claimed: which specific binaries/ternaries are assessed; Laves phases (not mentioned on the page).

### C26
Claim: Thermo-Calc's product page states that TCHEA9 was released with Thermo-Calc 2026b in June 2026 and that the mobility database MOBHEA requires the kinetics add-on licence.
Answers: Q4, Q5
Access: read-directly
Source: Thermo-Calc, High Entropy Alloys database page, https://thermocalc.com/products/databases/high-entropy-alloys/
Where: Highlights; licence note
Evidence: TCHEA9 released with Thermo-Calc 2026b, June 2026
Not claimed: system-by-system coverage.

### C27
Claim: Han et al. report that adding Ti to NbMoTaW and VNbMoTaW gives single-phase BCC alloys (stable after 1200 C / 24 h) with significantly higher room-temperature yield strength and compressive plastic strain, and 1200 C yield strengths of about 586 MPa (TiNbMoTaW) and 659 MPa (TiVNbMoTaW).
Answers: Q4
Access: abstract-only
Source: Z.D. Han, N. Chen, S.F. Zhao, L.W. Fan, G.N. Yang, Y. Shao, K.F. Yao, "Effect of Ti additions on mechanical properties of NbMoTaW and VNbMoTaW refractory high entropy alloys", Intermetallics 84 (2017) 153-157, doi:10.1016/j.intermet.2017.01.007
Where: abstract (XJTU scholar page)
Evidence: ~586 MPa and ~659 MPa at 1200 C
Not claimed: room-temperature numbers (not in abstract).

### C28
Claim: A DFT/Rice-model study of 35 W-Ta-Cr-V compositions finds V raises and W lowers predicted intrinsic ductility, Cr and Ta have no strong correlation, and notes that experimental WTaCrV shows about 1-2 % room-temperature fracture strain.
Answers: Q4
Access: read-directly
Source: A. Korpe, O. El-Atwani, E. Martinez Saez, "Effect of Alloying on Intrinsic Ductility in WTaCrV High Entropy Alloys", arXiv:2503.03875v2 (2025)
Where: Sections 1, 4.2; Conclusions
Evidence: V: R = -0.57; W: R = 0.5 (correlation with D)
Not claimed: experimental ductility measurements by the authors; see D6.

### C29
Claim: Gorr et al. state that CrO3 volatility limits chromia-forming alloys to about 1050 C, and that protection by CrTaO4 requires sufficient Cr and Ta.
Answers: Q2, Q4
Access: read-directly
Source: as C13
Where: Sections 3-4
Evidence: chromia formers limited to about 1050 C
Not claimed: a numeric Cr or Ta threshold.

## Q5. Diffusion

### C31
Claim: Radiotracer measurements (1073-1323 K) of Co, Mn and Zn in single-phase BCC HfTiZrNbTa and HfTiZrNbV find fast, interstitial-dominated Co diffusion, and the authors state that BCC RHEA diffusion cannot be described by a single "sluggish" concept.
Answers: Q5
Access: read-directly
Source: J. Zhang et al., "Lattice distortions and non-sluggish diffusion in BCC refractory high entropy alloys", arXiv:2508.15558v1 (Acta Mater., doi:10.1016/j.actamat.2025.121283)
Where: Sections V B, V D, Table II
Evidence: RHEA diffusion "cannot be simply described by a single concept"
Not claimed: self-diffusion of Nb, Ta, W, Mo or V.

### C32
Claim: The same paper tabulates Zr self-diffusion from earlier work as Q = 172.4 kJ/mol in TiZrHfNbTa (Tm used 2317 K) and 134.2 kJ/mol in TiZrHfNbV (Tm 1914 K), and states that Zr self-diffusion in these RHEAs is not sluggish but enhanced.
Answers: Q5, Q1
Access: read-directly
Source: as C31 (citing J. Zhang et al., Acta Mater. 233 (2022) 117970, doi:10.1016/j.actamat.2022.117970; that paper not opened beyond its catalogue record)
Where: Introduction; Section V B; Table III
Evidence: Q = 172.4 and 134.2 kJ/mol; Tm 2317 K and 1914 K
Not claimed: diffusion of the slow elements.

### C33
Claim: Ti / TiZrHfNbTaMo diffusion couples at 1473-1673 K give interdiffusion activation energies of 272 (Hf), 284 (Nb), 294 (Ta), 276 (Mo), 126 (Zr) and 139 (Ti) kJ/mol, and the authors conclude the sluggish-diffusion effect is not supported, as the Nb, Mo and Hf values are below literature self-diffusion activation energies.
Answers: Q5
Access: read-directly
Source: M.I. Razumovsky, B.S. Bokstein, A.O. Rodin, A.V. Khvan, "Interdiffusion in Refractory Metal System with a BCC Lattice: Ti/TiZrHfNbTaMo", Entropy 25 (2023) 490, doi:10.3390/e25030490
Where: Sections 4-6; Tables 2-4
Evidence: Q = 272, 284, 294, 276, 126, 139 kJ/mol (+-6 %)
Not claimed: a homologous-temperature comparison (none made).

### C34
Claim: A review of HEA diffusion concludes that diffusion in HEAs is not sluggish as a general "core effect", based on FCC tracer data, and lists BCC HEA diffusion as an open problem.
Answers: Q5
Access: read-directly
Source: S.V. Divinski, A. Pokoev, N. Esakkiraja, A. Paul, "A Mystery of 'Sluggish Diffusion' in High-Entropy Alloys: The Truth or a Myth?", Diffusion Foundations 17 (2018) 69-104, doi:10.4028/www.scientific.net/DF.17.69
Where: Sections 7, 8; Table 1
Evidence: diffusion in HEAs "not 'sluggish' at all"
Not claimed: any BCC refractory data.

## Project statement P1

### C24
Claim: The formula Q = R Tm (16 + V), with Engel-Brewer valence V = 1 for bcc, is stated in the abstract of Cahoon & Sherby, "The activation energy for lattice self-diffusion and the Engel-Brewer theory", Metall. Trans. A 23 (1992) 2491-2500, doi:10.1007/BF02658053; Brown & Ashby (Acta Metall. 28 (1980) 1085, doi:10.1016/0001-6160(80)90092-9) appears only in its reference list on the loaded page.
Answers: P1, Q1
Access: abstract-only
Source: https://link.springer.com/article/10.1007/BF02658053 ; Brown & Ashby record https://scilit.com/publications/95adcf641d6aa61031b7f0e08279be4a (no abstract)
Where: abstract
Evidence: "Q = RTm(16 +V)"
Not claimed: what Brown & Ashby's own correlation constant is (not opened).

---

## Status per question

- Q1: partly answered. One single-phase W-Mo-Ta-Nb-V creep study (VNbMoTaW, abstract only) and NbTaTiHf-type data; no creep data for MoNbTaW or W-rich compositions like the finalists.
- Q2: partly answered. Oxidation of WMoTaNb(V,Ti) and Cr/Al/Si-containing RHEAs, two coating studies; no long-term coating life on a W-Mo-Ta-Nb-V alloy.
- Q3: partly answered. Turbine (ULTIMATE 1300 C), hypersonics, C-103 baselines, W PFC drawbacks; few numeric creep/oxidation-life targets were found in open sources.
- Q4: partly answered. Ti effect (abstract), Cr-containing alloys, TCHEA element/system counts; the specific Cr/Ti binaries and ternaries and Laves coverage could not be confirmed from open pages.
- Q5: partly answered. Tracer and interdiffusion data for HfTiZrNb(Ta,V) and TiZrHfNbTaMo; no measured diffusion in W-Mo-Ta-Nb-V alloys found.

## Search log

Query: "refractory high entropy alloy creep stress exponent activation energy compression NbTaTiHf OR MoNbTaW arXiv"  Tool: WebSearch  Date: 2026-12-19
Opened: arXiv:2512.11088; KIT 1000191340; par.nsf.gov 10507017
Blocked: none
Stopped: no

Query: "Sahragard-Monfared Nb45Ta25Ti15Hf15 tensile creep stress exponent"  Tool: WebSearch  Date: 2026-12-19
Opened: par.nsf.gov 10507017
Blocked: none
Stopped: no

Query: "WMoNbTaV OR MoNbTaWV high entropy alloy compressive creep stress exponent activation energy"  Tool: WebSearch  Date: 2026-12-19
Opened: DOAJ record (Shen et al.)
Blocked: no full text link on the record
Stopped: no

Query: "\"Intermediate-temperature creep behaviors of an equiatomic VNbMoTaW\" doi 10.1016/j.jmrt"  Tool: WebSearch  Date: 2026-12-19
Opened: none new
Blocked: full text not located
Stopped: yes (abstract-level only)

Query: "tracer diffusion refractory high entropy alloy HfNbTaTiZr OR NbMoTaW sluggish homologous temperature measured"  Tool: WebSearch  Date: 2026-12-19
Opened: arXiv:2508.15558 (abs and html)
Blocked: cris-portal.uni-muenster.de (redirect); eref.uni-bayreuth.de 71446 (metadata only, no abstract)
Stopped: no

Query: "\"Zr diffusion in BCC refractory high entropy alloys\" non-sluggish"  Tool: WebSearch  Date: 2026-12-19
Opened: eref.uni-bayreuth.de 71446 (metadata)
Blocked: full text
Stopped: no

Query: "interdiffusion refractory high entropy alloy diffusion couple NbMoTaW OR MoNbTaV OR \"W-Mo-Nb-Ta\" diffusion coefficients measured"  Tool: WebSearch  Date: 2026-12-19
Opened: PMC10048413 (Razumovsky); Divinski review PDF (uni-bayreuth)
Blocked: none
Stopped: no

Query: "oxidation refractory high entropy alloy WMoNbTaV OR NbMoTaW 1000 C mass gain MoO3 V2O5 volatilization open access"  Tool: WebSearch  Date: 2026-12-19
Opened: mdpi Metals 12/1/41; PMC6513993
Blocked: none
Stopped: no

Query: "Gorr Ta-Mo-Cr-Ti-Al refractory high entropy alloy oxidation CrTaO4 protective scale"  Tool: WebSearch  Date: 2026-12-19
Opened: KIT 1000105177
Blocked: none
Stopped: no

Query: "silicide coating refractory high entropy alloy MoSi2 OR (Mo,W)Si2 oxidation protection 1300 C open access"  Tool: WebSearch  Date: 2026-12-19
Opened: PMC7475834; elib.dlr.de 145765
Blocked: none
Stopped: no

Query: "ARPA-E ULTIMATE program targets 1300 C substrate creep 100 MPa 1000 hours turbine alloy"  Tool: WebSearch  Date: 2026-12-19
Opened: energy.gov/node/4440886
Blocked: none
Stopped: no (no numeric creep target found)

Query: "C-103 niobium alloy rocket nozzle extension silicide coating R512E NASA NTRS properties"  Tool: WebSearch  Date: 2026-12-19
Opened: NTRS 20205003679 PDF; NTRS 20205003674 record
Blocked: none
Stopped: no

Query: "tungsten plasma-facing component requirements divertor DBTT recrystallization heat flux 10 MW/m2 review open access arXiv OR OSTI"  Tool: WebSearch  Date: 2026-12-19
Opened: arXiv:2407.00858; PNNL record for Hatler et al. 2025 (abstract only, not used)
Blocked: none
Stopped: no

Query: "hypersonic leading edge materials requirements temperature refractory alloys C-103 coated review OSTI OR DTIC OR NTRS"  Tool: WebSearch  Date: 2026-12-19
Opened: PMC11026513 (Peters et al.)
Blocked: none
Stopped: no

Query: "Thermo-Calc TCHEA database assessed binaries ternaries elements list Cr Ti W Mo Nb Ta V documentation"  Tool: WebSearch  Date: 2026-12-19
Opened: help.thermocalc.com TCHEA8 page; thermocalc.com TCHEA product page
Blocked: system-by-system list not on the pages
Stopped: no

Query: "NbMoTaWTi OR TiNbMoTaW refractory high entropy alloy Ti addition ductility compression yield strength Han"  Tool: WebSearch  Date: 2026-12-19
Opened: scholar.xjtu.edu.cn record (abstract)
Blocked: full text
Stopped: no

Query: "Cr addition WMoNbTa OR NbMoTaW OR WTaCrV refractory high entropy alloy Laves phase NbCr2 oxidation ductility measured"  Tool: WebSearch  Date: 2026-12-19
Opened: par.nsf.gov 10420066; arXiv:2503.03875
Blocked: none
Stopped: no

Query: "El-Atwani \"Outstanding radiation resistance of tungsten-based high-entropy alloys\" Science Advances W-Ta-Cr-V"  Tool: WebSearch  Date: 2026-12-19
Opened: arXiv:1811.01915
Blocked: none
Stopped: no

Query: "C-103 niobium alloy maximum use temperature 1200 C silicide coating density 8.85 NASA technical report"  Tool: WebSearch  Date: 2026-12-19
Opened: NTRS 20260007877 record (PDF redirect to S3 not followed)
Blocked: full PDF
Stopped: no

Query: "Brown Ashby 1980 \"correlations for diffusion constants\" activation energy Q/RTm bcc 17.8 OR 18 OR 16"  Tool: WebSearch  Date: 2026-12-19
Opened: Springer BF02658053 abstract; scilit record of Brown & Ashby (no abstract); arXiv:2110.10166 (no measured Q; not used)
Blocked: Brown & Ashby full text (paywalled)
Stopped: yes
