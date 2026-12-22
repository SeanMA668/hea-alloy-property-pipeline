# Research brief: run 2026-12-22

Project: computational screening of W-Mo-Ta-Nb-V refractory high-entropy alloys. Read
`reports/validation.md` (section 1), `reports/strength_model.md` and
`docs/research/run-2026-12-19/notes.md` for context. Do not repeat earlier runs except where a
question below needs it.

Theme: the strength model (Maresca-Curtin edge dislocations, `pipeline/strength_model.py`) is
1.3-1.9x too low at 1200-1600 C, checked on only two alloys from one study. What physics and what
data would fix or test that? Second theme: what a defensible oxidation screen could rest on.

## Questions

- **Q1. Closed-form strength models that keep strength at high temperature.** For BCC
  high-entropy alloys: the Maresca-Curtin screw theory (Acta Mater. 182 (2020) 144), the
  Rao-Suzuki screw/cross-kink model, and any later model tested above 1000 C. For each: the
  equations as printed (with numbering), every input it needs, which inputs come from elements
  alone and which need atomistic calculations for the alloy, and how well its authors say it
  matches measured strength at high temperature for MoNbTaW and MoNbTaVW.
- **Q2. Independent high-temperature yield strengths.** Measured yield strength at 800 C or
  above for BCC alloys made only of W, Mo, Ta, Nb, V, or of these plus Ti, Zr, Hf, Cr or Re, from
  sources OTHER than Senkov et al., Intermetallics 19 (2011) 698. For each: composition,
  processing, test type, strain rate, temperature, value. Alloys without Ti/Zr/Hf matter most
  (e.g. MoNbTa, NbTaW, MoNbW, NbTaVW, MoNbTaV, MoNbV, non-equiatomic W-Mo-Ta-Nb).
- **Q3. Elastic constants vs temperature.** Measured single-crystal C11, C12, C44 of W, Mo, Ta, Nb
  and V from room temperature to as high as measured. The model uses room-temperature values at
  every temperature.
- **Q4. Oxidation, quantitative.** For W-, Mo-, Ta-, Nb-, V-containing alloys: mass change or
  recession per area, temperature, time and atmosphere, in a form that lets alloys be ranked by
  composition; onset temperatures for volatile MoO3, WO3 and melting V2O5; and measured life of
  coatings on such alloys. Say plainly if the data do not support a composition-based score.

## Project statements to check

- P1. "The measured alloys keep a plateau between 600 and 1000 C that the model does not have,
  which the authors also report" (`reports/validation.md`, about Maresca & Curtin 2020).
- P2. "Real moduli fall with temperature, which would make the high-temperature underprediction
  worse" (`reports/validation.md`, limitations).
- P3. The high-temperature test strain rate in Senkov et al. 2011 is 1e-3 /s
  (`reports/validation.md`).

## Constraints

Open-access versions only (arXiv, OSTI, DTIC, NASA NTRS, university repositories, open
journals). List any paywalled paper that would be essential, with the reason. Paraphrase; quotes
under 15 words, at most one per source. Record equations and numbers exactly as printed.
