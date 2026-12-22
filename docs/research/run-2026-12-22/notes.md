# Research notes: run 2026-12-22 (high-temperature strength; oxidation screening)

Literature notes produced by AI agents (reviewer, fact-checker, note-writer, integrity auditor). Not peer review.

Tags such as [C3] and [P2] point to `claims.md` and `factcheck.md`; PARTIAL claims are used in the fact-checker's corrected wording. "Abstract only" means the full text was not read. Pages were read through a tool that returns an extracted reading, so no equation here is certified for coding.

## Summary

Two plain answers. **(1) No published screw-dislocation model that we could read can be evaluated for W-Mo-Ta-Nb-V from elemental data alone, because the solute-core energy is fitted to measured strengths or computed atomistically** [C5, C8, C9, C10]. **(2) The data found do not support a composition-based oxidation score for W-Mo-Ta-Nb-V alloys** [C28, C30, C31]. The second question is not closed: a possibly relevant dataset paper (PMC13452336) could not be opened. The search added one independent high-temperature strength for an alloy made only of our elements, NbMoTa at 1000 °C, and that specimen was porous [C17]. It is unclear whether the shear modulus of V, Nb and Ta falls or rises with temperature [P2]. Nothing found here removes the 1.3-1.9x underprediction at 1200-1600 °C (`strength_model.md`).

## Q1. Strength models at high temperature

**Literature.**
- Edge model (the one we use): strength follows from composition, misfit volumes, averaged elastic constants, Burgers vector and a chosen line-tension coefficient, then falls exponentially with temperature once below half its zero-temperature value [C1].
- For MoNbTaW and MoNbTaVW, its authors report predictions below experiment at high temperature, call the agreement fairly good, and say the measured plateau is not predicted [C3]. They suggest dynamic strain ageing as a possible cause but do not claim it is established [C3].
- A later study finds that the edge model broadly agrees with CrMoNbV but falls well below NbTaTiV, which its authors attribute mainly to about 1.6 at.% O+N [C14]. They add that it does not capture the 973-1273 K plateau seen in many BCC HEAs [C14].
- Curtin screw model: strength is a kink-glide term plus a cross-kink breaking term [C4]. Lattice parameter and vacancy, self-interstitial and kink energies are tabulated for all five of our elements [C5]. The solute-dislocation energy E_p is fitted to each alloy's measured strengths, except for W-Ta, where it is built from one DFT value plus a matching condition [C5].
- The paper read for that model does not analyse MoNbTaW or MoNbTaVW [C6].
- The open pySSpredict toolkit tabulates elemental solute-screw inputs only for Nb, Ti, Zr and Mo, so W-Mo-Ta-Nb-V alloys cannot be run from that paper alone [C8].
- Rao-Suzuki screw model: a 2026 study takes vacancy and interstitial energies from a rule of mixtures, but needed an alloy-specific machine-learned potential for the solute-core energies [C9]. A 2025 study of Nb45Ta25Ti15Hf15 adds diffusion-controlled jog drag, used only at 1473 K in the yield comparison, with the prefactor and dislocation density chosen within stated ranges [C10]. Its authors rate the agreement as fairly good over 298-1473 K, with an underestimate at intermediate temperature [C11].
- A revised screw theory is reported to agree broadly with Fe-Si, Nb-Mo and Nb-W alloys (abstract only) [C12]. The original screw theory was compared with Fe-Si, Nb-Mo, Nb-W and Ti-Nb-Zr-based alloys (abstract only) [C13].

**What a screw model would need** [C5, C8, C9, C10].

| Input | From elements alone? |
|---|---|
| Lattice parameter; vacancy and self-interstitial energies | Yes, all five |
| Kink energy (Curtin model) | Yes, all five |
| Kink width | Assumed value |
| Solidus or liquidus (Rao-Suzuki jog drag) | From CALPHAD |
| **Solute-core energy** | **No: fitted or atomistic** |

**Comparison with our results.** Our edge model has a mean absolute error of 100 MPa at 600-1000 °C and 178 MPa at 1200-1600 °C, on two alloys from one study (`validation.md`). The authors report a shortfall of the same sign [C3], so it is not evidence of a coding error. One setting differs between papers: the 2022 paper uses a line-tension coefficient of 1/6 [C6], and our code uses 1/12 (`docs/models/strength.md`). The fact-checker's rough estimate, not run in code, is that 1/6 would raise MoNbTaW at 1600 °C from 210 to about 243 MPa, against 405 MPa measured (`factcheck.md`, D1). That would not close the gap.

**Next step.** Keep the edge model as a ranking and a low estimate. Do not add a screw model with guessed solute-core energies, or with energies fitted to the two alloys used for validation. The options are to find published energies for all five elements (Open leads) or to compute them. A line-tension sensitivity run (1/12 against 1/6) is cheap and should be reported as sensitivity, not as a fix.

## Q2. Independent high-temperature strengths

**Literature.** All rows are compression except the last, which is tension.

| Alloy | Condition | Yield strength (MPa) | Caveat | Source |
|---|---|---|---|---|
| NbMoTa | laser-clad, no heat treatment | 530 at 1000 °C | about 12 % below theoretical density | [C17] |
| HfMoNbTaW | homogenised 2100 °C, 2 h | 974 / 954 / 840 / 571 at 800 / 1200 / 1400 / 1600 °C | contains Hf | [C18] |
| Hf0.5MoNbTaW | homogenised 2100 °C, 2 h | 882 / 859 / 735 / 537 at the same temperatures | contains Hf | [C18] |
| WReTaMo | arc-melted, as cast | 172 at 1600 °C | contains Re; no test between 25 and 1600 °C | [C19] |
| W0.5(TaTiVCr)0.5 | spark plasma sintered | 1136 / 830 / 425 at 1000 / 1200 / 1400 °C | contains TiC and a W-rich phase | [C20] |
| Nb45Ta25Ti15Hf15 | rolled, annealed 1100 °C, 1 h | 380 / 341 / 140 at 800 / 950 / 1200 °C | tension; strain rate not found | [C21] |

NbMoTa is the only independent point found inside the five-element family [C17]. The search found nothing it could read for NbTaW, MoNbW, NbTaVW, MoNbV or non-equiatomic W-Mo-Ta-Nb (`claims.md`, Q2 status).

**Comparison with our results.** The high-temperature check still rests on two alloys from Senkov et al. (`validation.md`). Borrowing the loss of strength from 22 other refractory BCC alloys failed its pre-registered test: the error at 1200-1600 °C was 288 MPa, against 178 MPa for the edge model (`strength_retention.md`). The Hf, Re and Ti/Cr alloys above are also outside our family, so they cannot stand in for in-family tests.

**Next step.** NbMoTa at 1000 °C can be compared with the model as one extra point, labelled porous and laser-clad and kept out of the headline error. The real need is a hot compression test of a dense, homogenised W-Mo-Ta-Nb-V alloy, ideally a finalist: no alloy with 30-35 % W and little V has been tested at any temperature (`validation.md`).

## Q3. Elastic constants against temperature

**Literature.**
- Measured from 0 to 300 K, C44 falls by 6.3 % in Ta, 1.5 % in W and 2.7 % in Mo [C22].
- In Mo, measured from -198 °C to above 650 °C, C44 falls by about 8 %, C11 by 11 % and C' by 18 %, while C12 rises by about 3 % (abstract only) [C24].
- W has been measured from 24 to 1800 °C, but the values were not visible (abstract only) [C23].
- For V, Nb and Ta the sources disagree and measure different things [P2]. A 2025 review says their shear modulus rises with temperature (abstract only) [C26]. DFT-based calculations put a minimum in C44 near 500 K for V and Nb, followed by a rise [C27]. A polycrystal fit for V, read only as quoted by a secondary site, instead gives a fall of about 12 % by 677 °C [P2].
- In the alloy NbTaTiV, C44 stays nearly constant from room temperature to 900 °C, while C11 and C12 drop sharply between 700 and 900 °C [C25].
- The edge model's authors hold the moduli constant, citing a decrease of only 10-15 % up to 1900 K for these five metals [C2].

**Comparison with our results.** Our model also uses room-temperature constants at every temperature (`validation.md`). A 10-15 % decrease would make the high-temperature underprediction somewhat worse, not better [P2]. The size of the effect in our alloys is not established, and in V-, Nb- and Ta-rich ones possibly not even its sign [P2]. No measurement on a W-Mo-Ta-Nb-V alloy was found [P2].

**Next step.** Leave the constants as they are. Adding temperature dependence for Mo and W alone would treat the five elements inconsistently. Revisit if the primary data for W, Nb, Ta and V are obtained (Open leads).

## Q4. Oxidation

**Literature.**
- One machine-learning study found usable 24 h mass-change data at 900-1000 °C in air for only 77 alloys, and its best model had a cross-validated mean absolute error of 11.08 mg/cm² [C28].
- That study models the magnitude of mass change [C29]. It describes V, Mo, W and Cr oxides as low-melting or volatile [C29].
- A follow-up study tested only Al-containing alloys, at 1000 °C for 24 h [C30]. The best gained 0.6-0.9 mg/cm², but Al15Mo35Ti35Cr15 was predicted at 2.4 and measured at 70.8 mg/cm² [C30].
- The one directly relevant study covers three alloys (WMoTaNb, WMoTaNbV and WMoTaNbTi, 1000 °C, dry air) and gives mass gain only as curves [C31]. It ranks WMoTaNb best, then the Ti alloy, then the V alloy [C31].
- Composition-based oxidation models do exist: Gorsse et al. trained one on 886 observations, but its new validation is three Al-Cr-Mo-Ta-Ti alloys, and it warns that mass gain does not capture spallation or vaporisation (`factcheck.md`, Q4).
- No usable source was found for oxide onset temperatures, or for coating life beyond run 2026-12-19 (`claims.md`, Q4 status).

**Answer.** The data found do not support a composition-based oxidation score for W-Mo-Ta-Nb-V alloys free of Al, Cr, Si and Ti [C28, C30, C31]. This is a statement about the data found, not proof that no such score is possible.

**Not closed.** "Dataset of oxidation properties of refractory alloys" (PMC13452336) could not be opened in four attempts because of the fetch service's rate limit. (The four-attempt count is from the run coordinator; `factcheck.md` records two tries on the PMC page and a failure on the PubMed page.) It could change this answer and should be read first.

**Comparison with our results.** The project does not model oxidation (`properties_results.md`), so there is no result to test. That gap is better stated than filled with an unsupported number.

**Next step.** Do not add an oxidation score. Keep the existing statement that oxidation is reviewed from the literature only (`study_results.md`). Open PMC13452336 and count the alloys in it that contain only W, Mo, Ta, Nb and V before reconsidering.

## Corrections to the project

1. **As-cast, not annealed (run-2026-11-09).** The Senkov et al. 2011 compression specimens were machined from the cast buttons; the 1400 °C anneal applied only to the neutron-diffraction samples (`factcheck.md`, D6). Three places are wrong: `run-2026-11-09/claims.md` C34 and C35 ("annealed at 1400 C"), their SUPPORTED verdicts in `run-2026-11-09/factcheck.md`, and the Q5 literature paragraph of `run-2026-11-09/notes.md` (line 49). The strength values are right, and `reports/validation.md` correctly says "cast". `run-2026-11-11/factcheck.md` had already found this. Add a dated correction note to the old files instead of silently rewriting them.
2. **P1, plateau (`reports/validation.md`, section 1).** Replace with: "The measured alloys keep a plateau between 600 and 1000 °C that the model does not have. The authors also report an unpredicted plateau, giving its range as 900-1300 K in the main text and 800-1100 K in an appendix." [P1]
3. **P2, moduli (`reports/validation.md`, Limitations).** "Real moduli fall with temperature" is too general. Replace with: "The model uses room-temperature elastic constants at all temperatures. Its authors cite a 10-15 % decrease up to 1900 K for these metals, which would make the high-temperature underprediction somewhat worse. Sources disagree on whether the shear modulus of V, Nb and Ta falls or rises with temperature, so the size of the effect in these alloys, and possibly its sign in V-, Nb- and Ta-rich ones, is not established." [P2]
4. **P3, strain rate.** No correction needed: 0.001 /s is right, as an initial strain rate [P3, C32].

Status of items 2 and 3 when these notes were written: `pipeline/validation.py` already contained revised wording for both, but `reports/validation.md` still had the old text, so it needs regenerating. The new P1 sentence in the code gives only the 900-1300 K range.

## Open leads

Not used as findings.

- **PMC13452336**, the oxidation dataset above. Highest priority.
- Rao et al. 2021, the Suzuki-model source cited by pySSpredict (title not confirmed): the likeliest place for solute-core energies of W, Mo, Ta, Nb and V. If it lists all five, answer (1) would need revising.
- Ghafarollahi & Curtin 2022, full text: revised screw equations. The library record says CC BY, so a browser may open it.
- Maresca & Curtin 2020 screw paper, full text: needed to resolve the garbled equations.
- Primary elastic data: J. Appl. Phys. 38 (1967) 4505 (W) and 602 (Mo); Armstrong et al. 1966 and Talmor et al. 1977 (Nb); Walker 1978 (V); Walker & Bujard 1980 (Ta).
- VNbMoTa, 811 MPa at 1000 °C: from run 2026-11-09, search snippet only.
- (NbMoTaW)Si2 coating paper, sciencedirect.com S0010938X2200052X: did not load.

## Open questions

- What causes the measured 600-1000 °C plateau in MoNbTaW and WMoTaNbV?
- Which temperature law and line-tension coefficient does the published edge paper print? Only the arXiv version was read.
- What are the measured elastic constants of any W-Mo-Ta-Nb-V alloy above room temperature?
- How does mass change split between oxygen uptake and oxide loss in these alloys?

## References

- [C1-C3, P1] F. Maresca, W.A. Curtin, arXiv:1901.02100v3 (2019), https://arxiv.org/pdf/1901.02100
- [C4-C6] C. Baruffi, F. Maresca, W.A. Curtin, MRS Commun. 12 (2022) 1111-1118, doi:10.1557/s43579-022-00278-2
- [C8] D. Wen, M.S. Titus, Comput. Mater. Sci. 220 (2023) 111977, doi:10.1016/j.commatsci.2022.111977
- [C9] W. Wang et al., Mater. Des. 261 (2026) 115368, doi:10.1016/j.matdes.2025.115368
- [C10, C11] S.I. Rao et al., Scripta Mater. 265 (2025), doi:10.1016/j.scriptamat.2025.116752
- [C12] A. Ghafarollahi, W.A. Curtin, Acta Mater. 226 (2022) 117617, doi:10.1016/j.actamat.2022.117617 (abstract only)
- [C13] F. Maresca, W.A. Curtin, Acta Mater. 182 (2020) 144-162, doi:10.1016/j.actamat.2019.10.007 (abstract only)
- [C14] C. Lee, F. Maresca, R. Feng et al., Nat. Commun. 12 (2021) 5474, doi:10.1038/s41467-021-25807-w
- [C17] Q. Li et al., Materials (2019), doi:10.3390/ma12030533
- [C18] K.-K. Tseng et al., Sci. Technol. Adv. Mater. 23 (2022) 642-654, doi:10.1080/14686996.2022.2129444
- [C19] Y. Wan et al., Adv. Eng. Mater. (2021) 2100765, doi:10.1002/adem.202100765
- [C20] S. Alvi, O.A. Waseem, F. Akhtar, Metals 10 (2020) 1512, doi:10.3390/met10111512
- [C21] Cook et al., Science 384 (2024) 178-184, doi:10.1126/science.adn2428
- [C22] F.H. Featherston, J.R. Neighbours, Phys. Rev. 130 (1963) 1324, https://core.ac.uk/download/81223136.pdf
- [C23] "Single-Crystal Elastic Properties of Tungsten from 24° to 1800°C", J. Appl. Phys. 38 (1967) 4505-4509, doi:10.1063/1.1709158 (abstract only)
- [C24] J.M. Dickinson, P.E. Armstrong, J. Appl. Phys. 38 (1967) 602-606, doi:10.1063/1.1709381 (abstract only)
- [C25] C. Lee, G. Kim, Y. Chou et al., manuscript on NbTaTiV, https://par.nsf.gov/servlets/purl/10192268
- [C26] A.I. Epishin, D.S. Lisovenko, Izv. RAN. Mekh. Tverd. Tela No. 5 (2025) 3-27, doi:10.31857/S1026351925050016 (abstract only)
- [C27] Y. Wang et al., Crystals 12 (2022) 1762, https://www.mdpi.com/2073-4352/12/12/1762
- [C28, C29] A. Bejjipurapu, A. Strachan, K.H. Sandhage, M.S. Titus, arXiv:2511.01095 (2025)
- [C30] Bejjipurapu et al., arXiv:2512.15958 (2025)
- [C31] S. Lu et al., Metals 12 (2022) 41, https://www.mdpi.com/2075-4701/12/1/41
- [C32, P1, P3] O.N. Senkov, G.B. Wilks, J.M. Scott, D.B. Miracle, AFRL-RX-WP-TP-2011-4289 (2011), https://apps.dtic.mil/sti/pdfs/ADA550865.pdf
- [`factcheck.md`, Q4] Gorsse et al., Scripta Mater. 255 (2025) 116394, doi:10.1016/j.scriptamat.2024.116394
- [P2] V polycrystal fit: Farraro & McLellan 1979, as quoted by qedfusion.org (primary not opened). Other sources compared are listed in `factcheck.md`, P2.
