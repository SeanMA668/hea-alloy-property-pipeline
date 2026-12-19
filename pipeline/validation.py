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
    out["rms_z"] = float(np.sqrt(np.mean(((y - mu) / sd)[~cens] ** 2)))
    return out


def round_of(alloy: str) -> int:
    return int(alloy[1]) if alloy.startswith("R") else 1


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

    d["round"] = d["alloy"].map(round_of)
    for t, cens in (("solidus_C", None), ("split_C", 500.0)):
        Y, M, S, F, Q68, Q95 = [], [], [], [], [], []
        for k in sorted(d["round"].unique())[1:]:
            tr, te = d[d["round"] < k], d[d["round"] == k]
            Xtr, ytr = tr[al.ELS].to_numpy() / 100, tr[t].to_numpy()
            m_l, s_l = _gp_loo(Xtr, ytr, seed)
            z = _abs_z(ytr, m_l, s_l, cens)
            m, s = al.gp(seed).fit(Xtr, ytr).predict(te[al.ELS].to_numpy() / 100, return_std=True)
            s = np.maximum(s, 1e-6)
            Y.append(te[t].to_numpy()); M.append(m); S.append(s)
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


# ---------------------------------------------------------------- figure

def strength_figure(d: pd.DataFrame, beta: float, out=None):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from pipeline.figures import BLUE, ORANGE, INK, INK2, MUTED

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


if __name__ == "__main__":
    from pipeline import uncertainty
    uncertainty.write_report()
