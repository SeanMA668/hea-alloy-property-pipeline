#!/usr/bin/env python3
"""
isopleth_check.py - Test the surrogates on a Thermo-Calc phase diagram they never saw.

data/calphad/hea_R5-1_isopleth.png is a TCHEA6 isopleth at Mo 21.4, Ta 28.8, Nb 8.4 mol% with
V 0-30 % and W as balance. Its solidus and split-temperature curves are read off the image and
compared with the Gaussian processes of active_learning.py. Pass marks were fixed in
docs/preregistration/2026-12-22-isopleth.md before the plot was digitised.

Writes data/validation/isopleth_R5-1.csv, reports/isopleth_check.md and
reports/figures/isopleth_check.png.
Usage: python -m pipeline.isopleth_check
"""
from __future__ import annotations

import warnings

import numpy as np
import pandas as pd

from pipeline import active_learning as al
from pipeline import paths as P
from pipeline.run_plan import corrected_table

IMAGE = P.CALPHAD / "hea_R5-1_isopleth.png"
FIXED = {"Mo": 21.4, "Ta": 28.8, "Nb": 8.4}
# pixel centres of the plot frame (left, right, 3500 C, 500 C)
X0, X30, Y3500, Y500 = 204.5, 2268.5, 56.5, 1206.5
LEGEND = np.s_[60:220, 1945:2262]            # the legend box holds coloured line samples
LIMITS = {"a": 10.0, "b": 28.0, "c": 37.0, "d": 3.0}
SWEEP_MIN = 500.0


def digitise(image=IMAGE) -> pd.DataFrame:
    """Solidus (blue line) and split temperature (purple line) at V = 0, 1, ... 30 and 6.4 %."""
    import matplotlib.image as mpimg
    a = (mpimg.imread(image)[..., :3] * 255).astype(int)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    masks = {"solidus_C": (b > r + 40) & (b > g + 20) & (r < 150), "split_C": (r > g + 40) & (b > g + 40)}
    for m in masks.values():
        m[LEGEND] = False
    rows = []
    for v in sorted([*range(31), 6.4]):
        x = X0 + (X30 - X0) * v / 30
        cols = [c for c in range(int(round(x)) - 3, int(round(x)) + 4) if X0 + 2 < c < X30 - 1]
        row = {"V": float(v)}
        for name, m in masks.items():
            pts = []
            for c in cols:
                ys = np.where(m[60:1205, c])[0] + 60
                if len(ys):
                    pts.append((c, ys.mean()))
            if len(pts) >= 3:
                c, y = np.array(pts, float).T
                yy = np.polyval(np.polyfit(c, y, 1), x)
                row[name] = SWEEP_MIN + (Y500 - yy) / (Y500 - Y3500) * 3000.0
        rows.append(row)
    d = pd.DataFrame(rows)
    d["split_C"] = d["split_C"].fillna(SWEEP_MIN)
    for e, x in FIXED.items():
        d[e] = x
    d["W"] = 100 - d["V"] - sum(FIXED.values())
    return d


def predict(train: pd.DataFrame, d: pd.DataFrame, seed: int = 0) -> pd.DataFrame:
    X, V = train[al.ELS].to_numpy(float) / 100, d[al.ELS].to_numpy(float) / 100
    sol = al.gp(seed).fit(X, train["solidus_C"].to_numpy()).predict(V)
    spl = al.gp(seed).fit(X, train["split_C"].to_numpy()).predict(V)
    return pd.DataFrame({"solidus": sol, "split": np.maximum(spl, SWEEP_MIN)})


def crossing(v, split, level: float = al.SPLIT_GOAL) -> float:
    """First V content where the split temperature rises through `level`."""
    v, s = np.asarray(v, float), np.asarray(split, float)
    i = np.where((s[1:] > level) & (s[:-1] <= level))[0]
    if len(i) == 0:
        return float("nan")
    i = i[0]
    return float(v[i] + (level - s[i]) / (s[i + 1] - s[i]) * (v[i + 1] - v[i]))


def score() -> tuple[pd.DataFrame, pd.DataFrame, dict]:
    warnings.filterwarnings("ignore")
    d = digitise()
    t = pd.read_csv(P.COMPARISON)
    models = {"T3 as recorded": t, "without T3": t[t["alloy"] != "T3"], "T3 as mass %": corrected_table()}
    inside = d["V"] >= 7
    rows = []
    for name, tr in models.items():
        p = predict(tr, d)
        d[f"solidus {name}"], d[f"split {name}"] = p["solidus"], p["split"]
        e1, e2 = (p["solidus"] - d["solidus_C"]).abs(), (p["split"] - d["split_C"]).abs()
        rows.append({"model": name, "solidus_mae": e1[inside].mean(), "split_mae": e2[inside].mean(),
                     "solidus_mae_low_V": e1[~inside].mean(), "split_max": e2[inside].max(),
                     "V_at_550": crossing(d["V"], p["split"])})
    s = pd.DataFrame(rows)
    read = float(d.loc[d["V"] == 6.4, "solidus_C"].iloc[0]) - 2822.47
    v0, m = crossing(d["V"], d["split_C"]), s.iloc[0]
    v = {"read_error": read, "V_at_550": v0,
         "pass": {"a": abs(read) <= LIMITS["a"], "b": m["solidus_mae"] <= LIMITS["b"],
                  "c": m["split_mae"] <= LIMITS["c"], "d": abs(m["V_at_550"] - v0) <= LIMITS["d"]}}
    return d, s, v


def figure(d: pd.DataFrame, out=None):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    from pipeline.figures import BLUE, INK, INK2, MUTED

    fig, axes = plt.subplots(1, 2, figsize=(8.4, 3.7), dpi=160)
    for ax, key, title in ((axes[0], "solidus", "Solidus"), (axes[1], "split", "Split temperature")):
        ax.axvspan(0, 7, color=MUTED, alpha=0.10, lw=0)
        ax.plot(d["V"], d[f"{key} T3 as recorded"], color=BLUE, lw=1.8, label="Surrogate, as used")
        if key == "split":
            ax.plot(d["V"], d[f"{key} without T3"], color=BLUE, lw=1.2, ls="--", label="Surrogate without T3")
        ax.scatter(d["V"], d[f"{key}_C"], s=13, color=INK2, zorder=3, label="Thermo-Calc isopleth")
        ax.set_title(title, loc="left", color=INK, fontsize=10.5, fontweight="bold")
        ax.set_xlabel("V (mol %), W as balance")
        ax.legend(frameon=False, fontsize=7.5, labelcolor=INK2)
    axes[0].set_ylabel("Temperature (°C)")
    fig.tight_layout()
    fig.savefig(out or P.FIGURES / "isopleth_check.png")
    plt.close(fig)


def report() -> str:
    d, s, v = score()
    d.to_csv(P.DATA / "validation" / "isopleth_R5-1.csv", index=False)
    figure(d)
    m, n = s.iloc[0], s.iloc[1]
    ok = lambda k: "pass" if v["pass"][k] else "**fail**"
    n_in = int((d["V"] >= 7).sum())
    allp = all(v["pass"].values())
    L = ["# Surrogate against a Thermo-Calc phase diagram it never saw\n",
         f"**{'Passed all four pre-registered checks.' if allp else 'Did not pass every pre-registered check.'}** "
         f"Along the line through R5-1 with V from 7 to 30 %, the surrogate is off by {m.solidus_mae:.1f} °C on the "
         f"solidus and {m.split_mae:.0f} °C on the split temperature, on average.\n",
         "Code: `pipeline/isopleth_check.py`. Pass marks: `docs/preregistration/2026-12-22-isopleth.md`. The "
         "diagram (`data/calphad/hea_R5-1_isopleth.png`, TCHEA6; Mo 21.4, Ta 28.8, Nb 8.4, W as balance) was never "
         f"used to train a model. Values were read off the image every 1 % V ({n_in} scored points); one pixel is 2.6 °C.\n",
         "| Check | Needed | Got | |", "|---|---:|---:|---|",
         f"| Reading the plot: solidus at R5-1 | within {LIMITS['a']:.0f} °C | {v['read_error']:+.1f} °C | {ok('a')} |",
         f"| Solidus, mean error | ≤ {LIMITS['b']:.0f} °C | {m.solidus_mae:.1f} °C | {ok('b')} |",
         f"| Split temperature, mean error | ≤ {LIMITS['c']:.0f} °C | {m.split_mae:.0f} °C (largest {m.split_max:.0f}) | {ok('c')} |",
         f"| V content where the split passes 550 °C | within {LIMITS['d']:.0f} % | {m.V_at_550:.1f} % vs {v['V_at_550']:.1f} % | {ok('d')} |",
         "", "![Isopleth check](figures/isopleth_check.png)\n",
         "The grey band (V below 7 %) is outside the 5–35 % range the surrogate is meant for, or next to R5-1 itself, "
         "and is not scored.\n",
         "## What this says about T3\n",
         f"Leaving out T3 lowers the split error from {m.split_mae:.0f} to {n.split_mae:.0f} °C on this diagram. "
         f"The solidus error hardly changes ({m.solidus_mae:.1f} and {n.solidus_mae:.1f} °C). This supports T3 being wrong as "
         "recorded, from data that has nothing to do with T3, but it is not proof.\n",
         "## Limits\n",
         "- One line through composition space, with Mo, Ta and Nb fixed. It starts at a training alloy (R5-1).",
         "- It tests agreement with Thermo-Calc, not with experiment.",
         f"- The surrogate rises too slowly with V: it is {(d['split_C'] - d['split T3 as recorded'])[d['V'] >= 7].max():.0f} °C "
         "too low at worst, so it is slightly optimistic about high-V alloys.",
         "- First reading corrected: at V = 26 % the program picked up the line samples in the plot's legend box and "
         "returned a split at 1883 °C. The legend is now masked. No other point and no pass mark changed.\n"]
    return "\n".join(L)


def main() -> None:
    txt = report()
    (P.REPORTS / "isopleth_check.md").write_text(txt)
    print(txt)


if __name__ == "__main__":
    main()
