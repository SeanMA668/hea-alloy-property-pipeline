# Independent fact-check: run 2026-12-19

Written 2026-12-19 by a separate fact-checker agent that did not write `claims.md`. It did not
read `factcheck.md`, `notes.md` or `audit.md` until all first-pass verdicts were done.
`notes.md` and `audit.md` were never read. Every source was re-opened with fresh WebFetch
calls. WebFetch returns a model-extracted reading of the page, not raw text, so
"read-directly" means the relevant passage of the full text was loaded and queried. No
paywalled paper was requested.

Revision note: after the first pass, the comparison with `factcheck.md` raised specific
points on C10, C11, C19, C20 and C22. Each was re-checked against the source itself, with a
new fetch where needed, before any verdict changed. Four verdicts moved from SUPPORTED to
PARTIAL (C10, C11, C19, C20), and the corrected wording for C22 was widened. No verdict was
raised. The disagreement section at the end records this.

---

## Claims

### C1 - SUPPORTED
Access: read-directly
Checked: https://par.nsf.gov/servlets/purl/10507017 (abstract, Sec. 2, Sec. 3.2, Fig. 2a-b caption). This is the publisher's typeset version, not an accepted manuscript as claims.md labels it. Title, 12 authors, Acta Mater. 272 (2024) 119940, doi:10.1016/j.actamat.2024.119940 confirmed.
Finding: Main tests were at 1173 K, 50-300 MPa true stress, in vacuum below 5e-6 torr, giving n = 4.1. Extra tests at 1123 and 1223 K (100 and 250 MPa) were for Q. The Fig. 2b caption gives 253 kJ/mol "for the samples tested in vacuum", which supports the claim's vacuum wording.

### C2 - SUPPORTED
Access: read-directly
Checked: same, Sec. 3.2-3.3.
Finding: In flowing UHP Ar, n = 1.2 at 50-150 MPa and n = 5.7 at 200-300 MPa. Sec. 3.3 attributes the Ar behaviour to oxygen ingress, grain-boundary HfO2 and brittle intergranular fracture, which is oxidation and embrittlement as claimed.

### C3 - SUPPORTED
Access: read-directly
Checked: same, Sec. 3.4 and Conclusions.
Finding: Creep is controlled by screw dislocations through cross-kinks: dipole drag below about 1e-6 s^-1 and jog drag around 1e-5 s^-1. Edge climb was considered (n near 4, Q near vacancy diffusion) and rejected.

### C4 - SUPPORTED
Access: abstract-only
Checked: DOAJ record https://doaj.org/article/5792ae6421c643a584a60e769b389f3a (abstract only; no DOI on the record). Title, 8 authors, JMRT 24 (2023) 4796-4807 confirmed.
Finding: Compressive creep at 973-1173 K and 130-520 MPa. n is about 1 at 973-1073 K. At 1123-1173 K, n is about 1 at 130-390 MPa and about 4 at 390-520 MPa. The grain size is 138 +- 36 um. The processing state is not stated in the abstract.

### C5 - SUPPORTED
Access: abstract-only
Checked: same.
Finding: Q is 139-156 kJ/mol at low T (pipe diffusion) and 307-373 kJ/mol at high T. The authors assign lattice-diffusion control at high T / low stress and lattice-diffusion-mediated climb at high T / high stress.
Note for Q1: in the only measured W-Mo-Ta-Nb-V alloy, n is about 4 only at high T and high stress. At 130-390 MPa it is about 1.

### C6 - PARTIAL
Access: read-directly
Checked: KIT copy https://publikationen.bibliothek.kit.edu/1000191340/176810666 (first 100k of 145k characters: Sec. 3.1, 3.2, Tables 5-6, Sec. 4, 5) and the arXiv:2512.11088 abstract. Intermetallics 192 (2026) 109242, doi:10.1016/j.intermet.2026.109242 and the four authors confirmed.
Finding: Table 5 holds three tensile data sets, with n = 2-4.2 and Q = 253-288 kJ/mol. The review says MoNbTaWV creep tests reach "only to 900 C". It does not say MoNbTaW has no creep data. It says undoped MoNbTaW has no tensile ductility up to 1200 C, and that tensile and creep data are not yet available for boron-doped MoNbTaW.
Corrected claim: A 2026 critical review of HEA creep lists only three single-phase BCC refractory HEA tensile creep data sets (HfNbTaTiZr twice, Nb45Ta25Ti15Hf15), with n = 2-4.2 and Q = 253-288 kJ/mol. It states that MoNbTaWV has been creep-tested only up to 900 C, that undoped MoNbTaW has no tensile ductility up to 1200 C, and that tensile and creep data are not yet available for boron-doped MoNbTaW.

### C7 - SUPPORTED
Access: read-directly
Checked: KIT copy, Table 6, Sec. 3.2.
Finding: Ta27.3Mo27.3Ti27.3Cr8Al10 (BCC + B2) was tested in compression at 1030 C: n = 18.7 at high stress, 4.3 at low stress, Q = 390 kJ/mol. It is comparable to CMSX-4 at about 1030 C below 125 MPa (from Yang et al. [93]).

### C8 - SUPPORTED
Access: read-directly
Checked: KIT copy, Sec. 4, 5.
Finding: Sec. 5 says creep studies have "largely negated" the assertions, at least in single-phase alloys. Sec. 4 gives Mo Q = 405 kJ/mol [207] against about 250 kJ/mol for HfNbTaTiZr.

### C9 - SUPPORTED
Access: read-directly
Checked: https://www.mdpi.com/2075-4701/12/1/41 (Methods, Results, Conclusions). Lu, Li, Liang, Yang, Chen, Metals 12 (2022) 41, doi:10.3390/met12010041 confirmed.
Finding: Methods say each test ran "until complete oxidation", and the Results refer to the state after complete oxidation for the alloys. The 0.5 h thicknesses of about 15.4, 346 and 43 um appear once, in the Results text. The D1 inconsistency is confirmed.

### C10 - PARTIAL
Access: read-directly
Checked: same paper, re-fetched specifically for the Ti statements.
Finding: The V statement ("aggravates the volatility of V2O5, MoO3 and WO3", disastrous internal oxidation) and the Ta18V4O55 scale are confirmed. For Ti, the paper says Ti reduces the mass gain needed to form the full passivating scale. It also says WMoTaNbTi's total mass gain after complete oxidation was higher than the other alloys'. The Nb2O5/TiO2/Ta2O5 scale is placed "in the further oxidation", not at a stated time. "Ti reduced mass gain" without that qualifier overstates the paper.
Corrected claim: Lu et al. report that V aggravates volatilisation of V2O5, MoO3 and WO3 and causes severe internal oxidation, with the WMoTaNbV scale mainly Ta18V4O55. Ti leads to a complex Nb2O5/TiO2/Ta2O5 scale in further oxidation and reduces the mass gain needed to form a full passivating scale. However, WMoTaNbTi's total mass gain after complete oxidation was the highest of the three alloys.

### C11 - PARTIAL
Access: read-directly
Checked: https://www.nature.com/articles/s41598-019-43819-x (text) and PMC6513993 (Table 1). Lo, Chang, Murakami, Yeh, Yeh, Sci. Rep. 9 (2019) 7266, doi:10.1038/s41598-019-43819-x confirmed.
Finding: The composition (Table 1, XRF bulk, as-cast) and the mass gains (6.53 mg/cm2 at 1000 C and 4.03 mg/cm2 at 1100 C, 200 h, flowing dry air) are confirmed. The CrTaO4-based layer was the main oxide at both temperatures, with Al2O3 and Cr2O3 discontinuous. At 1000 C, however, it was porous and mass gain stayed exponential. A dense, protective CrTaO4 layer with parabolic kinetics was reported only at 1100 C.
Corrected claim: An Al-Cr-Mo-Nb-Si-Ta-Ti RHEA (at.%: Al 17.6, Si 2.9, Ti 5.4, Cr 25.2, Nb 15.2, Mo 20.3, Ta 13.4) gained 4.03 mg/cm2 after 200 h at 1100 C and 6.53 mg/cm2 after 200 h at 1000 C in dry air. At 1100 C it was protected mainly by a dense CrTaO4-based oxide rather than continuous Al2O3 or Cr2O3. At 1000 C the CrTaO4-based layer was porous and mass gain did not slow to parabolic.

### C12 - SUPPORTED
Access: read-directly
Checked: same, Discussion.
Finding: The authors say lower Ti "very likely" promoted CrTaO4, which is an interpretation, and "argue" matches that. TiN particles of about 1.5 um formed in the internal nitridation zone.

### C13 - SUPPORTED
Access: read-directly
Checked: KIT copy https://publikationen.bibliothek.kit.edu/1000105177/56352840 (full text). Authors and title confirmed. No journal or DOI is shown on the copy.
Finding: The alloy is equiatomic Ta-Mo-Cr-Ti-Al, homogenised at 1500 C for 20 h. Tests were 12 h in air at 500 and 1000-1500 C. The paper reports outer TiO2 over a continuous CrTaO4-based layer, no pesting at 500 C, and "brittle below 1000 C". Caveat: cross-sections are shown at 1300 and 1500 C, and the paper states the 1000 C case holds on the basis of the authors' earlier study.

### C14 - SUPPORTED
Access: read-directly
Checked: https://par.nsf.gov/servlets/purl/10420066 (full text). Romero, Beyerlein, Ramana, ACS Appl. Eng. Mater. 1 (2023) 132-139, doi:10.1021/acsaenm.2c00025 confirmed.
Finding: The alloy is equiatomic, vacuum arc melted with no homogenisation, and tested "as-received" in lab air for 12 and 24 h. The paper says "as-synthesized/as-fabricated", which for an arc-melted button without heat treatment is the as-cast state. The parabolic range is 1100 C in Results and 1200 C in Conclusions (D3). Mass change decreases at 1200 C, there is mass loss at 1300-1400 C, and "no protective oxides were identified".

### C15 - SUPPORTED
Access: read-directly
Checked: same.
Finding: BCC with a = 3.1951 A. There is a W-rich phase (43.0 at.% W), a Mo-rich phase (30.2 at.% Mo) and a nearly equiatomic matrix. No B2 or Laves phase is reported.

### C16 - SUPPORTED
Access: read-directly
Checked: PMC7475834 (full text). Han, Su, Meng, Zhang, Wu, doi:10.3390/ma13163592 confirmed.
Finding: Si-20Cr-20Fe wt.% fused slurry on SPS MoNbTaTiW, oxidised 1 h at 1000 and 1300 C. The authors say it "could effectively prevent the oxidation". They report holes and cracks, and an oxide/silicide gap at 1000 C. Thickness went from 113 um to about 397 um at 1300 C (about 347 um at 1000 C) by Si/Cr/Fe diffusion into the substrate. Note: there are no mass-change data, and the side faces were uncoated.

### C17 - SUPPORTED
Access: read-directly
Checked: DLR author version https://elib.dlr.de/145765/1/AuthorsVersion_CorSc2021_ant.pdf (Sec. 2, 3.2, 4.1, 5). Anton et al., Corros. Sci. (2021), doi:10.1016/j.corsci.2021.109843 confirmed.
Finding: The substrate is as-cast Mo-9Si-8B. The coating protected it up to 300 h at 1200 C and 100 h at 800 C (pest suppressed). Sec. 3.2 gives about 62 % loss for the uncoated alloy after 10 h at 1200 C, and the coated alloy lost about 21 % after 300 h. Caveat: Sec. 4.1 pairs the 62 % with 300 h, an internal inconsistency that claims.md does not record.

### C18 - SUPPORTED
Access: read-directly
Checked: https://www.energy.gov/node/4440886 (full release). The 21 April 2020 date and the ULTIMATE name are confirmed.
Finding: The goal is gas-turbine blades that operate continuously at 1300 C "in a material test environment", or, with coatings, at turbine inlet temperatures of 1800 C or higher. The two are alternatives joined by "or". The current capability is about 1100 C. No creep stress, life or duration target is given, and the 1300 C figure is a material-test target, not a coated service condition.

### C19 - PARTIAL
Access: read-directly
Checked: https://www.nature.com/articles/s41467-024-46753-3 and PMC11026513 (bibliographic data). Peters et al. (9 authors), Nat. Commun. 15 (2024) 3328 confirmed.
Finding: The 800-1200 C range and "only a handful are manufactured and used today (such as C103, TZM, W25Re)" are confirmed. The paper says oxidation kinetics "will constrain their maximum service temperature". It does not call oxidation the main limit.
Corrected claim: A 2024 paper on hypersonic materials design states that refractory metals operate at about 800-1200 C, that only a handful of legacy refractory alloys (such as C103, TZM, W25Re) are manufactured and used today, and that oxidation kinetics constrain their maximum service temperature.

### C20 - PARTIAL
Access: read-directly
Checked: same, re-fetched for the context of the gradient figure.
Finding: The numbers are confirmed. The 1000 K across 4 mm gradient and about 100 MPa stress come from a hypothetical steady-state thermal finite-element evaluation of a sharp passive leading edge, not from measurement, and the stress is estimated from the gradient. The paper says "refractory MPEAs".
Corrected claim: In a hypothetical steady-state thermal simulation of a sharp leading edge, the paper finds thermal gradients as large as 1000 K across 4 mm, implying stresses of order 100 MPa. It lists MoNbTaVW at 1246 MPa yield and 12.4 g/cm3 among refractory MPEAs and notes that many of their properties are yet to be measured.

### C21 - SUPPORTED
Access: abstract-only
Checked: NTRS record https://ntrs.nasa.gov/citations/20260007877 (abstract). Brizes et al., NASA/TM-20260007877 (2026) confirmed.
Finding: An L-PBF LDNb-ODS alloy was tested at 1093 C / 20.7 MPa. It lasted 21.4 h uncoated ("tenfold increase over legacy C-103") and 84.8 h with R512E. The authors say this confirms that "oxidation accelerates low-stress failure".

### C22 - PARTIAL
Access: read-directly
Checked: NTRS PDF 20205003679 (Sec. II p. 2, III.F p. 9, III.H p. 12, IV), re-fetched for the application wording.
Finding: Nb-10Hf-1Ti is confirmed. Sec. III.H says C103 is mainly used for thrusters, throat sections and small main propulsion systems. "Radiative cooled nozzles" (Sec. II) is listed as a development area for refractory materials in general, not as a stated C103 use. R512E is named only as an example ("such as R512E") of the protective silicide coatings needed. D2 (the YS/UTS inversion) is confirmed.
Corrected claim: C-103 is Nb-10Hf-1Ti, mainly used for thrusters (including RCS), throat sections and small main propulsion systems. The paper names R512E as an example of the protective silicide coatings it requires.

### C23 - SUPPORTED
Access: read-directly
Checked: arXiv:2407.00858 (first 100k of 202k characters: Sec. I, IV C). Fedrigucci, Marzari, Ricci confirmed.
Finding: The paper says ITER moved to a full-W divertor from 2013 and gives about 10 MW/m2 steady and about 20 MW/m2 slow-transient loads. It lists recrystallisation at about 1300 C, a DBTT of 200-600 C (route-dependent), neutron embrittlement, Re/Os transmutation and low oxidation resistance.

### C24 - SUPPORTED
Access: abstract-only
Checked: https://link.springer.com/article/10.1007/BF02658053 (abstract and reference list). Cahoon & Sherby, Metall. Trans. A 23 (1992) 2491-2500 confirmed.
Finding: The abstract states Q = RTm(16 + V) with V = 1 for bcc. Brown & Ashby (1980, 1085-1101) appears in the reference list only.

### C25 - SUPPORTED
Access: read-directly
Checked: https://help.thermocalc.com/2025b/content/databases/tchea/tchea_ele-sys-pha.htm (heading "TCHEA8 Elements, Systems, and Phases").
Finding: 27 elements including Cr, Ti, W, Mo, Nb, Ta and V. 342 binaries, almost all assessed over the full range. 643 ternaries, 218 of them full range. B2 is handled by a partitioning model with BCC_A2. Laves phases are not mentioned. This page documents TCHEA8, not the current TCHEA9.

### C26 - PARTIAL
Access: read-directly
Checked: https://thermocalc.com/products/databases/high-entropy-alloys/.
Finding: TCHEA9 "was released with Thermo-Calc 2026b, in June 2026" is confirmed. On licensing, the page says MOBHEA4 is the mobility database for the kinetic add-on modules (DICTRA, TC-PRISMA), and that without a kinetic add-on licence you most likely do not need a mobility database. It does not say MOBHEA requires the licence.
Corrected claim: Thermo-Calc's product page states that TCHEA9 was released with Thermo-Calc 2026b in June 2026. The companion mobility database MOBHEA4 is used with the kinetic add-on modules (DICTRA, TC-PRISMA), so diffusion simulations need a kinetic add-on licence as well as MOBHEA.

### C27 - PARTIAL
Access: abstract-only
Checked: XJTU scholar record (abstract). Han et al., Intermetallics 84 (2017) 153-157, doi:10.1016/j.intermet.2017.01.007 confirmed.
Finding: Only TiNbMoTaW is stated to be single-phase BCC and stable after 1200 C / 24 h. No phase statement is made for TiVNbMoTaW. The strength and plasticity gains and the 586 / 659 MPa values are confirmed.
Corrected claim: Han et al. report that TiNbMoTaW is single-phase BCC and keeps that structure after 1200 C / 24 h. They report that adding Ti to NbMoTaW and VNbMoTaW significantly raises room-temperature yield strength and compressive plastic strain, and give 1200 C yield strengths of about 586 MPa (TiNbMoTaW) and 659 MPa (TiVNbMoTaW). The abstract does not state the phase structure of TiVNbMoTaW.

### C28 - SUPPORTED
Access: read-directly
Checked: arXiv:2503.03875v2 (Sec. 1, 4.2, Table 1, Conclusions).
Finding: 35 compositions (33 in Sec. 4.2, D6), DFT plus the Rice model. R = -0.57 for V and R = 0.5 for W against D, where D < 1 means ductile. Cr and Ta correlations are weak. The 1-2 % fracture strain is cited from ref. [3] (compression tests).

### C29 - SUPPORTED
Access: read-directly
Checked: Gorr et al. KIT copy.
Finding: CrO3 evaporation limits chromia formers to below about 1050 C. The paper says alloys need the "required concentrations of Cr and Ta" and gives no numbers.

### C30 - SUPPORTED
Access: read-directly
Checked: arXiv:1811.01915 abstract and PDF (Sec. 2.1, 2.2, 3.1, Methods). Sci. Adv. publication not independently verified.
Finding: Magnetron films, about 100 nm (TEM) and about 3 um (XRD, nanoindentation), composition W38 Ta36 Cr15 V11 at.%. In situ 1 MeV Kr at 1073 K to 8 dpa: no loops, small hardening. Cr/V-rich precipitates form above 1023 K on annealing and grow with dose at 1073 K.

### C31 - SUPPORTED
Access: read-directly
Checked: arXiv:2508.15558v1 abstract and HTML (Sec. I, V B, V D, V E, Tables II-III). doi:10.1016/j.actamat.2025.121283 confirmed.
Finding: Radiotracer data for Co, Mn and Zn at 1073-1323 K in single-phase BCC HfTiZrNbTa and HfTiZrNbV. Co diffusion is fast and interstitial-dominated. The "cannot be simply described by a single concept, aka 'sluggish'" statement is in Sec. V D.

### C32 - SUPPORTED
Access: read-directly
Checked: same, Sec. I, V B, Table III.
Finding: Zr Q = 172.4 kJ/mol (TiZrHfNbTa, Tm 2317 K) and 134.2 kJ/mol (TiZrHfNbV, Tm 1914 K), from Ref. [18]. Sec. I says "not sluggish but is rather enhanced", relative to the geometric mean of the unaries. D4 is confirmed.

### C33 - SUPPORTED
Access: read-directly
Checked: PMC10048413 (Tables 2-4). Razumovsky et al., Entropy 25 (2023) 490, doi:10.3390/e25030490 confirmed.
Finding: Couples at 1473-1673 K give Q = Hf 272, Nb 284, Ta 294, Mo 276, Zr 126, Ti 139 kJ/mol (+-6 %). Table 4 literature self-diffusion Q values are higher for Hf, Nb and Mo, and the authors judge this "not favorable to the sluggish effect". There is no homologous-temperature comparison.

### C34 - SUPPORTED
Access: read-directly
Checked: https://www.sppccahea.uni-bayreuth.de/pool/dokumente/Publications-Uni-Muenster/DF-review-diffusion-HEAs.pdf (first 100k of 110k characters) and the scientific.net record. Divinski et al., Diffusion Foundations 17 (2018) 69-104 confirmed.
Finding: Sec. 7 concludes that HEA diffusion is "not 'sluggish' at all", mainly on FCC tracer data. Sec. 8 lists BCC and HCP diffusion as open. The claim already says "based on FCC tracer data", which matches.

---

## Project statements

### P1 - PARTIAL
Access: abstract-only (Cahoon & Sherby). Brown & Ashby was UNREACHABLE: no abstract on the scilit or scispace records, and the full text is paywalled and was not requested.
Checked: Springer abstract for doi:10.1007/BF02658053, Brown & Ashby catalogue records, and `pipeline/creep.py` lines 10-12 and 134-136.
Finding: Q = R Tm (16 + V) with Engel-Brewer V = 1 for bcc, giving 17 R Tm, is stated by Cahoon & Sherby (1992), the paper at the cited DOI. No opened source shows that Brown & Ashby (1980) state this formula, so the "Brown & Ashby correlation" label is unsupported. The formula, V = 1 and the DOI are correct.
Corrected claim: Cahoon & Sherby correlation: lattice-diffusion activation energy Q = R Tm (16 + V) with Engel-Brewer valence V = 1 for bcc, i.e. Q = 17 R Tm (Metall. Trans. A 23 (1992) 2491, doi:10.1007/BF02658053).
Side note (brief Q1): 17 x 8.314 x 3095.15 J/mol = 437.5 kJ/mol, which rounds to 437 rather than the brief's 438 kJ/mol. This is negligible.

### P2 - SUPPORTED
Access: read-directly
Checked: Sahragard-Monfared et al. (as C1), and `pipeline/creep.py` lines 16 and 139-140.
Finding: The paper reports n = 4.1 for vacuum tensile creep of Nb45Ta25Ti15Hf15 at 1173 K, and the code cites it for n = 4. Caveats: the paper attributes this n to screw/cross-kink control and rejects climb (C3). In VNbMoTaW, n is about 4 only at high T and high stress (C4).

---

## Verdict counts

| Verdict | Claims (C) | Project (P) | Total |
|---|---|---|---|
| SUPPORTED | 26 | 1 (P2) | 27 |
| PARTIAL | 8 (C6, C10, C11, C19, C20, C22, C26, C27) | 1 (P1) | 9 |
| UNSUPPORTED | 0 | 0 | 0 |
| UNREACHABLE | 0 | 0 | 0 |
| LEAD-ONLY | 0 | 0 | 0 |

Abstract-only verdicts: C4, C5, C21, C24, C27, P1. The full text of Brown & Ashby (1980) was unreachable and was not counted as support for anything.

---

## Comparison with the original `factcheck.md`

The original has 16 SUPPORTED and 18 PARTIAL claims, with P1 PARTIAL and P2 SUPPORTED. This
check has 26 SUPPORTED and 8 PARTIAL claims, with P1 PARTIAL and P2 SUPPORTED. Both agree on
P1 and P2 and on C3, C4, C5, C6, C7, C8, C17, C18, C21, C23, C24, C25, C26, C27, C28, C29,
C30, C31 and C32.

Changed after comparison: on first pass this check gave SUPPORTED to C10, C11, C19 and C20.
The original's objections were re-checked against the sources, found correct, and these four
are now PARTIAL (see entries above). C22 was PARTIAL in both. Its corrected wording here now
adds the original's point that radiatively cooled nozzles are not a stated C103 use, on top
of this check's own point that R512E is given as an example.

Remaining disagreements (original PARTIAL, this check SUPPORTED):

| Claim | Original reason | Why this check keeps SUPPORTED |
|---|---|---|
| C1 | Page does not say the 1123/1223 K Q tests were in vacuum | The Fig. 2b caption gives 253 kJ/mol "for the samples tested in vacuum". The only error is that claims.md calls the PDF an accepted manuscript when it is the typeset version, which is a label error and not a content error. |
| C2 | 1.2 discussed as diffusional; attribution is "environmental" | Sec. 3.3 ties the Ar behaviour to oxygen ingress, HfO2 and intergranular fracture, so "oxidation and embrittlement" is a fair paraphrase. |
| C9 | Completion not documented per alloy | Methods say every test ran to complete oxidation, and Results refer to each alloy's state after complete oxidation. |
| C12 | Authors' hypothesis ("very likely") | The claim already says "argue", which conveys a hypothesis. |
| C13 | 1000 C from earlier work | The paper itself states the mechanism holds at 1000 C, citing the earlier work. This check records it as a caveat, not a narrowing. |
| C14, C15 | "as-fabricated", not "as-cast" | Vacuum arc melted with no homogenisation is the as-cast state. The wording change does not alter the meaning. |
| C16 | "Protected" is the authors' unquantified conclusion | The claim reports the authors' conclusion and then lists the defects. This check notes the lack of mass-change data as a caveat. |
| C33 | Authors say "in most cases" | The claim names only Nb, Mo and Hf, and for those three Table 4 does show self-diffusion Q above interdiffusion Q. |
| C34 | Data mainly FCC; Table 1 includes AlCoCrFeNi | The claim already says "based on FCC tracer data". The difference is "mainly" against an unqualified statement, which is minor. A reader wanting strict wording can adopt the original's correction. |

New findings not in the original:

- C17: the Sec. 4.1 pairing of 62 % with 300 h, against 10 h in Sec. 3.2, is an inconsistency inside the source.
- C5 and P2: in VNbMoTaW, n is about 4 only at high stress. At low stress n is about 1, so the pipeline's single n = 4 does not cover that regime.
- P1 side note: 17 R Tm for a 2822 C solidus is 437.5 kJ/mol, not 438.
- C1: the par.nsf.gov copy is the typeset publisher version, not an accepted manuscript.
- The original records the Sci. Adv. DOI for C30 from an OSTI record. This check did not open that record and did not independently confirm the publication.
