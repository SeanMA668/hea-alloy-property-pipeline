#!/usr/bin/env python3
"""
uncertainty.py - Monte Carlo uncertainty propagation for the finalist properties.

Propagated (assumptions listed in INPUT_SPREAD and the report):
  strength  Maresca-Curtin with sampled elemental inputs (lattice parameters, Cij,
            including the documented Nb C12 130-139 GPa and Mo C11 spreads), the three
            temperature laws in strength_model.py, and optionally the as-cast composition.
  density   rule of mixtures with the as-cast composition and the model error measured
            against refractory alloys in the MPEA dataset (validation.density_validation).
  creep     creep.py's power-law ranking with n ~ U(3, 5), kappa ~ U(0.3, 0.7), the
            sampled shear modulus / Burgers vector, and solidus uncertainty scenarios.
  solidus   GP surrogate leave-one-out prediction and sd at each finalist.

Nothing here changes the pipeline's default (nominal) numbers; tests check that the
vectorised model reproduces strength_model.yield_strength at the nominal inputs.

Usage: python -m pipeline.uncertainty   (writes reports/validation.md with validation.py)
"""
from __future__ import annotations

import warnings

import numpy as np
import pandas as pd
from scipy.stats import norm

from pipeline import paths as P
from pipeline import strength_model as sm

E = sm.ELEMENTS
ORDER = ["R5-1", "R5-2", "R5-13", "T6", "R5-4"]   # nominal strength / creep order (reports)
TEMPS_C = (25, 1000, 1300)
COMP_SD_AT = 1.0   # as-cast composition scatter, at.% per element (Yao et al. NbTaVW was off by up to 4.3)

# Elemental input spreads. ("n", sd) = normal with relative sd; ("u", lo, hi) = uniform;
# ("na", sd) = normal with absolute sd.
INPUT_SPREAD = {
    "a":   {"W": ("na", 0.0004), "Mo": ("na", 0.0004), "Ta": ("na", 0.0004), "V": ("na", 0.0004),
            "Nb": ("u", 3.3004, 3.3063)},              # Nb: code value vs the one found in the record
    "C11": {"W": ("n", 0.01), "Mo": ("u", 450.0, 480.0), "Ta": ("n", 0.02), "Nb": ("n", 0.02),
            "V": ("n", 0.02)},                          # Mo: measured values disagree by ~30 GPa
    "C12": {"W": ("n", 0.01), "Mo": ("n", 0.02), "Ta": ("n", 0.02), "Nb": ("u", 130.0, 139.0),
            "V": ("n", 0.02)},                          # Nb C12 130-139 GPa in the record read
    "C44": {"W": ("n", 0.01), "Mo": ("n", 0.02), "Ta": ("n", 0.02), "Nb": ("n", 0.02),
            "V": ("n", 0.02)},
}
LAWS = ("paper", "single_out", "single_in")


# ---------------------------------------------------------------- sampling

def _draw(spec, nominal, n, rng):
    if spec[0] == "u":
        return rng.uniform(spec[1], spec[2], n)
    if spec[0] == "na":
        return nominal + spec[1] * rng.standard_normal(n)
    return nominal * (1 + spec[1] * rng.standard_normal(n))


def sample_inputs(n: int, rng) -> tuple[np.ndarray, np.ndarray]:
    """Lattice parameters (n, 5) and Cij (n, 5, 3)."""
    a = np.column_stack([_draw(INPUT_SPREAD["a"][e], sm.LATTICE_A[e], n, rng) for e in E])
    C = np.stack([np.column_stack([_draw(INPUT_SPREAD[k][e], sm.ELASTIC[e][j], n, rng)
                                   for j, k in enumerate(("C11", "C12", "C44"))]) for e in E], axis=1)
    return a, C


def nominal_inputs() -> tuple[np.ndarray, np.ndarray]:
    a = np.array([[sm.LATTICE_A[e] for e in E]])
    C = np.array([[sm.ELASTIC[e] for e in E]])
    return a, C


def sample_compositions(comp_pct: np.ndarray, n: int, rng, sd_at: float = COMP_SD_AT) -> np.ndarray:
    """(k, 5) at.% -> (n, k, 5) fractions with independent normal scatter, renormalised."""
    c = comp_pct[None] + sd_at * rng.standard_normal((n, *comp_pct.shape))
    c = np.clip(c, 0.0, None)
    return c / c.sum(-1, keepdims=True)


# ---------------------------------------------------------------- vectorised models

def descriptors_vec(c, a, C):
    """c (n, k, 5) or (k, 5) fractions; a (n, 5); C (n, 5, 3). Returns mu (GPa), nu, b (A),
    misfit sum c dV^2 (A^6), each (n, k). Same equations as strength_model.descriptors."""
    c = np.broadcast_to(c, (a.shape[0], *np.shape(c)[-2:])) if np.ndim(c) == 2 else c
    V = a ** 3 / 2.0                                   # (n, 5)
    vbar = np.einsum("nke,ne->nk", c, V)
    dV = V[:, None, :] - vbar[..., None]
    misfit = np.einsum("nke,nke->nk", c, dV ** 2)
    alat = (2.0 * vbar) ** (1 / 3)
    b = np.sqrt(3.0) / 2.0 * alat
    c11, c12, c44 = (np.einsum("nke,ne->nk", c, C[:, :, j]) for j in range(3))
    mu = np.sqrt(0.5 * c44 * (c11 - c12))
    B = (c11 + 2.0 * c12) / 3.0
    nu = (3.0 * B - 2.0 * mu) / (2.0 * (3.0 * B + mu))
    return mu, nu, b, misfit


def yield_strength_vec(c, a, C, T_K: float, rate: float = 1e-3, law=None) -> np.ndarray:
    """Maresca-Curtin sigma_y (MPa), (n, k). law: None -> 'paper' for every sample, or an
    integer array (n,) indexing LAWS."""
    mu, nu, b, misfit = descriptors_vec(c, a, C)
    pf = (1 + nu) / (1 - nu)
    x = misfit / b ** 6
    tau0 = 0.040 * sm.ALPHA ** (-1 / 3) * mu * pf ** (4 / 3) * x ** (2 / 3) * 1e3
    de = 2.00 * sm.ALPHA ** (1 / 3) * mu * b ** 3 * pf ** (2 / 3) * x ** (1 / 3) * sm.GPA_A3_TO_EV
    s = sm.K_B * T_K / de * np.log(sm.EPS0 / rate)
    low = 1.0 - np.clip(s, 0, None) ** (2 / 3)
    paper = np.where(low > 0.5, low, np.exp(-s / 0.55))
    out_ = np.exp(-(1 / 0.55) * s ** 0.91)
    in_ = np.exp(-(s / 0.55) ** 0.91)
    if law is None:
        ratio = paper
    else:
        law = np.asarray(law)[:, None]
        ratio = np.where(law == 0, paper, np.where(law == 1, out_, in_))
    return sm.TAYLOR * tau0 * ratio


def density_vec(c) -> np.ndarray:
    """Rule-of-mixtures density (g/cm3) for fractions c (..., 5), as hea_properties.density."""
    from pymatgen.core import Element
    M = np.array([float(Element(e).atomic_mass) for e in E])
    Vm = M / np.array([float(Element(e).density_of_solid) / 1000 for e in E])
    return (c @ M) / (c @ Vm)


def log_creep_strength_vec(mu_GPa, b_A, Tm_K, T_K, n, kappa, q_coef=17.0):
    """creep.log_creep_strength with array inputs (broadcast)."""
    from pipeline.creep import K_B, R
    G = mu_GPa * 1e9 * (1.0 - kappa * (T_K - 300.0) / Tm_K)
    Q = q_coef * R * Tm_K
    return np.log(G) + (Q / (R * T_K) - np.log(G * b_A * 1e-10 / (K_B * T_K))) / n


# ---------------------------------------------------------------- finalist propagation

def finalists() -> pd.DataFrame:
    d = pd.read_csv(P.CALPHAD / "study_results.csv").set_index("alloy")
    return d.loc[ORDER]


def _summ(x):
    return {"p05": float(np.quantile(x, 0.05)), "median": float(np.median(x)),
            "p95": float(np.quantile(x, 0.95))}


def _order_probs(vals: np.ndarray, names, higher_better=True) -> dict:
    """vals (n, k) in the nominal order. Probability that each adjacent pair keeps its
    order, that the whole order holds, and that the first / last stay first / last."""
    v = vals if higher_better else -vals
    out = {f"P({names[i]} > {names[i+1]})": float((v[:, i] > v[:, i + 1]).mean())
           for i in range(len(names) - 1)}
    out["P(full order)"] = float((np.diff(v, axis=1) < 0).all(1).mean())
    out[f"P({names[0]} first)"] = float((v.argmax(1) == 0).mean())
    out[f"P({names[-1]} last)"] = float((v.argmin(1) == len(names) - 1).mean())
    return out


def strength_uq(n: int = 4000, seed: int = 0) -> tuple[pd.DataFrame, pd.DataFrame]:
    rng = np.random.default_rng(seed)
    f = finalists()
    comp = f[E].to_numpy(float)
    frac = comp / comp.sum(1, keepdims=True)
    a, C = sample_inputs(n, rng)
    law = rng.integers(0, 3, n)
    cs = sample_compositions(comp, n, rng)
    a0, C0 = nominal_inputs()
    rows, ranks = [], []
    for T in TEMPS_C:
        nom = yield_strength_vec(frac, a0, C0, T + 273.15)[0]
        A = yield_strength_vec(frac, a, C, T + 273.15, law=law)
        B = yield_strength_vec(cs, a, C, T + 273.15, law=law)
        for j, al in enumerate(ORDER):
            rows.append({"alloy": al, "T_C": T, "nominal": nom[j],
                         **{f"inputs_{k}": v for k, v in _summ(A[:, j]).items()},
                         **{f"inputs_comp_{k}": v for k, v in _summ(B[:, j]).items()}})
        ranks.append({"T_C": T, "scenario": "elemental inputs + temperature law", **_order_probs(A, ORDER)})
        ranks.append({"T_C": T, "scenario": f"+ as-cast composition (sd {COMP_SD_AT:g} at.%)",
                      **_order_probs(B, ORDER)})
    return pd.DataFrame(rows), pd.DataFrame(ranks)


def density_uq(n: int = 4000, seed: int = 1, model_sd_pct: float | None = None) -> pd.DataFrame:
    from pipeline.validation import density_validation
    rng = np.random.default_rng(seed)
    if model_sd_pct is None:
        model_sd_pct = float(np.sqrt(np.mean(density_validation()["err_pct"] ** 2)))
    f = finalists()
    comp = f[E].to_numpy(float)
    nom = density_vec(comp / comp.sum(1, keepdims=True))
    s = density_vec(sample_compositions(comp, n, rng)) * (1 + model_sd_pct / 100 * rng.standard_normal((n, 1)))
    rows = [{"alloy": al, "nominal": nom[j], "reported": f.loc[al, "density_gcc"], **_summ(s[:, j]),
             "model_sd_pct": model_sd_pct} for j, al in enumerate(ORDER)]
    return pd.DataFrame(rows)


def density_rank_prob(n: int = 4000, seed: int = 1) -> float:
    """P(R5-4 is the lightest finalist) under the density_uq sampling."""
    from pipeline.validation import density_validation
    rng = np.random.default_rng(seed)
    sd = float(np.sqrt(np.mean(density_validation()["err_pct"] ** 2)))
    comp = finalists()[E].to_numpy(float)
    s = density_vec(sample_compositions(comp, n, rng)) * (1 + sd / 100 * rng.standard_normal((n, 1)))
    return float((s.argmin(1) == ORDER.index("R5-4")).mean())


def gp_solidus_at_finalists(seed: int = 0) -> pd.DataFrame:
    """Leave-one-out GP solidus at each finalist (the finalist itself held out)."""
    from pipeline import active_learning as al
    d = pd.read_csv(P.COMPARISON)
    rows = []
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        for a in ORDER:
            tr, te = d[d["alloy"] != a], d[d["alloy"] == a]
            m, s = al.gp(seed).fit(tr[al.ELS].to_numpy() / 100, tr["solidus_C"].to_numpy()).predict(
                te[al.ELS].to_numpy() / 100, return_std=True)
            rows.append({"alloy": a, "thermocalc": float(te["solidus_C"].iloc[0]),
                         "gp_loo": float(m[0]), "gp_sd_raw": float(s[0])})
    return pd.DataFrame(rows)


def creep_uq(n: int = 4000, seed: int = 2, T_C: float = 1300.0,
             solidus_sd=(0.0, 25.0, 50.0), q_sd: float = 0.5) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Creep strength relative to R5-1 at T_C under sampled n, kappa, G, b and solidus."""
    rng = np.random.default_rng(seed)
    f = finalists()
    comp = f[E].to_numpy(float)
    frac = comp / comp.sum(1, keepdims=True)
    a, C = sample_inputs(n, rng)
    mu, _, b, _ = descriptors_vec(frac, a, C)
    nexp = rng.uniform(3.0, 5.0, (n, 1))
    kappa = rng.uniform(0.3, 0.7, (n, 1))
    Tm0 = f["solidus_C"].to_numpy() + 273.15
    T = T_C + 273.15
    rows, ranks = [], []
    scen = [(f"n 3-5, kappa 0.3-0.7, Cij; solidus exact", 0.0, 0.0)]
    scen += [(f"+ solidus sd {s:g} C", s, 0.0) for s in solidus_sd if s > 0]
    scen += [(f"+ solidus sd {max(solidus_sd):g} C + Q/(R Tm) sd {q_sd:g} per alloy",
              max(solidus_sd), q_sd)]
    for name, ssd, qsd in scen:
        Tm = Tm0[None] + ssd * rng.standard_normal((n, len(ORDER)))
        q = 17.0 + qsd * rng.standard_normal((n, len(ORDER)))
        ls = log_creep_strength_vec(mu, b, Tm, T, nexp, kappa, q)
        rel = np.exp(ls - ls[:, [0]])
        for j, al in enumerate(ORDER):
            rows.append({"scenario": name, "alloy": al, **_summ(rel[:, j])})
        ranks.append({"scenario": name, **_order_probs(ls, ORDER)})
    return pd.DataFrame(rows), pd.DataFrame(ranks)


# ---------------------------------------------------------------- report

def write_report() -> str:
    from pipeline.validation import build
    text = build()
    (P.REPORTS / "validation.md").write_text(text)
    print(text)
    return text


if __name__ == "__main__":
    write_report()
