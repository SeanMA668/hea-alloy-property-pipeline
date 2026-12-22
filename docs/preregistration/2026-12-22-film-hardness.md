# Pre-registration: composition trends against film nanohardness

Written, committed and pushed 2026-12-22 before any hardness or film modulus was read (compositions
and methods were listed with the values hidden).

## Data
From github.com/amkrajewski/ULTERA-contribute-amkrajewski. Sputtered films, each set from one paper:
- set A: 311 Mo-Nb-Ta-W compositions, doi 10.1007/s44210-022-00007-3;
- set B: 28 Mo-Nb-Ta-V-W compositions, doi 10.1016/j.jmrt.2025.02.011.
Each point has a nanohardness and a reduced modulus. One laboratory and one method per set, so
differences between points come mostly from composition. Films have very small grains, which add
hardness, so only trends are tested, not values.

## Tested, with nothing refitted
- strength at 25 C from the Maresca-Curtin model (MC) against nanohardness;
- rule-of-mixtures reduced modulus (Hill average; diamond tip, 1141 GPa, 0.07) against measured.

MC follows composition if both hold: (a) Spearman >= 0.50 in set A; (b) Spearman >= 0.50 in set B.
The moduli follow composition if (c) Spearman >= 0.50 in set A.

Also reported, not scored: the random forest; the best single element as a baseline; whether the
low-V, W-rich corner behaves differently.
