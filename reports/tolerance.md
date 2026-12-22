# How accurately must a finalist be cast?

With 1 at.% random scatter in every element, every finalist keeps a 97 % or better chance of splitting only below 550 °C. At 2 at.% the lowest is R5-4, at 91 %. These scatter levels are assumptions, not measured casting data.

Code: `pipeline/tolerance.py`. Uses the split-temperature surrogate with its calibrated uncertainty; the surrogate was off by about 20 °C on the one phase diagram it was checked against (`isopleth_check.md`). Everything is computed twice, with the suspect point T3 and without it, and **the less favourable value is shown**.

## Chance of meeting the limit

| Alloy | As designed | ±0.5 at.% | ±1 at.% | ±2 at.% |
|---|---:|---:|---:|---:|
| R5-1 | 100 % | 100 % | 100 % | 97 % |
| R5-2 | 100 % | 100 % | 99 % | 96 % |
| R5-13 | 100 % | 100 % | 99 % | 91 % |
| T6 | 100 % | 100 % | 99 % | 94 % |
| R5-4 | 99 % | 99 % | 98 % | 91 % |

± is one standard deviation per element, after which the total is brought back to 100 %.

## Room for each element

Extra at.% of one element (the others reduced in proportion) before the predicted split passes 550 °C:

| Alloy | W | Mo | Ta | Nb | V |
|---|---:|---:|---:|---:|---:|
| R5-1 | > 20 | 16 | > 20 | > 20 | 9 |
| R5-2 | > 20 | 14 | > 20 | > 20 | 6 |
| R5-13 | > 20 | 8 | > 20 | > 20 | 3 |
| T6 | > 20 | 12 | > 20 | > 20 | 4 |
| R5-4 | > 20 | 6 | > 20 | > 20 | 4 |

The tightest V margin is R5-13, 3 at.%.

## Limits

- Surrogate predictions, not Thermo-Calc runs. Large excursions leave the region the surrogate knows.
- Random scatter around the target only. Casting segregation inside a grain is much larger (see the Scheil ranges in `finalists.md`) and is a different question.
- T3 matters most for Mo: without it the Mo margins are much smaller. Rerun this after T3 is settled.
- Thermo-Calc finds no split above 500 °C for any finalist; the 550 °C limit is the optimizer's.
