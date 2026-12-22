#!/usr/bin/env python3
"""
strength_new_data.py - The strength model against measured alloys it has never seen.

data/validation/ultera_in_system.csv holds measurements on alloys made only of W, Mo, Ta, Nb, V,
taken from Adam Krajewski's (Penn State) public contribution to the ULTERA database
(github.com/amkrajewski/ULTERA-contribute-amkrajewski, commit a43b3c3), each with its paper's DOI.
Plan and pass marks: docs/preregistration/2026-12-22-new-strength-data.md, pushed before any
value was read. Nothing is fitted to these data.

Writes reports/strength_new_data.md, reports/figures/strength_new_data.png and
data/validation/strength_new_data.csv. Usage: python -m pipeline.strength_new_data
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

from pipeline import paths as P
from pipeline import strength_model as S
from pipeline import strength_retention as R

DATA = P.DATA / "validation" / "ultera_in_system.csv"
ELS = ["W", "Mo", "Ta", "Nb", "V"]
OLD = {(25, 25, 25, 25, 0): "MoNbTaW", (0, 25, 25, 25, 25): "MoNbTaV", (25, 0, 25, 25, 25): "NbTaVW"}
LIMITS = {"mae": 154.0, "rho": 0.60, "ratio": 2 / 3}


def name(r) -> str:
    c = tuple(round(r[e]) for e in ELS)
    return OLD.get(c) or "".join(f"{e}{r[e]:.0f}" for e in ELS if r[e] > 0)


def load() -> pd.DataFrame:
    """One row per alloy, paper and temperature, with predictions."""
    d = pd.read_csv(DATA)
    d = d[d["quantity"] == "yield"].copy()
    d["alloy"] = d.apply(name, axis=1)
    # a paper entered twice: keep the entry that states a strain rate
    d["has_rate"] = d["strain_rate"].notna()
    best = d.groupby(["alloy", "doi"])["has_rate"].transform("max")
    d = d[d["has_rate"] == best]
    d["strain_rate"] = d["strain_rate"].fillna(1e-3)
    g = d.groupby(["alloy", "doi", "T_C"], sort=False)
    t = g.agg(**{e: (e, "first") for e in ELS}, strain_rate=("strain_rate", "first"), measured=("value", "mean"),
              low=("value", "min"), high=("value", "max")).reset_index()
    t["mc"] = [S.yield_strength({e: r[e] for e in ELS}, r["T_C"] + 273.15, r["strain_rate"]) for _, r in t.iterrows()]
    t["retention"] = [R.yield_strength({e: r[e] for e in ELS}, r["T_C"]) for _, r in t.iterrows()]
    f = correction()
    t["corrected"] = t["mc"] * np.interp(t["T_C"], f.index, f.to_numpy())
    t["new"] = ~t["alloy"].isin(OLD.values())
    return t


def correction() -> pd.Series:
    """Geometric mean of measured/model for the two Senkov et al. alloys, by temperature."""
    s = R.transfer_test()
    return np.exp(np.log(s["measured"] / s["mc"]).groupby(s["T_C"]).mean())


def by_alloy(t: pd.DataFrame, col: str) -> float:
    """Mean absolute error, averaged per alloy first."""
    return float((t[col] - t["measured"]).abs().groupby(t["alloy"]).mean().mean())


def score() -> dict:
    t = load()
    rt = t[t["new"] & (t["T_C"] == 25)]
    old_mean = float(np.mean([m[2] for m in S.MEASURED]))
    hot = t[t["T_C"] >= 1000]
    top = t[t["T_C"].between(1200, 1600)]
    ratio = np.exp(np.log(top["measured"] / top["mc"]).groupby(top["alloy"]).mean())
    r = {"n": len(rt), "mae": by_alloy(rt, "mc"), "signed": float((rt["mc"] - rt["measured"]).mean()),
         "rho": float(spearmanr(rt["mc"], rt["measured"]).statistic),
         "guess": float((rt["measured"] - old_mean).abs().mean()), "old_mean": old_mean, "ratio": ratio,
         "hot": {c: by_alloy(hot, c) for c in ("mc", "corrected", "retention")}, "n_hot": hot["alloy"].nunique()}
    mid = t[t["T_C"].between(600, 1000)]
    r["mid"] = {c: by_alloy(mid, c) for c in ("mc", "corrected", "retention")}
    r["pass"] = {"a": r["mae"] <= LIMITS["mae"], "b": r["rho"] >= LIMITS["rho"], "c": r["mae"] < r["guess"],
                 "d": bool((ratio > 1).all()), "e": r["hot"]["corrected"] <= LIMITS["ratio"] * r["hot"]["mc"]}
    return r


def forest(t: pd.DataFrame, seed: int = 42) -> pd.Series:
    """The random forest of hea_properties.py, trained on all its data, applied to these alloys."""
    from pipeline import hea_model as hm
    from pipeline import hea_properties as H
    s = H.strength_rows(H.load(H.DATA))
    T, YS = H.col(s, "Test temperature"), H.col(s, "YS (MPa)")
    known = {tuple(round(100 * float(c[e])) for e in ELS) for c, els in zip(s["comp"], s["els"]) if set(els) <= set(ELS)}
    assert not any(tuple(round(r[e]) for e in ELS) in known for _, r in t[t["new"]].iterrows())
    model = H.rf(seed).fit(s[hm.FEATURES + ["rho_mix", T]].to_numpy(), s[YS].to_numpy())
    els = [[e for e in ELS if r[e] > 0] for _, r in t.iterrows()]
    fr = [[r[e] / 100 for e in es] for es, (_, r) in zip(els, t.iterrows())]
    x = hm.compute_features_general(els, fr)[hm.FEATURES].to_numpy()
    rho = [H.density(e, f) for e, f in zip(els, fr)]
    return pd.Series(model.predict(np.column_stack([x, rho, t["T_C"]])), index=t.index)


def forest_section(t: pd.DataFrame, r: dict) -> list[str]:
    f = score_forest(t)
    ok = lambda k: "pass" if f["pass"][k] else "**fail**"
    s = R.transfer_test().groupby("T_C")["measured"].mean()
    flat = t.assign(flat=np.interp(t["T_C"], s.index, s))
    base = by_alloy(flat[flat["T_C"] >= 1000], "flat")
    fin = S.finalist_compositions()
    g = pd.DataFrame([{**{e: c[e] for e in ELS}, "alloy": a, "T_C": T, "new": False} for a, c in fin.items() for T in (1000, 1300)])
    g["rf"] = forest(g)
    g["mc"] = [S.yield_strength({e: x[e] for e in ELS}, x["T_C"] + 273.15) for _, x in g.iterrows()]
    w = g.pivot(index="alloy", columns="T_C", values=["rf", "mc"])
    L = ["## The random forest does better when hot\n",
         "`hea_properties.py` has a second strength model, a random forest trained on 295 tests of many BCC alloy families. "
         "It was put through its own pre-registered test on the same alloys "
         "(`docs/preregistration/2026-12-22-ml-strength-new-data.md`).\n",
         "| Check | Needed | Got | |", "|---|---:|---:|---|",
         f"| Mean error at 25 °C | ≤ 196 MPa | {f['mae']:.0f} MPa | {ok('a')} |",
         f"| Beats the physics model and one guess at 25 °C | < {min(r['mae'], r['guess']):.0f} MPa | {f['mae']:.0f} MPa | {ok('b')} |",
         f"| Rank correlation at 25 °C | ≥ 0.60 | {f['rho']:.2f} | {ok('c')} |",
         f"| Mean error at 1000 °C and up | < {r['hot']['mc']:.0f} MPa | {f['hot']:.0f} MPa | {ok('d')} |", "",
         "**As a whole the forest failed too:** the plan asked for all four, so it is not adopted. At room temperature neither model is "
         "reliable for a new composition. At 1000 °C and above the forest has a "
         f"lower average error ({f['hot']:.0f} vs {r['hot']['mc']:.0f} MPa), and at 600–1000 °C too ({f['mid']:.0f} vs {r['mid']['mc']:.0f}). "
         f"Guessing the average of the two Senkov alloys at each temperature gives {base:.0f} MPa, so the forest does add "
         "information. Its training data include MoNbTaW (25–1600 °C) and MoNbTaV (25 °C) from other laboratories; on the new alloys only, the "
         f"errors at 1000 °C and up are {f['hot_new']:.0f} and {by_alloy(t[t['new'] & (t['T_C'] >= 1000)], 'mc'):.0f} MPa. At 1300 °C it misses two of the four "
         "new alloys by over 200 MPa, worse than the physics model does. It averages over what it has seen, so it squeezes differences between alloys.\n",
         "Finalists, in MPa:\n", "| Alloy | Forest, 1000 °C | Forest, 1300 °C | Physics model, 1000 °C | Physics model, 1300 °C |",
         "|---|---:|---:|---:|---:|"]
    for a in fin:
        x = w.loc[a]
        L.append(f"| {a} | {x[('rf', 1000)]:.0f} | {x[('rf', 1300)]:.0f} | {x[('mc', 1000)]:.0f} | {x[('mc', 1300)]:.0f} |")
    d = w[("rf", 1300)]
    return [*L, "", f"At 1300 °C the forest puts the finalists within {d.max() - d.min():.0f} MPa of each other, "
            f"{'less' if d.max() - d.min() < f['hot'] else 'not less'} than its own error, so it does not support picking a finalist by strength. "
            f"Its highest is {d.idxmax()}, which the physics model ranks lowest, so the finalist strength order is open.\n"]


def score_forest(t: pd.DataFrame) -> dict:
    """docs/preregistration/2026-12-22-ml-strength-new-data.md"""
    t = t.assign(rf=forest(t))
    rt, hot, mc = t[t["new"] & (t["T_C"] == 25)], t[t["T_C"] >= 1000], score()
    mid = t[t["T_C"].between(600, 1000)]
    r = {"mae": by_alloy(rt, "rf"), "rho": float(spearmanr(rt["rf"], rt["measured"]).statistic), "hot": by_alloy(hot, "rf"),
         "mid": by_alloy(mid, "rf"), "rt": rt,
         "hot_new": by_alloy(hot[hot["new"]], "rf")}
    r["pass"] = {"a": r["mae"] <= 196, "b": r["mae"] < min(mc["mae"], mc["guess"]), "c": r["rho"] >= 0.60,
                 "d": r["hot"] < mc["hot"]["mc"]}
    return r


def mace_misfit(t: pd.DataFrame) -> pd.Series:
    """Exploratory: the volume correction from mlip_strength.py, which the project had decided not to use."""
    from pipeline import mlip_strength as Q
    d = Q.load()
    coef, vp = Q.fit(d), Q.pure_volumes(d)
    out = []
    for _, r in t.iterrows():
        c = {e: r[e] for e in ELS}
        dv = Q.corrected_misfits(coef, vp, S._fractions(c))
        out.append(Q.strength_with_misfits(c, dv, r["T_C"] + 273.15, r["strain_rate"]))
    return pd.Series(out, index=t.index)


def rank_by_temperature(t: pd.DataFrame) -> pd.DataFrame:
    """Exploratory: rank correlation at each temperature, earlier alloys included, one value per alloy."""
    from pipeline.validation import NBMOTA, NBMOTA_RT
    s = R.transfer_test()
    rows = []
    for T in (25, 600, 800, 1000, 1300):
        a = t.loc[t["T_C"] == T, ["alloy", "measured", "mc"]]
        if T == 25:
            old = [(n, m, S.yield_strength(c)) for n, c, m, _, _ in S.MEASURED]
        else:
            old = [(n, np.interp(T, g["T_C"], g["measured"]), np.interp(T, g["T_C"], g["mc"]))
                   for n, g in s.groupby("alloy")]
        if T in (25, 1000):
            old.append(("NbMoTa, laser-clad", NBMOTA_RT if T == 25 else NBMOTA[2], S.yield_strength(NBMOTA[0], T + 273.15)))
        a = pd.concat([a, pd.DataFrame(old, columns=a.columns)]).groupby("alloy")[["measured", "mc"]].mean()
        rows.append({"T_C": T, "n": len(a), "rho": float(spearmanr(a["measured"], a["mc"]).statistic),
                     "ratio": float(np.exp(np.log(a["measured"] / a["mc"]).mean()))})
    return pd.DataFrame(rows)


def figure(t: pd.DataFrame, out=None):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    from pipeline.figures import BLUE, INK, INK2, MUTED, ORANGE

    fig, axes = plt.subplots(1, 2, figsize=(9.0, 4.3), dpi=160)
    ax, lim = axes[0], (300, 1850)
    ax.plot(lim, lim, color=MUTED, lw=1, ls="--")
    ax.scatter([m[2] for m in S.MEASURED], [S.yield_strength(m[1]) for m in S.MEASURED], s=42, color=MUTED,
               label="Four alloys used before")
    rt = t[t["new"] & (t["T_C"] == 25)]
    ax.scatter(rt["measured"], rt["mc"], s=42, color=ORANGE, label="Nine unseen alloys")
    for r in rt.itertuples():
        right = r.measured < 1500
        ax.annotate(r.alloy, (r.measured, r.mc), xytext=(6 if right else -6, -3), textcoords="offset points",
                    ha="left" if right else "right", fontsize=6.5, color=INK2)
    ax.set(xlim=lim, ylim=lim, xlabel="Measured (MPa)", ylabel="Model (MPa)")
    ax.set_title("Yield strength at 25 °C", loc="left", color=INK, fontsize=10.5, fontweight="bold")
    ax.legend(frameon=False, fontsize=7.5, loc="upper left", labelcolor=INK2)
    ax = axes[1]
    v = t[t["alloy"] == "W25Mo19Ta34Nb17V5"].sort_values("T_C")
    ax.fill_between(v["T_C"], v["low"], v["high"], color=MUTED, alpha=0.3, lw=0)
    ax.plot(v["T_C"], v["measured"], color=INK2, marker="o", ms=3, lw=1.2, label="Measured (band: two microstructures)")
    ax.plot(v["T_C"], v["mc"], color=BLUE, lw=1.8, label="Model")
    ax.set(xlabel="Temperature (°C)", ylabel="Yield strength (MPa)", ylim=(0, 1350))
    ax.set_title("W25Mo19Ta34Nb17V5, closest to R5-1", loc="left", color=INK, fontsize=10.5, fontweight="bold")
    ax.legend(frameon=False, fontsize=7.5, labelcolor=INK2)
    fig.tight_layout()
    fig.savefig(out or P.FIGURES / "strength_new_data.png")
    plt.close(fig)


def report() -> str:
    t, r = load(), score()
    t.drop(columns=["retention"]).round({"mc": 1, "corrected": 1, "measured": 1, "low": 1, "high": 1}).to_csv(
        P.DATA / "validation" / "strength_new_data.csv", index=False)
    figure(t)
    ok = lambda k: "pass" if r["pass"][k] else "**fail**"
    rt = t[t["new"] & (t["T_C"] == 25)].sort_values("measured", ascending=False)
    mace = mace_misfit(rt)
    conf = (rt["mc"] - rt["measured"]).abs()[rt["doi"] == "10.1016/j.intermet.2024.108379"]
    assert len(conf) == 3 and conf.sum() > LIMITS["mae"] * r["n"], "the verdict now depends on unverified values; reword"
    k = rank_by_temperature(t).set_index("T_C")
    v = t[t["alloy"] == "W25Mo19Ta34Nb17V5"].set_index("T_C")
    ra = r["ratio"].sort_values()
    old = {a: [m for n, _, m, _, _ in S.MEASURED if n == a][0] for a in ("MoNbTaW", "MoNbTaV")}
    rep = {a: sorted([old[a], *t.loc[(t["alloy"] == a) & (t["T_C"] == 25), "measured"]]) for a in old}
    verdict = "passed" if all(r["pass"][x] for x in "abc") else "failed"
    L = ["# The strength model on nine alloys it had never seen\n",
         f"**The model {verdict} at room temperature.** Its mean error is {r['mae']:.0f} MPa, against "
         f"{LIMITS['mae']:.0f} on the four alloys used before, and it does not beat guessing {r['old_mean']:.0f} MPa for "
         f"every alloy ({r['guess']:.0f} MPa). The good four-alloy result did not generalise.\n",
         "Code: `pipeline/strength_new_data.py`. Data: `data/validation/ultera_in_system.csv`, transcribed by "
         "Adam Krajewski (Penn State) for the ULTERA database, with each paper's DOI "
         "([source](https://github.com/amkrajewski/ULTERA-contribute-amkrajewski)). The plan and pass marks "
         "(`docs/preregistration/2026-12-22-new-strength-data.md`) were pushed to GitHub before any value was read. "
         "Nothing was fitted.\n",
         "**How far the data are checked.** Eight of the 27 main values were seen in excerpts of the papers themselves, and none was "
         "contradicted. The other 19, including the whole W25Mo19Ta34Nb17V5 series, rest on the transcription "
         "(`docs/research/run-2026-12-22/factcheck-strength-data.md`). The main verdict does not depend on them: the three "
         f"room-temperature values confirmed by an abstract alone carry {conf.sum():.0f} MPa of error, and check (a) allows "
         f"{LIMITS['mae'] * r['n']:.0f} MPa for all {r['n']} alloys together. The comparison with a constant guess does depend on them.\n",
         "**Two corrections to the plan's wording.** NbMoTa was new as a cast alloy, but the model had already been compared with a "
         "laser-clad NbMoTa (`validation.md`). And the 811 MPa of MoNbTaV at 1000 °C was already noted in research run 2026-11-09, so "
         "not every value was unknown. Neither changes a verdict.\n",
         "## Pre-registered checks\n",
         "| Check | Needed | Got | |", "|---|---:|---:|---|",
         f"| (a) Mean error at 25 °C, {r['n']} alloys | ≤ {LIMITS['mae']:.0f} MPa | {r['mae']:.0f} MPa | {ok('a')} |",
         f"| (b) Rank correlation at 25 °C | ≥ {LIMITS['rho']:.2f} | {r['rho']:.2f} | {ok('b')} |",
         f"| (c) Beats one constant guess | < {r['guess']:.0f} MPa | {r['mae']:.0f} MPa | {ok('c')} |",
         f"| (d) Reads low for every alloy at 1200–1600 °C | measured/model > 1 | {ra.min():.2f} to {ra.max():.2f} | {ok('d')} |",
         f"| (e) Correction from the two Senkov alloys, 1000 °C and up | ≤ {LIMITS['ratio'] * r['hot']['mc']:.0f} MPa | "
         f"{r['hot']['corrected']:.0f} MPa (model alone {r['hot']['mc']:.0f}) | {ok('e')} |",
         "", "![Strength on new data](figures/strength_new_data.png)\n",
         "## Room temperature\n",
         "| Alloy (at.%) | Measured (MPa) | Model (MPa) | Error | Paper |", "|---|---:|---:|---:|---|"]
    for x in rt.itertuples():
        L.append(f"| {x.alloy} | {x.measured:.0f} | {x.mc:.0f} | {x.mc - x.measured:+.0f} | {x.doi} |")
    L += ["", "The errors go both ways, so no single factor fixes them. The three alloys from one paper "
          "(10.1016/j.actamat.2023.118784: little or no W, much Mo and Nb) are weaker than the model says; the other "
          "six are stronger. The Nb-rich, V-free alloys are missed most.\n",
          "**The measurements scatter too.** Different laboratories give "
          f"{', '.join(f'{x:.0f}' for x in rep['MoNbTaW'])} MPa for MoNbTaW and "
          f"{' and '.join(f'{x:.0f}' for x in rep['MoNbTaV'])} MPa for MoNbTaV. That is up to about "
          f"{max(max(x) - min(x) for x in rep.values()):.0f} MPa, large but smaller than the worst model errors.\n",
          "## The alloy closest to a finalist\n",
          "W25Mo19Ta34Nb17V5 is the nearest measured alloy to R5-1 (W35Mo21Ta29Nb8V6). The model is "
          f"{100 * (1 - v.loc[25, 'mc'] / v.loc[25, 'measured']):.0f} % low at 25 °C "
          f"({v.loc[25, 'mc']:.0f} vs {v.loc[25, 'measured']:.0f} MPa), {v.loc[1000, 'measured'] / v.loc[1000, 'mc']:.1f}× low at "
          f"1000 °C ({v.loc[1000, 'mc']:.0f} vs {v.loc[1000, 'measured']:.0f}) and {v.loc[1300, 'measured'] / v.loc[1300, 'mc']:.1f}× low at "
          f"1300 °C ({v.loc[1300, 'mc']:.0f} vs {v.loc[1300, 'measured']:.0f}). For W-rich, low-V alloys like R5-1, R5-2 and R5-13 the "
          "model is therefore probably an underestimate. One alloy cannot prove that.\n",
          "## Does it still rank alloys? (exploratory, not pre-registered)\n",
          "All alloys together, earlier ones included, one value per alloy:\n",
          "| Temperature (°C) | Alloys | Rank correlation | Typical measured/model |", "|---:|---:|---:|---:|"]
    for T, x in k.iterrows():
        L.append(f"| {T} | {x.n:.0f} | {x.rho:.2f} | {x.ratio:.2f} |")
    L += ["", f"The ranking looks good at 600–1000 °C, on few alloys (three of the new ones differ only in Nb content), and is poor at 1300 °C (ρ = {k.loc[1300, 'rho']:.2f}), which is the temperature the "
          "optimizer uses. Two of the alloys that break it at 1300 °C, Mo45Ta5Nb35V15 and W5Mo25Nb50V20, are Mo- and Nb-rich "
          "with little W; the model has no softening mechanism other than thermally activated glide. This was looked at "
          "after the result was known, so treat it as a lead, not a finding.\n",
          "**V-rich alloys.** The project once tested a MACE volume correction that weakens V-containing alloys and did not "
          f"adopt it (`mlip_strength.md`). On these nine alloys it lowers the mean error from {r['mae']:.0f} to "
          f"{(mace - rt['measured']).abs().mean():.0f} MPa. It fixes most of the three that were too strong, not the six that were too "
          "weak. So it may be right about V, but something else is missing in alloys with little V.\n",
          "## The two proposed high-temperature fixes\n",
          "| Mean error (MPa), averaged per alloy | Model | Corrected by Senkov ratio | Strength-retention model |",
          "|---|---:|---:|---:|",
          f"| 600–1000 °C | {r['mid']['mc']:.0f} | {r['mid']['corrected']:.0f} | {r['mid']['retention']:.0f} |",
          f"| 1000 °C and up | {r['hot']['mc']:.0f} | {r['hot']['corrected']:.0f} | {r['hot']['retention']:.0f} |",
          "", "Neither is adopted. The retention model had already failed its own test (`strength_retention.md`); its fitted numbers "
          "are unchanged here.\n",
          *forest_section(t, r),
          "## What changes\n",
          "- Six of the optimizer's eight picks rested on this strength model; `mobo_robust.md` has a batch that does not.",
          "- Do not quote 154 MPa as the model's accuracy without this result beside it.",
          "- The finalist strength order (R5-1 > R5-2 > R5-13 > T6 > R5-4) is a model output with weak support at 25 and 1300 °C.",
          "- The model stays in the pipeline as an input-only estimate until Sean decides; no default was changed.",
          "- These measurements could now train a better model. That needs its own plan and held-out test.\n",
          "## Limits\n",
          "- Mo45Ta5Nb35V15 broke at about 1 % strain at 25 °C, so its 752 MPa may be limited by fracture, not yielding.",
          "- Nominal compositions. Grain size, impurities and early fracture differ between papers and are not in the model.",
          "- The values for W25Mo19Ta34Nb17V5 were read off a figure by the transcriber.",
          "- Strain rates are as listed (10⁻⁴ to 10⁻² s⁻¹), 10⁻³ where none is given.\n"]
    return "\n".join(L)


def main() -> None:
    txt = report()
    (P.REPORTS / "strength_new_data.md").write_text(txt)
    print(txt)


if __name__ == "__main__":
    main()
