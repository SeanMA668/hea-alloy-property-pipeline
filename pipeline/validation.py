#!/usr/bin/env python3
"""
validation.py - Validation of the pipeline's property models against independent data.

1. Strength vs temperature: Maresca-Curtin (strength_model.py, physics default, nothing
   fitted) against every measured yield strength of a W-Mo-Ta-Nb-V alloy in the MPEA
   dataset, at every test temperature. Error by temperature band.
2. Optional empirical high-temperature correction (NOT the default): one parameter,
       ln(sigma_meas / sigma_MC) = beta * (T - 298.15 K) / 1000 K,
   zero at room temperature so the physics prediction there is untouched. Scored by
   leave-one-alloy-out cross-validation (each alloy predicted with beta fitted on the
   others only).
3. Density: rule of mixtures (hea_properties.density) against measured densities of
   refractory-only alloys.
4. Gaussian-process calibration (active_learning.gp): coverage of nominal 68 % / 95 %
   intervals for the solidus and split temperature, (a) leave-one-out with the raw GP sd,
   (b) leave-one-out with the calibration factor recomputed without the held-out alloy,
   (c) prospectively, round by round (fitted and calibrated on earlier rounds only).

Writes reports/validation.md (together with uncertainty.py) and data/validation/*.csv.
Usage: python -m pipeline.validation
"""
from __future__ import annotations

import re

import numpy as np
import pandas as pd
from scipy.stats import norm

from pipeline import paths as P
from pipeline import strength_model as sm

OUT = P.DATA / "validation"
SYSTEM = set(sm.ELEMENTS)
REFRACTORY = {"Ti", "Zr", "Hf", "V", "Nb", "Ta", "Cr", "Mo", "W"}
T_REF_K = 298.15
Z68, Z95 = norm.ppf(0.84), norm.ppf(0.975)

T_COL = "Test temperature ($^\\circ$C)"
YS_COL = "YS (MPa)"


# ---------------------------------------------------------------- data

def parse_formula(f: str) -> dict:
    out: dict = {}
    for el, amt in re.findall(r"([A-Z][a-z]?)([0-9.]*)", f):
        out[el] = out.get(el, 0.0) + (float(amt) if amt else 1.0)
    return out


# names used elsewhere in the repository (strength_model.MEASURED)
NAMES = {frozenset("W Mo Ta Nb V".split()): "WMoTaNbV", frozenset("W Mo Ta Nb".split()): "MoNbTaW",
         frozenset("W Ta Nb V".split()): "NbTaVW", frozenset("Mo Ta Nb V".split()): "MoNbTaV"}


def alloy_name(comp: dict) -> str:
    return NAMES.get(frozenset(comp), "".join(sorted(comp)))


def _mpea() -> pd.DataFrame:
    d = pd.read_csv(P.MPEA)
    d.columns = [c.replace("PROPERTY: ", "") for c in d.columns]
    d["comp"] = d["FORMULA"].map(parse_formula)
    return d


def measured_strengths() -> pd.DataFrame:
    """Every compression yield strength of an alloy made only of W, Mo, Ta, Nb, V.

    Rows repeated by a later compilation (same formula, same value, room temperature
    written as 23 vs 25 C) are dropped, keeping the first (primary) source.
    """
    d = _mpea()
    d = d[d["comp"].map(lambda c: set(c) <= SYSTEM) & d[YS_COL].notna()
          & (d["Type of test"] == "C")].copy()
    d["T_C"] = d[T_COL].astype(float)
    d["T_key"] = np.where(d["T_C"] <= 30, 25.0, d["T_C"])
    d = d.drop_duplicates(["FORMULA", "T_key", YS_COL], keep="first")
    d["alloy"] = d["comp"].map(alloy_name)
    d["process"] = d["Processing method"].astype(str)
    d = d.rename(columns={YS_COL: "measured", "REFERENCE: doi": "doi"})
    return d[["alloy", "FORMULA", "comp", "process", "T_C", "measured", "doi"]].reset_index(drop=True)


def strength_comparison(rate: float = 1e-3) -> pd.DataFrame:
    """Maresca-Curtin prediction for every measured point (default law, plus the two
    single-form laws for reference)."""
    d = measured_strengths()
    T = d["T_C"].to_numpy() + 273.15
    for law, colname in (("paper", "mc"), ("single_out", "mc_single_out"), ("single_in", "mc_single_in")):
        d[colname] = [sm.yield_strength(c, t, rate, law=law) for c, t in zip(d["comp"], T)]
    d["error"] = d["mc"] - d["measured"]
    d["ratio"] = d["measured"] / d["mc"]
    d["band"] = pd.cut(d["T_C"], [-1, 30, 1000, 2000], labels=["RT (23-25 C)", "600-1000 C", "1200-1600 C"])
    d["main"] = d["process"] != "POWDER"
    return d


# Independent high-temperature strength from docs/research/run-2026-12-22 (C17): laser-clad NbMoTa,
# measured composition, compression in vacuum, 1e-3 /s, about 12 % below full density.
# Li et al. 2019, https://pmc.ncbi.nlm.nih.gov/articles/PMC6385082/
NBMOTA = ({"Nb": 31.3, "Mo": 32.9, "Ta": 35.8}, 1000.0, 530.0)
NBMOTA_RT = 874.0        # same paper, 25 C


def line_tension_table() -> pd.DataFrame:
    """Error by temperature band for the two line-tension coefficients in the literature."""
    d = strength_comparison()
    d = d[d["main"]].copy()
    rows = []
    for name, a in (("1/12", 1 / 12), ("1/6", 1 / 6)):
        d["alt"] = [sm.yield_strength(c, t + 273.15, 1e-3, alpha=a) for c, t in zip(d["comp"], d["T_C"])]
        m = band_metrics(d, "alt").set_index("band")["MAE"]
        f = {k: sm.yield_strength(c, 1573.15, alpha=a) for k, c in sm.finalist_compositions().items()}
        rows.append({"alpha": name, **m.to_dict(), "order_1300C": " > ".join(sorted(f, key=f.get, reverse=True))})
    return pd.DataFrame(rows)


def band_metrics(d: pd.DataFrame, pred: str = "mc") -> pd.DataFrame:
    rows = []
    for band, g in d.groupby("band", observed=True):
        e = g[pred] - g["measured"]
        rows.append({"band": band, "n": len(g), "alloys": g["alloy"].nunique(),
                     "MAE": e.abs().mean(), "mean_signed": e.mean(),
                     "MAPE_pct": (e.abs() / g["measured"]).mean() * 100,
                     "median_ratio": (g["measured"] / g[pred]).median()})
    return pd.DataFrame(rows)


# ---------------------------------------------------------------- optional high-T correction

def _x(T_C) -> np.ndarray:
    return (np.asarray(T_C, float) + 273.15 - T_REF_K) / 1000.0


def fit_correction(T_C, ratio) -> float:
    """Least-squares beta for ln(ratio) = beta * x (through the origin)."""
    x, y = _x(T_C), np.log(np.asarray(ratio, float))
    return float((x @ y) / (x @ x))


def corrected(mc, T_C, beta: float) -> np.ndarray:
    """EMPIRICAL high-temperature correction, opt-in only. Identity at 25 C."""
    return np.asarray(mc, float) * np.exp(beta * _x(T_C))


def loao_correction(d: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """Leave-one-alloy-out: each alloy's points predicted with beta fitted on the others.
    Only alloys with at least one point above room temperature can inform beta."""
    d = d[d["main"]].copy()
    d["mc_corr_loao"] = np.nan
    d["beta_loao"] = np.nan
    for a in d["alloy"].unique():
        tr = d[(d["alloy"] != a)]
        if (tr["T_C"] > 30).sum() == 0:
            continue
        b = fit_correction(tr["T_C"], tr["ratio"])
        m = d["alloy"] == a
        d.loc[m, "beta_loao"] = b
        d.loc[m, "mc_corr_loao"] = corrected(d.loc[m, "mc"], d.loc[m, "T_C"], b)
    beta_all = fit_correction(d["T_C"], d["ratio"])
    hot = d[d["T_C"] > 30]
    resid = np.log(hot["measured"] / hot["mc_corr_loao"])
    info = {"beta_all": beta_all, "n_hot": len(hot), "alloys_hot": sorted(hot["alloy"].unique()),
            "betas": d.groupby("alloy")["beta_loao"].first().dropna().to_dict(),
            "mae_raw_hot": float((hot["mc"] - hot["measured"]).abs().mean()),
            "mae_loao_hot": float((hot["mc_corr_loao"] - hot["measured"]).abs().mean()),
            "log_rmse_loao": float(np.sqrt(np.mean(resid ** 2)))}
    return d, info


# ---------------------------------------------------------------- density

def density_validation() -> pd.DataFrame:
    from pipeline.hea_properties import density
    d = _mpea()
    col = [c for c in d.columns if "Exp. Density" in c][0]
    d = d[d[col].notna() & d["comp"].map(lambda c: set(c) <= REFRACTORY)]
    d = d.drop_duplicates("FORMULA")
    d = d.assign(measured=d[col].astype(float),
                 rom=[density(list(c), list(c.values())) for c in d["comp"]])
    d["err_pct"] = 100 * (d["rom"] - d["measured"]) / d["measured"]
    d["in_system"] = d["comp"].map(lambda c: set(c) <= SYSTEM)
    return d[["FORMULA", "measured", "rom", "err_pct", "in_system"]].reset_index(drop=True)


# ---------------------------------------------------------------- GP calibration

def _gp_loo(X, y, seed=0):
    from sklearn.model_selection import LeaveOneOut

    from pipeline import active_learning as al
    mu, sd = np.zeros(len(y)), np.zeros(len(y))
    for tr, te in LeaveOneOut().split(X):
        m, s = al.gp(seed).fit(X[tr], y[tr]).predict(X[te], return_std=True)
        mu[te], sd[te] = m, s
    return mu, np.maximum(sd, 1e-6)


def coverage(y, mu, sd, censor_at=None) -> dict:
    """Fraction of y inside mu +/- z sd. For censored targets (true value <= censor_at
    whenever y == censor_at), a censored point counts as covered if the interval reaches
    down to censor_at."""
    y, mu, sd = map(np.asarray, (y, mu, sd))
    cens = np.zeros(len(y), bool) if censor_at is None else np.isclose(y, censor_at)
    out = {"n": len(y), "n_censored": int(cens.sum())}
    for name, z in (("cov68", Z68), ("cov95", Z95)):
        inside = np.abs(y - mu) <= z * sd
        inside_c = np.where(cens, mu - z * sd <= censor_at if censor_at is not None else inside, inside)
        out[name] = float(inside_c.mean())
        out[name + "_uncensored"] = float(inside[~cens].mean()) if (~cens).any() else np.nan
    out["rms_z"] = float(np.sqrt(np.mean(((y - mu) / sd)[~cens] ** 2))) if (~cens).any() else np.nan
    return out


def _abs_z(y, mu, sd, cens):
    z = np.abs((y - mu) / sd)
    return z[~np.isclose(y, cens)] if cens is not None else z


def gp_calibration(seed: int = 0, exclude=()) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Coverage of nominal 68 / 95 % GP intervals under several uncertainty schemes.

    Schemes (each scores alloys the model did not see):
      raw              GP posterior sd as returned
      rms factor       sd x sqrt(mean z^2) as in active_learning.loo (factor from all LOO
                       errors, i.e. including the scored alloy itself: optimistic)
      rms factor (-i)  same, factor recomputed without the scored alloy
      conformal (-i)   sd x empirical 68th / 95th percentile of |z| of the other alloys
                       (normalised jackknife conformal interval; no Gaussian assumption)
    and the same raw / rms / conformal schemes prospectively, round by round.
    """
    from pipeline import active_learning as al
    d = pd.read_csv(P.COMPARISON)
    d = d[~d["alloy"].isin(exclude)].reset_index(drop=True)
    X = d[al.ELS].to_numpy() / 100
    rows, pts = [], []

    def add(target, scheme, y, mu, s68, s95, cens, factor=np.nan):
        c68 = coverage(y, mu, s68 / Z68, cens)  # s68 is a half-width; coverage() multiplies by z
        c95 = coverage(y, mu, s95 / Z95, cens)
        rows.append({"target": target, "scheme": scheme, "n": c68["n"], "n_censored": c68["n_censored"],
                     "cov68": c68["cov68"], "cov95": c95["cov95"],
                     "cov68_uncensored": c68["cov68_uncensored"], "cov95_uncensored": c95["cov95_uncensored"],
                     "median_halfwidth95": float(np.median(s95)), "factor": factor})

    for t, cens in (("solidus_C", None), ("split_C", 500.0)):
        y = d[t].to_numpy()
        mu, sd = _gp_loo(X, y, seed)
        z = np.abs((y - mu) / sd)
        ok = ~np.isclose(y, cens) if cens is not None else np.ones(len(y), bool)
        f_all = max(float(np.sqrt(np.mean(((y - mu) / sd) ** 2))), 1.0)  # as active_learning.loo
        f_wo, q68, q95 = np.zeros(len(y)), np.zeros(len(y)), np.zeros(len(y))
        for i in range(len(y)):
            zo = z[ok & (np.arange(len(y)) != i)]
            f_wo[i] = max(float(np.sqrt(np.mean(zo ** 2))), 1.0)
            q68[i], q95[i] = np.quantile(zo, 0.68), np.quantile(zo, 0.95)
        add(t, "LOO: raw GP sd", y, mu, Z68 * sd, Z95 * sd, cens)
        add(t, "LOO: rms factor, all LOO errors (as active_learning.loo)", y, mu,
            Z68 * sd * f_all, Z95 * sd * f_all, cens, f_all)
        add(t, "LOO: rms factor without the scored alloy", y, mu, Z68 * sd * f_wo,
            Z95 * sd * f_wo, cens, float(np.median(f_wo)))
        add(t, "LOO: conformal quantiles without the scored alloy", y, mu, q68 * sd, q95 * sd, cens)
        pts.append(pd.DataFrame({"alloy": d["alloy"], "target": t, "y": y, "mu_loo": mu,
                                 "sd_raw": sd, "z": (y - mu) / sd, "censored": ~ok}))

    d["round"] = d["alloy"].map(al.round_of)
    for t, cens in (("solidus_C", None), ("split_C", 500.0)):
        Y, M, S, F, Q68, Q95 = [], [], [], [], [], []
        for k in sorted(d["round"].unique())[1:]:
            tr, te = d[d["round"] < k], d[d["round"] == k]
            Xtr, ytr = tr[al.ELS].to_numpy() / 100, tr[t].to_numpy()
            m_l, s_l = _gp_loo(Xtr, ytr, seed)
            z = _abs_z(ytr, m_l, s_l, cens)
            m, s = al.gp(seed).fit(Xtr, ytr).predict(te[al.ELS].to_numpy() / 100, return_std=True)
            s = np.maximum(s, 1e-6)
            Y.append(te[t].to_numpy())
            M.append(m)
            S.append(s)
            F.append(np.full(len(te), max(float(np.sqrt(np.mean(z ** 2))), 1.0)))
            Q68.append(np.full(len(te), np.quantile(z, 0.68)))
            Q95.append(np.full(len(te), np.quantile(z, 0.95)))
        y, m, s, f, q68, q95 = map(np.concatenate, (Y, M, S, F, Q68, Q95))
        add(t, "prospective: raw GP sd", y, m, Z68 * s, Z95 * s, cens)
        add(t, "prospective: rms factor from earlier-round LOO", y, m, Z68 * s * f, Z95 * s * f, cens)
        add(t, "prospective: conformal quantiles from earlier-round LOO", y, m, q68 * s, q95 * s, cens)
    return pd.DataFrame(rows), pd.concat(pts, ignore_index=True)


def entry_check(alloy: str = "T3", seed: int = 0) -> pd.DataFrame:
    """Does the recorded composition, or a plausible data-entry variant of it (values
    read as mass %, or shifted by k element positions), best explain the Thermo-Calc
    solidus and split temperature? GP fitted on all other alloys."""
    from pipeline import active_learning as al
    from pipeline.composition import mass_to_mole
    d = pd.read_csv(P.COMPARISON)
    tr, te = d[d["alloy"] != alloy], d[d["alloy"] == alloy].iloc[0]
    X = tr[al.ELS].to_numpy() / 100
    ms = al.gp(seed).fit(X, tr["solidus_C"].to_numpy())
    mp = al.gp(seed).fit(X, tr["split_C"].to_numpy())
    x = te[al.ELS].to_numpy(float) / 100
    variants = {"as recorded (mole %)": x, "recorded values read as mass %": mass_to_mole(x, al.ELS)}
    for k in range(1, 5):
        variants[f"shifted {k} position(s)"] = np.roll(x, k)
    rows = []
    for name, v in variants.items():
        rows.append({"variant": name, **{e: 100 * v[i] for i, e in enumerate(al.ELS)},
                     "pred_solidus": float(ms.predict(v[None])[0]), "calc_solidus": te["solidus_C"],
                     "pred_split": float(mp.predict(v[None])[0]), "calc_split": te["split_C"]})
    return pd.DataFrame(rows)


def batch_check(suspect: str = "T3", seed: int = 0) -> pd.DataFrame:
    """Do the optimizer's proposed alloys still pass the single-phase constraint if one suspect
    training alloy is dropped, or re-read as mass %? Same GP and calibration as mobo.py."""
    from pipeline import active_learning as al
    from pipeline.composition import mass_to_mole
    d = pd.read_csv(P.COMPARISON)
    b = pd.read_csv(P.ROUNDS / "mobo_proposal.csv")
    Xb = b[al.ELS].to_numpy(float) / 100
    X = d[al.ELS].to_numpy(float) / 100
    keep = (d["alloy"] != suspect).to_numpy()
    X_mass = X.copy()
    X_mass[~keep] = mass_to_mole(X[~keep], al.ELS)
    y = d["split_C"].to_numpy()
    out = b[["id", *al.ELS]].copy()
    for name, Xt, yt in (("as_recorded", X, y), ("without", X[keep], y[keep]), ("as_mass_pct", X_mass, y)):
        cv = al.loo(Xt, yt, seed)
        mu, sd = al.gp(seed).fit(Xt, yt).predict(Xb, return_std=True)
        out[f"split_{name}"] = mu
        out[f"p_{name}"] = norm.cdf((al.SPLIT_GOAL - mu) / np.maximum(sd * cv["calib"], 1e-6))
    dist = np.linalg.norm(Xb[:, None] - X[None], axis=2) * 100
    near = dist.argmin(1)
    out["nearest"], out["nearest_dist"] = d["alloy"].to_numpy()[near], dist.min(1)
    out["nearest_split"] = y[near]
    return out


# ---------------------------------------------------------------- figure

def strength_figure(d: pd.DataFrame, beta: float, out=None):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    from pipeline.figures import BLUE, INK, INK2, MUTED, ORANGE

    out = out or P.FIGURES / "strength_vs_temperature.png"
    fig, ax = plt.subplots(figsize=(7.0, 4.6), dpi=160)
    Tg = np.linspace(25, 1650, 120)
    colors = {"WMoTaNbV": BLUE, "MoNbTaW": ORANGE}
    for a, c in colors.items():
        comp = {e: 1.0 for e in re.findall(r"[A-Z][a-z]?", a)}  # equiatomic
        mc = np.array([sm.yield_strength(comp, t + 273.15, 1e-3) for t in Tg])
        ax.plot(Tg, mc, color=c, lw=1.6, label=f"{a}: Maresca–Curtin (physics default)")
        ax.plot(Tg, corrected(mc, Tg, beta), color=c, lw=1.0, ls="--",
                label=f"{a}: with optional empirical correction")
        g = d[(d["alloy"] == a) & d["main"]]
        ax.scatter(g["T_C"], g["measured"], color=c, edgecolor="white", s=46, zorder=3,
                   label=f"{a}: measured (cast)")
    other = d[~d["alloy"].isin(colors) & d["main"]]
    ax.scatter(other["T_C"], other["measured"], color=MUTED, marker="s", s=30, zorder=3,
               label="NbTaVW, MoNbTaV: measured (RT only)")
    ax.set_xlabel("Test temperature (°C)")
    ax.set_ylabel("Compressive yield strength (MPa)")
    ax.set_title("Maresca–Curtin vs every measured W-Mo-Ta-Nb-V yield strength",
                 loc="left", color=INK, fontsize=10.5, fontweight="bold")
    ax.legend(frameon=False, fontsize=6.8, labelcolor=INK2, ncol=1, loc="upper right")
    fig.text(0.01, 0.005, "Data: MPEA dataset (Borg et al. 2020); high-T points from one study "
             "(Senkov et al. 2011). Powder-processed specimens omitted.", fontsize=6.5, color=MUTED)
    fig.tight_layout(rect=(0, 0.02, 1, 1))
    fig.savefig(out)
    plt.close(fig)
    return out


# ---------------------------------------------------------------- report

def _pct(x):
    return f"{100 * x:.0f} %"


def build(seed: int = 0) -> str:
    import warnings

    from pipeline import uncertainty as U
    warnings.filterwarnings("ignore")
    OUT.mkdir(exist_ok=True)

    d = strength_comparison()
    main = d[d["main"]]
    bands = band_metrics(main)
    bands_in = band_metrics(main, "mc_single_in")
    dl, info = loao_correction(d)
    corr_bands = band_metrics(dl.assign(mc=dl["mc_corr_loao"]))
    d.drop(columns="comp").to_csv(OUT / "strength_vs_temperature.csv", index=False)
    strength_figure(d, info["beta_all"])

    # do the two alloys with high-T data come out in the right order at each temperature?
    piv = main[main["alloy"].isin(["WMoTaNbV", "MoNbTaW"])].groupby(["T_C", "alloy"])[["measured", "mc"]].mean().unstack()
    piv = piv[[("measured", "WMoTaNbV"), ("measured", "MoNbTaW"), ("mc", "WMoTaNbV"), ("mc", "MoNbTaW")]].dropna()
    gap_meas = piv[("measured", "WMoTaNbV")] / piv[("measured", "MoNbTaW")]
    gap_mc = piv[("mc", "WMoTaNbV")] / piv[("mc", "MoNbTaW")]
    n_right = int(((gap_meas > 1) == (gap_mc > 1)).sum())

    dens = density_validation()
    dens.to_csv(OUT / "density_validation.csv", index=False)
    cal, pts = gp_calibration(seed)
    cal_wo, _ = gp_calibration(seed, exclude=("T3",))
    cal.assign(T3="included").pipe(lambda x: pd.concat([x, cal_wo.assign(T3="excluded")])).to_csv(
        OUT / "gp_calibration.csv", index=False)
    pts.to_csv(OUT / "gp_loo_points.csv", index=False)
    t3 = entry_check("T3", seed)
    t3.to_csv(OUT / "T3_entry_check.csv", index=False)
    bc = batch_check("T3", seed)
    bc.to_csv(OUT / "T3_batch_check.csv", index=False)

    s_uq, s_rank = U.strength_uq()
    d_uq = U.density_uq()
    g_uq = U.gp_solidus_at_finalists(seed)
    c_uq, c_rank = U.creep_uq()
    for name, frame in (("finalist_strength_uq", s_uq), ("finalist_strength_rank", s_rank),
                        ("finalist_density_uq", d_uq), ("finalist_solidus_gp", g_uq),
                        ("finalist_creep_uq", c_uq), ("finalist_creep_rank", c_rank)):
        frame.to_csv(OUT / f"{name}.csv", index=False)

    def b(band, col="MAE", frame=bands):
        return float(frame.set_index("band").loc[band, col])

    def c(frame, target, scheme, col):
        return float(frame[(frame["target"] == target) & (frame["scheme"] == scheme)][col].iloc[0])

    rt, mid, hi = "RT (23-25 C)", "600-1000 C", "1200-1600 C"
    S = {"raw": "LOO: raw GP sd", "rms": "LOO: rms factor, all LOO errors (as active_learning.loo)",
         "rmsw": "LOO: rms factor without the scored alloy",
         "conf": "LOO: conformal quantiles without the scored alloy",
         "praw": "prospective: raw GP sd", "prms": "prospective: rms factor from earlier-round LOO",
         "pconf": "prospective: conformal quantiles from earlier-round LOO"}
    rows_in = dens[dens["in_system"]]
    rms_dens = float(np.sqrt(np.mean(dens["err_pct"] ** 2)))
    n_cens = int(pts["censored"].sum())
    sol_raw = (c(cal, "solidus_C", S["raw"], "cov68"), c(cal, "solidus_C", S["raw"], "cov95"))

    L = ["# Model validation and uncertainty", "",
         "Generated by `python -m pipeline.validation` (`pipeline/validation.py`, "
         "`pipeline/uncertainty.py`); tables in `data/validation/`. Validation metrics use data "
         "the model was not fitted to (the one exception, the pipeline's own calibration factor, "
         "is labelled). Nothing in this report changes a default model or an earlier reported "
         "number; problems found in existing work are listed in section 4.", "",
         "## Summary", "",
         "| Model | Data | Metric | n | Verdict |", "|---|---|---|---:|---|",
         f"| Maresca–Curtin strength, 23–25 °C | MPEA, cast W-Mo-Ta-Nb-V alloys | MAE {b(rt):.0f} MPa "
         f"({b(rt, 'MAPE_pct'):.0f} %), mean signed {b(rt, 'mean_signed'):+.0f} MPa | {int(b(rt, 'n'))} tests, "
         f"{int(b(rt, 'alloys'))} alloys | Did not hold on nine unseen alloys (`strength_new_data.md`); the error is as large as the finalist spread |",
         f"| Maresca–Curtin strength, 600–1000 °C | MPEA (Senkov et al. 2011) | MAE {b(mid):.0f} MPa, "
         f"measured/predicted median {b(mid, 'median_ratio'):.2f} | {int(b(mid, 'n'))} tests, 2 alloys | "
         "Underpredicts from 800 °C on |",
         f"| Maresca–Curtin strength, 1200–1600 °C | MPEA (Senkov et al. 2011) | MAE {b(hi):.0f} MPa, "
         f"measured/predicted median {b(hi, 'median_ratio'):.2f} (range "
         f"{main[main['band'] == hi]['ratio'].min():.2f}–{main[main['band'] == hi]['ratio'].max():.2f}) | "
         f"{int(b(hi, 'n'))} tests, 2 alloys | Absolute values are low estimates, not design values |",
         f"| Maresca–Curtin order of two alloys vs T | same | correct order | {n_right}/{len(piv)} temperatures | "
         "Right order everywhere; gap overstated at every temperature |",
         f"| Optional empirical high-T factor (not default) | same, leave-one-alloy-out | MAE above RT "
         f"{info['mae_raw_hot']:.0f} → {info['mae_loao_hot']:.0f} MPa | {info['n_hot']} tests, 2 alloys | "
         "Weak: helps at 1200–1600 °C, slightly worse at 600–1000 °C; opt-in only, cannot change any ranking |",
         f"| Rule-of-mixtures density | MPEA, refractory-only alloys | median abs. error "
         f"{dens['err_pct'].abs().median():.1f} %, RMS {rms_dens:.1f} % | {len(dens)} alloys "
         f"({len(rows_in)} in system: {', '.join(f'{e:+.1f} %' for e in rows_in['err_pct'])}) | Good |",
         f"| GP solidus, 68 / 95 % intervals | {len(pts) // 2} Thermo-Calc alloys, leave-one-out | coverage raw "
         f"{_pct(sol_raw[0])} / {_pct(sol_raw[1])}; conformal {_pct(c(cal, 'solidus_C', S['conf'], 'cov68'))} / "
         f"{_pct(c(cal, 'solidus_C', S['conf'], 'cov95'))} | {len(pts) // 2} | Raw sd overconfident, mostly because of one alloy (T3, section 3); conformal intervals calibrated |",
         f"| GP split temperature, 68 / 95 % | same ({n_cens} censored at 500 °C) | coverage raw "
         f"{_pct(c(cal, 'split_C', S['raw'], 'cov68'))} / {_pct(c(cal, 'split_C', S['raw'], 'cov95'))}; "
         f"with the pipeline's rms factor {_pct(c(cal, 'split_C', S['rms'], 'cov68'))} / "
         f"{_pct(c(cal, 'split_C', S['rms'], 'cov95'))} | {len(pts) // 2} | Raw too narrow; the factor the pipeline applies fixes it (slightly wide at 68 %) |",
         f"| GP, prospective by round | rounds 2–5, model fitted on earlier rounds | solidus 95 % coverage raw "
         f"{_pct(c(cal, 'solidus_C', S['praw'], 'cov95'))}, conformal {_pct(c(cal, 'solidus_C', S['pconf'], 'cov95'))}; "
         f"split raw {_pct(c(cal, 'split_C', S['praw'], 'cov95'))}, conformal {_pct(c(cal, 'split_C', S['pconf'], 'cov95'))} "
         f"| 36 | Use calibrated intervals, never raw GP sd |",
         "", "Thermo-Calc phase predictions (4 alloys, `finalists.md`) and the ductility indicators "
         "(4 alloys, `ductility.md`) are validated in their own reports and not repeated here.", ""]

    # ---- 1. strength vs temperature
    L += ["## 1. Strength against every measured W-Mo-Ta-Nb-V yield strength", "",
          "![Strength vs temperature](figures/strength_vs_temperature.png)", "",
          "All compression yield strengths in the MPEA dataset for alloys made only of W, Mo, Ta, Nb "
          "and V. Rows repeated by a later compilation (doi:10.1016/j.actamat.2019.06.032: same alloy, "
          "same value, 23 instead of 25 °C) are dropped. Predictions: `strength_model.yield_strength` "
          "at the test temperature, 10⁻³ s⁻¹ (Senkov et al.'s rate), nominal compositions, default "
          "arXiv-v3 law. Room temperature here is 298 K, so the 25 °C values differ by up to 2 MPa from "
          "`strength_model.md` (296 K).", "",
          "| Alloy | Processing | T (°C) | Measured (MPa) | Predicted (MPa) | Error | Measured / predicted |",
          "|---|---|---:|---:|---:|---:|---:|"]
    for _, r in d.sort_values(["alloy", "T_C"]).iterrows():
        tag = "" if r["main"] else " (excluded)"
        if r["alloy"] == "MoNbTaV" and r["process"] == "ANNEAL":
            tag = " (dataset label; as-cast per source, `finalists.md`)"
        L.append(f"| {r.alloy} | {r.process.lower()}{tag} | {r.T_C:.0f} | {r.measured:.0f} | {r.mc:.0f} | "
                 f"{r.error:+.0f} | {r.ratio:.2f} |")
    L += ["", "| Temperature band | Tests | Alloys | MAE (MPa) | Mean signed (MPa) | MAPE | Median measured/predicted | MAE, single-form law |",
          "|---|---:|---:|---:|---:|---:|---:|---:|"]
    for _, r in bands.iterrows():
        L.append(f"| {r.band} | {r.n} | {r.alloys} | {r.MAE:.0f} | {r.mean_signed:+.0f} | {r.MAPE_pct:.0f} % | "
                 f"{r.median_ratio:.2f} | {b(r.band, 'MAE', bands_in):.0f} |")
    L += ["", "**Reading.** At room temperature the model is within about 10 % on average, slightly low "
          "(4 of 5 tests underpredicted). From 800 °C up it underpredicts every point, and the shortfall grows with "
          "temperature: the measured alloys keep a plateau between 600 and 1000 °C that the model "
          "does not have. The authors report the same gap (900–1300 K in their text, 800–1100 K in an appendix). Two powder-processed specimens "
          "(WMoTaNbV 2612 MPa, MoNbTaW 1217 MPa) are excluded from the metrics: their fine grains "
          "and oxides add strengthening the model does not represent, and including them would "
          "make the room-temperature error look much worse "
          f"({d[~d['main']]['error'].abs().mean():.0f} MPa mean for those two).", "",
          "**Ranking at high temperature.** Only two alloys have a full high-temperature series. "
          f"WMoTaNbV is stronger than MoNbTaW at every test temperature, and so is the model "
          f"({n_right}/{len(piv)}). But the model overstates the gap at every temperature, most at 1600 °C:", "",
          "| T (°C) | Measured WMoTaNbV / MoNbTaW | Predicted |", "|---:|---:|---:|"]
    for T in piv.index:
        L.append(f"| {T:.0f} | {gap_meas[T]:.2f} | {gap_mc[T]:.2f} |")
    L += ["", "So the finalist strength ranking at 1000–1300 °C (`strength_model.md`) is supported "
          "in direction by one pair of alloys, but the predicted differences between finalists "
          "are probably exaggerated at those temperatures.", "",
          "**Independence caveat.** Maresca and Curtin compared their model with these same Senkov "
          "et al. data in their paper. Nothing in this pipeline is fitted to them, but the test is "
          "not one the model's authors had not seen.", ""]

    comp3, t3c, meas3 = NBMOTA
    pred3 = sm.yield_strength(comp3, t3c + 273.15)
    lt = line_tension_table()
    L += ["### A third alloy, from an independent source", "",
          f"Laser-clad NbMoTa (no W, no V) had a yield strength of {meas3:.0f} MPa at {t3c:.0f} °C (Li et al. 2019; "
          "research run 2026-12-22, C17). The model, at the measured composition, gives "
          f"**{pred3:.0f} MPa, {meas3 / pred3:.1f}× too low**. That is the same direction as the two alloys above, "
          "with a larger gap. At 25 °C the same material measured "
          f"{NBMOTA_RT:.0f} MPa against {sm.yield_strength(comp3, T_REF_K):.0f} predicted. It is not a clean benchmark: the material was as-deposited and about 12 % below "
          "full density. It is not included in the averages.", "",
          "### Does another published constant fix it?", "",
          "The model's line-tension coefficient is 1/12 in the paper used here and 1/6 in a later paper from the "
          "same group (Baruffi et al. 2022), who report better overall predictions with it for their alloys. "
          "Changing only that coefficient in this pipeline (they also use a slightly different Taylor factor "
          "and temperature law) gives these mean absolute errors in MPa:", "",
          "| Coefficient | " + " | ".join([rt, mid, hi]) + " | Finalist order at 1300 °C |",
          "|---|---:|---:|---:|---|"]
    for _, r in lt.iterrows():
        L.append(f"| {r.alpha} | {r[rt]:.0f} | {r[mid]:.0f} | {r[hi]:.0f} | {r.order_1300C} |")
    same = lt["order_1300C"].nunique() == 1
    L += ["", "No: 1/6 helps a little at 1200–1600 °C, and is worse at 600–1000 °C and much worse at room "
          "temperature. The pipeline keeps 1/12. The "
          f"finalist order is {'the same either way' if same else 'different'}.", "",
          "A separate attempt to predict high-temperature strength from other alloys' loss of strength failed its "
          "pre-registered test (`strength_retention.md`).", ""]

    # ---- optional correction
    fac = {T: float(np.exp(info["beta_all"] * _x(T))) for T in (1000, 1300)}
    L += ["### Optional empirical high-temperature factor (not the default)", "",
          "`validation.corrected(mc, T_C, beta)` multiplies the physics prediction by "
          "exp(β·(T − 298 K)/1000 K). It is 1 at room temperature, so the validated room-temperature "
          "physics is untouched, and it is never applied by any other module. One parameter was "
          "chosen before looking at the leave-one-alloy-out result; no other forms were tried.", "",
          "| Alloy held out | β fitted on the other alloys |", "|---|---:|"]
    for a, bb in info["betas"].items():
        if a in info["alloys_hot"]:
            L.append(f"| {a} | {bb:.3f} |")
    L += ["", "| Temperature band | MAE, physics only (MPa) | MAE, with held-out factor (MPa) |",
          "|---|---:|---:|"]
    for band in (mid, hi):
        L.append(f"| {band} | {b(band):.0f} | {b(band, 'MAE', corr_bands):.0f} |")
    L += ["", f"Fitted on both alloys, β = {info['beta_all']:.3f} (factor {fac[1000]:.2f} at 1000 °C, "
          f"{fac[1300]:.2f} at 1300 °C). Held-out log error {info['log_rmse_loao']:.2f} "
          f"(about ±{100 * (np.exp(info['log_rmse_loao']) - 1):.0f} %).", "",
          "**Verdict: weak support, opt-in only.** It lowers the error above room temperature from "
          f"{info['mae_raw_hot']:.0f} to {info['mae_loao_hot']:.0f} MPa, all of it at 1200–1600 °C; at "
          "600–1000 °C it is slightly worse than the physics alone. With two alloys from one "
          "study the leave-one-alloy-out test is a single swap, the two alloys need quite different β, "
          "and a smooth exponential cannot reproduce the 600–1000 °C plateau (it overpredicts "
          "WMoTaNbV at 600–800 °C). Because it multiplies every alloy by the same factor, it cannot "
          "change any ranking, which is how the pipeline uses strength. Use it only to give a rough "
          "upper-side estimate of absolute high-temperature strength, with the ± above.", ""]

    # ---- 2. finalist UQ
    sq = s_uq.set_index(["alloy", "T_C"])
    L += ["## 2. Uncertainty of the finalist properties (Monte Carlo)", "",
          "### Strength", "",
          "Sampled inputs (`uncertainty.INPUT_SPREAD`, 4000 draws): Nb C12 uniform 130–139 GPa and Mo "
          "C11 uniform 450–480 GPa (the spreads documented in `strength_model.py`); Nb lattice parameter "
          "uniform 3.3004–3.3063 Å (code value vs the unmatched value found); other lattice parameters "
          "±0.0004 Å; other Cij ±1 % (W) or ±2 % (1σ, assumed). Each draw also picks one of the three "
          "temperature laws. The second scenario adds an as-cast composition scatter of "
          f"{U.COMP_SD_AT:g} at.% per element (assumed; the tested NbTaVW ingot was off by up to 4.3 at.%).", "",
          "| Alloy | T (°C) | Nominal (MPa) | 90 % interval, inputs | 90 % interval, + composition |",
          "|---|---:|---:|---|---|"]
    for a in U.ORDER:
        for T in U.TEMPS_C:
            r = sq.loc[(a, T)]
            L.append(f"| {a} | {T} | {r.nominal:.0f} | {r.inputs_p05:.0f}–{r.inputs_p95:.0f} | "
                     f"{r.inputs_comp_p05:.0f}–{r.inputs_comp_p95:.0f} |")
    L += ["", "These intervals cover input uncertainty only. Add the model-form error from section 1: "
          f"about ±{b(rt, 'MAPE_pct'):.0f} % at room temperature, and at 1000–1600 °C the two measured "
          "alloys were 1.3–1.9× the prediction. The nominal 25 °C value sits near the low end of its "
          "interval because the two single-form temperature laws give 1–3 % higher room-temperature "
          "strength than the default law.", "",
          "| T (°C) | Scenario | " + " | ".join(c_ for c_ in s_rank.columns[2:]) + " |",
          "|---:|---|" + "---:|" * (len(s_rank.columns) - 2)]
    for _, r in s_rank.iterrows():
        L.append(f"| {r.T_C} | {r.scenario} | " + " | ".join(f"{r[c_]:.2f}" for c_ in s_rank.columns[2:]) + " |")
    L += ["", "**Reading.** Elemental-input and temperature-law uncertainty move all finalists "
          "together, so the order R5-1 > R5-2 > R5-13 > T6 > R5-4 never changes under them. What can "
          "change it is the composition actually cast: with 1 at.% scatter the full order holds in "
          f"{s_rank.iloc[1]['P(full order)']:.0%}–{s_rank['P(full order)'].iloc[1::2].max():.0%} of draws; R5-2 vs R5-13 is the "
          "least certain pair. R5-1 stays strongest in over 90 % of draws at every temperature. None "
          "of this includes the model-form error, which is as large as the whole finalist spread at "
          "room temperature.", ""]

    L += ["### Density", "",
          f"Rule of mixtures with 1 at.% composition scatter and a model error of {rms_dens:.1f} % (1σ; "
          f"RMS error against {len(dens)} refractory-only alloys, which is conservative: the two "
          "in-system alloys are within 0.6 %).", "",
          "| Alloy | Reported (g/cm³) | 90 % interval |", "|---|---:|---|"]
    for _, r in d_uq.iterrows():
        L.append(f"| {r.alloy} | {r.reported:.2f} | {r.p05:.2f}–{r.p95:.2f} |")
    L += ["", f"R5-4 is the lightest finalist in {U.density_rank_prob():.0%} of draws (the model "
          "error is applied as one shared bias, since a rule-of-mixtures error would affect similar "
          "alloys alike). Density is the best-determined property.", ""]

    L += ["### Solidus (GP surrogate at the finalists)", "",
          "The finalists' solidus values are direct Thermo-Calc results; the surrogate matters for "
          "new compositions (dashboard, optimizer). Held out, the GP reproduces each finalist:", "",
          "| Alloy | Thermo-Calc (°C) | GP, finalist held out (°C) | Raw GP sd (°C) |",
          "|---|---:|---:|---:|"]
    for _, r in g_uq.iterrows():
        L.append(f"| {r.alloy} | {r.thermocalc:.0f} | {r.gp_loo:.0f} | {r.gp_sd_raw:.1f} |")
    L += ["", "This is uncertainty relative to TCHEA6, not to experiment. The database's own solidus "
          "error for these alloys is unknown (no measured solidus in the repository), so the creep "
          "propagation below uses assumed scenarios.", ""]

    cq = c_uq.set_index(["scenario", "alloy"])
    scen = list(dict.fromkeys(c_uq["scenario"]))
    L += ["### Creep ranking (1300 °C)", "",
          "`creep.py` with the stress exponent n uniform 3–5, κ uniform 0.3–0.7, sampled shear "
          "modulus and Burgers vector, and the solidus uncertainty as independent normal errors "
          "per alloy (0, 25, 50 °C: assumptions, since TCHEA6's solidus error is unknown). The last "
          "scenario adds a per-alloy scatter of 0.5 in Q/(R·Tm) around Cahoon and Sherby's 17 "
          "(also an assumption).", "",
          "| Scenario | " + " | ".join(U.ORDER) + " |", "|---|" + "---|" * len(U.ORDER)]
    for sc in scen:
        L.append(f"| {sc} | " + " | ".join(
            f"{cq.loc[(sc, a), 'median']:.2f} ({cq.loc[(sc, a), 'p05']:.2f}–{cq.loc[(sc, a), 'p95']:.2f})"
            for a in U.ORDER) + " |")
    L += ["", "Creep strength relative to R5-1, median (90 % interval).", "",
          "| Scenario | " + " | ".join(c_rank.columns[1:]) + " |", "|---|" + "---:|" * (len(c_rank.columns) - 1)]
    for _, r in c_rank.iterrows():
        L.append(f"| {r.scenario} | " + " | ".join(f"{r[c_]:.2f}" for c_ in c_rank.columns[1:]) + " |")
    L += ["", "**Reading.** n and κ alone never change the creep order (as `creep.md` found). "
          "The order is only as good as the solidus differences: R5-2, R5-13 and T6 are 20–70 °C "
          "apart, so a 50 °C solidus error reshuffles them in about two-thirds of draws, and R5-1 "
          "stays first in only about 80 %. R5-4, 190 °C lower than the next alloy, stays last "
          "in essentially every draw. Treat the creep ranking as three groups: R5-1 (probably best), "
          "R5-2 / R5-13 / T6 (not separable), R5-4 (clearly worst).", ""]

    # ---- 3. GP calibration
    L += ["## 3. Gaussian-process calibration", "",
          "Coverage = fraction of held-out alloys inside the nominal 68 % / 95 % interval. Split "
          "temperature is censored at 500 °C (\"single-phase down to 500 °C\"); a censored alloy "
          "counts as covered if the interval reaches down to 500 °C. Schemes: raw GP sd; sd × "
          "the rms calibration factor that `active_learning.loo` computes (from all LOO errors, "
          "including the scored alloy, so slightly optimistic, and also recomputed without it); "
          "and a normalised jackknife conformal interval (sd × the empirical 68th / 95th "
          "percentile of |z| over the other alloys, no Gaussian assumption). Prospective rows fit "
          "and calibrate on earlier rounds only and score the next round.", "",
          "| T3 | Target | Scheme | n | 68 % coverage | 95 % coverage | Median 95 % half-width (°C) |",
          "|---|---|---|---:|---:|---:|---:|"]
    for lab, frame in (("in", cal), ("out", cal_wo)):
        for _, r in frame.iterrows():
            L.append(f"| {lab} | {r.target.replace('_C', '')} | {r.scheme} | {r.n} | {_pct(r.cov68)} | "
                     f"{_pct(r.cov95)} | {r.median_halfwidth95:.0f} |")
    f_sol = c(cal, "solidus_C", S["rms"], "factor")
    f_sol_wo = c(cal_wo, "solidus_C", S["rms"], "factor")
    f_spl = c(cal, "split_C", S["rms"], "factor")
    f_spl_wo = c(cal_wo, "split_C", S["rms"], "factor")
    L += ["", "**Reading.**", "",
          f"- The raw GP sd is too narrow for both targets (solidus 95 % coverage {_pct(sol_raw[1])} "
          f"in LOO, {_pct(c(cal, 'solidus_C', S['praw'], 'cov95'))} prospectively). Never quote raw GP sd.",
          f"- The rms calibration factor is dominated by one alloy. With T3 it is {f_sol:.1f} for the "
          f"solidus and {f_spl:.2f} for the split; without T3 it is {f_sol_wo:.1f} and {f_spl_wo:.2f}. "
          "With T3 the solidus factor makes the intervals about six times too wide for every other "
          "alloy (96 % inside the nominal 68 % interval). The optimizer (`mobo.py`), the API and the "
          "dashboard apply it to both targets, so their solidus ± values are about six times too wide. "
          "The split factor gives coverage close to nominal but is wider than needed because of T3.",
          "- The conformal intervals are close to nominal in leave-one-out for both targets and are "
          "robust to a single outlier. Prospectively the solidus 68 % interval is still too narrow "
          f"({_pct(c(cal, 'solidus_C', S['pconf'], 'cov68'))}) while the 95 % interval holds "
          f"({_pct(c(cal, 'solidus_C', S['pconf'], 'cov95'))}): the errors are heavier-tailed than "
          "Gaussian, so quote 95 % intervals.",
          "- Without T3 the raw solidus sd is roughly calibrated already (LOO "
          f"{_pct(c(cal_wo, 'solidus_C', S['raw'], 'cov68'))} / {_pct(c(cal_wo, 'solidus_C', S['raw'], 'cov95'))}), "
          "with a typical 95 % half-width of about 5 °C.", ""]

    L += ["### T3 looks like a mass-% entry error", "",
          "T3 is the largest outlier for both targets (solidus 140 °C below the leave-one-out "
          "prediction, split 162 °C above). The same check that found the round-2 mass-% batch "
          f"(`calphad_extra_points.csv`) was repeated with the GP fitted on the other {len(pts) // 2 - 1} alloys:", "",
          "| Composition tested | W | Mo | Ta | Nb | V | GP solidus | Thermo-Calc solidus | GP split | Thermo-Calc split |",
          "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for _, r in t3.iterrows():
        L.append(f"| {r.variant} | {r.W:.1f} | {r.Mo:.1f} | {r.Ta:.1f} | {r.Nb:.1f} | {r.V:.1f} | "
                 f"{r.pred_solidus:.0f} | {r.calc_solidus:.0f} | {r.pred_split:.0f} | {r.calc_split:.0f} |")
    L += ["", "Read as mass %, T3's recorded values reproduce both Thermo-Calc results to within "
          "2 °C; as recorded, the model misses by 140 and 162 °C. No other alloy shows this (scan of "
          "all 50 alloys for mass-% and shifted entries: T3 is the only one an alternative explains). "
          "**This is strong but indirect evidence; the data are left unchanged.** It should be "
          "confirmed by rerunning T3 at its intended mole-% composition in Thermo-Calc (access "
          "resumes after 2026-12-30). If confirmed, T3 should be re-labelled like R2-1m…R2-5m, "
          "which would also narrow the split-temperature uncertainty used in the optimizer. T3 is "
          "not a finalist and is single-phase in neither reading, so no finalist result changes.", ""]
    from pipeline.active_learning import SPLIT_GOAL
    lost = bc[bc["p_without"] < 0.9]
    kept = bc[bc["p_without"] >= 0.9]
    L += ["### The proposed batch depends on T3", "",
          f"The optimizer's batch (`mobo.md`) must have P(split < {SPLIT_GOAL:.0f} °C) ≥ 0.9. The same "
          "check with T3 left out, and with T3 read as mass %:", "",
          "| Pick | P, T3 as recorded | P, without T3 | P, T3 as mass % | Predicted split without T3 (°C) | "
          "Nearest calculated alloy (distance, at.%) | Its split (°C) |",
          "|---|---:|---:|---:|---:|---|---:|"]
    for _, r in bc.iterrows():
        ns = "none ≥ 500" if r.nearest_split <= 500 else f"{r.nearest_split:.0f}"
        L.append(f"| {r.id} | {r.p_as_recorded:.2f} | {r.p_without:.2f} | {r.p_as_mass_pct:.2f} | "
                 f"{r.split_without:.0f} | {r.nearest} ({r.nearest_dist:.1f}) | {ns} |")
    L += ["", f"**{' and '.join(lost['id'])} fail the constraint** once T3 is out or corrected; the other "
          f"{len(kept)} pass more clearly (P ≥ {kept['p_without'].min():.2f}). So rerun T3 first: one "
          "calculation decides whether these picks are worth running. The batch itself is left "
          "unchanged until then.", ""]

    # ---- findings about existing work
    L += ["## 4. Problems found in existing work", "",
          "Status after the December 2026 audit (`audit.md`).", "",
          "1. **T3 composition (data).** Probable mass-% entry, section 3. Unconfirmed until Thermo-Calc "
          "is available.",
          "2. **Calibration factor (`active_learning.loo`).** The rms factor is computed from all "
          "leave-one-out errors including each scored alloy's own, and one outlier dominates it. "
          f"`active_learning.md` reports the split factor as 1.5 on 34 alloys; on the current {len(pts) // 2} it is "
          f"{f_spl:.2f}, or {f_spl_wo:.2f} without T3. A robust alternative (conformal quantiles, "
          "section 3) is provided in `validation.py`. Decision: not switched on before T3 is rerun, "
          "because the rerun removes the cause (`audit.md`).",
          "3. **Solidus uncertainty (corrected statement).** This report and the README said the "
          "calibration factor was used only for the split temperature. That was wrong: the "
          f"optimizer, the API and the dashboard also multiply the solidus sd by {f_sol:.1f}.",
          "4. **Strength-model statement (fixed).** `strength_model.md` called the high-temperature "
          "values \"not validated here\"; it now quotes section 1.",
          "5. **MPEA duplicates (fixed).** Later compilations in the dataset quote earlier papers' "
          "strengths again. `hea_properties.py` now counts each measurement once "
          "(`strength_rows`; before → after values in `audit.md`).", ""]

    # ---- limitations
    L += ["## Limitations", "",
          "- **The high-temperature averages rest on two alloys from one study** (Senkov et al. 2011, "
          "cast, 10⁻³ s⁻¹), which the model's authors had also compared against. The dataset "
          "has no test of a finalist-like composition (30–35 % W, little V) at any temperature. Measurements found "
          "later, including one alloy near R5-1, are scored in `strength_new_data.md`; the model failed there.",
          "- Room-temperature strength: 4 alloys, 5 tests, all near-equiatomic and as-cast, at "
          "nominal compositions. Errors of ±10 % are as large as the whole finalist spread. On nine other alloys the "
          "mean error is much larger (`strength_new_data.md`).",
          "- The model uses room-temperature elastic constants at all temperatures. Its authors cite a "
          "10–15 % decrease up to 1900 K, which would make the high-temperature underprediction "
          "somewhat worse. Sources disagree on whether the shear modulus of V, Nb and Ta falls or rises "
          "with temperature, so the effect in these alloys is not established (research run 2026-12-22, P2).",
          "- Input spreads in the Monte Carlo are partly assumed (±1–2 % Cij, 1 at.% composition, "
          "solidus 25/50 °C, Q/(R·Tm) 0.5). The rank probabilities are conditional on them.",
          "- The GP is validated against Thermo-Calc, not experiment. All solidus and split "
          "statements inherit TCHEA6's unknown error for this system; the phase check in "
          "`finalists.md` covers only four equiatomic, single-phase alloys.",
          "- Coverage on 36–50 alloys has a sampling error of about ±7 percentage points at 68 % "
          "and ±3–4 at 95 %; differences between schemes smaller than that are not meaningful.",
          "- Creep: ranking only; no creep data exist for any alloy in this family in the dataset.",
          ""]
    return "\n".join(L)


def main():
    text = build()
    (P.REPORTS / "validation.md").write_text(text)
    print(text)


if __name__ == "__main__":
    main()
