# Ductility parameter D for alloys (MACE-MPA-0, icet SQS)

Code: `pipeline/mlip_alloy_d.py`. One special quasirandom structure (icet) per alloy, 2x2 in-plane (110) cells, about 24 Å thick; one fault position. Pure-element check in `mlip_planar.md`: MACE D within 5 % of DFT for W, Mo, Nb; 13 % low for Ta, 18 % low for V.

| Alloy | Atoms | a (Å) | γ_surf(110) (J/m²) | γ_usf(110) (J/m²) | D (MACE) | D published |
|---|---:|---:|---:|---:|---:|---:|
| MoNbTaW | 96 | 3.236 | 2.82 | 1.40 | 2.01 | 2.11 |
| R5-4 | 96 | 3.237 | 2.40 | 0.98 | 2.45 |  |
| R5-1 | 96 | 3.213 | 2.77 | 1.52 | 1.82 |  |

Published values: Hu et al., *Acta Mater.* 210 (2021) 116800, Table C.1 (model trained on SQS DFT).

## Reading

- **Check passes**: MoNbTaW comes out at D = 2.01 against 2.11 published (−5 %), the same agreement as W, Mo and Nb on their own.
- **R5-4 has a higher D than R5-1 (2.45 vs 1.82)**, which agrees with the ductility screen's ranking (ductility.md). The difference comes mostly from the stacking-fault energy (0.98 vs 1.52 J/m²): R5-4's Nb and V make slip easier to start. MACE reads V and Ta low, and R5-4 has 12 % V and 24 % Ta, so its true D is probably a little higher still.
- **Neither reaches the ductile range** (about 3.5 for alloys; 3.0–3.4 for the ductile pure metals by DFT). R5-1 sits below MoNbTaW, which fails at 2 % compressive strain; R5-4 sits above it and above MoNbTaVW (2.28).
- **Limits**: one SQS and one fault plane per alloy; scatter between random configurations is not sampled, so differences under about 0.2 should not be trusted.
