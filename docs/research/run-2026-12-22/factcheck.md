# Fact-check: run 2026-12-22

Written 2026-12-22 by the fact-check stage. 59 web calls. Pages were opened with WebFetch, which
returns a model-extracted reading, not raw text, so "read-directly" means the full text loaded and
the relevant passage was read that way. No equation is certified character by character. Where the
extraction was garbled, the claim is PARTIAL even if its prose matches.

## Q1. Strength models

### C1 - PARTIAL
Checked: arXiv:1901.02100v3 PDF (Secs. 4, 5, Apps. A, C) and the ar5iv HTML up to Eq. 12. read-directly.
Finding: Authors, title, constants and both prefactors match. Eqs. 11-12 read the same in the PDF and the cleaner HTML, with no outer exponent on Eq. 12; the reduced-theory equations were garbled in the PDF. The claim's input list omits the Burgers vector, temperature and strain rate.
Corrected claim: The reduced edge theory gives a zero-temperature strength and a barrier from composition, misfit volumes, averaged elastic constants, Burgers vector and a chosen line-tension coefficient (1/12 here). Strength at temperature T and strain rate then follows an exponential law (Eq. 12) once it is below half the zero-temperature value. Compare the prefactors with the PDF by eye.

### C2 - SUPPORTED
Checked: arXiv:1901.02100v3, Sec. 4. read-directly.
Finding: The 10-15 % decrease up to 1900 K is stated for Mo, Nb, Ta, V and W, and the alloy moduli are held constant. The cited sources are refs. 42-44: Farraro & McLellan 1977 and 1979, and Skoro et al. 2011. This fills the gap in the reviewer's "Not claimed".

### C3 - SUPPORTED
Checked: arXiv:1901.02100v3, Sec. 4 and App. C. read-directly.
Finding: Predictions lie below experiment, agreement is called fairly good, and the plateau is not predicted (900-1300 K in Sec. 4, 800-1100 K in App. C). Strain ageing by cross-core diffusion is only postulated; the authors say the origin is not well established.

### C4 - PARTIAL
Checked: Baruffi et al. 2022, RUG PDF (three targeted readings). read-directly.
Finding: Citation, the sum (Eq. 6, factor 2.74), Eq. 5, zeta_v = 7.5 zeta_c, zeta_i = 2 zeta_v and "the larger of these two" all match. Eq. 4 is garbled and the zeta_c formula is missing.
Corrected claim: Same wording, but Eq. 4 and zeta_c are not usable from this record; take them from the PDF by eye.

### C5 - PARTIAL
Checked: Baruffi et al. 2022, Tables I-II, Eqs. 10-14. read-directly.
Finding: All five element rows and the 55-108 meV range match. The W-Ta exception is overstated: only the Ta-in-W term is DFT (136.9 meV). The W term (194 meV) comes from matching two expressions at 1 at.% Ta.
Corrected claim: Lattice parameter and vacancy, self-interstitial and kink energies are tabulated per element (including W, Mo, Ta, Nb, V) and averaged by composition. E_p is fitted to each alloy's measured strengths, except for W-Ta, where it is built from one DFT value plus a matching condition.

### C6 - SUPPORTED
Checked: Baruffi et al. 2022, Results, Table II, Eqs. 7-9. read-directly.
Finding: Matches; neither MoNbTaW nor MoNbTaVW is analysed. The Nb alloys where the screw fit falls well below experiment at T/Tm of 0.4 and above are the concentrated Nb-Hf-W type. For dilute Nb90.7 and for Nb-Ti-Mo it is the edge theory that is too low.
Missed by the reviewer: this paper sets the line-tension coefficient to 1/6, not 1/12 (see D1).

### C7 - PARTIAL
Checked: Ghafarollahi & Curtin 2021, EPFL PDF. read-directly.
Finding: Citation and prose match, and my reading of Eq. 14 agrees with the claim, including sqrt(w/b). The extraction is garbled, so the equation is not certified. The paper says its results do not directly apply to screw-controlled HEAs.
Corrected claim: Same wording, adding "for dilute alloys only; the authors say it does not directly apply to HEAs".

### C8 - PARTIAL
Checked: Wen & Titus 2023, par.nsf.gov PDF. read-directly.
Finding: Models, min[tau_k, tau_P] and the xi definitions match; equations were garbled. Omitted: the toolkit builds E_p for an alloy as sqrt(sum c_n E_p(n)^2). Per-element E_p(n) and E_w values are listed only for Nb, Ti, Zr and Mo (Mo: 0.1579 eV and 0.070 eV, fitted from Nb-Mo binaries), not for Ta, W or V.
Corrected claim: Same wording, adding "elemental solute-screw inputs are tabulated only for Nb, Ti, Zr and Mo, so W-Mo-Ta-Nb-V alloys cannot be run from this paper alone".

### C9 - PARTIAL
Checked: Wang et al. 2026, eScholarship PDF. read-directly.
Finding: Citation, Eqs. 12-14 and the E_w values match. Energies come from an atomic cluster expansion potential trained on DFT, computed in the alloy itself. Eqs. 3 and 15-17 were garbled.
Corrected claim: Same wording, adding "vacancy and interstitial energies come from a rule of mixtures of first-principles values; only the solute-core energies needed the alloy-specific potential". Do not code Eqs. 15-17 from this record.

### C10 - PARTIAL
Checked: Rao et al. 2025, eScholarship PDF. read-directly.
Finding: Citation, the (Dt)^0.5 > b switch, solidus/liquidus scaling and E_w values match. The prefactor in Eq. 10 (claimed as 14) was unreadable to me. Jog drag was needed only at 1473 K; dipole drag served at all lower temperatures. A prefactor of 18.3 and a dislocation density of 4e13 /m2 were chosen for 1473 K.
Corrected claim: Same wording, adding "used only at 1473 K in the yield comparison, with the prefactor and dislocation density chosen within stated ranges". The 14 in Eq. 10 is unverified.

### C11 - SUPPORTED
Checked: Rao et al. 2025, yield and creep discussion. read-directly.
Finding: Matches: 298-1473 K, 1e-3 /s, "fairly" good agreement, intermediate-temperature underestimate put down to strain ageing, 179 MPa against a 250 MPa creep test.

### C12 - SUPPORTED
Checked: EPFL record 294105. abstract-only.
Finding: Title, authors, volume, DOI and the three alloy systems match. No equations or errors are visible.

### C13 - SUPPORTED
Checked: EPFL record 275630 and the Groningen record of the same paper. abstract-only.
Finding: Matches. The Groningen record supplies what was missing: Francesco Maresca and William A. Curtin, doi:10.1016/j.actamat.2019.10.007. The full text there is embargoed.

### C14 - PARTIAL
Checked: PMC8446014, Results and Methods. read-directly.
Finding: Lee, Maresca, Feng et al., Nature Communications 12 (2021) 5474, doi:10.1038/s41467-021-25807-w. The 973-1273 K plateau is described as seen in many BCC HEAs, not as measured in CrMoNbV. NbTaTiV was homogenised (1473 K, 3 days); CrMoNbV was as cast.
Corrected claim: The parameter-free edge theory broadly agrees with CrMoNbV and lies well below NbTaTiV, which the authors attribute mainly to about 1.6 at.% O+N. They add that the model does not capture the 973-1273 K plateau seen in many BCC HEAs.

### C15 - SUPPORTED
Checked: arXiv:2511.10869, abstract and full PDF. read-directly (the reviewer had abstract-only).
Finding: Matches; first author is Tamanna Zakia. Tests were in tension at 5e-4 /s, 573-1573 K, on cold-rolled and annealed sheet. The authors also say edge control alone does not explain the plateau. Strengths are in a figure only.

### C16 - SUPPORTED
Checked: PMC9586648, Eqs. 21-22 and discussion. read-directly.
Finding: Matches. The fit uses only the 1200, 1400 and 1600 C points, extrapolated to 298 K. 2915 and 2950 MPa are both non-measured values for MoNbTaVW.

**Q1 status line: confirmed.** What the models need, and what elements alone give:

| Input | Curtin screw | Rao-Suzuki | From elements alone? |
|---|---|---|---|
| Lattice parameter | yes | yes | Yes, all five |
| Vacancy, self-interstitial energy | yes | yes | Yes, all five (C5 table, averaged) |
| Kink energy E_k | yes | no | Yes, all five (C5 table, averaged) |
| Solute-core energy (E_p or E_w) | yes | yes | No. Fitted or atomistic; per-element values found for Nb and Mo only |
| Kink width | yes, about 10b | yes | Assumed value |
| Solidus or liquidus | no | yes, for jog drag | From CALPHAD |

## Q2. Independent high-temperature strengths

### C17 - SUPPORTED
Checked: PMC6385082, Methods, Tables 2 and 6, Conclusions. read-directly.
Finding: 530 MPa yield, 684 MPa maximum, 8.5 % at 1000 C, compression, 0.001 /s, vacuum, 15 min soak: all match. Caveats the claim lacks: as-deposited, no heat treatment; measured Nb31.3Mo32.9Ta35.8 (at.%); density 10.486 against 11.913 g/cm3 theoretical, i.e. about 12 % low, which the authors put down to gas porosity. The value is therefore not a clean dense-alloy benchmark.

### C18 - SUPPORTED
Checked: PMC9586648, Table 2, Methods. read-directly.
Finding: All 16 values match. Compression, 1e-3 /s, homogenised at 2100 C for 2 h. The as-cast alloys are dendritic with Hf-rich interdendrites; the homogenised ones are single-phase BCC, so prefer the homogenised rows.

### C19 - SUPPORTED
Checked: Wan et al. 2021, SEU PDF, Methods and Table 1. read-directly.
Finding: 172 MPa is the 0.2 % offset yield at 1600 C (maximum 244 MPa at 25 % strain); 1075 MPa at room temperature. Compression, 0.001 /s, argon. No other temperature was tested in compression.

### C20 - SUPPORTED
Checked: Metals 10 (2020) 1512 (two readings). read-directly.
Finding: Values, rate and phases match; doi:10.3390/met10111512. The bright W-rich phase is 70.9 at.% W. Sintered at 1600 C, 50 MPa, 10 min. TiO2 was seen on heating to 1200 C.

### C21 - SUPPORTED
Checked: Rao et al. 2025, and the primary source, Cook et al., Science 384 (2024) 178-184, doi:10.1126/science.adn2428 (par.nsf.gov 10507015). read-directly.
Finding: The primary source confirms 341 MPa at 1223 K and 140 MPa at 1473 K, and adds 380 MPa at 1073 K and 596 MPa at 298 K. These are tensile tests on material rolled about 33 % and annealed at 1373 K for 1 h. No strain rate was found.

**Q2 status line: confirmed.** One independent Ti/Zr/Hf-free point inside the five-element family (NbMoTa, 1000 C), on porous laser-clad material. C18-C21 contain Hf, Re or Ti/Cr.

## Q3. Elastic constants

### C22 - SUPPORTED
Checked: Featherston & Neighbours 1963, core.ac.uk PDF, Tables II-IV. read-directly.
Finding: All 18 values and the column assignments match. C44 changes are -6.3 % (Ta), -1.5 % (W) and -2.7 % (Mo). C' also falls in all three. The unit exponent is unreadable. Ta constants are less direct (perturbation calculation).

### C23 - SUPPORTED
Checked: scilit record. abstract-only.
Finding: Title, journal, pages and DOI match; the 24-1800 C range is in the title and the abstract. No values and no authors shown.

### C24 - SUPPORTED
Checked: scilit record. abstract-only.
Finding: All four percentages match. The abstract does not state the baseline, so the reviewer's note that they cover the whole range is an inference.

### C25 - SUPPORTED
Checked: par.nsf.gov 10192268, Table 1. read-directly.
Finding: All values match. Title: "Temperature Dependence of Elastic and Plastic Deformation Behavior of a Ductile Refractory High-entropy Alloy", C. Lee, G. Kim, Y. Chou et al. A near-identical title is published as Science Advances, doi:10.1126/sciadv.aaz4748 (not opened). No uncertainties are given. It also gives compressive yield of 1064 MPa at room temperature and 595 MPa at 900 C (1e-4 /s, homogenised).

### C26 - SUPPORTED
Checked: journals.eco-vector.com 691672. abstract-only.
Finding: The abstract says this, without a temperature range or size. It is the review's statement, not a verified fact: a measured fit found for V has the opposite sign (see P2).

### C27 - SUPPORTED
Checked: Crystals 12 (2022) 1762, first 100000 of 136811 characters. read-directly.
Finding: Matches; these are DFT-based calculations. No measured C44(T) at ambient pressure appears in the part read.

## Q4. Oxidation

### C28 - SUPPORTED
Checked: arXiv:2511.01095, data and results. read-directly.
Finding: 408 points, 145 compositions, 77 alloys, and all four errors match. The model is trained on -log of the absolute mass change. The source-database paper (Mishra et al., arXiv:2310.15083) counts 407 curves, 600-1400 C.

### C29 - PARTIAL
Checked: arXiv:2511.01095 (second targeted reading). read-directly.
Finding: Target and oxide statements match. The groups are model predictions for a 5147-alloy design space in which every alloy contains Al, not measurements. V is also listed among the main elements of the low-change group.
Corrected claim: The study models the magnitude of mass change. Among its predictions for Al-containing alloys, a significant population of V-bearing alloys falls in the high-change groups, although V is also common in the low-change group. It describes V, Mo, W and Cr oxides as low-melting or volatile.

### C30 - SUPPORTED
Checked: arXiv:2512.15958, batch tables, SI Fig. 5. read-directly.
Finding: All values match. Al15Mo35Ti35Cr15 was predicted at 2.4 and measured at 70.8 mg/cm2, about 30 times higher.

### C31 - SUPPORTED
Checked: Metals 12 (2022) 41. read-directly.
Finding: Matches: curves only, no K or n values, no oxide temperatures. The paper's own ranking is WMoTaNb best, then the Ti alloy, then the V alloy.

**Q4 status line: conclusion stands, wording too broad.** For Al-, Cr-, Si- and Ti-free W-Mo-Ta-Nb-V alloys, nothing read supports a composition-based score. Two corrections:
- Composition-based models do exist and their authors rate them well. Gorsse et al., Scripta Mater. 255 (2025) 116394, doi:10.1016/j.scriptamat.2024.116394, trained on 886 observations (600-1400 C, 3-100 h) using 11 element concentrations, time and temperature. Its fresh validation is three Al-Cr-Mo-Ta-Ti alloys at 1000 C, and it warns that mass gain does not capture spallation or vaporisation.
- "Dominated by alloys with Al, Cr or Ti" is confirmed for the design spaces. For the training set I found only that Nb, Cr and Ti are the most common elements in the source database; no Al-free count is given.
- Not opened: "Dataset of oxidation properties of refractory alloys", pmc.ncbi.nlm.nih.gov/articles/PMC13452336 (fetch service rate limit, two tries; the PubMed page failed the same way). It could change this answer and should be read before the question is closed.

## Senkov 2011

### C32 - SUPPORTED
Checked: DTIC ADA550865 preprint, Experimental section, Tables 2-3, figure captions (two readings). read-directly.
Finding: Initial strain rate 0.001 /s at room and elevated temperature, vacuum 1e-6 torr, 15 min soak, 3.6 x 5.4 mm samples. The published Intermetallics text was not opened.

## Project statements

### P1 - PARTIAL
Checked: arXiv:1901.02100v3, Sec. 4 and App. C; ADA550865, Tables 2-3; PMC8446014. read-directly.
Finding: The measured plateau is real (561 to 548 MPa for MoNbTaW and 862 to 842 MPa for WMoTaNbV, 600 to 1000 C). The authors do report that the model misses a plateau, but over 900-1300 K (627-1027 C) or 800-1100 K (527-827 C). The reviewer's extra support from C14 does not concern CrMoNbV specifically.
Corrected claim: "The measured alloys keep a plateau between 600 and 1000 C that the model does not have. The authors also report an unpredicted plateau, giving its range as 900-1300 K in the main text and 800-1100 K in an appendix."

### P2 - PARTIAL
Checked: C2, C22, C24-C27 sources above, plus the additional sources in the table.
Finding: The sign is settled for Mo and W (W to 300 K only) and unsettled for V, Nb and Ta, because sources disagree and they measure different things.

| Metal | Evidence for a fall | Evidence for a rise |
|---|---|---|
| Mo | C44, C11 and C' fall to about 650 C (measured, abstract) | none found |
| W | C44 and C' fall to 300 K (measured) | none found |
| V | Polycrystal G = 45.9[1 - 1.82e-4 (T - 20)] GPa to 677 C, about -12 % (Farraro & McLellan 1979, as quoted by qedfusion.org; primary not opened) | Review abstract: G rises (C26). Calculated G rises to about 1200 K, then falls (arXiv:2511.20197). C44 anomalous, 300-2100 K (Walker 1978, abstract) |
| Nb | C' falls steadily, 1300-2600 K (Talmor 1977, abstract) | C44 anomalous to melting (same abstract), described as a rise by Bowling et al. 2024, who call the slope for pure Nb uncertain. Review: G rises |
| Ta | C44 falls 6 % to 300 K (measured). Calculated C' falls 44 to 32 GPa, 0-3000 K (cond-mat/0111227) | Calculated C44 falls 70 to 56 GPa by 947 K, then rises to 62 GPa at 3000 K. Review: G rises |

Maresca & Curtin cite a 10-15 % decrease up to 1900 K for all five metals (C2). No measurement on a W-Mo-Ta-Nb-V alloy was found.
Corrected claim: "The model uses room-temperature elastic constants at all temperatures. Its authors cite a 10-15 % decrease up to 1900 K for these metals, which would make the high-temperature underprediction somewhat worse. Sources disagree on whether the shear modulus of V, Nb and Ta falls or rises with temperature, so the size of the effect in these alloys, and possibly its sign in V-, Nb- and Ta-rich ones, is not established."

### P3 - SUPPORTED
Checked: ADA550865, Experimental section. read-directly.
Finding: 0.001 /s, as an initial strain rate (constant ram speed), at room and elevated temperature.

## Reviewer's disagreements

- **D1 (partly resolved).** arXiv v3 Eq. 12 has no outer exponent in two independent renderings. Baruffi 2022 prints 0.91, apparently on the bracketed kT/E_b term. New: Baruffi 2022 also uses a line-tension coefficient of 1/6, against 1/12 in arXiv v3 and `pipeline/strength_model.py`. In the printed formulas that multiplies tau_y0 by 0.79 and the barrier by 1.26. My rough estimate from the `validation.md` MoNbTaW predictions is +7 % at 1200 C and +16 % at 1600 C (210 to about 243 MPa, against 405 measured), so it does not close the gap. Not run in code.
- **D2.** Confirmed: both ranges are in the paper.
- **D3.** Not resolved; Eq. 4 of Baruffi 2022 is garbled. The 2021 paper has sqrt(w/b) in both readings.
- **D4.** Confirmed: the inconsistency is in the paper (CrMoNbV, 2e-4 /s in Methods, 1e-3 /s in Results).
- **D5 (corrected).** 1058 MPa is MoNbTaW and 1246 MPa is MoNbTaVW, both from Senkov 2011, so these are two alloys, not a conflict. In my reading the 550 and about 840 MPa plateaus are both attached to MoNbTaVW; Senkov's data show about 550 MPa belongs to MoNbTaW.
- **D6 (resolved: as cast).** The preprint says compression specimens were "electric-discharged machined from the cast buttons". The 1400 C anneal applies only to the crushed-powder neutron diffraction samples, and no text or caption says the compression samples were annealed. Maresca & Curtin also treat them as as-cast. This agrees with the run-2026-11-11 fact-check. Wrong, and still uncorrected: `run-2026-11-09/claims.md` C34 and C35, their SUPPORTED verdicts in `run-2026-11-09/factcheck.md`, and `run-2026-11-09/notes.md` line 49 ("annealed at 1400 C"). The strength values themselves are right, and `reports/validation.md` correctly says "cast".
- **D7.** See P2; still open for V, Nb and Ta.
- **D8.** The source contradicts itself: it gives 5 h for WMoTaNbTi but also says Ti prolongs passivation from 8 h to 10 h. Do not use the 5 h value.
- **D9 (mostly harmless).** E_w enters the garbled strength equations squared, as far as they can be read, so the sign should not matter. Magnitudes differ by about 3-17 %.

## Verdict count

| Verdict | C1-C32 | P1-P3 | Total |
|---|---:|---:|---:|
| SUPPORTED | 23 | 1 | 24 |
| PARTIAL | 9 | 2 | 11 |
| UNSUPPORTED | 0 | 0 | 0 |
| UNREACHABLE | 0 | 0 | 0 |
| LEAD-ONLY | 0 | 0 | 0 |

PARTIAL: C1, C4, C5, C7, C8, C9, C10, C14, C29, P1, P2. For C1, C4, C7, C8, C9 and C10 garbled equations are at least part of the reason. SUPPORTED on an abstract or catalogue record only: C12, C13, C23, C24, C26.

Additional pages that could not be opened: osti.gov/etdeweb 6121494 and 5132151 (robots.txt unreachable), link.springer.com S0025654425602721, science.org sciadv.aaz4748 and ResearchGate 230998736 (client errors), and the PMC and PubMed pages of the oxidation dataset (rate limit).
