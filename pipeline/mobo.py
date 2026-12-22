#!/usr/bin/env python3
"""
mobo.py - Constrained multi-objective Bayesian optimization over W-Mo-Ta-Nb-V.

Four objectives, each from the best model the project has for it:
  solidus (C), maximise       Gaussian process on 50 Thermo-Calc (TCHEA6) results
  yield strength 1300 C, max  Maresca-Curtin physics model (strength_model.py, no fitting)
  density (g/cm3), minimise   rule of mixtures
  gamma_usf (J/m2), minimise  ductility proxy: MACE-MPA-0 stacking-fault energy, predicted by
                              Delta-learning = rule of mixtures of the elemental MACE values
                              plus a GP fitted to the residuals of alloy SQS calculations
                              (gamma_usf separates R5-4 from R5-1 cleanly; D is noisier)
Constraint: calibrated P(split < 550 C) >= 0.9 from the split-temperature GP. This is 50 C
looser than the "single-phase to 500 C" label used for calculated alloys.

Acquisition: Monte-Carlo expected hypervolume improvement (EHVI) over the current front of
Thermo-Calc-verified single-phase alloys, sampling the two uncertain objectives (solidus,
gamma_usf) from their GP posteriors. A batch is built greedily: after each pick the front is
updated with that pick's mean prediction ("Kriging believer").

Writes data/rounds/mobo_proposal.csv, data/mlip/usf_model_loo.csv, reports/mobo.md and
reports/figures/mobo_front.png.
Usage: python -m pipeline.mobo [--batch 8] [--seed 0]
"""
from __future__ import annotations

import argparse

import numpy as np
import pandas as pd
from scipy.stats import norm, spearmanr
from sklearn.gaussian_process import GaussianProcessRegressor
from sklearn.gaussian_process.kernels import RBF, ConstantKernel
from sklearn.model_selection import LeaveOneOut

from pipeline import active_learning as al
from pipeline import paths as P
from pipeline.strength_model import yield_strength

ELS = al.ELS
P_MIN = 0.9
T_YS_C = 1300
OBJ = ["solidus_C", "YS_1300C_MPa", "density_gcc", "usf_Jm2"]
SENSE = np.array([1, 1, -1, -1])          # +1 maximise, -1 minimise


# ---------------- objectives ----------------

def density(X: np.ndarray) -> np.ndarray:
    from pymatgen.core import Element
    M = np.array([float(Element(e).atomic_mass) for e in ELS])
    V = M / np.array([float(Element(e).density_of_solid) / 1000 for e in ELS])
    return (X @ M) / (X @ V)


def strength(X: np.ndarray) -> np.ndarray:
    return np.array([yield_strength(dict(zip(ELS, 100 * x)), T_K=T_YS_C + 273.15) for x in X])


def usf_runs():
    """Every SQS gamma_usf run (alloy_d.csv and alloy_usf.csv), one row per alloy and seed."""
    rows = []
    for f in ("alloy_d.csv", "alloy_usf.csv"):
        p = P.DATA / "mlip" / f
        if p.exists():
            d = pd.read_csv(p)
            rows.append(d[["alloy", "seed", "usf110"]])
    return pd.concat(rows).drop_duplicates(["alloy", "seed"])


def pooled_sd(d):
    """Pooled within-alloy standard deviation of single-cell gamma_usf, and its degrees of freedom."""
    g = [x.to_numpy() for _, x in d.groupby("alloy")["usf110"] if len(x) > 1]
    dof = sum(len(x) - 1 for x in g)
    if dof == 0:
        return SQS_SD_PRIOR, 0
    return float(np.sqrt(sum(((x - x.mean()) ** 2).sum() for x in g) / dof)), dof


def _usf_data():
    """Seed-averaged alloy gamma_usf from every SQS run."""
    from pipeline.mlip_alloy_d import composition
    d = usf_runs()
    g = d.groupby("alloy")["usf110"].agg(["mean", "std", "count"]).reset_index()
    X = []
    for a in g["alloy"]:
        c = composition(a)
        x = np.array([c.get(e, 0.0) for e in ELS], float)
        X.append(x / x.sum())
    return np.array(X), g


def usf_rom(X: np.ndarray) -> np.ndarray:
    e = pd.read_csv(P.DATA / "mlip" / "elemental_planar.csv").set_index("element")
    return X @ e.loc[ELS, "usf_mace"].to_numpy()


SQS_SD_PRIOR = 0.13   # J/m2, first estimate (6 seeds each of R5-1/R5-4); used only with no repeats
SQS_SD, SQS_DOF = pooled_sd(usf_runs())   # pooled over every alloy with more than one cell


def _usf_gp(seed, counts):
    """Noise per alloy = single-cell scatter / sqrt(number of cells)."""
    k = ConstantKernel(0.05, (1e-4, 1)) * RBF([0.3] * len(ELS), (0.05, 5))
    return GaussianProcessRegressor(k, alpha=SQS_SD ** 2 / np.asarray(counts, float),
                                    normalize_y=False, n_restarts_optimizer=5, random_state=seed)


class UsfModel:
    """Delta-learning: rule of mixtures + GP on the residual."""

    def __init__(self, seed=0):
        self.X, self.table = _usf_data()
        self.y = self.table["mean"].to_numpy()
        self.n = self.table["count"].to_numpy()
        self.gp = _usf_gp(seed, self.n).fit(self.X, self.y - usf_rom(self.X))
        self.seed = seed
        lu = self.loo()
        z = (lu["delta_gp"] - lu["measured"]) / np.sqrt(lu["sd"] ** 2 + SQS_SD ** 2 / self.n)
        self.calib = max(float(np.sqrt(np.mean(z ** 2))), 1.0)

    def predict(self, X, return_std=False):
        mu, sd = self.gp.predict(X, return_std=True)
        mu = mu + usf_rom(X)
        return (mu, sd * getattr(self, "calib", 1.0)) if return_std else mu

    def loo(self):
        rows = []
        for tr, te in LeaveOneOut().split(self.X):
            g = _usf_gp(self.seed, self.n[tr]).fit(self.X[tr], self.y[tr] - usf_rom(self.X[tr]))
            mu, sd = g.predict(self.X[te], return_std=True)
            rows.append({"alloy": self.table["alloy"].iloc[te[0]], "measured": self.y[te[0]],
                         "rom": float(usf_rom(self.X[te])[0]),
                         "delta_gp": float(mu[0] + usf_rom(self.X[te])[0]), "sd": float(sd[0])})
        return pd.DataFrame(rows)


# ---------------- hypervolume ----------------

def pareto_mask(Y: np.ndarray) -> np.ndarray:
    """Y in 'larger is better' form."""
    keep = np.ones(len(Y), bool)
    for i in range(len(Y)):
        keep[i] = not ((Y >= Y[i]).all(1) & (Y > Y[i]).any(1)).any()
    return keep


class HV:
    """Monte-Carlo hypervolume in normalised 'larger is better' space [0, 1]^4."""

    def __init__(self, front, n=6000, seed=0):
        self.U = np.random.default_rng(seed).random((n, front.shape[1]))
        self.dom = self._dominated(front)

    def _dominated(self, F):
        if len(F) == 0:
            return np.zeros(len(self.U), bool)
        return (F[:, None, :] >= self.U[None]).all(2).any(0)

    def value(self):
        return float(self.dom.mean())

    def ehvi(self, samples):
        """samples: (S, 4) draws of one candidate; mean newly dominated fraction."""
        new = (samples[:, None, :] >= self.U[None]).all(2) & ~self.dom[None]
        return float(new.mean(1).mean())

    def add(self, y):
        self.dom |= (y[None] >= self.U).all(1)


# ---------------- main ----------------

def batch_ids(rows: list[dict]) -> list[str]:
    """IDs for a proposal. A BO number always means one composition: a batch that repeats a
    frozen one (data/rounds/mobo_batch*_points.csv) keeps its IDs, anything new continues
    after the highest number ever used."""
    used = 0
    comps = [tuple(float(r[e]) for e in ELS) for r in rows]
    for f in sorted(P.ROUNDS.glob("mobo_batch*_points.csv")):
        b = pd.read_csv(f)
        if [tuple(float(r[e]) for e in ELS) for _, r in b.iterrows()] == comps:
            return b["id"].tolist()
        used = max(used, *(int(i.split("-")[1]) for i in b["id"]))
    return [f"BO-{used + k}" for k in range(1, len(rows) + 1)]


def run(batch: int = 8, seed: int = 0, n_pool: int = 6000, n_mc: int = 24,
        table: pd.DataFrame | None = None, planned: np.ndarray | None = None) -> dict:
    """table: Thermo-Calc results to learn from (default: the committed study table).
    planned: mole fractions already going to be calculated; they join the front at their
    predicted means before the first pick, so new picks complement them."""
    rng = np.random.default_rng(seed)
    d = pd.read_csv(P.COMPARISON) if table is None else table
    Xd = d[ELS].to_numpy() / 100
    cv_split = al.loo(Xd, d["split_C"].to_numpy(), seed)
    cv_sol = al.loo(Xd, d["solidus_C"].to_numpy(), seed)
    m_split = al.gp(seed).fit(Xd, d["split_C"].to_numpy())
    m_sol = al.gp(seed).fit(Xd, d["solidus_C"].to_numpy())
    usf = UsfModel(seed)
    loo_usf = usf.loo()

    # observed front: Thermo-Calc single-phase alloys, measured solidus
    ok = d["single_to_500"].astype(bool).to_numpy()
    Xo = Xd[ok]
    Yo = np.column_stack([d.loc[ok, "solidus_C"], strength(Xo), density(Xo), usf.predict(Xo)])

    # candidate pool and constraint
    Xp = al.pool(n_pool, rng)
    mu_s, sd_s = m_split.predict(Xp, return_std=True)
    p_ok = norm.cdf((al.SPLIT_GOAL - mu_s) / np.maximum(sd_s * cv_split["calib"], 1e-6))
    feas = p_ok >= P_MIN
    Xp, p_ok = Xp[feas], p_ok[feas]
    sol_mu, sol_sd = m_sol.predict(Xp, return_std=True)
    sol_sd *= cv_sol["calib"]
    u_mu, u_sd = usf.predict(Xp, return_std=True)
    ys, rho = strength(Xp), density(Xp)
    Yp = np.column_stack([sol_mu, ys, rho, u_mu])

    # normalisation to [0,1], larger is better, reference = worst observed/pool value
    allY = np.vstack([Yo, Yp]) * SENSE
    lo, hi = allY.min(0), allY.max(0)
    norm_ = lambda Y: (Y * SENSE - lo) / (hi - lo)
    front_o = norm_(Yo)[pareto_mask(norm_(Yo))]
    hv = HV(front_o, seed=seed)
    if planned is not None:
        Yk = np.column_stack([m_sol.predict(planned), strength(planned), density(planned), usf.predict(planned)])
        for y in norm_(Yk):
            hv.add(y)
    hv0 = hv.value()

    # EHVI for every feasible candidate, then greedy batch
    z = rng.standard_normal((n_mc, 2))
    def draws(i):
        Y = np.tile(Yp[i], (n_mc, 1))
        Y[:, 0] = sol_mu[i] + sol_sd[i] * z[:, 0]
        Y[:, 3] = u_mu[i] + u_sd[i] * z[:, 1]
        return norm_(Y)
    picks, gains = [], []
    cand = np.arange(len(Xp))
    for _ in range(batch):
        e = np.array([hv.ehvi(draws(i)) * p_ok[i] for i in cand])
        j = cand[int(np.argmax(e))]
        picks.append(j)
        gains.append(float(e.max()))
        hv.add(norm_(Yp[j][None])[0])
        cand = cand[cand != j]
    hv_after = hv.value()

    # baseline: same-size random feasible batch, expected-mean HV gain (20 repeats)
    base = []
    for r in range(20):
        h = HV(front_o, seed=seed)
        for j in np.random.default_rng(100 + r).choice(len(Xp), batch, replace=False):
            h.add(norm_(Yp[j][None])[0])
        base.append(h.value() - hv0)

    rows = []
    for j, g in zip(picks, gains):
        pct = {e: round(100 * Xp[j, i], 1) for i, e in enumerate(ELS) if e != "W"}
        pct["W"] = round(100 - sum(pct.values()), 1)
        rows.append({"id": "", **{e: pct[e] for e in ELS},
                     "p_single_phase": round(float(p_ok[j]), 2),
                     "pred_solidus_C": round(float(sol_mu[j])), "solidus_sd_C": round(float(sol_sd[j])),
                     "YS_1300C_MPa": round(float(ys[j])), "density_gcc": round(float(rho[j]), 2),
                     "pred_usf_Jm2": round(float(u_mu[j]), 2), "usf_sd_Jm2": round(float(u_sd[j]), 2),
                     "ehvi": round(g, 4)})
    prop = pd.DataFrame(rows)
    prop["id"] = batch_ids(rows)
    obs = d.loc[ok, ["alloy"] + ELS].reset_index(drop=True)
    obs[OBJ] = Yo
    obs["on_front"] = pareto_mask(norm_(Yo))
    return {"prop": prop, "obs": obs, "loo_usf": loo_usf, "cv_split": cv_split, "cv_sol": cv_sol,
            "n_feas": int(feas.sum()), "n_pool": n_pool, "hv0": hv0, "hv_after": hv_after,
            "hv_random": (float(np.mean(base)), float(np.std(base))), "usf": usf,
            "pool_Y": Yp}


def figure(res, out=None):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    out = out or P.FIGURES / "mobo_front.png"
    o, p, Y = res["obs"], res["prop"], res["pool_Y"]
    pairs = [("solidus_C", "usf_Jm2", "Solidus (°C)", "γ_usf (J/m²), lower = more ductile"),
             ("YS_1300C_MPa", "density_gcc", "Yield strength at 1300 °C (MPa)", "Density (g/cm³)")]
    pcol = {"solidus_C": "pred_solidus_C", "usf_Jm2": "pred_usf_Jm2",
            "YS_1300C_MPa": "YS_1300C_MPa", "density_gcc": "density_gcc"}
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.6), dpi=150)
    for ax, (a, b, la, lb) in zip(axes, pairs):
        ia, ib = OBJ.index(a), OBJ.index(b)
        ax.scatter(Y[:, ia], Y[:, ib], s=4, c="#dee2e6", label="Feasible pool (predicted)")
        ax.scatter(o[a], o[b], s=22, c="#6c757d", label="Thermo-Calc single-phase alloys")
        f = o[o["on_front"]]
        ax.scatter(f[a], f[b], s=36, facecolor="none", edgecolor="#264653", lw=1.2,
                   label="Current Pareto front (4 objectives)")
        fin = o[o["alloy"].isin(["R5-1", "R5-4"])]
        for _, r in fin.iterrows():
            ax.annotate(r["alloy"], (r[a], r[b]), xytext=(4, 3), textcoords="offset points", fontsize=7)
        ax.scatter(p[pcol[a]], p[pcol[b]], s=60, marker="*", c="#e76f51", edgecolor="k", lw=0.4,
                   label="Proposed batch (EHVI)", zorder=5)
        for _, r in p.iterrows():
            ax.annotate(r["id"], (r[pcol[a]], r[pcol[b]]), xytext=(4, -8), textcoords="offset points",
                        fontsize=6.5, color="#9d0208")
        ax.set_xlabel(la)
        ax.set_ylabel(lb)
    axes[0].legend(fontsize=7, frameon=False, loc="best")
    fig.suptitle("Constrained multi-objective Bayesian optimization (single-phase BCC, P ≥ 0.9)",
                 fontsize=10)
    fig.tight_layout()
    fig.savefig(out)
    plt.close(fig)
    return out


def seed_table():
    """Seed 1 vs seed 2 for alloys with exactly those two cells: how noisy is one cell?"""
    d = usf_runs()
    w = d.pivot_table(index="alloy", columns="seed", values="usf110")
    if 2 not in w.columns:
        return []
    w = w[w[1].notna() & w[2].notna()]
    diff = w[2] - w[1]
    L = ["### Seed-to-seed scatter (second SQS cell)\n",
         "| Alloy | Seed 1 | Seed 2 | Difference |", "|---|---:|---:|---:|"]
    for a, r in w.iterrows():
        L.append(f"| {a} | {r[1]:.2f} | {r[2]:.2f} | {r[2] - r[1]:+.2f} |")
    L.append(f"\nMean |difference| {diff.abs().mean():.3f} J/m², largest {diff.abs().max():.2f} "
             f"({diff.abs().idxmax()}); mean signed difference {diff.mean():+.3f} (no systematic "
             "shift between seeds). A single cell is therefore good to about ±0.1 J/m², comparable "
             "to the Δ-learning error, so further gains in the model need more alloys rather than "
             "more seeds of the same alloys.\n")
    return L


def check_section(path=None):
    """Independent check: MACE gamma_usf of proposed compositions vs the prediction made for them."""
    path = path or P.DATA / "mlip" / "mobo_check_usf.csv"
    if not path.exists():
        return []
    d = pd.read_csv(path)
    g = d.groupby("alloy").agg(usf=("usf110", "mean"), n=("usf110", "size"),
                               pred=("pred_usf_Jm2", "first"), sd=("usf_sd_Jm2", "first"),
                               **{e: (e, "first") for e in ELS}).reset_index()
    g = g.sort_values("alloy", key=lambda s: s.str.extract(r"(\d+)$")[0].astype(int), ignore_index=True)
    g["rom"] = usf_rom(g[ELS].to_numpy() / g[ELS].to_numpy().sum(1, keepdims=True))
    g["err"] = g["pred"] - g["usf"]
    g["z"] = g["err"] / np.sqrt(g["sd"] ** 2 + SQS_SD ** 2 / g["n"])
    L = ["## Check of the proposal against new MACE calculations\n",
         "γ_usf computed with MACE-MPA-0 on new SQS cells of the proposed compositions, which are "
         "not in the Δ-learning training set (`data/mlip/mobo_check_usf.csv`; the prediction "
         "stored there is the one in the proposal at the time of the run).\n",
         "| ID | W | Mo | Ta | Nb | V | Predicted (± sd) | MACE SQS | Cells | Error | z | Rule of mixtures |",
         "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for _, r in g.iterrows():
        L.append(f"| {r['alloy']} | " + " | ".join(f"{r[e]:.1f}" for e in ELS) +
                 f" | {r['pred']:.2f} ± {r['sd']:.2f} | {r['usf']:.2f} | {r['n']} | {r['err']:+.2f} | "
                 f"{r['z']:+.1f} | {r['rom']:.2f} |")
    if len(g) >= 3:
        rho = spearmanr(g["pred"], g["usf"]).statistic
        L.append(f"\nn = {len(g)}. Mean absolute error {g['err'].abs().mean():.3f} J/m² "
                 f"(rule of mixtures {(g['rom'] - g['usf']).abs().mean():.3f}); mean signed error "
                 f"{g['err'].mean():+.3f}; {int((g['z'].abs() <= 2).sum())} of {len(g)} within 2σ "
                 f"(σ includes the {SQS_SD:.2f} J/m² single-cell scatter); Spearman ρ {rho:.2f}. "
                 "Compare with the leave-one-out MAE on the training alloys above.\n")
        out = g.loc[g["z"].abs() > 2, "alloy"]
        if len(out):
            L.append(f"Outside 2σ: {', '.join(out)}. MACE gives a higher γ_usf than predicted for "
                     f"{int((g['err'] < 0).sum())} of {len(g)}, so the surrogate is probably a little optimistic about ductility.\n")
    return L


def finalist_check(model) -> list[str]:
    """Pre-registered (2026-12-22-larger-cells.md): R5-13, a finalist with no earlier MACE value."""
    d = pd.read_csv(P.DATA / "mlip" / "finalist_check_usf.csv")
    x = d[ELS].iloc[[0]].to_numpy(float)
    mu, sd = model.predict(x / x.sum(), return_std=True)
    got, n = d["usf110"].mean(), len(d)
    z = (mu[0] - got) / np.sqrt(sd[0] ** 2 + SQS_SD ** 2 / n)
    return [f"**R5-13** (pre-registered, not used for training): predicted {mu[0]:.2f}, MACE {got:.2f} J/m² ({n} cells), "
            f"z = {z:+.1f}: {'within' if abs(z) <= 2 else 'outside'} 2σ.\n"]


def without_strength(res, seed: int = 0) -> dict:
    """The batch's hypervolume gain when the strength objective is ignored, against random batches."""
    p, o, k = res["prop"], res["obs"], [0, 2, 3]
    Yo, pool = o[OBJ].to_numpy()[:, k], res["pool_Y"][:, k]
    Yb = p[["pred_solidus_C", "density_gcc", "pred_usf_Jm2"]].to_numpy(float)
    s = np.asarray(SENSE)[k]
    allY = np.vstack([Yo, pool]) * s
    lo, hi = allY.min(0), allY.max(0)
    n = lambda Y: (Y * s - lo) / (hi - lo)
    front = n(Yo)[pareto_mask(n(Yo))]

    def gain(Y):
        h = HV(front, seed=seed)
        v = h.value()
        for y in n(Y):
            h.add(y)
        return h.value() - v

    rnd = [gain(pool[np.random.default_rng(100 + r).choice(len(pool), len(p), replace=False)]) for r in range(20)]
    alone = {i: gain(y[None]) for i, y in zip(p["id"], Yb)}
    return {"alone": alone, "batch": gain(Yb), "random": float(np.mean(rnd)), "sd": float(np.std(rnd)), "best_random": float(max(rnd))}


def strain_section(model) -> list[str]:
    """Exploratory: the gamma_usf surrogate against measured room-temperature compressive strain."""
    from pipeline.ductility import in_system_strain
    t = in_system_strain()
    X = t[ELS].to_numpy(float)
    t["usf"] = model.predict(X / X.sum(1, keepdims=True))
    a, b = (spearmanr(t[k], t["strain"]) for k in ("usf", "VEC"))
    return ["## Does γ_usf track measured ductility? (exploratory)\n",
            f"For the {len(t)} W-Mo-Ta-Nb-V alloys with a measured room-temperature compressive strain (`ductility.md`), the "
            f"rank correlation of predicted γ_usf with strain is {a.statistic:.2f} (p = {a.pvalue:.3f}). The sign is right: lower "
            f"γ_usf, more strain. Plain VEC does as well ({b.statistic:.2f}), so on these data γ_usf is a supported proxy but not a "
            "better one. The strains come from different laboratories and this was not pre-registered.\n"]


def report(res) -> str:
    p, o, lu = res["prop"], res["obs"], res["loo_usf"]
    mae_rom = (lu["rom"] - lu["measured"]).abs().mean()
    mae_gp = (lu["delta_gp"] - lu["measured"]).abs().mean()
    rho_rom = spearmanr(lu["rom"], lu["measured"]).statistic
    rho_gp = spearmanr(lu["delta_gp"], lu["measured"]).statistic
    rm, rs = res["hv_random"]
    t = res["usf"].table
    L = ["# Multi-objective Bayesian optimization\n",
         "Code: `pipeline/mobo.py`. Picks the next compositions to calculate by how much they are "
         "expected to grow the four-objective Pareto front, rather than by one goal at a time "
         "(`active_learning.py`) or by spreading along a predicted front (`study_design.py`).\n",
         "## Objectives and models\n",
         "| Objective | Direction | Model | Check |", "|---|---|---|---|",
         f"| Solidus | max | Gaussian process on {len(pd.read_csv(P.COMPARISON))} Thermo-Calc results | "
         f"leave-one-out MAE {res['cv_sol']['mae']:.0f} °C |",
         f"| Yield strength at {T_YS_C} °C | max | Maresca–Curtin, elemental inputs (`strength_model.py`) | "
         "mean error 154 MPa on four alloys but 346 MPa on nine unseen ones, at room temperature (`strength_new_data.md`) |",
         "| Density | min | rule of mixtures | 0.3 % median error on measured alloys |",
         f"| γ_usf (110)[111] | min | Δ-learning: rule of mixtures of MACE elemental values + GP "
         f"on SQS residuals ({len(t)} alloys, {int(t['count'].sum())} SQS cells) | leave-one-out below |",
         f"| Constraint: split below {al.SPLIT_GOAL:.0f} °C | P ≥ {P_MIN} | split-temperature GP, calibrated | "
         f"leave-one-out MAE {res['cv_split']['mae']:.0f} °C |\n",
         "γ_usf stands in for ductility because it separated R5-4 from R5-1 with no overlap across "
         "six random cells each, while D's surface-energy half added scatter (`mlip_alloy_d.md`).\n",
         "## Δ-learning check for γ_usf (leave-one-alloy-out)\n",
         "| Alloy | SQS mean | Rule of mixtures | Δ-learning GP (± sd) |", "|---|---:|---:|---:|"]
    for _, r in lu.iterrows():
        L.append(f"| {r['alloy']} | {r['measured']:.2f} | {r['rom']:.2f} | {r['delta_gp']:.2f} ± {r['sd']:.2f} |")
    L.append(f"\nMean absolute error: rule of mixtures {mae_rom:.3f} J/m², Δ-learning {mae_gp:.3f} J/m². "
             f"Spearman ρ: {rho_rom:.2f} vs {rho_gp:.2f}. The rule of mixtures underestimates "
             "γ_usf for every alloy (chemical disorder raises the fault energy) but already ranks "
             "them well; the GP removes most of the offset at the cost of slightly noisier ranking, "
             "and is least accurate for the W-rich alloys (T6, R5-8). "
             f"Every training alloy except MoNbTaVW now has at least two SQS cells; the pooled "
             f"single-cell scatter is {SQS_SD:.3f} J/m² ({SQS_DOF} degrees of freedom), which sets "
             "the GP noise (divided by the number of cells per alloy). Model uncertainty is "
             f"inflated by a leave-one-out calibration factor of {res['usf'].calib:.2f}.\n")
    L += seed_table()
    Yp = res["pool_Y"]
    r_su = spearmanr(Yp[:, 0], Yp[:, 3]).statistic
    L.append(f"**Trade-off found:** across the feasible pool, predicted solidus and γ_usf are "
             f"strongly correlated (Spearman ρ = {r_su:.2f}): compositions that melt higher also resist "
             "dislocation nucleation more. No composition is best on both, which is why the batch "
             "spans the front instead of converging on one alloy.\n")
    L += ["## Acquisition\n",
          f"{res['n_feas']} of {res['n_pool']} random compositions (each element 5–35 %) pass the "
          f"single-phase constraint. The current front is the {int(o['on_front'].sum())} non-dominated "
          f"alloys among the {len(o)} Thermo-Calc single-phase alloys (with four objectives almost "
          "every alloy is non-dominated, which is why hypervolume, not front membership, is the "
          "measure used). Expected hypervolume "
          "improvement is estimated by Monte Carlo, sampling solidus and γ_usf from their posteriors "
          "and weighting by the probability of staying single-phase.\n",
          f"- Normalised hypervolume of the current front: {res['hv0']:.3f}",
          f"- After the proposed batch (at predicted means): {res['hv_after']:.3f} "
          f"(+{res['hv_after'] - res['hv0']:.3f})",
          f"- Same-size random feasible batch: +{rm:.3f} ± {rs:.3f} (20 draws)\n",
          "## Proposed batch\n",
          "Order for Thermo-Calc entry is Mo, Ta, Nb, V with W as balance, mole percent.\n",
          "| ID | Mo | Ta | Nb | V | W | P(single) | Solidus (°C) | YS 1300 °C (MPa) | Density | γ_usf (J/m²) | EHVI |",
          "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for _, r in p.iterrows():
        L.append(f"| {r['id']} | {r['Mo']} | {r['Ta']} | {r['Nb']} | {r['V']} | {r['W']} | {r['p_single_phase']} | "
                 f"{r['pred_solidus_C']} ± {r['solidus_sd_C']} | {r['YS_1300C_MPa']} | {r['density_gcc']} | "
                 f"{r['pred_usf_Jm2']} ± {r['usf_sd_Jm2']} | {r['ehvi']} |")
    L += ["", "![Pareto front and proposal](figures/mobo_front.png)\n",
          "## Current front (Thermo-Calc alloys)\n",
          "| Alloy | Solidus | YS 1300 °C | Density | γ_usf (model) |", "|---|---:|---:|---:|---:|"]
    for _, r in o[o["on_front"]].sort_values("solidus_C", ascending=False).iterrows():
        L.append(f"| {r['alloy']} | {r['solidus_C']:.0f} | {r['YS_1300C_MPa']:.0f} | "
                 f"{r['density_gcc']:.2f} | {r['usf_Jm2']:.2f} |")
    L += [""] + check_section() + finalist_check(res["usf"])
    L += [""] + strain_section(res["usf"])
    w = without_strength(res)
    none = [i for i, v in w["alone"].items() if v == 0]
    L += ["## If the strength objective is wrong\n",
          "The strength model failed on unseen alloys (`strength_new_data.md`), and its ranking at 1300 °C is poor. Scored on "
          f"solidus, density and γ_usf alone, the batch adds {w['batch']:+.3f} to the hypervolume, against "
          f"{w['random']:+.3f} ± {w['sd']:.3f} for a random feasible batch. But all of that comes from "
          f"{' and '.join(i for i in w['alone'] if i not in none)}. "
          f"**{', '.join(none)} add nothing:** an alloy already calculated is at least as good on all three. "
          "`mobo_robust.md` proposes a batch that does not depend on the strength model.\n"]
    L += ["", "## Caveats\n",
          f"- The constraint is a split below {al.SPLIT_GOAL:.0f} °C, 50 °C looser than \"single-phase to "
          "500 °C\", so a pick can meet it and still split just above 500 °C.",
          f"- The solidus sd is multiplied by a calibration factor of {res['cv_sol']['calib']:.1f}, "
          "almost all of it caused by one suspect alloy (T3). `validation.md` section 3 shows which "
          "picks depend on T3.",
          "- Only solidus and γ_usf carry uncertainty; strength and density are deterministic model "
          "outputs, so EHVI cannot account for their model error.",
          "- Maresca–Curtin underpredicts measured strength at high temperature (literature notes, "
          "C40), and its ranking of measured alloys at 1300 °C is poor (`strength_new_data.md`).",
          "- γ_usf is an MLIP quantity (V, Ta biased) and a ductility proxy, not a ductility "
          "prediction; the GP is trained on few alloys and its uncertainty grows away from them.",
          "- The batch is a proposal for Thermo-Calc (and MACE γ_usf) runs; nothing here is "
          "experimentally verified.\n"]
    return "\n".join(L)


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--batch", type=int, default=8)
    ap.add_argument("--seed", type=int, default=0)
    a = ap.parse_args(argv)
    res = run(a.batch, a.seed)
    res["prop"].to_csv(P.ROUNDS / "mobo_proposal.csv", index=False)
    res["loo_usf"].to_csv(P.DATA / "mlip" / "usf_model_loo.csv", index=False)
    figure(res)
    (P.REPORTS / "mobo.md").write_text(report(res))
    print(report(res))


if __name__ == "__main__":
    main()
