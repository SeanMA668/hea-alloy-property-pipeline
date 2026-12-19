# Research brief: run 2026-12-19

Project: computational screening of W-Mo-Ta-Nb-V refractory high-entropy alloys
(repo hea-alloy-property-pipeline, branch base `creep-model`). Read `reports/creep.md`,
`reports/finalists.md`, `reports/ashby.md` and `reports/ductility.md` for context. Earlier runs
(`run-2026-11-09`, `run-2026-11-11`, `run-2026-11-13`) covered phase stability, CALPHAD vs
experiment, strength models, segregation, V, cost and a first comparison with TZM / C-103 /
Ta-10W / superalloys; do not repeat them except where a question below needs it.

Theme of this run: what an industry customer would need from a usable alloy, and what
measured data exist to validate the project's models.

## Questions

- **Q1. Measured creep data.** Measured creep rates, stress exponents (n) and apparent
  activation energies (Q) for W-, Mo-, Ta-, Nb- or V-containing refractory HEAs / RCCAs
  (compression or tension, any temperature). `pipeline/creep.py` ranks alloys by a power law
  with n = 4 and Q = 17 R Tm (Brown-Ashby), using the Thermo-Calc solidus; for R5-1
  (solidus 2822 C) that gives Q = 438 kJ/mol. Are measured Q close to 17 R Tm? Are measured n
  near 4, or do these alloys show n ~ 3 (solute drag) or higher?
- **Q2. Oxidation and protection.** How W-Mo-Ta-Nb-V alloys oxidise (rates, volatile MoO3 /
  V2O5, pesting, oxide spallation) and the established alloying (Cr, Al, Si, Ti) and coating
  (silicide, aluminide) strategies; what an alloy must show to be usable at high temperature
  in air.
- **Q3. Industry requirements and incumbents.** For hypersonic leading edges, rocket nozzles
  (C-103 and other Nb alloys), fusion plasma-facing components (W) and turbine parts: the
  incumbent materials and typical property targets (temperature, strength, creep, density,
  ductility / DBTT, oxidation life, irradiation where relevant).
- **Q4. Ti and Cr additions.** Effect of adding Ti and/or Cr to W-Mo-Ta-Nb-V-type alloys on
  phase stability (Laves, B2), ductility and oxidation; whether Thermo-Calc's TCHEA database
  assesses the relevant binaries/ternaries; measured alloys usable for validation (with
  composition, processing state and property).
- **Q5. Diffusion.** Measured (tracer or interdiffusion) diffusion coefficients in BCC
  refractory HEAs; evidence for or against "sluggish diffusion", particularly when diffusion
  is compared at the same homologous temperature T/Tm. This tests the project's assumption
  that diffusion scales with the solidus only.

## Project statements to check

- P1. Brown & Ashby correlation: lattice-diffusion activation energy Q = R Tm (16 + V) with
  V = 1 for bcc, i.e. Q = 17 R Tm (`pipeline/creep.py`, doi:10.1007/BF02658053).
- P2. Nb45Ta25Ti15Hf15 has a measured stress exponent n = 4.1 in vacuum tensile creep
  (Sahragard-Monfared et al.), the basis of n = 4 in `pipeline/creep.py`.

## Constraints

Open-access versions only (arXiv, OSTI, DTIC, NASA NTRS, university repositories, open
journals); do not ask the project owner for paywalled papers. Paraphrase; quotes under 15
words, at most one per source.
