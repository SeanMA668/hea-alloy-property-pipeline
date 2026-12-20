# Fact-check: run 2026-12-19 (fact-checker stage)

Date 2026-12-19. Every source in `claims.md` was re-opened with WebFetch using a new,
verification-specific prompt (statement-by-statement true/false with the passage), not the
reviewer's summary. WebFetch returns a model-extracted reading; "read-directly" below means
the passage was in what loaded.

**Independence caveat.** No agent-spawning tool was available in this session, so this
stage was run by the same agent that wrote `claims.md`, following
`.claude/agents/fact-checker.md`. Sources were re-fetched, but the checker is not
independent of the reviewer. Several WebFetch results came from stored copies of the page.

### C1 - PARTIAL
Checked: par.nsf.gov 10507017 (typeset Acta Mater. version with DOI on page), abstract, Sections 2, 3.2. read-directly.
Finding: n = 4.1 in vacuum at 1173 K over 50-300 MPa and Q = 253 kJ/mol for vacuum samples are confirmed; the page says extra tests at 1123 and 1223 K were for activation energies but does not say explicitly that they were in vacuum. The loaded copy is the typeset version, not labelled "accepted manuscript".
Corrected claim: Nb45Ta25Ti15Hf15 tested in tension at 1173 K in high vacuum over 50-300 MPa shows n = 4.1; the reported activation energy for vacuum-tested samples is 253 kJ/mol (Acta Mater. 272 (2024) 119940).

### C2 - PARTIAL
Checked: as C1, Section 3.2-3.3. read-directly.
Finding: the Ar exponents (1.2 at 50-150 MPa; 5.7 at 200-300 MPa) are confirmed, but the 1.2 value is discussed as diffusional creep; the authors link the vacuum-Ar difference to an environmental effect and tie HfO2 formation to the high-stress regime.
Corrected claim: In ultrahigh-purity Ar the same alloy gave n = 1.2 at 50-150 MPa and n = 5.7 at 200-300 MPa; the authors attribute the difference from vacuum to an environmental (oxidation-related) effect.

### C3 - SUPPORTED
Checked: as C1, Section 3.4, Conclusions. read-directly.
Finding: climb is considered and rejected in favour of screw dislocations with cross-kinks; dipole drag below 1e-6 s-1 and jog drag near 1e-5 s-1.

### C4 - SUPPORTED
Checked: DOAJ record of Shen et al. (abstract). abstract-only.
Finding: temperatures, stresses and n values as stated. The abstract gives grain size 138 +- 36 um and no processing route. The utm.my mirror showed only the first sentence.

### C5 - SUPPORTED
Checked: as C4. abstract-only.
Finding: Q 139-156 kJ/mol (low T) and 307-373 kJ/mol (high T); mechanisms as stated.

### C6 - PARTIAL
Checked: Intermetallics 192 (2026) 109242, KIT open copy, Table 5, Section 3.1. read-directly.
Finding: Table 5 holds only HfNbTaTiZr (two rows) and Nb45Ta25Ti15Hf15; MoNbTaWV creep "only to 900 C" is confirmed. The review does not say MoNbTaW has no creep data; it reports MoNbTaW tensile behaviour only.
Corrected claim: The 2026 review's table of single-phase BCC RHEA creep lists only HfNbTaTiZr (two studies) and Nb45Ta25Ti15Hf15, with n = 2-4.2 and Q = 253-288 kJ/mol, and notes that MoNbTaWV has been creep-tested only up to 900 C.

### C7 - SUPPORTED
Checked: as C6, Table 6, Section 3.2. read-directly.
Finding: n 18.7 / 4.3, Q 390 kJ/mol at 1030 C (compression); comparable to CMSX-4 below 125 MPa.

### C8 - SUPPORTED
Checked: as C6, Sections 1, 4, 5. read-directly.
Finding: Section 5 says extensive creep studies have largely negated the assertions (sluggish diffusion among them), at least for single-phase alloys; Mo 405 vs HfNbTaTiZr ~250 kJ/mol in Section 4.

### C9 - PARTIAL
Checked: Metals 12 (2022) 41, Methods, Fig. 4 text. read-directly.
Finding: thicknesses confirmed; the Methods say each test ran until complete oxidation, but the paper does not separately document completion for each alloy.
Corrected claim: At 1000 C in dry air (tests run until complete oxidation), scale thicknesses after 0.5 h were about 15.4 um (WMoTaNb), 346 um (WMoTaNbV) and 43 um (WMoTaNbTi).

### C10 - PARTIAL
Checked: as C9, abstract and Results. read-directly.
Finding: V statement and Ta18V4O55 confirmed. The Nb2O5/TiO2/Ta2O5 scale on WMoTaNbTi appears in further oxidation, not at 0.5 h. Ti reduces the mass gain needed to reach full passivating coverage and prolongs passivation, but total mass gain after complete oxidation was higher for WMoTaNbTi.
Corrected claim: Lu et al. report that V aggravates volatilisation of V2O5, MoO3 and WO3 and causes severe internal oxidation (WMoTaNbV scale mainly Ta18V4O55 at 0.5 h), while Ti reduces the mass gain needed to form a full passivating scale and prolongs passivation, although WMoTaNbTi's total mass gain after complete oxidation was higher.

### C11 - PARTIAL
Checked: Sci. Rep. 9 (2019) 7266, Table 1, Results, Discussion. read-directly.
Finding: composition and mass gains (TGA in flowing dry air) confirmed. The dense CrTaO4 layer did not form at 1000 C; the CrTaO4 protection statement applies mainly to 1100 C.
Corrected claim: The Al-Cr-Mo-Nb-Si-Ta-Ti RHEA gained 4.03 mg/cm2 after 200 h at 1100 C and 6.53 mg/cm2 after 200 h at 1000 C (TGA, dry air); at 1100 C it was protected mainly by a CrTaO4-based oxide, with Al2O3 and Cr2O3 discontinuous.

### C12 - PARTIAL
Checked: as C11, Discussion. read-directly.
Finding: the Ti statement is the authors' hypothesis ("very likely"); TiN in the nitridation zone confirmed.
Corrected claim: Lo et al. suggest it is very likely that the reduced Ti content promoted the CrTaO4 layer; TiN particles formed in the internal nitridation zone.

### C13 - PARTIAL
Checked: KIT 1000105177. read-directly.
Finding: homogenisation, TiO2 over continuous CrTaO4, no pesting at 500 C, brittle below 1000 C all confirmed; cross-sections shown only at 1300 and 1500 C (1000 C from earlier work). Journal/year/DOI not stated on the copy.
Corrected claim: Equiatomic Ta-Mo-Cr-Ti-Al (1500 C / 20 h) forms an outer TiO2 layer over a continuous CrTaO4-based layer (shown at 1300 and 1500 C), shows no pesting at 500 C, and is brittle below 1000 C.

### C14 - PARTIAL
Checked: par.nsf.gov 10420066, abstract, Results, Conclusions. read-directly.
Finding: the page says vacuum-arc-melted, "as-fabricated", not "as-cast". Oxidation sequence and the Results/Conclusions inconsistency confirmed; no protective oxides.
Corrected claim: Vacuum-arc-melted (as-fabricated) equiatomic CrMoNbTaW showed parabolic mass gain in air up to 1100 C (Abstract and Results), decreasing gain at 1200 C and mass loss at 1300 and 1400 C, with no protective oxide identified.

### C15 - PARTIAL
Checked: as C14. read-directly.
Finding: phases confirmed; same "as-cast" wording issue.
Corrected claim: The as-fabricated CrMoNbTaW is BCC by XRD with W-rich (43.0 at.% W) and Mo-rich (30.2 at.% Mo) regions and a near-equiatomic matrix; no B2 or Laves phase is reported.

### C16 - PARTIAL
Checked: Materials 13 (2020) 3592. read-directly.
Finding: all details confirmed; "protected" is the authors' abstract conclusion, not quantified (no mass-change data).
Corrected claim: A fused-slurry Si-20Cr-20Fe (wt.%) coating on SPS MoNbTaTiW was oxidised 1 h at 1000 and 1300 C; the authors state it effectively prevented oxidation but report no mass-change data, and the silicide developed holes and cracks (plus an oxide/silicide gap at 1000 C) while thickening from ~113 um to ~397 um by interdiffusion.

### C17 - SUPPORTED
Checked: DLR author version, Sections 3.2, Conclusions; DOI on page. read-directly.
Finding: as stated. Note the 62 % (10 h, uncoated) and 21 % (300 h, coated) are different durations and rest on three data points.

### C18 - SUPPORTED
Checked: energy.gov/node/4440886. read-directly.
Finding: 1300 C continuous operation in a material test environment, 1800 C turbine inlet with coatings, ~1100 C current; 21 April 2020; programme named ULTIMATE.

### C19 - PARTIAL
Checked: Nat. Commun. 15 (2024) 3328 (PMC11026513). read-directly.
Finding: 800-1200 C and the legacy-alloy list confirmed; the paper says oxidation kinetics constrain maximum service temperature but does not call it the main limit.
Corrected claim: The review states refractory metals serve at about 800-1200 C in oxidising atmospheres, that only a handful of legacy refractory alloys (e.g. C103, TZM, W25Re) are made and used today, and that oxidation kinetics constrain their maximum service temperature.

### C20 - PARTIAL
Checked: as C19. read-directly.
Finding: numbers confirmed; the gradient and stress come from hypothetical steady-state simulations of a sharp leading edge.
Corrected claim: In simulations of a sharp leading edge the review shows gradients as large as 1000 K across 4 mm giving stresses of order 100 MPa; it lists MoNbTaVW at 1246 MPa yield and 12.4 g/cm3 and treats RHEAs as prospective.

### C21 - SUPPORTED
Checked: NTRS 20260007877 record (abstract). abstract-only.
Finding: 1093 C / 20.7 MPa, 21.4 h uncoated ("tenfold increase over legacy C-103"), 84.8 h with R512E silicide; oxidation accelerates low-stress failure. NASA/TM-20260007877, 1 Sept 2026.

### C22 - PARTIAL
Checked: NTRS 20205003679 PDF. read-directly.
Finding: Nb-10Hf-1Ti, thrusters/throat sections/small main propulsion, RCS thrusters and R512E as a protective silicide confirmed; "radiative cooled nozzles" is framed as a development area for refractory materials generally, not a stated C103 use.
Corrected claim: C-103 is Nb-10Hf-1Ti, used primarily in thrusters (including RCS), throat sections and small main propulsion systems; R512E is named as a protective silicide coating for it.

### C23 - SUPPORTED
Checked: arXiv:2407.00858, Sections I, IV C. read-directly.
Finding: all items confirmed; DBTT range is stated as depending on manufacturing route. No journal/year visible.

### C24 - SUPPORTED
Checked: Springer abstract of doi:10.1007/BF02658053. abstract-only.
Finding: Cahoon & Sherby, Metall. Trans. A 23 (1992) 2491-2500; abstract gives Q = RTm(16 + V), V = 1 for bcc; Brown & Ashby only in references (ref. 1).

### C25 - SUPPORTED
Checked: help.thermocalc.com TCHEA8 page. read-directly.
Finding: 27 elements; 342 binaries; 643 ternaries, 218 full range; B2 by partitioning model. No system list or Laves mention.

### C26 - PARTIAL
Checked: thermocalc.com TCHEA page. read-directly.
Finding: TCHEA9 release confirmed. On mobility the page says without a kinetics add-on licence one most likely does not need a mobility database, and recommends MOBHEA4 with TCHEA9.
Corrected claim: TCHEA9 was released with Thermo-Calc 2026b in June 2026; the mobility database MOBHEA4 is recommended with it and is useful only with a kinetics add-on module licence.

### C27 - PARTIAL
Checked: XJTU scholar abstract record. abstract-only.
Finding: the single-BCC-after-anneal statement is made for TiNbMoTaW only; strength/plasticity enhancement and 586 / 659 MPa confirmed.
Corrected claim: Han et al. report that TiNbMoTaW is single-phase BCC and stays so after 1200 C / 24 h, that TiNbMoTaW and TiVNbMoTaW have significantly higher room-temperature yield strength and compressive plastic strain than NbMoTaW and VNbMoTaW, and 1200 C yield strengths of about 586 and 659 MPa.

### C28 - SUPPORTED
Checked: arXiv:2503.03875 abstract and v2 text. read-directly.
Finding: as stated (Ta R ~ -0.13, Cr R ~ 0.09).

### C29 - SUPPORTED
Checked: KIT 1000105177. read-directly.
Finding: chromia formers limited below 1050 C by CrO3; protection needs required Cr and Ta concentrations.

### C30 - SUPPORTED
Checked: arXiv:1811.01915 abstract and full text; OSTI record (metadata only) confirms Sci. Adv. 5(3) 2019, doi:10.1126/sciadv.aav2002. read-directly.
Finding: no loops to 8 dpa at 1073 K, almost negligible hardening, Cr/V-rich particles; thin films. (The abstract's "room temperature" claim to 8 dpa is not supported by the text, which reaches 1.6 dpa at RT; the claim as worded does not use it.)

### C31 - SUPPORTED
Checked: arXiv:2508.15558v1 html, abstract, Sections V C, V D. read-directly.
Finding: as stated (paper spells alloys TiZrHfNbTa / TiZrHfNbV).

### C32 - SUPPORTED
Checked: as C31, Introduction, Section V B, Table III. read-directly.
Finding: Q values, melting points and the "not sluggish but rather enhanced" statement (relative to the geometric mean of the unaries) confirmed.

### C33 - PARTIAL
Checked: PMC10048413, Tables 2-4, Sections 1, 5, 6. read-directly.
Finding: anneals and Q values confirmed. The authors' wording is that self-diffusion Q exceeding interdiffusion Q "for more cases" is not favourable to the sluggish effect.
Corrected claim: Ti/TiZrHfNbTaMo couples (1473-1673 K) give interdiffusion activation energies of 272 (Hf), 284 (Nb), 294 (Ta), 276 (Mo), 126 (Zr) and 139 (Ti) kJ/mol; the authors find literature self-diffusion activation energies are higher in most cases and judge this not favourable to the sluggish-diffusion effect.

### C34 - PARTIAL
Checked: Divinski et al. review PDF, Sections 7, 8, Table 1. read-directly.
Finding: confirmed, except the data are mainly FCC (Table 1 also includes AlCoCrFeNi, which has B2 at high temperature).
Corrected claim: The review concludes diffusion in HEAs is not sluggish as a core effect, based mainly on FCC tracer data, and lists diffusion in BCC and HCP HEAs as an open problem.

## Project statements

### P1 - PARTIAL (attribution)
Checked: as C24.
Finding: The formula Q = R Tm (16 + V), V = 1 for bcc (so Q = 17 R Tm), is confirmed as stated in Cahoon & Sherby (1992), the paper at the DOI the code cites. Whether Brown & Ashby (1980) give the same constant could not be checked (paywalled, no abstract). The code and `reports/creep.md` call it the "Brown & Ashby correlation".
Corrected statement: Q = R Tm (16 + V) with V = 1 for bcc, from Cahoon & Sherby, Metall. Trans. A 23 (1992) 2491, doi:10.1007/BF02658053.

### P2 - SUPPORTED
Checked: as C1.
Finding: n = 4.1 for vacuum tensile creep of Nb45Ta25Ti15Hf15 at 1173 K. Note C3: the authors attribute it to screw/cross-kink control, not climb.

## Counts

SUPPORTED: 16 (C3, C4, C5, C7, C8, C17, C18, C21, C23, C24, C25, C28, C29, C30, C31, C32)
PARTIAL: 18 (C1, C2, C6, C9, C10, C11, C12, C13, C14, C15, C16, C19, C20, C22, C26, C27, C33, C34)
UNSUPPORTED: 0
UNREACHABLE: 0
LEAD-ONLY: 0
Total: 34 claims. Project statements: P1 PARTIAL (attribution), P2 SUPPORTED.
