# Model cards

One page per model: what goes in, what comes out, how it was validated (numbers copied
from the reports, not recomputed here), and where it should not be trusted.

| Model | Output | Validated against | Card |
|---|---|---|---|
| Gaussian-process surrogates | solidus, two-BCC split temperature, P(single phase) | Thermo-Calc, leave-one-out and prospective per round | [surrogates](surrogates.md) |
| Maresca-Curtin edge model | yield strength vs temperature | good on 4 measured alloys, failed on 9 unseen ones | [strength](strength.md) |
| Pugh / Cauchy / VEC | ductility indicators | 5 pure metals, 4 measured alloys, MPEA dataset | [ductility](ductility.md) |
| Rule of mixtures + GP (Δ-learning) | γ_usf (110)[111] | MACE SQS calculations, leave-one-out | [γ_usf](gamma_usf.md) |
| Power-law creep | creep strength relative to R5-1 | not validated (no creep data); sensitivity only | [creep](creep.md) |
| Rule of mixtures | density, cost, supply risk | 31 measured densities | [density and cost](density_cost.md) |
| Random Forest | P(single-phase BCC), cross-family | MPEA dataset, grouped CV | [phase screen](phase_screen.md) |

All of them share one scope limit: **W-Mo-Ta-Nb-V only**, single-phase BCC assumed for the
mechanical models, and no microstructure, interstitials or processing.
