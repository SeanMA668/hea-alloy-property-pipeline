# Refractory high-entropy alloy discovery: ML + Thermo-Calc active learning

[![tests](https://github.com/SeanMA668/hea-alloy-property-pipeline/actions/workflows/tests.yml/badge.svg)](https://github.com/SeanMA668/hea-alloy-property-pipeline/actions/workflows/tests.yml)

A Python pipeline that searches the W-Mo-Ta-Nb-V alloy family for compositions that stay
**single-phase BCC** from 500 °C to melting. A machine-learning screen picks candidates,
Thermo-Calc (TCHEA6 v6.1) calculates them, and a Gaussian-process surrogate trained on
those results chooses the next batch.

**Result:** over five rounds, **50 alloys** were calculated and **28** were single-phase
BCC up to the solidus, the highest melting at **2822 °C**. Fitted only on earlier
rounds, the surrogate predicted each new round's solidus to within **8–28 °C** on
average, where guessing the average would miss by 148–241 °C. Thermo-Calc's phase
predictions agree with all four alloys in this family that have experimentally reported
phases, and the finalists are predicted to segregate less on casting than earlier
candidates. Strength is not solved: the physics-based model did well on four measured alloys and
failed a pre-registered test on nine new ones.

On top of the Thermo-Calc loop, the project screens room-temperature ductility (elastic
indicators and stacking-fault energies from the MACE-MPA-0 machine-learning potential on
random-alloy cells), ranks creep resistance, and runs a constrained multi-objective Bayesian
optimization over solidus, high-temperature strength, density and a ductility proxy.
Compositions from it are ready to calculate in Thermo-Calc, with a
[run plan](reports/run_plan.md) that lists what each run should give. Models are checked
against measurements or DFT wherever data exist, and the whole pipeline installs as a package with a `hea` command and a
`predict(composition)` API.

![Solidus vs density for the 50 calculated alloys](reports/figures/melting_vs_density.png)

**Try it:** the [interactive explorer](https://seanma668.github.io/hea-alloy-property-pipeline/)
predicts phase stability, solidus, density, strength, creep resistance and ductility
indicators for any composition in the browser, using the same models as the pipeline. It
also shows the optimization front, compares alloys side by side, and greys out compositions
far from the calculated alloys (`site/`, data from `python -m pipeline.dashboard`).

## How it works

```mermaid
flowchart LR
    A[Materials Project + pymatgen<br/>elemental data] --> B[Features<br/>δ, ΔHmix, VEC, ΔSmix, Tm]
    C[MPEA dataset<br/>1,545 experimental entries] --> D[Random Forest<br/>P single-phase BCC]
    B --> D
    D --> E[Candidate<br/>compositions]
    E --> F[Thermo-Calc TCHEA6<br/>500–3000 °C sweeps]
    F --> G[Gaussian-process surrogate<br/>solidus + split temperature]
    G --> H[Next batch: constrained multi-objective BO<br/>solidus · strength · density · ductility proxy]
    I[MACE-MPA-0 ML potential<br/>on icet SQS cells] --> J[Stacking-fault energy<br/>Δ-learning surrogate]
    J --> H
    H --> F
```

1. **Screen** (`pipeline/hea_model.py`): computes atomic-size mismatch δ, mixing
   enthalpy ΔHmix (Miedema pair values, checked against matminer), VEC, ΔSmix and Tm for
   10,000 random compositions, and trains a Random Forest on the MPEA experimental dataset
   (Borg et al., *Sci. Data* 2020) to estimate P(single-phase BCC).
2. **Calculate** (done by hand in Thermo-Calc Graphical Mode): equilibrium phase amounts
   from 500 to 3000 °C for each proposed composition, exported to `data/calphad/`.
3. **Learn and propose** (`pipeline/active_learning.py`, `pipeline/study_design.py`):
   Gaussian processes on composition predict the solidus and the temperature where the
   alloy splits into two BCC phases. The split-temperature uncertainty is calibrated by
   leave-one-out. The solidus uncertainty is scaled the same way, but one suspect alloy (T3)
   makes that factor 6.3, so its ± values are about six times too wide
   ([`reports/validation.md`](reports/validation.md)).
4. **Optimize** (`pipeline/mobo.py`): constrained multi-objective Bayesian optimization
   (Monte Carlo expected hypervolume improvement) over solidus, yield strength at 1300 °C,
   density and the unstable stacking-fault energy γ_usf (a ductility proxy), keeping only
   compositions with P(split below 550 °C) ≥ 0.9. γ_usf comes from a Δ-learning model:
   rule of mixtures of MACE elemental values plus a Gaussian process trained on MACE
   calculations of 14 alloys (36 random-alloy SQS cells).
5. **Report** (`pipeline/study_results.py`, `pipeline/figures.py`): writes
   [`reports/study_results.md`](reports/study_results.md) and the figures here.

## What the loop achieved

![Prospective prediction error per round](reports/figures/prediction_by_round.png)

Each bar is a genuine forecast: the model saw only earlier rounds. The error does not
fall steadily, because later rounds deliberately probed new regions; what holds is that
it stays roughly 3–20× smaller than the no-model baseline.

| | Solidus (°C) | Density (g/cm³) | Raw material, 2025 ($/kg) | Scheil freezing range (°C) | Composition (at.%) |
|---|---:|---:|---:|---:|---|
| Highest melting (R5-1) | 2822 | 14.93 | 108 | 672 | W35.0 Mo21.4 Ta28.8 Nb8.4 V6.4 |
| Balanced (R5-13) | 2707 | 13.12 | 71 | 623 | W31.9 Mo29.3 Ta10.0 Nb22.9 V5.9 |
| Lightest above 2450 °C (R5-4) | 2499 | 11.85 | 108 | 732 | W11.3 Mo17.2 Ta24.4 Nb35.0 V12.1 |
| Cheapest (T6) | 2688 | 12.70 | 60 | 600 | W32.2 Mo26.9 Ta5.5 Nb30.2 V5.2 |

A smaller Scheil range means less segregation in a casting. Full list:
[`reports/study_results.md`](reports/study_results.md); validation, solidification and
strength checks: [`reports/finalists.md`](reports/finalists.md).

## How they compare with existing high-temperature metals

![Melting point vs density, with EduPack reference materials](reports/figures/ashby_melting_density.png)

Against Ansys Granta EduPack data for pure refractory metals, refractory alloys (TZM,
C-103, Ta-10W) and Ni superalloys, four of the five candidates are calculated to sit in a
gap: hotter than Mo alloys (about 2615 °C) and lighter than Ta alloys (16.5–16.9 g/cm³).
Their calculated solidus is 1160–1560 °C above Inconel 718's melting range, at 1.4–1.8×
its density. The lightest finalist, R5-4, is beaten by Mo and TZM on these two axes alone.
Details and caveats: [`reports/ashby.md`](reports/ashby.md).

## Findings worth knowing

- **Validation and uncertainty in one place** ([`reports/validation.md`](reports/validation.md)).
  Against every measured W-Mo-Ta-Nb-V yield strength, the strength model is within about 11 % at
  room temperature, starts to underpredict from 800 °C, and is 1.3–1.9× too low at
  1200–1600 °C (two alloys, one study). It orders those two alloys correctly at all seven
  test temperatures, so its high-temperature values are rankings, not design numbers. Under Monte Carlo input uncertainty
  the finalist strength order never changes, but a 1 at.% casting-composition scatter reshuffles
  it in 34–57 % of draws; the creep order beyond "R5-1 first, R5-4 last" depends on
  solidus errors of a few tens of degrees. Raw Gaussian-process uncertainties are too narrow;
  calibrated intervals reach nominal coverage. One Thermo-Calc point (T3) looks like a mass-%
  entry error and is flagged for rechecking, not changed; it also inflates the split-temperature
  calibration factor (2.47 with it, 1.33 without). Two of the optimizer's eight proposed alloys
  (BO-1, BO-6) pass the single-phase constraint only with T3 as recorded, so T3 gets rerun first.
- **The solidus surrogate matches a phase diagram not used in training.** Along a Thermo-Calc
  isopleth through R5-1 (V from 7 to 30 %), it is off by 0.9 °C on average. The split temperature
  is weaker: 22 °C off, no better than a straight-line fit, and too low at high V. The pass marks
  were set before the plot was digitised, though it had been seen
  ([`reports/isopleth_check.md`](reports/isopleth_check.md)).

  <img src="reports/figures/isopleth_check.png" alt="Surrogate against the R5-1 isopleth" width="560">

- **The finalists should tolerate small composition errors.** With an assumed 1 at.% random error in
  every element, the surrogate gives each at least a 97 % chance of splitting only below 550 °C; at
  2 at.% the lowest is 91 %. Segregation is not included. V is the element to control: R5-13 has room
  for only about 3 at.% more ([`reports/tolerance.md`](reports/tolerance.md)).
- **High-temperature strength is still unsolved, and two fixes failed.** A third alloy from an
  independent source (laser-clad NbMoTa, about 12 % porous, 1000 °C) is 2.3× stronger than the model says. Another published
  constant does not close the gap, and a model built on how 22 other refractory alloys lose
  strength failed its pre-registered test
  ([`reports/strength_retention.md`](reports/strength_retention.md)).
- **Thermo-Calc agrees with experiments on phases.** All four W-Mo-Ta-Nb-V alloys with
  reported phases (MoNbTaW, NbTaVW, MoNbTaV, WMoTaNbV) are single-phase BCC in experiments,
  and TCHEA6 predicts single-phase BCC for all of them at casting and annealing
  temperatures. It predicts a split into two BCC phases below 664–791 °C for the two
  V-and-Mo alloys, which those experiments could not have seen. Four equiatomic alloys
  cannot show whether it predicts a *failure* correctly.
- **The finalists should segregate less.** Under Scheil (no diffusion in the solid) they
  freeze over 600–732 °C, against 785–844 °C for earlier candidates and equiatomic
  WMoTaNbV. Only liquid and BCC form.
- **Neither strength model is reliable. Thermo-Calc's fails on four alloys; the physics-based
  replacement does better there but fails on nine new ones.**
  Against the four measured room-temperature yield strengths, Thermo-Calc's ranking is
  wrong (Spearman ρ = −0.20): NbTaVW is predicted at 787 MPa against 1530 MPa measured,
  and the others are 209–445 MPa too high. Rerunning with different settings reproduced
  the same values, so this is the model, not the setup. The Maresca–Curtin
  edge-dislocation model, built from elemental lattice parameters and elastic constants
  with nothing fitted to measured data, gets every alloy within about 215 MPa (mean error
  154 vs 455 MPa) and NbTaVW within about 110 MPa at its nominal composition
  ([`reports/strength_model.md`](reports/strength_model.md)). It ranks the finalists
  R5-1 > R5-2 > R5-13 > T6 > R5-4 at 25, 1000 and 1300 °C, though at room temperature their
  155 MPa spread is about the size of the model's error. Four alloys is a small test; the
  NbTaVW value (1530 MPa, as-cast) is now checked against its primary paper, which also
  shows the tested ingot was not equiatomic (at its measured composition the model gives
  about 1260 MPa). **A larger test then failed:** on nine further W-Mo-Ta-Nb-V alloys the mean error
  is 346 MPa, no better than guessing one value for all, so the finalist strength order is weakly
  supported. The project's random forest failed its own test on them too, though its error is lower
  when hot (108 vs 199 MPa error at 1000 °C and up). Retrained on the new data and tested on papers it had
  not seen, it is usable when hot (114 MPa error) and no better than an average at room temperature
  ([`reports/strength_new_data.md`](reports/strength_new_data.md),
  [`reports/strength_refit.md`](reports/strength_refit.md)). A four-agent literature check of the model passed
  ([`docs/research/run-2026-11-13`](docs/research/run-2026-11-13/notes.md)).

  <img src="reports/figures/strength_parity.png" alt="Predicted vs measured yield strength, Thermo-Calc and Maresca-Curtin" width="480">

- **An ML interatomic potential tests the strength model's key assumption.** The
  Maresca–Curtin model takes solute misfit volumes from Vegard's law. Relaxing 35 random
  alloys with the MACE-MPA-0 universal potential shows V expanding these alloys more than
  Vegard predicts, which would cut predicted strength of V-containing alloys by about 20 %.
  Measured lattice parameters of four alloys do not favour the correction, so Vegard stays;
  the finalist ranking is the same either way
  ([`reports/mlip_strength.md`](reports/mlip_strength.md)).
- **Expect brittleness at room temperature; R5-4 is the one to test.** Three cheap
  ductility indicators (Pugh ratio, Cauchy pressure, valence electron concentration) each
  get at least one pure element wrong, so only their direction is used. Inside this
  system all three order the first four measured alloys by compressive fracture strain (2, 2, 12,
  21 %). Across 13 measured alloys only valence electron concentration keeps a strong correlation
  (ρ = −0.81), but it failed a pre-registered test on 82 GE Research alloys that mostly contain Re or Ru. Four finalists sit beyond the two brittle W+Mo alloys on every indicator; R5-4
  (35 % Nb, least W) sits next to the two deformable ones. Nb raises the indicators most and
  W lowers them most, the opposite of strength and solidus
  ([`reports/ductility.md`](reports/ductility.md)).

  <img src="reports/figures/ductility_map.png" alt="Pugh ratio vs VEC for the study alloys, finalists, measured alloys and pure elements" width="520">

- **An ML potential, checked first, resolves R5-4 as less brittle than R5-1.** MACE-MPA-0
  reproduces published DFT stacking-fault and surface energies of the five elements well
  enough to rank (Rice D within 5 % for W, Mo, Nb; V and Ta read low)
  ([`reports/mlip_planar.md`](reports/mlip_planar.md)). On six random-alloy cells each, R5-4's
  mean D is 2.32 against R5-1's 1.76 (Welch p = 0.003), and their stacking-fault energies do
  not overlap (0.91–1.20 vs 1.39–1.74 J/m²). In larger cells (216 atoms, three each) every R5-4
  value is above every R5-1 value (means 2.24 and 1.77), which passed a test set in advance. Both are below the ~3.5 usually taken as
  ductile, as are the published values for MoNbTaW and MoNbTaVW (which MACE reproduces to
  within 8–11 %) ([`reports/mlip_alloy_d.md`](reports/mlip_alloy_d.md)).
- **The optimizer finds a batch worth calculating.** The proposed eight compositions raise
  the normalised hypervolume of the 28-alloy front from 0.223 to 0.272 (+0.049), against
  +0.013 ± 0.005 for a random feasible batch. The γ_usf surrogate's leave-one-out error is
  0.068 J/m² (rule of mixtures alone: 0.205); on ten proposals it had not seen, MACE gave an
  error of 0.090 J/m², with 9 of 10 within 2σ. Predicted γ_usf also tracks measured room-temperature
  strain (ρ = −0.66, 13 alloys). **Six of the eight add nothing without the strength model**, which
  failed on new alloys, so a second batch, BO-11 to BO-18, was chosen without it. MACE then agreed
  with its predicted γ_usf to 0.038 J/m² on average
  ([`reports/mobo_robust.md`](reports/mobo_robust.md)). Solidus and γ_usf correlate
  (ρ = 0.79): melting point and ductility pull against each other
  ([`reports/mobo.md`](reports/mobo.md), batch in `data/rounds/mobo_proposal.csv`).

  <img src="reports/figures/mobo_front.png" alt="Multi-objective front and proposed batch" width="560">

- **Creep resistance follows the solidus.** A power-law creep model (activation energy
  Q = 17·R·Tm after Cahoon & Sherby 1992, rule-of-mixtures shear modulus) ranks the finalists
  R5-1 > R5-2 > R5-13 > T6 > R5-4 at 1300 °C, with R5-4 creeping about 100× faster than
  R5-1. The ranking tracks the solidus (ρ = 0.98) and holds for stress exponents 1–5; with
  the solidus uncertainty included, it reduces to three groups: R5-1, then R5-2 / R5-13 / T6,
  then R5-4 ([`reports/creep.md`](reports/creep.md)).
- **One ML-potential check failed, and the project stopped there.** MACE vacancy formation
  energies missed DFT by up to 0.68 eV (V), above a pass bar fixed before computing, and the
  errors run in opposite directions for W/Mo and Ta/Nb. So MACE is not used for defect
  energies, and creep keeps the solidus-based Q ([`reports/mlip_vacancy.md`](reports/mlip_vacancy.md)).
- **Oxidation is the biggest gap for real use.** An independently fact-checked and audited
  literature run ([`docs/research/run-2026-12-19`](docs/research/run-2026-12-19/notes.md))
  finds that V, Mo and W all form volatile oxides, that WMoTaNb with V or Ti oxidised to
  completion at 1000 °C in dry air, and that the protective scales reported so far are
  CrTaO4-based, needing Cr together with Ta (in alloys that also contain Ti and Al or Si). The finalists contain neither Cr nor Si, so they would
  need a coating in air. The same run found the only W-Mo-Ta-Nb-V creep study (VNbMoTaW),
  which measured a stress exponent near 1 at 130–390 MPa, so n = 1 is now in the creep
  sensitivity check.

- **The cross-family ML classifier ties the textbook rules.** Under cross-validation
  grouped by chemical system, the Random Forest and the empirical δ/Ω/VEC rules both reach
  balanced accuracy 0.812 (AUC 0.89 for the forest). Within W-Mo-Ta-Nb-V its ranking
  agrees only weakly with Thermo-Calc (Spearman ρ = −0.37 against split temperature,
  n = 50). That is why the loop switched to a surrogate trained on Thermo-Calc itself.
- **The surrogate caught data-entry errors.** Two batches came back hundreds of degrees
  off prediction in one direction. Testing alternatives showed one batch was entered as
  mass % instead of mole %, and another was shifted one element over; both were confirmed
  and the runs kept at the compositions actually calculated (`data/rounds/`). `hea check-run`
  now makes that check right after each run; on past runs it identified 10 of 11 entry errors, with
  1 false alarm in 44.
- **Composition pattern.** Single-phase alloys average 9.6 at.% V against 23.1 % for those
  that split, and contain more W and Ta. This is a pattern in these calculations, not a
  tested rule. The surrogate's slopes agree: +1 at.% V lowers the solidus by 18 °C and
  raises the split temperature by 9 °C ([`reports/sensitivity.md`](reports/sensitivity.md)).
  The phase diagram through the highest-melting alloy shows the same thing directly:
  with W as balance, it stays single-phase down to 500 °C only up to about 11 % V.

  <img src="data/calphad/hea_R5-1_isopleth.png" alt="Isopleth through R5-1, V 0-30 mol%" width="560">
- **Cost and supply risk.** At 2025 raw-material prices, Ta content explains 98 % of the
  cost spread between single-phase alloys; at the October 2026 tungsten price the
  low-W finalist becomes the cheapest. Every alloy in the family contains four
  EU-critical raw materials (W, Ta, Nb, V) ([`reports/cost_supply.md`](reports/cost_supply.md)).

## Limitations

- **Calculated, not measured.** Every result is a TCHEA6 calculation. The phase
  predictions agree with the four experimental alloys above, but none of the finalists
  has been made.
- **Strength is the weakest property.** The physics-based model was within about 215 MPa on four
  as-cast alloys at room temperature, but missed nine new ones by 346 MPa on average (up to 561).
  When hot it is usually too low (1.3–1.9× on two alloys at 1200–1600 °C), though three new alloys came out
  too strong at 1300 °C, where its ranking is poor. It covers edge
  dislocations only, and a 2024 study finds screw dislocations rate-controlling at room
  temperature in VNbMoTaW, so the room-temperature agreement does not show the mechanism
  is right. The ML strength model has a 196 MPa error on unseen alloy families, but 278 MPa
  on the nine new alloys at room temperature; Thermo-Calc's model failed validation.
- **Cost** uses 2025 raw-material prices (ore, oxide, ferroalloy), not high-purity metal,
  and tungsten's price moved several-fold during 2026.
- **Density** is a rule-of-mixtures estimate (median error 0.3 % on 31 measured alloys).
- **Ductility** is screened only with rule-of-mixtures indicators whose absolute cut-offs
  fail on the pure elements; it gives a ranking and a direction, not a prediction.
- **Creep** is ranked with a power-law model whose diffusion term depends only on the solidus;
  it gives relative creep strength, not creep rates or rupture lives, and its
  activation energy is 3–26 % above that measured in the only creep study in this family (VNbMoTaW).
- **ML-potential results** (stacking-fault energies, D) come from MACE-MPA-0 on small
  random-alloy cells; single cells scatter by about ±0.1 J/m², and V and Ta are biased low.
  MACE failed the vacancy-energy check and is not used for defects.
- **Oxidation** is reviewed from the literature only; the alloys' own oxidation is not
  modelled. **Processing** is not assessed.
- **Selection bias:** 28 of 50 single-phase reflects targeted sampling, not how common
  single-phase alloys are in the system.

## Install and use as a package

```bash
# predictions only, no clone needed
pip install git+https://github.com/SeanMA668/hea-alloy-property-pipeline

# everything, from a clone
pip install -r requirements.txt && pip install --no-deps -e .   # adds the `hea` command
hea predict W=35 Mo=21.4 Ta=28.8 Nb=8.4 V=6.4                   # every modelled property, as JSON
hea list                                                        # one subcommand per script below
make reports                                                    # rebuild all reports from committed data
```

From Python: `from pipeline.api import predict`. Quickstart, API reference and a model
card per model (inputs, validation, limitations) are in [`docs/`](docs/index.md)
(`mkdocs serve` to browse, or online at
https://seanma668.github.io/hea-alloy-property-pipeline/docs/ after the next deploy); changes are in [`CHANGELOG.md`](CHANGELOG.md).

## Reproduce

```bash
git clone https://github.com/SeanMA668/hea-alloy-property-pipeline.git
cd hea-alloy-property-pipeline
pip install -r requirements.txt

export MP_API_KEY=...            # optional; adds Materials Project structures to the report
python -m pipeline.hea_model     # screen + classifier        -> reports/results.md
python -m pipeline.hea_properties # density + strength         -> reports/properties_results.md
python -m pipeline.calphad_summary # first five alloys + Scheil -> reports/calphad_results.md
python -m pipeline.calphad_vs_ml # collect Thermo-Calc runs    -> data/calphad/calphad_vs_ml.csv
python -m pipeline.study_results # study summary              -> reports/study_results.md
python -m pipeline.figures       # README figures             -> reports/figures/
python -m pipeline.sensitivity   # composition sensitivity    -> reports/sensitivity.md
python -m pipeline.cost_supply   # cost + supply risk         -> reports/cost_supply.md
python -m pipeline.finalists     # validation, Scheil, strength -> reports/finalists.md
python -m pipeline.ashby         # EduPack comparison chart -> reports/ashby.md
python -m pipeline.strength_model # physics-based strength   -> reports/strength_model.md
python -m pipeline.mlip_strength  # Vegard check with an ML potential -> reports/mlip_strength.md
python -m pipeline.ductility     # ductility indicators         -> reports/ductility.md
python -m pipeline.creep         # power-law creep ranking       -> reports/creep.md
python -m pipeline.mobo          # multi-objective Bayesian optimization -> reports/mobo.md
python -m pipeline.mlip_planar   # ML-potential check for D (--compute needs mace-torch, atomman) -> reports/mlip_planar.md
python -m pipeline.mlip_alloy_d  # alloy D and γ_usf on SQS cells (--compute needs [mlip]) -> reports/mlip_alloy_d.md
python -m pipeline.mlip_vacancy  # vacancy-energy check (--pure needs [mlip])   -> reports/mlip_vacancy.md
python -m pipeline.validation    # validation and uncertainty  -> reports/validation.md
python -m pipeline.benchmark_search # search-strategy benchmark -> reports/search_benchmark.md
python -m pipeline.isopleth_check # surrogate vs an unseen phase diagram -> reports/isopleth_check.md
python -m pipeline.tolerance     # casting tolerance of the finalists -> reports/tolerance.md
python -m pipeline.mobo_robust   # batch without the strength objective -> reports/mobo_robust.md
python -m pipeline.strength_new_data # strength model on nine unseen alloys (failed) -> reports/strength_new_data.md
python -m pipeline.strength_retention # high-T strength test (failed) -> reports/strength_retention.md
python -m pipeline.dashboard     # browser explorer data       -> site/data.json
pytest                           # tests
```

To run another round: `python -m pipeline.study_design --batch 8` writes the next
compositions to `data/rounds/`. Calculate them in Thermo-Calc (mole %, W as balance,
500–3000 °C), save the tables as `data/calphad/hea_<ID>.csv`, check each with
`hea check-run <ID>`, then run `hea reports`. The next planned session, including the
optimizer's batch, is in [`reports/run_plan.md`](reports/run_plan.md).
Thermo-Calc and the TCHEA6 database need their own licence. ML-potential steps need the
`[mlip]` extra (mace-torch, atomman, icet, ase) and take about 7 minutes per cell on 2 cores.

## Repository layout

```
pipeline/   all code; run as python -m pipeline.<script>
data/       MPEA dataset, Thermo-Calc exports (data/calphad/), batch files (data/rounds/)
reports/    generated reports and figures
tests/      pytest suite, 186 tests (runs without Thermo-Calc, MACE or an API key)
docs/       user docs and model cards (mkdocs.yml); literature runs, each fact-checked and audited (docs/research/)
site/       browser explorer, deployed to GitHub Pages
```

## Credits

Built by [SeanMA668](https://github.com/SeanMA668). Code was written with an AI coding assistant (Claude);
the Thermo-Calc calculations, study design decisions and review are mine. Training data:
Borg et al., "Expanded dataset of mechanical properties and observed phases of
multi-principal element alloys", *Sci. Data* 7, 430 (2020), Apache-2.0
(`data/LICENSE-MPEA_dataset`).
