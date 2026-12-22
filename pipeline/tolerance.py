#!/usr/bin/env python3
"""
tolerance.py - How far can a finalist's composition drift before it stops being single-phase?

Two views, both from the split-temperature surrogate (active_learning.py):
  - random casting scatter: independent normal errors of 0.5, 1 and 2 at.% per element,
    renormalised (as uncertainty.sample_compositions), combined with the surrogate's calibrated
    uncertainty; gives the chance that the split stays below 550 C;
  - one element at a time: how much more of it (taken from the others in proportion) before the
    predicted split passes 550 C.
A screening estimate for planning Thermo-Calc or casting trials, not a specification.

Writes reports/tolerance.md and data/calphad/tolerance.csv. Usage: python -m pipeline.tolerance
"""
from __future__ import annotations

import warnings

import numpy as np
import pandas as pd
from scipy.stats import norm

from pipeline import active_learning as al
from pipeline import paths as P
from pipeline import uncertainty as U
from pipeline.sensitivity import perturb

SCATTER = (0.5, 1.0, 2.0)
MAX_EXTRA = 20.0
N = 4000


def split_model(seed: int = 0, drop=()):
    d = pd.read_csv(P.COMPARISON)
    d = d[~d["alloy"].isin(drop)]
    X, y = d[al.ELS].to_numpy(float) / 100, d["split_C"].to_numpy()
    return al.gp(seed).fit(X, y), al.loo(X, y, seed)["calib"]


def chance_ok(model, calib: float, comp_pct: np.ndarray, sd: float, seed: int = 0) -> float:
    rng = np.random.default_rng(seed)
    X = U.sample_compositions(comp_pct[None], N, rng, sd)[:, 0] if sd else comp_pct[None] / comp_pct.sum()
    mu, s = model.predict(X, return_std=True)
    return float(norm.cdf((al.SPLIT_GOAL - mu) / np.maximum(s * calib, 1e-6)).mean())


def room(model, comp_pct: np.ndarray, j: int) -> float:
    """Extra at.% of element j until the predicted split passes 550 C (inf if beyond MAX_EXTRA)."""
    x = comp_pct[None] / comp_pct.sum()
    steps = np.arange(0.0, MAX_EXTRA + 0.25, 0.25)
    mu = model.predict(np.vstack([perturb(x, j, s / 100) for s in steps]))
    over = np.where(mu > al.SPLIT_GOAL)[0]
    return float(steps[over[0]]) if len(over) else float("inf")


def cases() -> dict[str, pd.DataFrame]:
    return {"T3 as recorded": table(), "without T3": table(("T3",))}


def table(drop=()) -> pd.DataFrame:
    warnings.filterwarnings("ignore")
    model, calib = split_model(drop=drop)
    f = U.finalists()
    rows = []
    for a, r in f.iterrows():
        c = r[al.ELS].to_numpy(float)
        rows.append({"alloy": a, "p_nominal": chance_ok(model, calib, c, 0.0),
                     **{f"p_sd{s:g}": chance_ok(model, calib, c, s) for s in SCATTER},
                     **{f"room_{e}": room(model, c, j) for j, e in enumerate(al.ELS)}})
    return pd.DataFrame(rows)


def lower(c: dict[str, pd.DataFrame]) -> pd.DataFrame:
    """The less favourable of the cases, cell by cell."""
    a, b = (x.set_index("alloy") for x in c.values())
    return np.minimum(a, b).reset_index()


def report(t: pd.DataFrame) -> str:
    f = lambda v: f"> {MAX_EXTRA:.0f}" if np.isinf(v) else f"{v:.0f}"
    worst = t.loc[t["p_sd2"].idxmin()]
    low_v = t.loc[t["room_V"].idxmin()]
    L = ["# How accurately must a finalist be cast?\n".replace("\\\n", ""),
         f"With 1 at.% random scatter in every element, every finalist keeps a {np.floor(100 * t['p_sd1'].min()):.0f} % or better "
         f"chance of splitting only below {al.SPLIT_GOAL:.0f} °C. At 2 at.% the lowest is {worst.alloy}, at "
         f"{100 * worst.p_sd2:.0f} %. These scatter levels are assumptions, not measured casting data.\n",
         "Code: `pipeline/tolerance.py`. Uses the split-temperature surrogate with its calibrated uncertainty; the "
         "surrogate was off by about 20 °C on the one phase diagram it was checked against (`isopleth_check.md`). Everything is computed twice, "
         "with the suspect point T3 and without it, and **the less favourable value is shown**.\n",
         "## Chance of meeting the limit\n",
         "| Alloy | As designed | ±0.5 at.% | ±1 at.% | ±2 at.% |", "|---|---:|---:|---:|---:|"]
    for r in t.itertuples():
        L.append(f"| {r.alloy} | {100 * r.p_nominal:.0f} % | {100 * t.loc[r.Index, 'p_sd0.5']:.0f} % | "
                 f"{100 * r.p_sd1:.0f} % | {100 * r.p_sd2:.0f} % |")
    L += ["", "± is one standard deviation per element, after which the total is brought back to 100 %.\n",
          "## Room for each element\n",
          f"Extra at.% of one element (the others reduced in proportion) before the predicted split passes "
          f"{al.SPLIT_GOAL:.0f} °C:\n",
          "| Alloy | W | Mo | Ta | Nb | V |", "|---|---:|---:|---:|---:|---:|"]
    for r in t.itertuples():
        L.append(f"| {r.alloy} | " + " | ".join(f(getattr(r, f"room_{e}")) for e in al.ELS) + " |")
    L += ["", f"The tightest V margin is {low_v.alloy}, {f(low_v.room_V)} at.%.\n",
          "## Limits\n",
          "- Surrogate predictions, not Thermo-Calc runs. Large excursions leave the region the surrogate knows.",
          "- Random scatter around the target only. Casting segregation inside a grain is much larger (see the Scheil "
          "ranges in `finalists.md`) and is a different question.",
          "- T3 matters most for Mo: without it the Mo margins are much smaller. Rerun this after T3 is settled.",
          f"- Thermo-Calc finds no split above 500 °C for any finalist; the {al.SPLIT_GOAL:.0f} °C limit is the "
          "optimizer's.\n"]
    return "\n".join(L)


def main() -> None:
    c = cases()
    pd.concat([t.assign(training=k) for k, t in c.items()]).to_csv(P.CALPHAD / "tolerance.csv", index=False)
    txt = report(lower(c))
    (P.REPORTS / "tolerance.md").write_text(txt)
    print(txt)


if __name__ == "__main__":
    main()
