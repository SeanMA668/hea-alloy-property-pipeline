"""Public API (pipeline.api.predict) and CLI (pipeline.cli)."""

import importlib.util
import json

import pandas as pd
import pytest

from pipeline import cli
from pipeline import paths as P
from pipeline import strength_model as S
from pipeline.api import CompositionError, predict, validate_composition

R5_13 = {"W": 31.9, "Mo": 29.3, "Ta": 10.0, "Nb": 22.9, "V": 5.9}
NEW = {"W": 30.0, "Mo": 25.0, "Ta": 15.0, "Nb": 22.0, "V": 8.0}  # not a study alloy


@pytest.fixture(scope="module")
def r5_13():
    return predict(R5_13)


@pytest.fixture(scope="module")
def new():
    return predict(NEW)


def _row(csv, alloy):
    return pd.read_csv(P.CALPHAD / csv).set_index("alloy").loc[alloy]


# ---------- input validation ----------


@pytest.mark.parametrize(
    "comp, msg",
    [
        ({"W": 50, "Cr": 50}, "unsupported element"),
        ({"W": 60, "Mo": 50}, "sum to 100"),
        ({"W": 0.2, "Mo": 0.2, "Ta": 0.2, "Nb": 0.2, "V": 0.2}, "mole fractions"),
        ({"W": 110, "Mo": -10}, "non-negative"),
        ({"W": float("nan"), "Mo": 100}, "finite"),
        ({"W": "lots", "Mo": 100}, "not a number"),
        ([("W", 100)], "mapping"),
    ],
)
def test_invalid_compositions_rejected(comp, msg):
    with pytest.raises(CompositionError, match=msg):
        validate_composition(comp)


def test_missing_elements_are_zero_and_tolerance():
    c = validate_composition({"W": 25, "Mo": 25, "Ta": 25, "Nb": 25.05})
    assert c["V"] == 0.0 and set(c) == {"W", "Mo", "Ta", "Nb", "V"}


# ---------- predictions reproduce the committed report data ----------


def test_study_alloy_matches_thermocalc_and_reports(r5_13):
    assert r5_13["thermocalc"]["alloy"] == "R5-13"
    study = _row("study_results.csv", "R5-13")
    assert r5_13["thermocalc"]["solidus_C"] == pytest.approx(study["solidus_C"])
    assert r5_13["density_gcc"] == pytest.approx(study["density_gcc"], rel=1e-9)

    creep = _row("creep_ranking.csv", "R5-13")
    for tc in (1100, 1300, 1500):
        assert r5_13["creep"][f"strength_rel_{tc}C"] == pytest.approx(creep[f"strength_rel_{tc}C"], rel=1e-9)
        assert r5_13["creep"][f"rate_rel_{tc}C"] == pytest.approx(creep[f"rate_rel_{tc}C"], rel=1e-9)

    cost = _row("cost_supply.csv", "R5-13")
    assert r5_13["cost"]["usd_per_kg_2025"] == pytest.approx(cost["cost_2025"], rel=1e-9)
    assert r5_13["cost"]["eu_supply_risk"] == pytest.approx(cost["sr_eu"], rel=1e-9)

    duct = _row("ductility.csv", "R5-13")
    for k in ("pugh_BG", "cauchy_GPa", "VEC"):
        assert r5_13["ductility"][k] == pytest.approx(duct[k], rel=1e-9)

    for t in (25, 1000, 1300):
        assert r5_13["yield_strength_MPa"][f"{t}C"] == pytest.approx(
            S.yield_strength(R5_13, T_K=t + 273.15))


def test_reference_alloy_creep_is_one():
    r = predict({"W": 35.0, "Mo": 21.4, "Ta": 28.8, "Nb": 8.4, "V": 6.4}, surrogates=False)
    assert r["creep"]["strength_rel_1300C"] == pytest.approx(1.0)


def test_surrogate_close_to_thermocalc_for_training_alloy(r5_13):
    # GP has a noise term, so it need not interpolate exactly; within its LOO error.
    assert abs(r5_13["solidus"]["mean_C"] - r5_13["thermocalc"]["solidus_C"]) < r5_13["solidus"]["loo_mae_C"]


def test_new_composition(new):
    assert "thermocalc" not in new
    assert new["creep"]["solidus_source"] == "gp"
    assert new["solidus"]["sd_C"] > 0 and 0 <= new["split"]["p_single_phase_to_550C"] <= 1
    assert new["domain"]["within_5_to_35_pct_box"]
    assert new["gamma_usf_Jm2"]["sd"] > 0
    json.dumps(new)  # serialisable


def test_without_surrogates_is_fast_path():
    r = predict(NEW, surrogates=False, temperatures_C=(25, 1500))
    assert "solidus" not in r and "creep" not in r
    assert set(r["yield_strength_MPa"]) == {"25C", "1500C"}


# ---------- CLI ----------


def test_cli_modules_exist():
    for module, _, _ in cli.COMMANDS.values():
        assert importlib.util.find_spec(f"pipeline.{module}") is not None, module
    assert set(cli.REPORT_ORDER) <= set(cli.COMMANDS)


def test_cli_list_and_unknown(capsys):
    assert cli.main(["list"]) == 0
    assert "creep" in capsys.readouterr().out
    assert cli.main(["no-such-command"]) == 2


def test_cli_predict(capsys):
    assert cli.main(["predict", "--no-gp", "W=25", "Mo=25", "Ta=25", "Nb=25"]) == 0
    out = json.loads(capsys.readouterr().out)
    assert out["composition_mol_pct"]["V"] == 0.0
