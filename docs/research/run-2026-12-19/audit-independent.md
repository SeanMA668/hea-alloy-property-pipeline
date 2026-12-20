# Independent integrity audit: run 2026-12-19

This is an in-project AI audit, not peer review. It was written by a separate auditor agent
that did not write `claims.md`, `factcheck.md`, `factcheck-independent.md` or `notes.md`.
Agents checking agents can share blind spots: this auditor is the same kind of model as the
writers, read pages through WebFetch (a model-extracted reading, not raw text), and may miss
the same things they missed.

Order of work: `notes.md`, `factcheck-independent.md`, `claims.md`, `factcheck.md`, `brief.md`
and the cited project files were read. Sources were re-opened, `notes.md` was edited, and only
then was `audit.md` (the original self-audit) read for the comparison at the end.

Verdict basis: `factcheck-independent.md` is authoritative (27 SUPPORTED; 9 PARTIAL: C6, C10,
C11, C19, C20, C22, C26, C27, P1). Where it marks a claim SUPPORTED that `factcheck.md` marked
PARTIAL (C1, C2, C9, C12-C16, C33, C34), the notes already used the stricter original
corrected wording. That wording was kept, since it is narrower than both.

## Sentences checked

Every sentence of `notes.md` was traced: the header, Summary, Q1-Q5 (literature, comparison,
next step), Corrections, Open leads, Open questions and References. That is roughly 75
statements before editing. Each literature sentence was traced to its claim tag and verdict.
Each project sentence was traced to the cited file:

| Number in notes | File | Status |
|---|---|---|
| R5-1 solidus 2822 C, Q 438 kJ/mol, n = 4, 100 MPa, 1100/1300/1500 C | `reports/creep.md` | matches |
| Code credits Brown & Ashby; n = 4 from Sahragard-Monfared | `pipeline/creep.py` l.10-16, 134-140 | matches |
| Equiatomic W20Mo20Ta20Nb20V20 solidus 2457 C | `reports/calphad_results.md` row 5 | matches |
| TCHEA6 v6.1 | `reports/finalists.md` l.3 | matches |
| V 5.7-12.1 at.% | `reports/finalists.md` (four finalists; T6, a "cost candidate", has 5.2) | matches for the four finalists; wording now says "four finalists" |
| W 11.3-35.0, Mo 17.2-29.3 at.% | `reports/ductility.md` §5 | matches |
| Densities 11.85-14.93; C-103 8.8-8.95; Ta-10W 16.7-16.9 g/cm3 | `reports/ashby.md` | matches (finalist densities are calculated) |
| "Oxidation is not assessed" | `reports/ashby.md` Limits | matches |
| W lowers / Nb raises elastic ductility indicators | `reports/ductility.md` §5 | matches |

Arithmetic was re-done: 17 x 8.314 x 2730.15 = 385.9 kJ/mol; 385.9/373 = 1.035 and 385.9/307 =
1.257 (so "about 3-26 %" holds); 17 x 8.314 x 2317 = 327.5 kJ/mol, which is 1.90 x 172.4 kJ/mol.

## Defects found and fixed (all in `notes.md`)

Each fix deletes or weakens a sentence, or swaps in the fact-checkers' corrected wording. No
new literature facts were added. The only additions are qualifiers already in a claim or
fact-check entry (C11 porous at 1000 C, C27 TiVNbMoTaW phase not stated, C30 Kr ions, D1 typo
note) and process facts about this audit.

1. **Header.** The header said all checks were by one agent. Added that
   `factcheck-independent.md` and `audit-independent.md` were written by separate agents, and
   that those are AI agents, not peer reviewers.
2. **Summary, P1/C24.** "stated by Cahoon & Sherby (1992), not by the Brown & Ashby paper the
   code names". The negative half was unverified, because Brown & Ashby was paywalled and not
   opened (P1 PARTIAL). Changed to: stated by Cahoon & Sherby, the paper at the DOI the code
   cites; the code credits Brown & Ashby, which was not opened, so no checked source shows
   they state it [C24, P1].
3. **Summary, C6.** "lists no single-phase BCC creep data for W-Mo-Ta-Nb-V alloys beyond
   MoNbTaWV tests up to 900 C". Narrowed to: the review's table of single-phase BCC *tensile*
   creep data contains no W-Mo-Ta-Nb-V alloy, and it notes MoNbTaWV creep-tested only to
   900 C.
4. **Summary, sluggish diffusion.** "Measured diffusion in BCC refractory HEAs does not show a
   general sluggish effect" generalised from three Ti-Zr-Hf alloy studies. Weakened to "The
   measured diffusion data found ... do not support a general effect". "Penalty" was changed
   to "correction" here and in Q5.
5. **Summary, C18.** "1300 C continuous-operation goal" omitted the source's qualifier. Added
   "in a material test environment".
6. **Summary, C19.** "where refractory metals serve today in oxidising air" became "operate in
   oxidising atmospheres". The source wording was confirmed by the re-fetch.
7. **Summary, C9/C10.** "W-Mo-Ta-Nb alloys with V or Ti oxidising fast at 1000 C, V making it
   worse". "Fast" is not in either claim, and for Ti the total mass gain was the highest. Now
   reads: in the study of WMoTaNb with V or Ti, all three alloys were oxidised to completion
   at 1000 C in dry air, and V caused severe internal oxidation.
8. **Q1 literature, C6.** Added "tensile" to the review-table sentence (C6 corrected wording).
9. **Q1 comparison, C4.** "at the 100 MPa used in `creep.md` the measured exponent was about 1"
   was an extrapolation, since the lowest stress tested was 130 MPa. Also, "i.e. diffusional
   creep" was the writer's gloss. Now reads: at the lowest stresses tested (130-390 MPa, still
   above 100 MPa) n was about 1 [C4], and the authors assign this regime to lattice-diffusion
   control [C5].
10. **Q1 next step (1)-(2).** (1) now states the stress range of the n ~ 1 data. In (2), "a check
    within about 3-26 %" read as if the measured range brackets 17 R Tm, which it does not.
    Changed to "17 R Tm is about 3-26 % above the measured range".
11. **Q2 literature, C10 (PARTIAL).** Deleted "and prolongs passivation". It is not in the
    independent corrected wording, and the source contradicts itself on passivation
    durations: the re-fetch found 8/10/5 h listed against "prolonged from 8 h to 10 h" (D1).
    "Higher" was changed to "the highest of the three alloys". Also flagged that the 346 um
    value may be a source typo (D1).
12. **Q2 literature, C11 (PARTIAL).** "The protective route that works in open sources is a
    CrTaO4-based scale" was an overgeneralisation. It now reads "In the open sources read
    here, the alloys that protected themselves did so with CrTaO4-based scales". Added the
    corrected-claim qualifiers: dense CrTaO4 at 1100 C; porous at 1000 C with no slowing to
    parabolic kinetics.
13. **Q2 literature, C16.** Added "(at 1300 C)" to the 397 um thickness, as in the claim.
14. **Q2 literature, C21.** "a Nb alloy" became "an additively manufactured ODS low-density Nb
    alloy", as in the claim.
15. **Q2 comparison.** "The finalists" became "the four finalists", since the V range excludes
    T6. "The three volatile-oxide formers" became "the elements of the three volatile oxides
    named in [C10]".
16. **Q2 next step.** "Need a coating for any use in air" was weakened to "high-temperature use
    in air". "The literature points to adding Cr (with Ta) and some Al/Si" implied that Al and
    Si are protective, but in C11 Al2O3 was discontinuous. It now reads: the self-protecting
    alloys read here contain Cr and Ta, plus Al (and Si in one case) [C11, C13].
17. **Q3 literature, C20 (PARTIAL).** "Simulations ... give gradients ... and stresses" became "A
    hypothetical steady-state thermal simulation ... implying stresses of order 100 MPa".
    "Prospective, not qualified, alloy" was replaced by the corrected wording: listed among
    refractory MPEAs, many of whose properties are yet to be measured. "Not qualified" came
    from a "Not claimed" line, not a claim.
18. **Q3 literature, C22 (PARTIAL).** "With R512E named as its protective silicide coating"
    became "names R512E as an example of the protective silicide coatings it requires". The
    notes already omitted radiatively cooled nozzles.
19. **Q3 literature, C21.** "Described as tenfold legacy C-103" became "which the authors
    describe as a tenfold increase over legacy C-103" (the source wording).
20. **Q3 literature, C23.** Deleted "(about 400 s)" after the steady load. The duration is in no
    claim or fact-check entry.
21. **Q3 literature, C30.** Added "under 1 MeV Kr ion irradiation" (in the claim). The bare
    statement could be read as neutron data in a fusion paragraph.
22. **Q3 comparison.** "The deciding properties are oxidation life, creep/rupture at 1093-1300
    C ..." was stronger than the sources. C18 gives a temperature goal, not a creep target.
    Weakened to "point to properties beyond density and melting point". "None of which the
    pipeline predicts" contradicted `creep.md`, which does produce a relative creep ranking.
    Now: "predicts none of these, apart from a relative creep ranking with no absolute rates
    or rupture lives (`creep.md`)". "Densities" became "calculated densities" (`ashby.md`).
23. **Q3 next step.** "The C-103 stress-rupture condition" became "the NASA stress-rupture
    condition with C-103 as the baseline". The test was on LDNb-ODS.
24. **Q4 literature, C27 (PARTIAL).** Added that the abstract does not state the phase of
    TiVNbMoTaW.
25. **Q4 next step, C27.** "TiNbMoTaW and TiVNbMoTaW (single BCC after 1200 C / 24 h [C27])"
    asserted single BCC for TiVNbMoTaW, which is unsupported. Split so that single BCC applies
    only to TiNbMoTaW, and TiVNbMoTaW is marked "phase not stated in the abstract".
26. **Q4 literature, C25.** "B2 is modelled with its disordered BCC in one Gibbs energy" went
    beyond the claim. It became "B2 is handled by a partitioning model with disordered BCC".
27. **Q4 literature, C26 (PARTIAL).** "MOBHEA4 is only useful with a kinetics add-on licence"
    was replaced by the independent corrected wording: used with the kinetic add-on modules
    (DICTRA, TC-PRISMA), so diffusion simulations need a kinetic add-on licence as well.
28. **Q4 literature, Laves.** "Neither page lists the specific Cr/Ti systems or mentions Laves
    phases [C25, C26]" became a statement about the TCHEA8 page only [C25], since the claims
    did not cover Laves on the product page. (My own re-fetch of the product page also found
    no Laves mention, but I did not use that as a finding.)
29. **Q5 literature, C32.** "Relative to the unaries" became "relative to the geometric mean of
    the unaries" (fact-check finding). Added "From earlier work", as the values are tabulated
    from Ref. [18].
30. **Q5 literature, C8.** Added "hypothesised" and "at least" to match the claim.
31. **Q5 comparison.** "Zr is a fast diffuser there, so this does not test the rule for the
    slow species that control creep" asserted an untagged general fact about which species
    control creep. Weakened to: Zr diffusion is enhanced in that alloy [C32], so this does not
    test the rule for W-Mo-Ta-Nb-V alloys. Added that the measured data are all for Ti-, Zr-
    and Hf-containing alloys.
32. **Corrections 1, P1.** Added the [P1] tag and the reason Brown & Ashby was not checked
    (paywalled).
33. **Corrections 2, C4.** "n of about 1 below 390 MPa" took in untested stresses below 130 MPa.
    Changed to "at 973-1073 K and, at 1123-1173 K, at 130-390 MPa".
34. **Open leads.** The silicide-coating lead gave specific numbers (850 C, 1700 C, aeroshearing)
    that were never claimed or checked. The numbers were deleted, leaving a pointer to the
    paper.
35. **References.** [C24] became [C24, P1]. [C30] now marks the Sci. Adv. DOI as coming from an
    OSTI record seen by the original fact-check and not confirmed by the independent one.

Specific checks the coordinator asked for: oxidation lines re C10/C11 (fixes 7, 11, 12, 16),
C19 "main limit" (notes already said "oxidation kinetics constrain", no "main limit"; fix 6
aligned the remaining wording), C20 simulated gradient (fix 17), C22 nozzle/R512E (fix 18;
the nozzles were already absent), P1 creep-formula attribution to Cahoon & Sherby 1992
(fixes 2, 32, 35).

## Overreach check

- No "first", "novel", "proves" or "always" in `notes.md`. "Confirms" does not appear.
- Single-alloy and single-state generalisations were removed or labelled: VNbMoTaW creep is from
  one abstract; the CrMoNbTaW result is confined to "in that study"; the 100 MPa extrapolation
  was removed (fix 9); the diffusion conclusion is limited to the Ti-Zr-Hf alloys measured
  (fixes 4, 31).
- CALPHAD and ML: the solidus values are labelled Thermo-Calc. The 17 R Tm comparisons are
  labelled project computations. The finalist densities are labelled calculated. The DFT/Rice
  result [C28] says "predicted". The leading-edge gradient is labelled a hypothetical
  simulation (fix 17).
- Thin films: W-Ta-Cr-V results [C30] are labelled thin-film and ion-irradiated (fix 21).

## Sources re-opened by this auditor (fresh WebFetch, 2026-12-19)

| Source | Claims | Access | Result |
|---|---|---|---|
| Shen et al., DOAJ record | C4, C5 | abstract-only | T, stress, n per regime, Q 139-156 / 307-373 kJ/mol, mechanisms, grain size 138 +- 36 um confirmed; no processing route |
| Cahoon & Sherby, Springer BF02658053 | C24, P1 | abstract-only | Q = RTm(16 + V), V = 1 bcc, Metall. Trans. A 23 (1992) 2491-2500 confirmed; Brown & Ashby is only reference 1 on the page |
| Lu et al., Metals 12 (2022) 41 | C9, C10 | read-directly | complete-oxidation endpoint, 15.4/346/43 um, V statement, Ti reduces mass gain for full coverage, WMoTaNbTi highest total mass gain confirmed; passivation durations self-contradictory (supports deleting "prolongs passivation") |
| Peters et al., Nat. Commun. 15 (2024) 3328 | C19, C20 | read-directly | 800-1200 C, oxidising atmospheres, "only a handful ... C103, TZM, W25Re", oxidation kinetics constrain max service T; gradient from hypothetical steady-state simulation; MoNbTaVW 1246 MPa, 12.4 g/cm3; properties "yet to be measured" stated for MPEAs generally |
| Brizes et al., NTRS 20260007877 | C21 | abstract-only | 1093 C / 20.7 MPa, 21.4 h uncoated, 84.8 h R512E, tenfold over legacy C-103, oxidation accelerates low-stress failure confirmed |
| Lo et al., Sci. Rep. 9 (2019) 7266 | C11, C12 | read-directly | 6.53 and 4.03 mg/cm2; porous CrTaO4 and exponential kinetics at 1000 C; denser, parabolic at 1100 C; Al2O3/Cr2O3 discontinuous; reduced Ti "very likely"; TiN in nitridation zone confirmed |
| Zhang et al., arXiv:2508.15558 (abs + HTML v1) | C31, C32 | read-directly (HTML) | 1073-1323 K; single "sluggish" concept insufficient; Zr Q 172.4 / 134.2 kJ/mol, Tm 2317 / 1914 K; enhanced vs geometric mean of unaries confirmed |
| Thermo-Calc TCHEA product page | C26 | read-directly | TCHEA9 with 2026b, June 2026; MOBHEA4 for DICTRA/TC-PRISMA; "most likely do not need a mobility database" without kinetic licence; no Laves or specific Cr/Ti systems |
| DOE ULTIMATE release | C18 | read-directly | 1300 C in a material test environment, or 1800 C TIT with coatings; ~1100 C current; 21 April 2020; no creep target confirmed |
| Sahragard-Monfared et al., par.nsf.gov 10507017 | C1-C3, P2 | read-directly | n = 4.1 vacuum; 253 kJ/mol for vacuum samples; Ar 1.2 / 5.7 and environmental effect; climb considered and rejected; screw cross-kink dipole/jog drag confirmed |
| Mireles et al., NTRS 20205003679 PDF | C22 | read-directly | Nb-10Hf-1Ti; mainly thrusters, throat sections, small main propulsion; nozzles a general development area; R512E a needed protective silicide coating. My reading did not show the "such as" phrasing, so the independent wording, which is weaker, was kept |

This covers 11 sources, including the three most important (Shen et al., Cahoon & Sherby,
Sahragard-Monfared et al.) and every source behind a number the notes' comparisons rely on:
307-373 kJ/mol, n regimes, 438/385.9 basis, 172.4 kJ/mol and 2317 K, 1300 C, 800-1200 C,
1093 C / 20.7 MPa / 21.4 / 84.8 h, and the mass gains and scale thicknesses.

## Could not verify

- Brown & Ashby (1980) itself (paywalled, not requested): whether it gives the same constant.
  The notes now make no claim either way.
- Full text of Shen et al.: processing state, and n/Q per regime in detail.
- Sources not re-opened by me, which rest on `factcheck-independent.md` and `factcheck.md`
  (both read-directly unless noted): Zhang/Glatzel review [C6-C8], Gorr et al. [C13, C29],
  Romero et al. [C14, C15], Han et al. 2020 [C16], Anton et al. [C17], Fedrigucci et al. [C23],
  TCHEA8 page [C25], Han et al. 2017 [C27] (abstract-only), Korpe et al. [C28], El-Atwani et
  al. [C30], Razumovsky et al. [C33] and Divinski et al. [C34].
- The Sci. Adv. publication of C30 and the journal/DOI of the Gorr et al. KIT copy.

## Comparison with the original `audit.md`

Read only after the edits above. The original was a self-audit by the agent that wrote the
notes. It found 6 defects and signed PASS. It states that every PARTIAL claim was used in its
corrected wording, but it checked against `factcheck.md` only (the independent fact-check
came later). Against the independent verdicts and on a closer reading, it missed:

- the unverified negative "not by the Brown & Ashby paper" in the Summary (fix 2);
- C27: the Next step still asserted single BCC for TiVNbMoTaW (fix 25), although it used
  the corrected wording in the literature bullet;
- C10 "prolongs passivation", which the source contradicts (fix 11);
- C11 1000 C porous / non-parabolic qualifier (fix 12), C20 "hypothetical" and "not
  qualified" (fix 17), C22 R512E "example" (fix 18), C26 licence wording (fix 27). These were
  partly matters of the newer, stricter corrected wording;
- the "about 400 s" duration with no claim behind it (fix 20);
- the extrapolation of n ~ 1 to 100 MPa, below the tested range (fixes 9, 33);
- "none of which the pipeline predicts", which contradicts `creep.md` (fix 22), and "deciding
  properties" (fix 22);
- "oxidising fast" and "the protective route that works" (fixes 7, 12);
- the unchecked numbers left in the Open leads (fix 34). The original said the lead was "not
  used", but the numbers were still stated as facts.

Its six fixes all appear to stand, and none was reversed here. Its statement that
"no 'confirms'" appears is also true of the current file. The main lesson matches its own
independence caveat: a self-audit caught the large overreaches but not the PARTIAL-wording
drift, the stress-range extrapolation or the internal contradiction with `creep.md`.

## Memory and instructions

Nothing in the fetched pages or run files asked for any action outside this task.

## Result

35 defects were found and fixed in `notes.md` by deletion, weakening or substitution of the
fact-checkers' corrected wording. After the edits, no unsupported literature statement remains
that this auditor could identify. Every literature sentence rests on a SUPPORTED claim or on
a PARTIAL claim in its corrected wording. Every project number matches its cited file.
Residual limits: several sources rest on the fact-checkers' readings rather than mine (listed
above). Brown & Ashby was not read, so the notes deliberately make no claim about it.

SIGN-OFF: PASS
