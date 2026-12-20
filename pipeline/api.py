"""Public Python API: every modelled property of one W-Mo-Ta-Nb-V composition.

>>> from pipeline.api import predict
>>> r = predict({"W": 35.0, "Mo": 21.4, "Ta": 28.8, "Nb": 8.4, "V": 6.4})
>>> round(r["density_gcc"], 2)
14.93

``predict`` only wraps the models already used for the reports; it does not refit or change
them, so a study alloy gets the same numbers as in ``reports/`` and ``data/calphad/``:

=====================  =====================================================================
Key                    Model (module)
=====================  =====================================================================
``solidus``            Gaussian process on the 50 Thermo-Calc (TCHEA6) results, sd widened by
                       the leave-one-out calibration factor (``active_learning``)
``split``              Same, for the temperature below which two BCC phases form; 500 °C means
                       single-phase over the whole calculated range
``density_gcc``        Rule of mixtures on atomic volumes (``hea_properties.density``)
``yield_strength_MPa`` Maresca-Curtin edge model, nothing fitted (``strength_model``)
``ductility``          Pugh ratio, Cauchy pressure, VEC (``ductility.metrics``); direction only
``gamma_usf``          Rule of mixtures + GP on MACE SQS results (``mobo.UsfModel``)
``creep``              Power-law creep strength and rate relative to R5-1 (``creep``)
``cost``               Raw-material cost and EU supply risk (``cost_supply``)
=====================  =====================================================================

Every number is a model prediction with the limitations listed in ``docs/models/``. The
``domain`` block says whether the composition is close to the calculated alloys; outside
that, the surrogates extrapolate.
"""

from __future__ import annotations

import math
from collections.abc import Iterable, Mapping
from functools import lru_cache
from typing import Any

import numpy as np
import pandas as pd
from scipy.stats import norm

from pipeline import active_learning as al
from pipeline import creep as C
from pipeline import ductility as D
from pipeline import paths as P
from pipeline import strength_model as S
from pipeline.cost_supply import alloy_metrics
from pipeline.hea_properties import density

ELEMENTS: tuple[str, ...] = ("W", "Mo", "Ta", "Nb", "V")
SUM_TOLERANCE = 0.1  # mole %: how far the total may be from 100
DOMAIN_DISTANCE = 0.12  # mole-fraction distance to nearest calculated alloy (same as site/)
DOMAIN_SOLIDUS_SD = 60.0  # °C (same as site/)
MATCH_TOLERANCE = 0.05  # mole %: a composition this close to a study alloy is that alloy
DEFAULT_TEMPS_C: tuple[float, ...] = (25.0, 1000.0, 1300.0)
SEED = 0


class CompositionError(ValueError):
    """Raised when a composition is not valid mole-percent W-Mo-Ta-Nb-V."""


def validate_composition(composition: Mapping[str, float]) -> dict[str, float]:
    """Check a composition and return it with all five elements present.

    Rules: keys must be among W, Mo, Ta, Nb, V (missing elements count as 0); values are
    mole percent, finite and non-negative, and must sum to 100 within ``SUM_TOLERANCE``.
    Mole fractions (summing to 1) are rejected rather than silently rescaled, because a
    unit mix-up is exactly the error this project has caught before.
    """
    if not isinstance(composition, Mapping):
        raise CompositionError("composition must be a mapping such as {'W': 20, 'Mo': 20, ...}")
    unknown = sorted(set(composition) - set(ELEMENTS))
    if unknown:
        raise CompositionError(f"unsupported element(s) {unknown}; allowed: {list(ELEMENTS)}")
    out: dict[str, float] = {}
    for e in ELEMENTS:
        v = composition.get(e, 0.0)
        try:
            v = float(v)
        except (TypeError, ValueError) as exc:
            raise CompositionError(f"{e}: {v!r} is not a number") from exc
        if not math.isfinite(v) or v < 0:
            raise CompositionError(f"{e}: {v} must be a finite, non-negative mole percent")
        out[e] = v
    total = sum(out.values())
    if abs(total - 100.0) > SUM_TOLERANCE:
        hint = " (looks like mole fractions; multiply by 100)" if abs(total - 1.0) < 1e-3 else ""
        raise CompositionError(f"mole percent must sum to 100, got {total:g}{hint}")
    return out


# ---------------- cached models (fitted once per process) ----------------


@lru_cache(maxsize=1)
def _study() -> pd.DataFrame:
    return pd.read_csv(P.CALPHAD / "study_results.csv")


@lru_cache(maxsize=1)
def _surrogates() -> dict[str, Any]:
    """The two GPs exactly as dashboard.py / mobo.py fit them (seed 0, all 50 alloys)."""
    d = pd.read_csv(P.COMPARISON)
    X = d[al.ELS].to_numpy() / 100
    out: dict[str, Any] = {"X": X}
    for key, col in (("solidus", "solidus_C"), ("split", "split_C")):
        y = d[col].to_numpy()
        cv = al.loo(X, y, SEED)
        out[key] = (al.gp(SEED).fit(X, y), cv)
    return out


@lru_cache(maxsize=1)
def _usf_model() -> Any:
    from pipeline.mobo import UsfModel

    return UsfModel(seed=SEED)


def _matching_study_alloy(comp: dict[str, float]) -> pd.Series | None:
    d = _study()
    diff = (d[list(ELEMENTS)] - pd.Series(comp)).abs().max(axis=1)
    i = int(diff.idxmin())
    return d.loc[i] if diff[i] <= MATCH_TOLERANCE else None


def _gp_block(name: str, x: np.ndarray) -> dict[str, float]:
    model, cv = _surrogates()[name]
    mu, sd = model.predict(x, return_std=True)
    return {
        "mean_C": float(mu[0]),
        "sd_C": float(sd[0] * cv["calib"]),
        "loo_mae_C": float(cv["mae"]),
        "calibration_factor": float(cv["calib"]),
    }


# ---------------- public API ----------------


def predict(
    composition: Mapping[str, float],
    temperatures_C: Iterable[float] = DEFAULT_TEMPS_C,
    surrogates: bool = True,
) -> dict[str, Any]:
    """Every modelled property for one composition in mole percent.

    Args:
        composition: e.g. ``{"W": 35, "Mo": 21.4, "Ta": 28.8, "Nb": 8.4, "V": 6.4}``.
        temperatures_C: temperatures for the yield-strength curve.
        surrogates: fit and use the Gaussian-process surrogates (solidus, split, gamma_usf).
            The first call fits them (a few seconds); later calls reuse them. With False,
            the solidus-dependent creep block is omitted unless the alloy is a study alloy.

    Returns:
        A JSON-serialisable dict; see the module docstring for the keys.

    Raises:
        CompositionError: if the composition is not valid mole-percent W-Mo-Ta-Nb-V.
    """
    comp = validate_composition(composition)
    x = np.array([[comp[e] / 100 for e in ELEMENTS]])
    out: dict[str, Any] = {"composition_mol_pct": comp}

    match = _matching_study_alloy(comp)
    if match is not None:
        out["thermocalc"] = {
            "alloy": str(match["alloy"]),
            "solidus_C": float(match["solidus_C"]),
            "split_C": float(match["split_C"]),
            "single_phase_500C": bool(match["single_phase_500C"]),
        }

    # Surrogates
    tm_C: float | None = float(match["solidus_C"]) if match is not None else None
    tm_source = "thermocalc" if match is not None else None
    if surrogates:
        sol = _gp_block("solidus", x)
        split = _gp_block("split", x)
        split["p_single_phase_to_550C"] = float(
            norm.cdf((al.SPLIT_GOAL - split["mean_C"]) / max(split["sd_C"], 1e-6))
        )
        out["solidus"], out["split"] = sol, split
        dmin = float(np.min(np.linalg.norm(_surrogates()["X"] - x, axis=1)))
        out["domain"] = {
            "distance_to_nearest_calculated": dmin,
            "in_domain": bool(dmin <= DOMAIN_DISTANCE and sol["sd_C"] <= DOMAIN_SOLIDUS_SD),
            "within_5_to_35_pct_box": bool(all(5.0 <= v <= 35.0 for v in comp.values())),
        }
        if tm_C is None:
            tm_C, tm_source = sol["mean_C"], "gp"
        mu_u, sd_u = _usf_model().predict(x, return_std=True)
        out["gamma_usf_Jm2"] = {"mean": float(mu_u[0]), "sd": float(sd_u[0])}

    out["density_gcc"] = float(density(list(ELEMENTS), x[0]))
    out["yield_strength_MPa"] = {
        f"{t:g}C": S.yield_strength(comp, T_K=float(t) + 273.15) for t in temperatures_C
    }

    m = D.metrics(comp)
    out["ductility"] = {
        "pugh_BG": float(m["pugh_BG"]),
        "cauchy_GPa": float(m["cauchy_GPa"]),
        "VEC": float(m["VEC"]),
        "poisson": float(m["poisson"]),
        "B_GPa": float(m["B_GPa"]),
        "G_GPa": float(m["G_GPa"]),
        "pugh_above_1p75": bool(m["pugh_ductile"]),
        "cauchy_positive": bool(m["cauchy_ductile"]),
        "vec_below_4p5": bool(m["vec_ductile"]),
    }

    if tm_C is not None:
        ref = _study().set_index("alloy").loc[C.REF]
        ref_comp = {e: float(ref[e]) for e in ELEMENTS}
        ref_tm = float(ref["solidus_C"]) + 273.15
        creep: dict[str, Any] = {
            "reference": C.REF,
            "solidus_source": tm_source,
            "Q_kJmol": float(C.activation_energy(tm_C + 273.15) / 1e3),
        }
        for tc in C.T_C:
            T = tc + 273.15
            ls = C.log_creep_strength(comp, tm_C + 273.15, T) - C.log_creep_strength(ref_comp, ref_tm, T)
            lr = C.log_rate(comp, tm_C + 273.15, T) - C.log_rate(ref_comp, ref_tm, T)
            creep[f"strength_rel_{tc}C"] = float(np.exp(ls))
            creep[f"rate_rel_{tc}C"] = float(np.exp(lr))
        out["creep"] = creep

    cm = alloy_metrics(pd.DataFrame([comp])).iloc[0]
    out["cost"] = {
        "usd_per_kg_2025": float(cm["cost_2025"]),
        "usd_per_kg_W_oct2026": float(cm["cost_W2026"]),
        "eu_supply_risk": float(cm["sr_eu"]),
    }
    return out
