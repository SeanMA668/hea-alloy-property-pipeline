# Phase screen: Random Forest P(single-phase BCC)

**Code:** `pipeline/hea_model.py`. **Reports:** `reports/results.md`,
`reports/calphad_vs_ml.md`. Not part of `api.predict`: within W-Mo-Ta-Nb-V the
Thermo-Calc-trained surrogates replace it.

## What it predicts
Probability that an alloy is single-phase BCC, from δ, ΔHmix (Miedema), VEC, ΔSmix and Tm,
trained on the MPEA experimental dataset (Borg et al., *Sci. Data* 2020, 1,545 entries).

## Validation (from the reports)
5-fold cross-validation grouped by chemical system: balanced accuracy 0.812 and ROC AUC
0.890, against 0.812 for the empirical δ/Ω/VEC rules. Within W-Mo-Ta-Nb-V its ranking agrees
only weakly with Thermo-Calc (Spearman ρ = −0.37 against split temperature, n = 50).

## Limitations
Cross-family model: useful for ranking across chemistries, not for choosing within this
one. That is why the design loop switched to surrogates trained on Thermo-Calc.
