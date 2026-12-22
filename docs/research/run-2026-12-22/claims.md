# Claims: run 2026-12-22 (literature-reviewer stage)

Written 2026-12-22. Pages were opened with WebFetch, which returns a model-extracted reading of
the page, not raw text. `read-directly` = the relevant passage of the full text loaded and was
read this way; `abstract-only` = only an abstract or catalogue record loaded; `search-summary` =
snippet only (lead, not finding).

**Equation warning.** PDF extraction garbled several equations (missing Delta glyphs, square
roots, exponents). Equations are recorded as the reading returned them. Symbols marked [CHECK]
must be compared by eye with the PDF before being coded. No equation here is certified as printed.

Disagreements and inconsistencies (recorded, not resolved):

- D1. Edge law, high-T branch: arXiv:1901.02100v3 Eq. 12 has no outer exponent (C1); Baruffi et
  al. 2022 Eq. 9 carries an exponent 0.91 (C6). Placement of 0.91 was ambiguous in extraction;
  Tseng et al. (C16) linearise ln(sigma) against T^0.91, which suggests it acts on kT/E_b.
- D2. Plateau range in arXiv:1901.02100v3: 900-1300 K (Sec. 4) but 800-1100 K (App. C).
- D3. Kink-migration law: Ghafarollahi & Curtin 2021 Eq. 14 has 1.07 sqrt(w/b) (C7); the Baruffi
  2022 Eq. 4 extraction shows 1.07 w_k/b (C4). The square root may have been lost.
- D4. Lee et al. 2021: CrMoNbV strain rate is 2e-4 /s in Methods, 1e-3 /s in Results.
- D5. Tseng et al. 2022 give the MoNbTaW room-temperature strength as 1058 MPa in one place and
  1246 MPa in another, and plateaus of about 550 and about 840 MPa.
- D6. Condition of the Senkov 2011 compression samples: this run's reading says cut from as-cast
  buttons, with annealing at 1400 C for the diffraction samples only (C32). The run-2026-11-09
  claims say annealed at 1400 C. Needs a fact-check against the PDF.
- D7. Temperature trend of the shear modulus: falls in Mo (C24) and in the values cited by Maresca
  & Curtin (C2), but a 2025 review says G rises with temperature in V, Nb and Ta (C26). For Ta,
  measured C44 falls from 0 to 300 K (C22).
- D8. Oxidation of WMoTaNbV and WMoTaNbTi (Lu et al. 2022): this reading gives passivation times
  of 8 h (WMoTaNb), 10 h (WMoTaNbV), 5 h (WMoTaNbTi). See also D1 of run 2026-12-19.
- D9. Solute-core energies for Nb45Ta25Ti15Hf15 differ in sign and size between two papers from
  overlapping authors (C9 vs C10).

---

## Q1. Closed-form strength models at high temperature

### C1
Claim: The Maresca-Curtin edge theory gives, in its reduced elastic form, a zero-temperature shear strength and an energy barrier that depend only on composition, misfit volumes, averaged elastic constants and a line-tension coefficient, with an exponential law once strength falls below half the zero-temperature value.
Answers: Q1
Access: read-directly
Source: F. Maresca, W.A. Curtin, "Mechanistic Origin of High Strength in Refractory BCC High Entropy Alloys up to 1900K", arXiv:1901.02100v3 (2019), https://arxiv.org/pdf/1901.02100
Where: Eqs. 11, 12; Sec. 5 (reduced model); Table 2
Evidence: Eq. 12: tau_y = tau_y0 exp[-(1/0.55)(kT/dE_b) ln(edot0/edot)]; tau_y0 = 0.040 alpha^(-1/3) mu ((1+nu)/(1-nu))^(4/3) (Sum c_n dV_n^2/b^6)^(2/3); dE_b = 2.00 alpha^(1/3) mu b^3 ((1+nu)/(1-nu))^(2/3) (Sum c_n dV_n^2/b^6)^(1/3); alpha = 1/12; M = 3.067; edot0 = 1e4 /s
Not claimed: that these are new to the project (they are the model already in use); that extraction is free of errors.

### C2
Claim: Maresca and Curtin hold the alloy moduli constant with temperature, justifying this by a cited decrease of only 10-15 % up to 1900 K.
Answers: Q1, Q3, P2
Access: read-directly
Source: as C1
Where: Sec. 4
Evidence: "fairly insensitive to temperature up to 1900K"
Not claimed: which elements or measurements the 10-15 % comes from (not returned by the reading).

### C3
Claim: For MoNbTaW and MoNbTaVW the authors report predictions below experiment at high temperature, call the agreement fairly good, and say the measured mid-temperature plateau is not predicted; they suggest dynamic strain ageing by cross-core diffusion as one possible cause.
Answers: Q1, P1
Access: read-directly
Source: as C1
Where: Sec. 4 (900-1300 K); App. C (800-1100 K)
Evidence: plateau ranges 900-1300 K and 800-1100 K, i.e. about 627-1027 C and 527-827 C
Not claimed: a percentage error; that strain ageing is established as the cause.

### C4
Claim: Baruffi, Maresca and Curtin print the screw theory as the sum of a kink-glide stress and a cross-kink breaking stress, with separate vacancy and self-interstitial cross-kink cases of which the larger controls.
Answers: Q1
Access: read-directly
Source: C. Baruffi, F. Maresca, W.A. Curtin, "Screw vs. edge dislocation strengthening in body-centered-cubic high entropy alloys and implications for guided alloy design", MRS Communications 12 (2022) 1111-1118, doi:10.1557/s43579-022-00278-2; https://pure.rug.nl/ws/files/274719702/s43579_022_00278_2.pdf
Where: Eqs. 3-6
Evidence: (3) tau_b = 1.08 E_k/(a b^2 zeta_c). (4) if tau_k > tau_b: tau_k = tau_b + tau_c [ (3.26 (dH/E_p - 0.06 E_k/E_p + 1.07 w_k/b)^-1) - 1.58 E_p/E_k ] [CHECK bracket, inverse and sqrt]; if tau_k < tau_b: tau_k = tau_b - tau_c (E_p^2/(1.59 E_k^2)) (dH/E_p - 2.12 E_k/E_p + 1.07 w_k/b) [CHECK]. tau_c = E_p/(a b^2). (5) tau_xk = (pi E_v/i/(a b zeta_v/i)) (1 - (dH/E_v/i)^(2/3)). (6) sigma_y = 2.74 (tau_xk + tau_k). zeta_v = 7.5 zeta_c; zeta_i = 2 zeta_v
Not claimed: the defining formula of zeta_c in this paper (missing from the extraction; see C8 for another paper's form); a Peierls-mechanism branch.

### C5
Claim: In that screw theory the vacancy, self-interstitial and kink energies and lattice parameter are tabulated per element, but the solute-dislocation interaction parameter E_p was fitted to each alloy's measured strengths, except for W-Ta where it came from DFT.
Answers: Q1
Access: read-directly
Source: as C4
Where: Tables I and II; Eqs. 12-14
Evidence: E_v / E_i / E_k in meV: Ta 2950/5832/585; W 3800/9548/901; Nb 2850/5253/640; Mo 2900/7417/500; V 2150/3367/445. Fitted E_p 55-108 meV. w_k about 10b; edot0 = 1e4 /s
Not claimed: any E_p for MoNbTaW, MoNbTaVW or other W-Mo-Ta-Nb-V quaternary or quinary alloys (none given). Consequence for use: E_p is not obtainable from elements alone in this paper.

### C6
Claim: The same paper gives no MoNbTaW or MoNbTaVW comparison; it finds the edge theory good but slightly low at high temperature for Ta42Nb40V18, and the fitted screw theory well below experiment for some Nb alloys at T/Tm of 0.4 and above.
Answers: Q1
Access: read-directly
Source: as C4
Where: Results; Table II; edge law Eqs. 7-9
Evidence: Ta42Nb40V18 E_p 84 meV, Tm 2666 K, "Edge", data to T/Tm = 0.6; edge Taylor factor 3.06; Eq. 9 includes an exponent 0.91 [CHECK placement]
Not claimed: percentage errors (none printed); measured values (figures only).

### C7
Claim: Ghafarollahi and Curtin derive an analytic law for kink migration of screw dislocations in dilute BCC alloys in which strength depends on E_p, segment length, kink width and an experimental enthalpy set by temperature and strain rate.
Answers: Q1
Access: read-directly
Source: A. Ghafarollahi, W.A. Curtin, "Theory of kink migration in dilute BCC alloys", Acta Materialia 215 (2021) 117078, doi:10.1016/j.actamat.2021.117078; https://infoscience.epfl.ch/record/287235/files/1-s2.0-S1359645421004584-main.pdf
Where: Eqs. 8, 10, 14
Evidence: Eq. 14: tau = tau_c [3.26 (dH_exp/E_p - 0.035 sqrt(L/b) + 1.07 sqrt(w/b))^-1 - 2.7 sqrt(b/L)]; tau_c = E_p/(a b^2)
Not claimed: validity for HEAs; tests above 700 K (comparisons are Fe-Si and W-Re, W-Re at 150-700 K).

### C8
Claim: The open pySSpredict toolkit implements the Maresca-Curtin edge and screw models and the Rao-Suzuki screw model, defining the characteristic kink length from the kink energy and E_p, and taking the lower of kink-glide and Peierls stress in the Curtin screw model.
Answers: Q1
Access: read-directly
Source: D. Wen, M.S. Titus, "pySSpredict: A python-based solid-solution strength prediction toolkit for complex concentrated alloys", Computational Materials Science 220 (2023) 111977, doi:10.1016/j.commatsci.2022.111977; https://par.nsf.gov/servlets/purl/10409787
Where: Eqs. 2a, 2c, 3a, 3h
Evidence: tau = tau_xk + min[tau_k, tau_P]; xi_c = (1.083 E_k/E_p)^2 b; xi_si = 15 xi_c; xi_v = 7.5 xi_c; Suzuki: tau_y,i = tau_k,i(L) + tau_j,i(L) with d tau/dL = 0, tau_y = [Sum tau_y,i^(1/q)]^q. The reading calls its LaTeX a reconstruction [CHECK]
Not claimed: validation of MoNbTaW or MoNbTaVW against measured high-T strength (only against published model results for MoNbTaVW).

### C9
Claim: A 2026 study writes the Rao-Suzuki model as a kink-migration term plus a jog term minimised over cross-kink spacing, and feeds it solute-core interaction energies computed with a machine-learned potential for the alloy.
Answers: Q1
Access: read-directly
Source: W. Wang, A.A. Abu-Odeh, D.H. Cook, R.O. Ritchie, M. Asta, S. Rao, "A theoretical study of solid solution strengthening in the refractory medium entropy alloy Nb45Ta25Ti15Hf15", Materials & Design 261 (2026) 115368, doi:10.1016/j.matdes.2025.115368; https://escholarship.org/content/qt0f66h7kr/qt0f66h7kr.pdf
Where: Eqs. 12-17; Tables 1-3
Evidence: (12) tau_y = tau_j(L) + tau_k(L), d tau_y/dL = 0; (13) tau_j = (E_vac + E_int)/(4bL); (14) tau_k^4 + S tau_k - R = 0. E_w (eV): Nb 0.023, Ta 0.035, Ti 0.068, Hf 0.062
Not claimed: S, dV and R (Eqs. 15-17 garbled); MoNbTaW or MoNbTaVW results (not in the paper).

### C10
Claim: Rao et al. 2025 switch the Rao-Suzuki model from dipole drag to diffusion-controlled jog drag at high temperature, using a diffusivity scaled from the solidus or liquidus.
Answers: Q1
Access: read-directly
Source: S.I. Rao, W. Wang, M. Asta, R.O. Ritchie, M. Zhang, "Rationalization of the tensile creep behavior of the Nb45Ta25Ti15Hf15 bcc refractory complex concentrated alloy using Rao-Suzuki screw dislocation glide model", Scripta Materialia 265 (2025), doi:10.1016/j.scriptamat.2025.116752; https://escholarship.org/content/qt3wb498pd/qt3wb498pd.pdf
Where: Eqs. 1-12; Table 1
Evidence: (2) switch when (Dt)^0.5 > b; (3) t = 0.002/edot; (9) tau_j = (kT/(2 L b^2)) asinh(edot/(2.598 pi rho D)) [CHECK]; (10) D = 14 nu0 b^2 exp(-Q/kT); (11) Q ~ [17.9-20.1] k T_S,L; (12) rho = (5 pi kT/(mu b V))^2 [CHECK]. E_w (eV): Nb 0.0197, Ta 0.0362, Ti -0.0663, Hf -0.0599
Not claimed: an elements-only parameter set. E_w and E_1-E_4 are atomistic; the Q prefactor (18.3) and rho (4e13 /m2 at 1473 K) were reported as fitted or derived.

### C11
Claim: For Nb45Ta25Ti15Hf15 at 298-1473 K and 1e-3 /s, those authors rate the Rao-Suzuki yield-stress agreement as fairly good, with underestimation at intermediate temperature that they attribute to dynamic strain ageing.
Answers: Q1
Access: read-directly
Source: as C10
Where: Fig. 2 and its discussion
Evidence: range 298-1473 K; creep at 1173 K: model 179 MPa for a 250 MPa test
Not claimed: a numeric yield-stress error; any W-, Mo- or V-containing alloy.

### C12
Claim: A revised screw theory based on a new kink-migration model is reported to agree broadly with measured strengths of non-dilute Fe-Si, Nb-Mo and Nb-W alloys over temperature and composition.
Answers: Q1
Access: abstract-only
Source: A. Ghafarollahi, W.A. Curtin, "Screw-controlled strength of BCC non-dilute and high-entropy alloys", Acta Materialia 226 (2022) 117617, doi:10.1016/j.actamat.2022.117617; https://infoscience.epfl.ch/record/294105?ln=fr
Where: abstract
Evidence: alloys named: Fe-Si, Nb-Mo, Nb-W
Not claimed: equations, temperature range or errors (full text did not load, though the record says CC BY).

### C13
Claim: The original screw theory paper describes screws that are kinked in their lowest-energy state in the random solute field, and compares its analytic strength model with Fe-Si, Nb-Mo, Nb-W and Ti-Nb-Zr-based alloys.
Answers: Q1
Access: abstract-only
Source: "Theory of screw dislocation strengthening in random BCC alloys from dilute to 'High-Entropy' alloys", Acta Materialia 182 (2020) 144-162; https://infoscience.epfl.ch/record/275630 (authors not shown on the loaded page; the brief gives Maresca and Curtin)
Where: abstract
Evidence: volume/pages shown as 182, 144, 162
Not claimed: its equations; any comparison with MoNbTaW or MoNbTaVW (not named in the abstract).

### C14
Claim: Lee et al. apply the parameter-free edge theory to NbTaTiV and CrMoNbV; it broadly agrees for CrMoNbV but misses the 973-1273 K plateau, and lies well below measurements for NbTaTiV, which they attribute to O and N impurities.
Answers: Q1, P1
Access: read-directly
Source: "Strength can be controlled by edge dislocations in refractory high-entropy alloys" (2021; authors not captured by the reading), https://pmc.ncbi.nlm.nih.gov/articles/PMC8446014/
Where: Eqs. 2-5; Results; Methods
Evidence: plateau 973-1273 K; about 1.6 at.% O+N; about +300 MPa at 300 K when O is added
Not claimed: temperature-dependent moduli (room-temperature values only: NbTaTiV mu 47.8 GPa, CrMoNbV mu 76.6 GPa); tabulated high-T strengths (figures only).

### C15
Claim: An experimental and simulation study of Nb-Ta-Ti-V concludes that adding V raises the edge glide barrier relative to the screw barrier and so shifts control gradually from screws to edges, raising high-temperature strength.
Answers: Q1, Q2
Access: abstract-only
Source: T. Zakia et al., "Mechanistic Transition from Screw to Edge Dislocation Glide Enhances High-Temperature Strength in Refractory Complex Concentrated Alloys", https://arxiv.org/abs/2511.10869
Where: abstract
Evidence: NbTaTi and NbTaTiV tested at 1173 K (mentioned outside the abstract)
Not claimed: any strength value (the tool dropped two full-text readings).

### C16
Claim: Tseng et al. use the edge-theory temperature law only as a linearised fit (ln sigma against T^0.91) extrapolated to room temperature, and report no direct comparison of a predicted with a measured high-temperature strength.
Answers: Q1
Access: read-directly
Source: K.-K. Tseng, H.-H. Huang, W.-R. Wang, J.-W. Yeh, C.-W. Tsai, "Edge-dislocation-induced ultrahigh elevated-temperature strength of HfMoNbTaW refractory high-entropy alloys", Science and Technology of Advanced Materials 23 (2022) 642-654, doi:10.1080/14686996.2022.2129444; https://pmc.ncbi.nlm.nih.gov/articles/PMC9586648
Where: Eqs. 1-2, 7-9, 21-22
Evidence: MoNbTaVW: 2915 MPa (edge-control calculation) against 2950 MPa (extrapolated)
Not claimed: predictive validation; both numbers are model outputs at room temperature.

**Q1 status:** partly answered. Equations and inputs were obtained for the edge, Curtin screw (via Baruffi 2022) and Rao-Suzuki models, with some garbled terms. In the sources read, the screw models need a fitted or atomistic solute-core energy, and no screw-model comparison with measured MoNbTaW or MoNbTaVW strength was found.

## Q2. Independent high-temperature yield strengths

### C17
Claim: Laser-clad NbMoTa (no Ti, Zr or Hf) had a compressive yield strength of 530 MPa at 1000 C.
Answers: Q2
Access: read-directly
Source: Q. Li, H. Zhang, D. Li, Z. Chen, S. Huang, Z. Lu, H. Yan, "WxNbMoTa Refractory High-Entropy Alloys Fabricated by Laser Cladding Deposition", 2019, doi:10.3390/ma12030533; https://pmc.ncbi.nlm.nih.gov/articles/PMC6385082/
Where: Methods; Results; Conclusions
Evidence: 1000 C: yield 530 MPa, maximum 684 MPa, 8.5 %; 25 C: yield 874 MPa. Compression, 0.001 /s, vacuum 1e-3 torr, 15 min soak, 4 mm x 6 mm cylinder
Not claimed: high-T data for the W-containing alloys (W0.16, W0.33, W0.53 tested at 25 C only, maximum strengths 840, 895, 890 MPa); one temperature above 800 C only.

### C18
Claim: Arc-melted HfMoNbTaW and Hf0.5MoNbTaW keep compressive yield strengths of several hundred MPa to 1600 C, in both as-cast and homogenised (2100 C, 2 h) states.
Answers: Q2
Access: read-directly
Source: as C16
Where: Table 2; Methods
Evidence: MPa at 800/1200/1400/1600 C: Hf0.5 as-cast 790/790/695/545; Hf0.5 homogenised 882/859/735/537; Hf1 as-cast 950/932/670/433; Hf1 homogenised 974/954/840/571. Compression, 1e-3 /s, Gleeble-3500
Not claimed: new MoNbTaW data (its curve is taken from their ref. 34); 1600 C samples were smaller (3.6 x 6 mm).

### C19
Claim: Arc-melted equimolar WReTaMo, single-phase BCC as cast, had a compressive yield strength of 172 MPa at 1600 C.
Answers: Q2
Access: read-directly
Source: Y. Wan, Q. Wang, J. Mo, Z. Zhang, X. Wang, X. Liang, B. Shen, "WReTaMo Refractory High-Entropy Alloy with High Strength at 1600 °C", Advanced Engineering Materials (2021) 2100765, doi:10.1002/adem.202100765; https://smse.seu.edu.cn/_upload/article/files/03/3b/e487a17f4df18c0de212bed88b8a/d7e9dca8-63c5-459f-8628-d05ef26cd3cc.pdf
Where: Methods; Results
Evidence: 1075 MPa at 25 C; 172 MPa at 1600 C; 0.001 /s, argon, to 25 % height reduction
Not claimed: any temperature between 25 and 1600 C.

### C20
Claim: Spark-plasma-sintered W0.5(TaTiVCr)0.5 had compressive yield strengths of 1136, 830 and 425 MPa at 1000, 1200 and 1400 C, but contained in-situ TiC and a W-rich phase beside the BCC solid solution.
Answers: Q2
Access: read-directly
Source: S. Alvi, O.A. Waseem, F. Akhtar, "High Temperature Performance of Spark Plasma Sintered W0.5(TaTiVCr)0.5 Alloy", Metals 10 (2020) 1512; https://www.mdpi.com/2075-4701/10/11/1512
Where: Methods; Results
Evidence: 1136 +- 40, 830 +- 60, 425 +- 15 MPa; 1e-3 /s, vacuum, Gleeble-3800, two tests per temperature
Not claimed: single-phase solid-solution strength.

### C21
Claim: Nb45Ta25Ti15Hf15 is quoted at 341 MPa yield at 950 C and 140 MPa at 1200 C.
Answers: Q2
Access: read-directly
Source: as C10 (secondary: the values are cited there from its ref. 6, not opened)
Where: main text
Evidence: 341 MPa; 140 MPa
Not claimed: processing or strain rate for these two values (not stated there).

**Q2 status:** partly answered. One independent point was read for a Ti/Zr/Hf-free W-Mo-Ta-Nb-V-family alloy (NbMoTa, 1000 C). Nothing was found in the sources that loaded for NbTaW, MoNbW, NbTaVW, MoNbV or non-equiatomic W-Mo-Ta-Nb. Leads carried from run 2026-11-09: VNbMoTa 811 MPa at 1000 C (snippet only) and TiNbMoTaW/TiVNbMoTaW 586/659 MPa at 1200 C (abstract).

## Q3. Elastic constants vs temperature

### C22
Claim: Featherston and Neighbours measured single-crystal C11, C12 and C44 of Ta, W and Mo by ultrasonic pulses from 4.2 to 300 K; between 0 and 300 K C44 falls by about 6 % in Ta, 1.5 % in W and 3 % in Mo.
Answers: Q3, P2
Access: read-directly
Source: F.H. Featherston, J.R. Neighbours, "Elastic Constants of Tantalum, Tungsten, and Molybdenum", Physical Review 130 (1963) 1324; https://core.ac.uk/download/81223136.pdf
Where: Table II (Ta), Table III (W), Table IV (Mo)
Evidence: C11/C12/C44 at 0 K then 300 K: Ta 2.6632/1.5816/0.8736, 2.6091/1.5743/0.8182; W 5.3255/2.0495/1.6313, 5.2327/2.0453/1.6072; Mo 4.5002/1.7292/1.2503, 4.4077/1.7243/1.2165
Not claimed: the unit exponent (lost in extraction: "10^? dyn/cm2"; the size fits 1e12, i.e. x100 GPa); column headers (garbled, assigned by the reading); anything above 300 K. Percentages are computed here from the printed values.

### C23
Claim: Single-crystal elastic stiffnesses of tungsten have been measured ultrasonically from 24 to 1800 C.
Answers: Q3
Access: abstract-only
Source: "Single-Crystal Elastic Properties of Tungsten from 24° to 1800°C", Journal of Applied Physics 38 (1967) 4505-4509, doi:10.1063/1.1709158; https://scilit.com/publications/bc070e4630d7f12d5317c4b490d9c72b (authors not shown on the loaded page)
Where: abstract
Evidence: 24-1800 C
Not claimed: any value (none in the abstract).

### C24
Claim: In molybdenum single crystals measured from -198 C to above 650 C, C44 fell by about 8 %, C11 by 11 % and C' by 18 %, while C12 rose by about 3 %.
Answers: Q3, P2
Access: abstract-only
Source: J.M. Dickinson, P.E. Armstrong, "Temperature Dependence of the Elastic Constants of Molybdenum", Journal of Applied Physics 38 (1967) 602-606, doi:10.1063/1.1709381; https://scilit.com/publications/09d6d6b4c78149c1f66fc5eda11e6ef1
Where: abstract
Evidence: C44 -8 %, C11 -11 %, C' -18 %, C12 +3 %
Not claimed: values above about 650 C; changes from room temperature (percentages cover the whole range).

### C25
Claim: For the alloy NbTaTiV, in-situ neutron diffraction gives a nearly constant C44 from room temperature to 900 C, while C11 and C12 drop sharply between 700 and 900 C.
Answers: Q3, P2
Access: read-directly
Source: manuscript on NbTaTiV (the reading returned no title, journal or year), https://par.nsf.gov/servlets/purl/10192268
Where: Table 1
Evidence: C11/C12/C44 GPa: RT 196.8/121.4/46.7; 500 C 190.5/129.9/46.0; 700 C 184.3/122.5/45.9; 900 C 134.9/76.8/46.7
Not claimed: elemental data; why the 900 C values drop.

### C26
Claim: A 2025 review of cubic elements states that elastic moduli generally fall with temperature, but lists BCC V, Nb and Ta as anomalies whose shear modulus rises.
Answers: Q3, P2
Access: abstract-only
Source: A.I. Epishin, D.S. Lisovenko, "Temperature dependences of elastic properties of cubic crystals of simple substances. Review", Izvestiya RAN. Mekhanika tverdogo tela No. 5 (2025) 3-27, doi:10.31857/S1026351925050016; https://journals.eco-vector.com/1026-3519/article/view/691672
Where: abstract; reference list
Evidence: V, Nb, Ta named as having G increasing with temperature
Not claimed: the temperature range or size of the rise. The visible reference list points to primary data not opened: Walker 1978 (V, C44); Armstrong et al. 1966 and Talmor et al. 1977 (Nb, the latter to the melting point); Walker & Bujard 1980 (Ta, C44).

### C27
Claim: A 2022 review describes calculations in which C44 of V and Nb passes through a minimum near 500 K and then rises, whereas Mo falls monotonically.
Answers: Q3, P2
Access: read-directly
Source: Y. Wang, H. Wu, Y. Liu, H. Wang, X. Chen, H. Geng, "Recent Progress in Phase Stability and Elastic Anomalies of Group VB Transition Metals", Crystals 12 (2022) 1762; https://www.mdpi.com/2073-4352/12/12/1762
Where: Sec. 2.3 (citing Keuter et al., its ref. 63)
Evidence: minimum near 500 K (V, Nb)
Not claimed: measured data (these are DFT-based); only the first 100000 of 136811 characters were read.

**Q3 status:** partly answered. Numbers were read only to 300 K (Ta, W, Mo) and as percentage changes to about 650 C (Mo). High-temperature measurements exist for W (to 1800 C) and are referenced for Nb, V and Ta, but no values were obtained.

## Q4. Oxidation, quantitative

### C28
Claim: Bejjipurapu et al. found usable 24 h mass-change data at 900-1000 C in air for only 77 alloys, drawn from a literature database of 408 points and 145 compositions, and their best model still had a cross-validated mean absolute error of 11.08 mg/cm2.
Answers: Q4
Access: read-directly
Source: A. Bejjipurapu, A. Strachan, K.H. Sandhage, M.S. Titus, "Machine learning descriptors for predicting the high temperature oxidation of refractory complex concentrated alloys", arXiv:2511.01095 (2025), https://arxiv.org/pdf/2511.01095
Where: dataset and results sections
Evidence: test MAE 7.18 to 5.78 mg/cm2 and 5-fold CV MAE 12.04 to 11.08 when oxidation-product descriptors are added
Not claimed: accuracy for Al-, Cr-, Si-free W-Mo-Ta-Nb-V alloys; a measured table for such alloys (none in the paper as read).

### C29
Claim: The same study uses the magnitude of mass change as its target, places V-bearing alloys among the high-change groups, and names V, Mo, W and Cr oxides as volatile or low-melting.
Answers: Q4
Access: read-directly
Source: as C28
Where: Methods; discussion of clusters
Evidence: target |dm|/A in mg/cm2
Not claimed: onset temperatures. A net mass change cannot separate oxygen uptake from oxide loss; that remark is the reviewer's, not a quotation from the paper.

### C30
Claim: In an active-learning study at 1000 C for 24 h in air, all alloys contained Al, the best gained 0.6-0.9 mg/cm2, and several predictions missed by large factors.
Answers: Q4
Access: read-directly
Source: Bejjipurapu, Karumuri, Flanagan, Tucker, Bilionis, Strachan, Sandhage, Titus, "Active Learning Discovery of High Temperature Oxidation Resistant Refractory Complex Concentrated Alloys", arXiv:2512.15958 (2025), https://arxiv.org/pdf/2512.15958
Where: batch tables
Evidence: Al30Mo5Ti15Cr50 0.6 and 0.9; Al15Mo35Ti35Cr15 70.8; Al15V35Ti20Cr30 predicted 21.6, measured about 121; five-component checks predicted 0.79-0.93, measured 4.76 and 5.87 (mg/cm2)
Not claimed: anything on Al-free W-Mo-Ta-Nb-V alloys (Al was fixed at 5-40 at.%).

### C31
Claim: Lu et al. define mass gain per area for WMoTaNb, WMoTaNbV and WMoTaNbTi at 1000 C in dry air but give the values only as curves, and they state no melting or volatilisation temperatures for MoO3, WO3 or V2O5.
Answers: Q4
Access: read-directly
Source: S. Lu, X. Li, X. Liang, W. Yang, J. Chen, "Effect of V and Ti on the Oxidation Resistance of WMoTaNb Refractory High-Entropy Alloy at High Temperatures", Metals 12 (2022) 41 (bibliographic data from run 2026-12-19 C9); https://www.mdpi.com/2075-4701/12/1/41
Where: Sec. 2 (Eq. 1), Sec. 3, Fig. 2
Evidence: Eq. 1 dm/A = K t^n; 50 mL/min dry air; samples 4.5 x 4.5 x 2 mm
Not claimed: digitised values; recession rates.

**Q4 status:** partly answered; no for a composition score. The data read here do not support a composition-based oxidation score for W-Mo-Ta-Nb-V alloys: the quantitative sets are dominated by alloys with Al, Cr or Ti, model errors exceed 10 mg/cm2 in cross-validation, and the one directly relevant study gives curves for three alloys. Oxide onset or melting temperatures were not found in a source that loaded. Coating life was not extended beyond run 2026-12-19: the (NbMoTaW)Si2 coating paper failed to load.

## Project statements

### C32
Claim: Senkov et al. 2011 ran both room- and elevated-temperature compression at a ram speed giving an initial strain rate of 0.001 /s, with elevated-temperature tests in vacuum after a 15 min soak.
Answers: P3
Access: read-directly
Source: O.N. Senkov, G.B. Wilks, J.M. Scott, D.B. Miracle, AFRL-RX-WP-TP-2011-4289 (preprint, July 2011; bibliographic data from run 2026-11-09), https://apps.dtic.mil/sti/pdfs/ADA550865.pdf
Where: Experimental procedures
Evidence: 0.001 /s initial; 3.6 mm x 5.4 mm samples; 1e-6 torr
Not claimed: a constant true strain rate; the published Intermetallics version was not opened. See D6 on sample condition.

- **P1:** supported in substance by C3. The paper gives 900-1300 K (about 627-1027 C) in Sec. 4 and 800-1100 K (about 527-827 C) in App. C, not "600 to 1000 C" as such. C14 reports the same miss at 973-1273 K for CrMoNbV.
- **P2:** supported for Mo (C24) and by the 10-15 % decrease Maresca & Curtin cite (C2). Not supported as a general statement for V, Nb and Ta, whose shear modulus a 2025 review says rises with temperature (C26, abstract only; see C27). The effect on W-Mo-Ta-Nb-V alloys was not found measured.
- **P3:** supported (C32), as an initial strain rate.

---

## Essential papers not obtained

- Maresca & Curtin, Acta Mater. 182 (2020) 144: original screw equations, including zeta_c; needed to resolve the [CHECK] terms. Abstract only.
- Ghafarollahi & Curtin, Acta Mater. 226 (2022) 117617: revised screw equations and Nb-Mo, Nb-W tests. The EPFL record says CC BY, so a browser may open it; the tool reached only a redirect stub.
- Rao et al. 2021 (the Suzuki-model source cited by pySSpredict; title not confirmed from a page): most likely place for solute-core energies of W, Mo, Ta, Nb, V.
- J. Appl. Phys. 38 (1967) 4505 (W to 1800 C) and 602 (Mo to about 650 C); Armstrong et al. 1966 and Talmor et al. 1977 (Nb); Walker 1978 (V); Walker & Bujard 1980 (Ta): values for Q3.
- "Formation and oxidation behavior of refractory high-entropy silicide (NbMoTaW)Si2 coating", sciencedirect.com/science/article/abs/pii/S0010938X2200052X: coating data on the closest substrate.
- Epishin & Lisovenko 2025 (full text restricted): would collect Q3 data in one place.

## Search log

60 web calls in total (budget about 60). WebSearch mode is given in brackets.

Query: "Maresca Curtin theory of screw dislocation strengthening in random BCC alloys from dilute to high-entropy alloys arXiv"  Tool: WebSearch (standard)  Date: 2026-12-22
Opened: infoscience 275630 (abstract); infoscience 294105 (abstract); pure.rug.nl 274719702 (twice)
Blocked: doi.org/10.1016/j.actamat.2022.117617 (redirect to linkinghub.elsevier.com, stub only)
Stopped: no

Query: "Rao Suzuki model screw dislocation solid solution strengthening BCC high entropy alloys cross-kink MoNbTaW high temperature yield strength model open access"  Tool: WebSearch (standard)  Date: 2026-12-22
Opened: arXiv:1901.02100; escholarship qt0f66h7kr; escholarship qt3wb498pd; par.nsf.gov 10409787; arXiv:2602.16883 (Chakraborty & Qi 2026: simulations at 300 K, no closed-form model; not used)
Blocked: none; escholarship qt8n38515b not opened
Stopped: no

Query: "Rao Woodward Akdim Senkov Miracle "Theory of solid solution strengthening of BCC Chemically Complex Alloys" Suzuki model equations kink vacancy interstitial energies pdf"  Tool: WebSearch (standard)  Date: 2026-12-22
Opened: infoscience 287235 PDF
Blocked: the Rao paper itself was not among the results
Stopped: no

Query: "Maresca Curtin screw dislocation strengthening random BCC alloys accepted manuscript pdf kink glide Peierls cross-kink equations Lee "Strength can be controlled by edge dislocations in refractory high-entropy alloys" NbTaTiV NbTaTiVZr"  Tool: WebSearch (standard)  Date: 2026-12-22
Opened: PMC8446014 (after redirect)
Blocked: no open copy of the 2020 screw paper; par.nsf.gov 10343625 not opened
Stopped: no

Query: "MoNbTa OR NbTaW OR MoNbW OR NbTaVW OR MoNbTaV refractory medium entropy alloy compressive yield strength 1000 °C 1200 °C 1400 °C MPa strain rate arc melted"  Tool: WebSearch (extended)  Date: 2026-12-22
Opened: PMC9586648 (after redirect)
Blocked: osti.gov 1482351 (robots.txt unreachable)
Stopped: no

Query: "temperature dependence single-crystal elastic constants tungsten molybdenum tantalum niobium vanadium C11 C12 C44 high temperature measured 2000 °C Lowrie Gonas Dickinson Armstrong Walker Bujard"  Tool: WebSearch (standard)  Date: 2026-12-22
Opened: core.ac.uk 81223136 (twice); osti.gov 4718167 (record); scilit record of Dickinson & Armstrong; par.nsf.gov 10192268
Blocked: none
Stopped: no

Query: "Rao Suzuki model yield strength temperature 1000 K to 1900 K MoNbTaW MoNbTaVW screw dislocation jog dragging self-interstitial vacancy formation energy "Suzuki" refractory complex concentrated alloys modeling OSTI"  Tool: WebSearch (extended)  Date: 2026-12-22
Opened: arXiv abs 2511.10869 (abstract)
Blocked: osti.gov 3028596 and 2573990 (robots.txt unreachable; the latter read from eScholarship instead); arXiv PDF 2511.10869 (two readings dropped by the tool)
Stopped: no

Query: "NbMoTaW high-temperature compression yield strength 1000 °C 1200 °C powder metallurgy OR "spark plasma sintering" OR "laser" OR "directed energy deposition" WMoTaNb measured MPa open access"  Tool: WebSearch (extended)  Date: 2026-12-22
Opened: PMC6385082; mdpi Metals 10/11/1512 (after redirect)
Blocked: link.springer.com s00170-026-19144-9 (client error)
Stopped: no

Query: "Lowrie Gonas "single-crystal elastic properties of tungsten from 24° to 1800°C" elastic constants values; niobium tantalum vanadium elastic constants high temperature Walker Bujard"  Tool: WebSearch (standard)  Date: 2026-12-22
Opened: scilit record of the W paper (abstract)
Blocked: full text
Stopped: no

Query: "elastic constants niobium OR vanadium OR tantalum single crystal measured temperature dependence up to 1000 K OR 2000 K OR 2700 K C44 anomaly experimental "Walker" "Bujard" "Armstrong" "Dickinson""  Tool: WebSearch (extended)  Date: 2026-12-22
Opened: journals.eco-vector.com 691672 (abstract and references)
Blocked: link.springer.com S0025654425602721 (client error)
Stopped: no

Query: "single-phase BCC refractory alloy without Ti Zr Hf NbMoTaW variants "yield strength" 1200 °C 1400 °C 1600 °C compression WReTaMo OR MoNbTaWRe OR NbTaMoW OR VNbMoTa OR "NbTaV" new data 2020..2026 open access"  Tool: WebSearch (extended)  Date: 2026-12-22
Opened: smse.seu.edu.cn WReTaMo PDF
Blocked: arXiv:2602.06225 (PDF and abstract page; both readings dropped by the tool)
Stopped: no

Query: "refractory high-entropy alloy oxidation mass change mg/cm2 comparison many compositions Nb Mo Ta W V 1000 °C dataset ranking machine learning parabolic rate constant open access"  Tool: WebSearch (extended)  Date: 2026-12-22
Opened: arXiv:2511.01095; arXiv:2512.15958
Blocked: none
Stopped: no

Query: "volatilization onset temperature MoO3 WO3 melting point V2O5 oxidation refractory high entropy alloy thermogravimetric NbMoTaW mass loss mg/cm2 open access"  Tool: WebSearch (extended)  Date: 2026-12-22
Opened: mdpi Metals 12/1/41 (after redirect)
Blocked: none; doi.org/10.3390/ma15155416 not opened
Stopped: no

Query: "silicide OR aluminide coating on NbMoTaW OR WMoTaNbV OR MoNbTaW high-entropy alloy oxidation hours at 1300 °C 1500 °C 1700 °C mass gain mg/cm2 coating life"  Tool: WebSearch (extended)  Date: 2026-12-22
Opened: none new
Blocked: smse.seu.edu.cn (NbMoTaW)Si2 PDF (client error)
Stopped: no

Query: ""Temperature Dependence of the Elastic Stiffness Coefficients of Niobium" OR "Anomalous temperature behaviour of the shear elastic constant C44 in tantalum" OR "elastic constants of vanadium" temperature single crystal abstract"  Tool: WebSearch (extended)  Date: 2026-12-22
Opened: mdpi Crystals 12/12/1762 (after redirect; first 100000 of 136811 characters)
Blocked: ResearchGate Nb-Mo record not tried
Stopped: yes (call budget reached)

Fetched directly from an earlier run's source list: apps.dtic.mil ADA550865 (for P3).
