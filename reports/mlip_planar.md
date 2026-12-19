# Can the ML potential compute the ductility parameter D?

Code: `pipeline/mlip_planar.py`. Potential: MACE-MPA-0 (medium), the same one used in `mlip_strength.md`. Slabs built with atomman (NIST); D = γ_surf(110) / γ_usf(110)[111].

References (DFT, VASP-PAW, GGA): γ_usf from Xu, Su, Smith & Beyerlein, *J. Mech. Phys. Solids* 141 (2020) 104017, Table 4; γ_surf from Lee et al., "The surface energy and stress of metals", Tables 2–4.

Method as in those papers: lattice parameter relaxed with the potential; stacking fault shifted along ½[1̄11] on (110) in steps of 0.05 b, atoms relaxed only normal to the plane, maximum taken as γ_usf (always at ½ b); surfaces from symmetric slabs (≥ 30 Å thick, 12 Å vacuum), positions relaxed. Thickening the slabs to 45 Å changed nothing at three decimals (checked for V and W).

## Results (J/m²)

| Element | γ_usf MACE | DFT | error | γ_surf(110) MACE | DFT | error | γ_surf(100) error | D MACE | D DFT | error |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| W | 1.703 | 1.773 | -4 % | 3.26 | 3.28 | 0 % | +1 % | 1.92 | 1.85 | +4 % |
| Mo | 1.477 | 1.443 | +2 % | 2.76 | 2.73 | +1 % | +3 % | 1.87 | 1.89 | -1 % |
| Ta | 0.778 | 0.724 | +7 % | 2.21 | 2.37 | -7 % | -1 % | 2.84 | 3.27 | -13 % |
| Nb | 0.695 | 0.677 | +3 % | 2.05 | 2.06 | 0 % | -6 % | 2.96 | 3.04 | -3 % |
| V | 0.881 | 0.701 | +26 % | 2.50 | 2.41 | +4 % | +14 % | 2.84 | 3.44 | -18 % |

## Reading

- **W, Mo and Nb pass**: D within 5 % of DFT (W, Mo, Nb), with both energies within about 4 % except Nb(100) (−6 %).
- **V fails on the stacking fault**: γ_usf is 26 % too high, so D is 18 % too low. Its surface energies are also high, (100) by 14 %. **Ta is borderline**: γ_usf +7 % and γ_surf(110) −7 % compound to D −13 %.
- **The split that matters survives**: MACE puts W and Mo at D ≈ 1.9 and Ta, Nb, V at 2.8–3.0, against 1.85–1.89 and 3.04–3.44 from DFT. Within the group-V metals the order is wrong (DFT: V > Ta > Nb; MACE: Nb > V ≈ Ta).
- **Bias direction for alloys**: the errors push D down for V and Ta, so MACE alloy D values should read low (pessimistic) in proportion to V and Ta content. That matters most for R5-4 (12 % V, 24 % Ta), the finalist the ductility screen flagged as worth testing.
- **The 3.5 threshold is not sharp either**: even DFT puts the ductile pure metals Nb, Ta and V at D = 3.0–3.4, below the 3.5 cut-off used for alloys. D is safer used as a relative ranking, as in `ductility.md`.

## Verdict

MACE-MPA-0 is good enough to rank alloys by D if the V and Ta bias is reported with the result, and not good enough to quote absolute D values. Next step: SQS cells (icet) for R5-1 and R5-4, with the same calculations, plus MoNbTaW and MoNbTaVW as checks against the D values Hu et al. (2021) list for them (2.11 and 2.28, from their DFT-trained model).
