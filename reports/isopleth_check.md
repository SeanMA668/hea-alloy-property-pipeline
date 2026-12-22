# Surrogate against a Thermo-Calc phase diagram it never saw

**Passed all four pre-registered checks.** Along the line through R5-1 with V from 7 to 30 %, the surrogate is off by 0.9 °C on the solidus and 22 °C on the split temperature, on average.

Code: `pipeline/isopleth_check.py`. Pass marks: `docs/preregistration/2026-12-22-isopleth.md`. The diagram (`data/calphad/hea_R5-1_isopleth.png`, TCHEA6; Mo 21.4, Ta 28.8, Nb 8.4, W as balance) was never used to train a model. Values were read off the image every 1 % V (24 scored points); one pixel is 2.6 °C.

| Check | Needed | Got | |
|---|---:|---:|---|
| Reading the plot: solidus at R5-1 | within 10 °C | +1.5 °C | pass |
| Solidus, mean error | ≤ 28 °C | 0.9 °C | pass |
| Split temperature, mean error | ≤ 37 °C | 22 °C (largest 42) | pass |
| V content where the split passes 550 °C | within 3 % | 14.5 % vs 13.7 % | pass |

![Isopleth check](figures/isopleth_check.png)

The grey band (V below 7 %) is outside the 5–35 % range the surrogate is meant for, or next to R5-1 itself, and is not scored.

## What this says about T3

Leaving out T3 lowers the split error from 22 to 14 °C on this diagram. The solidus error hardly changes (0.9 and 0.7 °C). This supports T3 being wrong as recorded, from data that has nothing to do with T3, but it is not proof.

## Limits

- One line through composition space, with Mo, Ta and Nb fixed. It starts at a training alloy (R5-1).
- It tests agreement with Thermo-Calc, not with experiment.
- The surrogate rises too slowly with V: it is 42 °C too low at worst, so it is slightly optimistic about high-V alloys.
- First reading corrected: at V = 26 % the program picked up the line samples in the plot's legend box and returned a split at 1883 °C. The legend is now masked. No other point and no pass mark changed.
