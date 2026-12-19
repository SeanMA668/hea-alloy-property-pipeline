# Research notes: run 2026-12-19 (what a customer needs; data to validate the models)

Literature notes produced by AI agents (reviewer, fact-checker, note-writer, integrity auditor). Not peer review.
In this run the four original stages were carried out by one agent in sequence (no agent-spawning tool was available), so those checks are not independent; see `audit.md`. A separate fact-checker later wrote `factcheck-independent.md`, and a separate auditor wrote `audit-independent.md`. Both are AI agents, not peer reviewers.

## Summary

Measured creep data for alloys like ours are scarce. The one W-Mo-Ta-Nb-V creep study found (equiatomic VNbMoTaW, abstract only) reports high-temperature activation energies of 307-373 kJ/mol, with n of about 4 only at high stress [C4, C5]. The 2026 creep review's table of single-phase BCC tensile creep data contains no W-Mo-Ta-Nb-V alloy, and the review notes that MoNbTaWV has been creep-tested only up to 900 C [C6]. The n = 4 used in `pipeline/creep.py` comes from an alloy whose creep the authors attribute to screw-dislocation/cross-kink control, not climb [C1, C3]. The formula Q = R Tm (16 + V) is stated by Cahoon & Sherby (1992), the paper at the DOI the code cites. The code credits Brown & Ashby (1980), which was not opened, so no checked source shows that Brown & Ashby state it [C24, P1]. The measured diffusion data found for BCC refractory HEAs do not support a general "sluggish" effect [C31, C32, C33], so they give no reason to add a sluggish-diffusion correction to the solidus-only scaling. However, the measured alloys contain Ti, Zr and Hf, not W-Mo-Ta-Nb-V. On the customer side, the clearest open-source targets are a goal of continuous blade operation at 1300 C in a material test environment [C18] and the 800-1200 C range at which refractory metals operate in oxidising atmospheres [C19]. In the study of WMoTaNb with V or Ti, all three alloys were oxidised to completion at 1000 C in dry air, and V caused severe internal oxidation [C9, C10]. Oxidation is not assessed for the project's alloys (`ashby.md`).

## Q1. Measured creep data

**Literature.**
- Nb45Ta25Ti15Hf15 tested in tension at 1173 K in high vacuum over 50-300 MPa shows n = 4.1, and the activation energy reported for vacuum-tested samples is 253 kJ/mol [C1]. In argon the exponents were 1.2 (50-150 MPa) and 5.7 (200-300 MPa), and the authors attribute the difference from vacuum to an environmental (oxidation-related) effect [C2].
- The same authors considered and rejected edge-dislocation climb. They attribute creep to screw dislocations with cross-kinks, with dipole drag at low rates and jog drag at higher rates [C3].
- Equiatomic VNbMoTaW in compressive creep (973-1173 K, 130-520 MPa) has n of about 1 at 973-1073 K. At 1123-1173 K, n is about 1 at 130-390 MPa and about 4 at 390-520 MPa [C4]. The abstract gives activation energies of 139-156 kJ/mol at the lower temperatures and 307-373 kJ/mol at the higher ones. It assigns climb only to the high-temperature, high-stress regime [C5].
- The 2026 creep review's table of single-phase BCC RHEA tensile creep lists only HfNbTaTiZr (two studies) and Nb45Ta25Ti15Hf15, with n = 2-4.2 and Q = 253-288 kJ/mol. The review notes that MoNbTaWV has been creep-tested only up to 900 C [C6]. A precipitation-strengthened Ta27.3Mo27.3Ti27.3Cr8Al10 (BCC + B2) tested in compression at 1030 C reached n = 18.7 at high stress, n = 4.3 at low stress and Q = 390 kJ/mol. It was comparable to CMSX-4 below about 125 MPa [C7].

**Comparison with our results.** `reports/creep.md` uses n = 4 and Q = 17 R Tm, which gives 438 kJ/mol for R5-1 (solidus 2822 C). The following is a project computation from this run, not from a source. With the Thermo-Calc solidus of equiatomic W20Mo20Ta20Nb20V20, 2457 C (`calphad_results.md`), 17 R Tm = 385.9 kJ/mol. That is about 3-26 % above the 307-373 kJ/mol measured for VNbMoTaW at high temperature [C5]. This is the only like-for-like check found. The measured range comes from an abstract and covers 1123-1173 K, far below the 1100-1500 C used in the ranking. The measured n of about 4 appears only above 390 MPa [C4]. At the lowest stresses tested (130-390 MPa, still above the 100 MPa used in `creep.md`), the measured exponent was about 1 [C4], and the authors assign this to lattice-diffusion control [C5]. The power law with n = 4 does not describe that regime.

**Next step.** (1) State in `creep.md` that n = 4 at 100 MPa is not supported by the only W-Mo-Ta-Nb-V data, which show n of about 1 at 130-390 MPa [C4], and add an n = 1 case to the sensitivity table. (2) Keep Q = 17 R Tm but cite VNbMoTaW as a check: 17 R Tm is about 3-26 % above the measured range. (3) Change the "n = 4.1, Sahragard-Monfared" justification to note that those authors reject climb [C3].

## Q2. Oxidation and protection

**Literature.**
- At 1000 C in dry air (tests run until complete oxidation), scale thicknesses after 0.5 h were about 15.4 um for WMoTaNb, 346 um for WMoTaNbV and 43 um for WMoTaNbTi [C9]. The 346 um value may be a typo in the source (D1 in `claims.md`). V aggravates volatilisation of V2O5, MoO3 and WO3 and causes severe internal oxidation. Ti reduces the mass gain needed to form a full passivating scale, but WMoTaNbTi's total mass gain after complete oxidation was the highest of the three alloys [C10].
- Vacuum-arc-melted equiatomic CrMoNbTaW gained mass parabolically up to 1100 C, gained less at 1200 C and lost mass at 1300 and 1400 C. No protective oxide was identified [C14]. So in that study, adding Cr alone to W-Mo-Ta-Nb did not give protection.
- In the open sources read here, the alloys that protected themselves did so with CrTaO4-based scales. An Al-Cr-Mo-Nb-Si-Ta-Ti RHEA gained 4.03 mg/cm2 after 200 h at 1100 C and 6.53 mg/cm2 after 200 h at 1000 C. At 1100 C it was protected mainly by a dense CrTaO4-based oxide, with Al2O3 and Cr2O3 discontinuous. At 1000 C the CrTaO4-based layer was porous and the mass gain did not slow to parabolic [C11]. Equiatomic Ta-Mo-Cr-Ti-Al forms TiO2 over a continuous CrTaO4-based layer (shown at 1300 and 1500 C) and shows no pesting at 500 C, but it is brittle below 1000 C [C13]. Its authors state that CrO3 volatility limits chromia formers to below about 1050 C and that protection needs sufficient Cr and Ta [C29].
- Coatings: a Si-20Cr-20Fe slurry silicide on MoNbTaTiW was tested for only 1 h at 1000 and 1300 C. The authors state it prevented oxidation but report no mass-change data. The silicide cracked and thickened by interdiffusion from about 113 um to about 397 um (at 1300 C) [C16]. On a Mo-Si-B alloy (not an HEA), a graded Mo-Si/Si coating protected for 300 h at 1200 C and 100 h at 800 C, while the uncoated alloy lost about 62 % of its mass in 10 h at 1200 C [C17]. A 2026 NASA TM reports that an R512E silicide raised the rupture life of an additively manufactured ODS low-density Nb alloy at 1093 C / 20.7 MPa from 21.4 to 84.8 h. The authors conclude that oxidation accelerates low-stress failure [C21].

**Comparison with our results.** Oxidation is not assessed for our alloys (`ashby.md`). The four finalists contain W, Mo and V (V 5.7-12.1 at.% in `finalists.md`; W 11.3-35.0 and Mo 17.2-29.3 at.% in `ductility.md`). These are the elements of the three volatile oxides named in [C10]. None of our alloys contains Cr or Si. Cr together with Ta is what forms the protective CrTaO4-based scales reported in [C11, C13, C29].

**Next step.** Treat the W-Mo-Ta-Nb-V finalists as alloys that need a coating for high-temperature use in air, and say so in the README. If an uncoated alloy is wanted, note that the self-protecting alloys read here contain Cr and Ta, plus Al (and Si in one case) [C11, C13]. Adding these changes the alloy family (Q4).

## Q3. Industry requirements and incumbents

**Literature.**
- Turbines: ARPA-E's ULTIMATE programme (April 2020) targets blade materials that operate continuously at 1300 C in a material test environment, or at turbine inlet temperatures of 1800 C or higher with coatings. Current blade materials reach about 1100 C [C18]. The page gives no creep stress or life target.
- Hypersonics: refractory metals operate at about 800-1200 C in oxidising atmospheres, only a handful of legacy alloys (e.g. C103, TZM, W25Re) are made and used, and oxidation kinetics constrain their maximum service temperature [C19]. A hypothetical steady-state thermal simulation of a sharp leading edge gives gradients as large as 1000 K across 4 mm, implying stresses of order 100 MPa. The paper lists MoNbTaVW (1246 MPa yield, 12.4 g/cm3) among refractory MPEAs and notes that many of their properties are yet to be measured [C20].
- Rockets: C-103 is Nb-10Hf-1Ti, used mainly in thrusters (including RCS), throat sections and small main propulsion systems. The paper names R512E as an example of the protective silicide coatings it requires [C22]. In NASA's 2026 stress-rupture test at 1093 C and 20.7 MPa, a new low-density ODS Nb alloy lasted 21.4 h uncoated, which the authors describe as a tenfold increase over legacy C-103 [C21].
- Fusion: ITER moved to a full-W divertor in 2013. Divertor loads are about 10 MW/m2 steady and up to about 20 MW/m2 in slow transients. W's drawbacks include recrystallisation near 1300 C, a DBTT of 200-600 C depending on manufacturing route, neutron embrittlement, transmutation to Re and Os, and poor oxidation resistance [C23]. Thin-film W38Ta36Cr15V11 under 1 MeV Kr ion irradiation showed no dislocation loops at 1073 K to 8 dpa and only small irradiation hardening, with Cr- and V-rich precipitates [C30].

**Comparison with our results.** `ashby.md` already compares density and melting point with W, Mo, Ta, Nb, TZM, C-103, Ta-10W and superalloys. The finalists' calculated densities (11.85-14.93 g/cm3, `ashby.md`) are above C-103 (8.8-8.95) and below Ta-10W (16.7-16.9). The customer sources read here point to properties beyond density and melting point: oxidation behaviour [C19, C21], high-temperature creep and rupture (the NASA 1093 C rupture test [C21]; the 1300 C turbine goal [C18]), and, for fusion, DBTT, recrystallisation and irradiation behaviour [C23]. The pipeline predicts none of these, apart from a relative creep ranking with no absolute rates or rupture lives (`creep.md`). This run has no checked source for activation limits (Open questions).

**Next step.** Add a short "application fit" table to `ashby.md`. For each application, give the incumbent [C19, C22, C23], the temperature range [C18, C19], and the property the pipeline does not model. Use the NASA stress-rupture condition with C-103 as the baseline (1093 C, 20.7 MPa) as a concrete benchmark for any future creep test [C21].

## Q4. Ti and Cr additions; TCHEA coverage

**Literature.**
- Ti: TiNbMoTaW is single-phase BCC and stays so after 1200 C / 24 h. TiNbMoTaW and TiVNbMoTaW have significantly higher room-temperature yield strength and compressive plastic strain than NbMoTaW and VNbMoTaW, and 1200 C yield strengths of about 586 and 659 MPa. The abstract does not state the phase structure of TiVNbMoTaW [C27]. In oxidation, Ti changes the WMoTaNb scale (Q2) [C10]. In a CrTaO4-forming alloy, the authors suggest that less Ti helped the protective layer form, and TiN formed internally [C12].
- Cr: as-fabricated CrMoNbTaW is BCC by XRD, with W-rich and Mo-rich regions and a near-equiatomic matrix. No B2 or Laves phase is reported [C15]. A DFT/Rice-model study of 35 W-Ta-Cr-V compositions finds that V raises and W lowers predicted intrinsic ductility, with no strong Cr or Ta correlation. It notes that experimental WTaCrV fractures at about 1-2 % strain at room temperature [C28]. Thin-film W-Ta-Cr-V forms Cr- and V-rich precipitates [C30].
- TCHEA: TCHEA8 has 27 elements, including Cr and Ti. It has 342 binaries (almost all full range) and 643 assessed ternaries, 218 of them full range. B2 is handled by a partitioning model with disordered BCC [C25]. TCHEA9 was released with Thermo-Calc 2026b in June 2026. Its companion mobility database MOBHEA4 is used with the kinetic add-on modules (DICTRA, TC-PRISMA), so diffusion simulations need a kinetic add-on licence as well [C26]. The TCHEA8 page does not list the specific Cr/Ti systems or mention Laves phases [C25].

**Comparison with our results.** The project runs TCHEA6 v6.1 (`finalists.md`), an older version than the TCHEA8/9 described above [C25, C26]. The ductility screen already finds that W lowers and Nb raises the elastic ductility indicators (`ductility.md`). The WTaCrV DFT study's W trend agrees in direction [C28], though it covers different alloys and uses a different criterion.

**Next step.** Before adding Ti or Cr to the search, run Thermo-Calc on these validation points: TiNbMoTaW (single BCC after 1200 C / 24 h [C27]), TiVNbMoTaW (phase not stated in the abstract [C27]) and CrMoNbTaW (multi-region as fabricated [C15]). Record whether TCHEA predicts Laves or B2 for the Cr alloy. Check the TCHEA system list in the database documentation available through the university licence.

## Q5. Diffusion

**Literature.**
- Radiotracer measurements of Co, Mn and Zn in TiZrHfNbTa and TiZrHfNbV (1073-1323 K) find Co diffusion fast and interstitial-dominated. The authors state that BCC RHEA diffusion cannot be described by a single "sluggish" concept [C31]. From earlier work, Zr self-diffusion in these alloys has Q = 172.4 kJ/mol (TiZrHfNbTa, Tm 2317 K) and 134.2 kJ/mol (TiZrHfNbV, Tm 1914 K). It is not sluggish but enhanced relative to the geometric mean of the unaries [C32].
- Ti/TiZrHfNbTaMo diffusion couples (1473-1673 K) give interdiffusion activation energies of 272 (Hf), 284 (Nb), 294 (Ta), 276 (Mo), 126 (Zr) and 139 (Ti) kJ/mol. The authors find literature self-diffusion activation energies higher in most cases and judge this not favourable to the sluggish-diffusion effect [C33].
- A diffusion review concludes that diffusion in HEAs is not sluggish as a core effect, based mainly on FCC tracer data, and lists BCC HEAs as an open problem [C34]. The 2026 creep review states that creep studies have largely negated the hypothesised sluggish-diffusion benefit, at least in single-phase alloys [C8].

**Comparison with our results.** `creep.py` scales diffusion with the solidus only and does not model sluggish diffusion (`creep.md`). The measured data found, all for Ti-, Zr- and Hf-containing alloys, give no reason to add a sluggish-diffusion correction [C31, C33, C34]. The following is a project computation, not from a source. At Tm = 2317 K, 17 R Tm is 327.5 kJ/mol, about twice the 172.4 kJ/mol measured for Zr self-diffusion in TiZrHfNbTa [C32]. But Zr diffusion is enhanced in that alloy [C32], so this does not test the rule for W-Mo-Ta-Nb-V alloys. No measured diffusion data for W-Mo-Ta-Nb-V alloys were found.

**Next step.** Keep the solidus-only diffusion assumption, describe it as untested for W-Mo-Ta-Nb-V, and remove any wording implying HEAs diffuse sluggishly.

## Corrections to the project

1. `pipeline/creep.py` docstring and `reports/creep.md`: attribute Q = R Tm (16 + V), V = 1 for bcc, to Cahoon & Sherby, Metall. Trans. A 23 (1992) 2491, doi:10.1007/BF02658053. Do not attribute it to Brown & Ashby [C24, P1]. Whether Brown & Ashby give the same constant was not checked: the paper was paywalled and not opened.
2. `pipeline/creep.py` and `reports/creep.md`: the n = 4 justification should note two points. Sahragard-Monfared et al. attribute n = 4.1 to screw-dislocation/cross-kink control and reject climb [C3]. VNbMoTaW shows n of about 1 at 973-1073 K and, at 1123-1173 K, at 130-390 MPa [C4].
3. `reports/creep.md`: add the VNbMoTaW check, measured 307-373 kJ/mol [C5] against 385.9 kJ/mol from 17 R Tm with the Thermo-Calc solidus (project computation).

## Open leads (not used as findings)

- The hypersonics paper [C19] also discusses the temperature limits of silicide coatings. This was seen in passing during the fact-check and was not recorded or checked as a claim.
- Shen et al. full text (JMRT 24 (2023) 4796) for processing state, grain size and the n/Q per regime.
- Zhang et al., Acta Mater. 233 (2022) 117970 (Zr diffusion; not opened).
- Hatler et al., Curr. Opin. Solid State Mater. Sci. 34 (2025) 101201 (review of W-based RHEAs for plasma-facing components; abstract only).
- Yang et al., Acta Mater. 288 (2025) 120827 (Ta-Mo-Ti-Cr-Al creep; via review only).

## Open questions

- Numeric creep and oxidation-life targets for turbine, nozzle and leading-edge users. The open pages gave temperatures, not stress-life pairs, except for the NASA 1093 C / 20.7 MPa rupture test.
- Activation and waste limits for fusion materials (Mo, Nb vs W, Ta, V, Cr).
- Which Cr- and Ti-containing binaries and ternaries, and which Laves descriptions, are in TCHEA6 vs TCHEA9.
- Measured diffusion (tracer or interdiffusion) in any W-Mo-Ta-Nb-V alloy.

## References

- [C1-C3] G. Sahragard-Monfared et al., Acta Mater. 272 (2024) 119940, doi:10.1016/j.actamat.2024.119940; https://par.nsf.gov/servlets/purl/10507017
- [C4, C5] X. Shen et al., J. Mater. Res. Technol. 24 (2023) 4796-4807; https://doaj.org/article/5792ae6421c643a584a60e769b389f3a
- [C6-C8] M. Zhang, U. Glatzel, M. Heilmaier, E.P. George, Intermetallics 192 (2026) 109242, doi:10.1016/j.intermet.2026.109242; arXiv:2512.11088
- [C9, C10] S. Lu et al., Metals 12 (2022) 41, doi:10.3390/met12010041
- [C11, C12] K.-C. Lo et al., Sci. Rep. 9 (2019) 7266, doi:10.1038/s41598-019-43819-x
- [C13, C29] B. Gorr et al., "A new strategy to intrinsically protect refractory metal based alloys at ultra high temperatures", https://publikationen.bibliothek.kit.edu/1000105177/56352840
- [C14, C15] R. Romero, I.J. Beyerlein, C.V. Ramana, ACS Appl. Eng. Mater. 1 (2023) 132-139, doi:10.1021/acsaenm.2c00025
- [C16] J. Han et al., Materials 13 (2020) 3592, doi:10.3390/ma13163592
- [C17] R. Anton et al., Corros. Sci. (2021), doi:10.1016/j.corsci.2021.109843
- [C18] US DOE / ARPA-E ULTIMATE announcement, 21 April 2020, https://www.energy.gov/node/4440886
- [C19, C20] A.B. Peters et al., Nat. Commun. 15 (2024) 3328, doi:10.1038/s41467-024-46753-3
- [C21] E. Brizes et al., NASA/TM-20260007877 (2026), https://ntrs.nasa.gov/citations/20260007877
- [C22] O.R. Mireles et al., NTRS 20205003679 (2020)
- [C23] A. Fedrigucci, N. Marzari, P. Ricci, arXiv:2407.00858
- [C24, P1] J.R. Cahoon, O.D. Sherby, Metall. Trans. A 23 (1992) 2491-2500, doi:10.1007/BF02658053
- [C25] Thermo-Calc, TCHEA8 Elements, Systems, and Phases, https://help.thermocalc.com/2025b/content/databases/tchea/tchea_ele-sys-pha.htm
- [C26] Thermo-Calc, High Entropy Alloys database, https://thermocalc.com/products/databases/high-entropy-alloys/
- [C27] Z.D. Han et al., Intermetallics 84 (2017) 153-157, doi:10.1016/j.intermet.2017.01.007
- [C28] A. Korpe, O. El-Atwani, E. Martinez Saez, arXiv:2503.03875
- [C30] O. El-Atwani et al., arXiv:1811.01915 (Sci. Adv. 5 (2019) eaav2002, doi:10.1126/sciadv.aav2002, per an OSTI record; not confirmed by the independent fact-check)
- [C31, C32] J. Zhang et al., Acta Mater. (2025), doi:10.1016/j.actamat.2025.121283; arXiv:2508.15558
- [C33] M.I. Razumovsky et al., Entropy 25 (2023) 490, doi:10.3390/e25030490
- [C34] S.V. Divinski et al., Diffusion Foundations 17 (2018) 69-104, doi:10.4028/www.scientific.net/DF.17.69
