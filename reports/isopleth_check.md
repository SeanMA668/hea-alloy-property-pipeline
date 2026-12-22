# Surrogate against a Thermo-Calc phase diagram not used in training

**Passed all four pre-registered checks.** Along the line through R5-1 with V from 7 to 30 %, the surrogate is off by 0.9 °C on the solidus and 22 °C on the split temperature, on average. The solidus result is strong; the split result is not, because a straight-line fit does as well.

Code: `pipeline/isopleth_check.py`. Pass marks: `docs/preregistration/2026-12-22-isopleth.md`. The diagram (`data/calphad/hea_R5-1_isopleth.png`, TCHEA6; Mo 21.4, Ta 28.8, Nb 8.4, W as balance) was never used to train a model, but it had been seen by eye before the pass marks were set (the split reaches 500 °C near 11 % V), so the last check was partly informed. Values were read off the image every 1 % V (24 scored points); one pixel is 2.6 °C.

| Check | Needed | Got | |
|---|---:|---:|---|
| Reading the plot: solidus at R5-1 | within 10 °C | +1.5 °C | pass |
| Solidus, mean error | ≤ 28 °C | 0.9 °C | pass |
| Split temperature, mean error | ≤ 37 °C | 22 °C (largest 42) | pass |
| V content where the split passes 550 °C | within 3 % | 14.5 % vs 13.7 % | pass |

![Isopleth check](figures/isopleth_check.png)

The grey band (V below 7 %) is outside the 5–35 % range the surrogate is meant for, or next to R5-1 itself, and is not scored.

## How hard was this test?

Not very, for the split temperature. A straight-line fit to the same training alloys, added after the result was known, would also pass checks 2 to 4:

| | Surrogate | Straight line |
|---|---:|---:|
| Solidus, mean error | 0.9 °C | 4.9 °C |
| Split temperature, mean error | 22 °C | 19 °C |
| V where the split passes 550 °C (diagram: 13.7 %) | 14.5 % | 12.9 % |

So this diagram supports the solidus surrogate, and shows no advantage of the split surrogate over a straight line. The surrogate's split is also too low at every point from V = 13 % up, by up to 42 °C. That is the optimistic direction.

## What this says about T3: nothing reliable

Leaving out T3 lowers the split error from 22 to 14 °C on this diagram. The solidus error hardly changes (0.9 and 0.7 °C). But leaving out any of 4 other alloys lowers the split error more (for example #2, to 8 °C), and nobody suspects those. The pre-registration expected this comparison to be evidence about T3; it is not. The case against T3 rests on `validation.md`.

## Limits

- One line through composition space, with Mo, Ta and Nb fixed. It starts at a training alloy (R5-1).
- It tests agreement with Thermo-Calc, not with experiment.
- The surrogate rises too slowly with V: it is 42 °C too low at worst, so it is slightly optimistic about high-V alloys.
- First reading corrected: at V = 26 % the program picked up the line samples in the plot's legend box and returned a split at 1883 °C. The legend is now masked. No other point and no pass mark changed.
