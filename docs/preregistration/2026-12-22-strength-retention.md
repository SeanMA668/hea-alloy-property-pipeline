# Pre-registration: high-temperature strength from other alloys' strength retention

Written and committed 2026-12-22, before the model was fitted or scored. Known at this point: the
list of alloys and test temperatures in the MPEA dataset, and the in-system measurements and
Maresca-Curtin errors already in `reports/validation.md`. Not looked at: any retention value or
fit for the other alloys.

## Question
The Maresca-Curtin (MC) model is about right at room temperature and 1.3-1.9x too low at
1200-1600 C. Does the measured fading of strength in OTHER refractory BCC alloys, scaled by
melting point, predict the two W-Mo-Ta-Nb-V alloys better?

## Model
sigma(T) = sigma_MC(25 C) * R, with ln R = -(theta/theta0)^m and
theta = (T - 298.15 K) / (Tm - 298.15 K). Tm is the mole-fraction average of elemental melting
points (K). Two fitted numbers, theta0 and m, by least squares on ln R. No other form will be tried
for this test.

## Training data
MPEA dataset; only Ti, Zr, Hf, V, Nb, Ta, Cr, Mo, W, Re; compression; microstructure "BCC"; repeated
quotations removed (`hea_properties.strength_rows`). An alloy needs a 15-30 C value and at least one
value at 600 C or above from the same source. **Every alloy made only of W, Mo, Ta, Nb, V is
excluded from training.** R = sigma(T) / sigma(room temperature), same source.

## Test 1, transfer to the two in-system alloys (12 hot points, Senkov et al. 2011)
Prediction uses MC at 25 C, never the measured room-temperature value.
- PASS needs all of:
  (a) mean absolute error at 1200-1600 C <= 89 MPa (half of MC's 178);
  (b) mean absolute error at 600-1000 C <= 100 MPa (MC's own);
  (c) WMoTaNbV predicted stronger than MoNbTaW at all six hot temperatures.

## Test 2, leave-one-alloy-out on the training alloys
- PASS needs both:
  (d) RMS error of ln R <= 0.35;
  (e) lower error than the same law in plain temperature (theta replaced by (T - 298.15)/1000 K),
      which shows that scaling by melting point carries information.

## What follows
- Both pass: offer it as the recommended estimate of absolute strength above 600 C, beside MC. The
  optimizer keeps MC until the owner decides.
- Test 1 passes, Test 2 fails, or the reverse: report as partial; not recommended.
- Test 1 fails: report the failure; nothing changes.
- If literature values for further W-Mo-Ta-Nb-V alloys turn up in run-2026-12-22, they are scored
  separately with the same fitted numbers, and reported whatever they show.
