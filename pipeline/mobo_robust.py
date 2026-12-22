#!/usr/bin/env python3
"""
mobo_robust.py - A Thermo-Calc batch that needs neither the strength model nor an answer on T3.

mobo.py chooses compositions on four objectives. One of them, Maresca-Curtin strength, failed on
unseen alloys (strength_new_data.md), and two of its picks depend on the suspect point T3. This
module repeats the choice with
  - three objectives: solidus, density, gamma_usf;
  - the split limit met with P >= 0.9 both with T3 as recorded and with T3 read as mass %;
  - the gamma_usf surrogate also trained on the MACE cells computed since (BO-1 to BO-10, R5-13).
The batch is frozen in data/rounds/mobo_batch2_points.csv.

Writes reports/mobo_robust.md (and the batch file when run with --propose).
Usage: python -m pipeline.mobo_robust [--propose]
"""
from __future__ import annotations

import sys
import warnings

import numpy as np
import pandas as pd
from scipy.stats import norm

from pipeline import active_learning as al
from pipeline import mobo as M
from pipeline import paths as P

BATCH = P.ROUNDS / "mobo_batch2_points.csv"
MIN_GAP = 7.0                      # at.%, Euclidean: distance between picks and from calculated alloys
K = [0, 2, 3]                      # solidus, density, gamma_usf in mobo.OBJ
SENSE = M.SENSE[K]


class UsfPlus(M.UsfModel):
    """gamma_usf surrogate with the checked compositions added to its training set."""

    def __init__(self, seed: int = 0):
        X, t = M._usf_data()
        new = pd.concat([pd.read_csv(P.DATA / "mlip" / f) for f in ("mobo_check_usf.csv", "finalist_check_usf.csv")])
        g = new.groupby("alloy").agg(mean=("usf110", "mean"), std=("usf110", "std"), count=("usf110", "size"),
                                     **{e: (e, "first") for e in M.ELS}).reset_index()
        Xn = g[M.ELS].to_numpy(float)
        self.X = np.vstack([X, Xn / Xn.sum(1, keepdims=True)])
        self.table = pd.concat([t, g[["alloy", "mean", "std", "count"]]], ignore_index=True)
        self.y, self.n, self.seed = self.table["mean"].to_numpy(), self.table["count"].to_numpy(), seed
        self.gp = M._usf_gp(seed, self.n).fit(self.X, self.y - M.usf_rom(self.X))
        lu = self.loo()
        self.loo_table = lu
        z = (lu["delta_gp"] - lu["measured"]) / np.sqrt(lu["sd"] ** 2 + M.SQS_SD ** 2 / self.n)
        self.calib = max(float(np.sqrt(np.mean(z ** 2))), 1.0)


def _surrogates(seed: int):
    """Split models for both readings of T3; solidus model with T3 read as mass %."""
    from pipeline.run_plan import corrected_table
    out = []
    for t in (pd.read_csv(P.COMPARISON), corrected_table()):
        X = t[al.ELS].to_numpy(float) / 100
        y = t["split_C"].to_numpy()
        out.append((al.gp(seed).fit(X, y), al.loo(X, y, seed)["calib"]))
    y = t["solidus_C"].to_numpy()
    return out, (al.gp(seed).fit(X, y), al.loo(X, y, seed)["calib"])


def chance(splits, X: np.ndarray) -> np.ndarray:
    """P(split < 550 C) under each reading of T3, one column each."""
    cols = []
    for m, c in splits:
        mu, sd = m.predict(X, return_std=True)
        cols.append(norm.cdf((al.SPLIT_GOAL - mu) / np.maximum(sd * c, 1e-6)))
    return np.column_stack(cols)


class Space:
    """Objectives, observed front and candidate pool, shared by the search and the comparison."""

    def __init__(self, seed: int = 0, n_pool: int = 6000):
        self.seed, self.rng = seed, np.random.default_rng(seed)
        self.splits, (self.sol, self.sol_c) = _surrogates(seed)
        self.usf = UsfPlus(seed)
        d = pd.read_csv(P.COMPARISON)
        d = d[d["single_to_500"].astype(bool)]
        Xo = d[al.ELS].to_numpy(float) / 100
        self.known = pd.read_csv(P.COMPARISON)[al.ELS].to_numpy(float) / 100
        self.obs = np.column_stack([d["solidus_C"], M.density(Xo), self.usf.predict(Xo)])
        X = al.pool(n_pool, self.rng)
        p = chance(self.splits, X).min(1)
        self.X, self.p = X[p >= M.P_MIN], p[p >= M.P_MIN]
        self.Y = self.means(self.X)
        a = np.vstack([self.obs, self.Y]) * SENSE
        self.lo, self.hi = a.min(0), a.max(0)
        o = self.norm(self.obs)
        self.front = o[M.pareto_mask(o)]

    def means(self, X):
        return np.column_stack([self.sol.predict(X), M.density(X), self.usf.predict(X)])

    def norm(self, Y):
        return (Y * SENSE - self.lo) / (self.hi - self.lo)

    def hv(self):
        return M.HV(self.front, n=20000, seed=self.seed)

    def alone(self, X) -> np.ndarray:
        """Hypervolume each composition would add by itself, at its predicted means."""
        out = []
        for y in self.norm(self.means(X)):
            h = self.hv()
            v = h.value()
            h.add(y)
            out.append(h.value() - v)
        return np.array(out)

    def together(self, X) -> float:
        h = self.hv()
        v = h.value()
        for y in self.norm(self.means(X)):
            h.add(y)
        return h.value() - v


def propose(s: Space, batch: int = 8, n_mc: int = 24) -> pd.DataFrame:
    sol, ssd = s.sol.predict(s.X, return_std=True)
    usf, usd = s.usf.predict(s.X, return_std=True)
    ssd = ssd * s.sol_c
    z = s.rng.standard_normal((n_mc, 2))
    far = np.linalg.norm(s.X[:, None] - s.known[None], axis=2).min(1) * 100 >= MIN_GAP
    h, cand, rows = s.hv(), np.arange(len(s.X))[far], []
    for _ in range(batch):
        def ehvi(i):
            Y = np.tile(s.Y[i], (n_mc, 1))
            Y[:, 0], Y[:, 2] = sol[i] + ssd[i] * z[:, 0], usf[i] + usd[i] * z[:, 1]
            return h.ehvi(s.norm(Y)) * s.p[i]
        e = np.array([ehvi(i) for i in cand])
        j = cand[int(e.argmax())]
        h.add(s.norm(s.Y[j][None])[0])
        cand = cand[np.linalg.norm(s.X[cand] - s.X[j], axis=1) * 100 >= MIN_GAP]
        pct = {k: round(100 * s.X[j, i], 1) for i, k in enumerate(al.ELS) if k != "W"}
        pct["W"] = round(100 - sum(pct.values()), 1)
        rows.append({"id": "", **{k: pct[k] for k in al.ELS}, "p_single_phase": round(float(s.p[j]), 2),
                     "pred_solidus_C": round(float(sol[j])), "solidus_sd_C": round(float(ssd[j])),
                     "YS_1300C_MPa": round(float(M.strength(s.X[j][None])[0])),
                     "density_gcc": round(float(M.density(s.X[j][None])[0]), 2),
                     "pred_usf_Jm2": round(float(usf[j]), 2), "usf_sd_Jm2": round(float(usd[j]), 2),
                     "ehvi": round(float(e.max()), 4)})
    out = pd.DataFrame(rows)
    out["id"] = M.batch_ids(rows)
    return out


def compare(s: Space, b: pd.DataFrame) -> dict:
    x = lambda t: t[al.ELS].to_numpy(float) / 100
    b1 = pd.read_csv(P.ROUNDS / "mobo_batch1_points.csv")
    alt = pd.read_csv(P.ROUNDS / "mobo_batch1_alternates_points.csv")
    swap = pd.concat([b1[~b1["id"].isin(["BO-1", "BO-6"])], alt])
    n = len(b)
    rnd = [s.together(s.X[np.random.default_rng(100 + k).choice(len(s.X), n, replace=False)]) for k in range(20)]
    first = pd.concat([b1, alt])
    return {"new": s.together(x(b)), "old": s.together(x(b1)), "swap": s.together(x(swap)),
            "random": float(np.mean(rnd)), "sd": float(np.std(rnd)),
            "alone_new": dict(zip(b["id"], s.alone(x(b)))), "alone_old": dict(zip(first["id"], s.alone(x(first)))),
            "p_new": chance(s.splits, x(b)), "split_new": s.splits[1][0].predict(x(b))}


def check_batch() -> list[str]:
    """MACE gamma_usf of the batch, never used for training, against the predictions frozen with it."""
    f = P.DATA / "mlip" / "batch2_check_usf.csv"
    if not f.exists():
        return []
    d = pd.read_csv(f)
    g = d.groupby("alloy").agg(got=("usf110", "mean"), n=("usf110", "size"), pred=("pred_usf_Jm2", "first"),
                               sd=("usf_sd_Jm2", "first")).reset_index()
    g["err"] = g["pred"] - g["got"]
    g["z"] = g["err"] / np.sqrt(g["sd"] ** 2 + M.SQS_SD ** 2 / g["n"])
    L = ["## MACE check of the batch\n",
         "Calculated after the batch was frozen and not used for training.\n",
         "| ID | Predicted (J/m²) | MACE (J/m²) | Cells | Error | z |", "|---|---:|---:|---:|---:|---:|"]
    L += [f"| {r.alloy} | {r.pred:.2f} ± {r.sd:.2f} | {r.got:.2f} | {r.n} | {r.err:+.2f} | {r.z:+.1f} |" for r in g.itertuples()]
    return [*L, "", f"{len(g)} of 8 alloys: mean error {g['err'].abs().mean():.3f} J/m², {int((g['z'].abs() <= 2).sum())} of {len(g)} "
            f"within 2σ, mean signed error {g['err'].mean():+.3f}. The scatter between cells alone would give about "
            f"{M.SQS_SD / np.sqrt(g['n'].mean()) * np.sqrt(2 / np.pi):.3f} J/m², so part of this agreement is luck. Do not quote it as the model's accuracy.\n"]


def report(seed: int = 0) -> str:
    s, b = Space(seed), pd.read_csv(BATCH)
    c, lu = compare(s, b), s.usf.loo_table
    err = lambda k: float((lu[k] - lu["measured"]).abs().mean())
    zero = [i for i, v in c["alone_old"].items() if v == 0]
    L = ["# A Thermo-Calc batch that does not need the strength model\n",
         f"**{len(zero)} of the 10 proposed alloys (BO-1 to BO-10) add nothing on solidus, density and γ_usf.** They were picked for "
         f"strength, using a model that failed its test on new alloys. This page proposes {len(b)} others that need neither the strength model nor an answer on T3.\n",
         "Code: `pipeline/mobo_robust.py`. Same method as `mobo.md` with three changes: strength is not an objective (solidus, density "
         "and γ_usf remain); the split limit must hold with P ≥ 0.9 both with T3 as recorded and with T3 read as mass %; and picks "
         f"must be at least {MIN_GAP:.0f} at.% from each other and from every calculated alloy.\n",
         "## The proposed batch\n",
         "| ID | Mo | Ta | Nb | V | W | Solidus (°C) | Density (g/cm³) | γ_usf (J/m²) | P(split < 550 °C), lower case | Adds alone |",
         "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for r, p in zip(b.itertuples(), c["p_new"]):
        L.append(f"| {r.id} | {r.Mo:.1f} | {r.Ta:.1f} | {r.Nb:.1f} | {r.V:.1f} | {r.W:.1f} | {r.pred_solidus_C} | {r.density_gcc:.2f} | "
                 f"{r.pred_usf_Jm2:.2f} ± {r.usf_sd_Jm2:.2f} | {p.min():.2f} | {c['alone_new'][r.id]:+.3f} |")
    L += ["", "\"Adds alone\" is the gain in three-objective hypervolume from that alloy by itself.\n",
          "## Compared with the earlier batch\n",
          "| Batch of 8 | Gain on solidus, density and γ_usf |", "|---|---:|",
          f"| This one | {c['new']:+.3f} |", f"| BO-1 to BO-8 | {c['old']:+.3f} |",
          f"| BO-1 to BO-8 with BO-9 and BO-10 for BO-1 and BO-6 | {c['swap']:+.3f} |",
          f"| Random feasible picks (20 draws) | {c['random']:+.3f} ± {c['sd']:.3f} |", "",
          f"Alone, {', '.join(zero)} add nothing: an alloy already calculated is at least as good on all three counts. They were "
          "picked for their predicted strength at 1300 °C. They would still teach the solidus and split models something in the V-rich "
          "region.\n",
          "This comparison favours the new batch, because it was chosen on these three objectives and all batches are scored with the "
          "same surrogates. The independent test is the Thermo-Calc run.\n",
          "## The γ_usf model used here\n",
          f"It is trained on {len(lu)} alloys instead of 14: the MACE cells for BO-1 to BO-10 and R5-13 are added. Leave-one-out error "
          f"{err('delta_gp'):.3f} J/m² (rule of mixtures {err('rom'):.3f}). `mobo.md` keeps the 14-alloy model, because those cells are its test.\n",
          *check_batch(),
          "## Limits\n",
          "- The chances were filtered at 0.9 before the compositions were rounded to 0.1 at.%, so one or two sit just under it (0.897).",
          "- Every pick is within 2 at.% of the 5 % or 35 % bound, where the surrogates have fewer neighbours to learn from.",
          "- It is a good batch, not the only one. Another random seed or pool gives different compositions; every variant tried still beat random picks.",
          "- BO-16, BO-17 and BO-18 add little; stop after BO-15 if time is short.",
          "- These alloys have no strength case at all. A strength requirement could rule them out later.",
          "- γ_usf is a stand-in for ductility: ρ = −0.66 with measured strain on 13 alloys, and VEC does as well.",
          "- The earlier batch is not deleted. Which one to run is Sean's choice.\n"]
    return "\n".join(L)


def main() -> None:
    warnings.filterwarnings("ignore")
    if "--propose" in sys.argv:
        propose(Space()).to_csv(BATCH, index=False)
    txt = report()
    (P.REPORTS / "mobo_robust.md").write_text(txt)
    print(txt)


if __name__ == "__main__":
    main()
