"""Numbers quoted in the README must match the data and reports they come from.

Each case is (exact README text, function returning the text the data gives). When a result
changes, the failing case shows the sentence to update.
"""
import re

import pandas as pd
import pytest

from pipeline import paths as P

README = re.sub(r"\s+", " ", (P.ROOT / "README.md").read_text())


def rep(name):
    return re.sub(r"\s+", " ", (P.REPORTS / f"{name}.md").read_text())


def find(name, pattern):
    m = re.search(pattern, rep(name))
    assert m, f"{name}.md no longer contains /{pattern}/"
    return m.groups()


STUDY = pd.read_csv(P.CALPHAD / "study_results.csv")
COST = pd.read_csv(P.CALPHAD / "cost_supply.csv").set_index("alloy")
ROUNDS = pd.read_csv(P.CALPHAD / "prediction_by_round.csv")
SOL = ROUNDS[ROUNDS["target"] == "Solidus"]
CREEP = pd.read_csv(P.CALPHAD / "creep_ranking.csv").set_index("alloy")
RANK = pd.read_csv(P.DATA / "validation" / "finalist_strength_rank.csv")
SINGLE = STUDY[STUDY["single_phase_500C"]]
SPLIT = STUDY[~STUDY["single_phase_500C"]]


def finalist_row(alloy):
    r, c = STUDY.set_index("alloy").loc[alloy], COST.loc[alloy]
    comp = " ".join(f"{e}{r[e]:.1f}" for e in ("W", "Mo", "Ta", "Nb", "V"))
    scheil = find("finalists", rf"\| {alloy} \([a-z ]+\) \| [0-9.]+ \| [0-9]+ \| [0-9]+ \| ([0-9]+) \|")[0]
    return f"({alloy}) | {r.solidus_C:.0f} | {r.density_gcc:.2f} | {c.cost_2025:.0f} | {scheil} | {comp} |"


def full_order_drop():
    p = RANK[RANK["scenario"].str.contains("composition")]["P(full order)"]
    return f"in {100 * (1 - p.max()):.0f}–{100 * (1 - p.min()):.0f} % of draws"


CASES = {
    "study size": lambda: f"**{len(STUDY)} alloys** were calculated and **{len(SINGLE)}** were single-phase",
    "highest solidus": lambda: f"the highest melting at **{SINGLE.solidus_C.max():.0f} °C**",
    "forecast error": lambda: f"within **{SOL.model.min():.0f}–{SOL.model.max():.0f} °C** on average",
    "forecast baseline": lambda: f"would miss by {SOL.baseline.min():.0f}–{SOL.baseline.max():.0f} °C",
    "R5-1 row": lambda: finalist_row("R5-1"),
    "R5-13 row": lambda: finalist_row("R5-13"),
    "R5-4 row": lambda: finalist_row("R5-4"),
    "T6 row": lambda: finalist_row("T6"),
    "V pattern": lambda: f"average {SINGLE.V.mean():.1f} at.% V against {SPLIT.V.mean():.1f} %",
    "strength order kept": full_order_drop,
    "strength errors": lambda: "(mean error {} vs {} MPa)".format(*find(
        "strength_model", r"Maresca–Curtin (\d+) MPa, Thermo-Calc (\d+) MPa")),
    "creep of R5-4": lambda: f"R5-4 creeping about {round(CREEP.loc['R5-4', 'rate_rel_1300C'], -2):.0f}× faster",
    "ML strength error": lambda: "has a {} MPa error on unseen".format(*find(
        "properties_results", r"mean absolute error \*\*(\d+) MPa\*\*")),
    "ML classifier": lambda: "balanced accuracy {}".format(*find(
        "results", r"Random Forest \(this model\) \| ([0-9.]+)")),
    "ML vs Thermo-Calc": lambda: "Spearman ρ = −{} against split".format(*find(
        "calphad_vs_ml", r"split temperature is \*\*-([0-9.]+)\*\*")),
    "hypervolume": lambda: "from {} to {} ({})".format(*find(
        "mobo", r"current front: ([0-9.]+) .*?predicted means\): ([0-9.]+) \((\+[0-9.]+)\)")),
    "random batch": lambda: "{} for a random feasible batch".format(*find(
        "mobo", r"random feasible batch: (\+[0-9.]+ ± [0-9.]+)")),
    "usf error": lambda: "leave-one-out error is {1} J/m² (rule of mixtures alone: {0})".format(*find(
        "mobo", r"rule of mixtures ([0-9.]+) J/m², Δ-learning ([0-9.]+) J/m²")),
    "solidus vs usf": lambda: "(ρ = {}): melting point".format(*find(
        "mobo", r"strongly correlated \(Spearman ρ = ([0-9.]+)\)")),
    "D means": lambda: "mean D is {} against R5-1's {} (Welch p = {})".format(*find(
        "mlip_alloy_d", r"R5-4 vs R5-1\*\*: mean ([0-9.]+) vs ([0-9.]+);.*?p = ([0-9.]+)")),
    "usf ranges": lambda: "({} vs {} J/m²)".format(*find(
        "mlip_alloy_d", r"separate cleanly: R5-4 ([0-9.–]+) J/m² vs R5-1 ([0-9.–]+) J/m²")),
    "T3 factor": lambda: "({} with it, {} without)".format(*find(
        "validation", r"and ([0-9.]+) for the split; without T3 it is [0-9.]+ and ([0-9]\.[0-9]+)")),
    "Ta and cost": lambda: "Ta content explains {} % of the".format(*find(
        "cost_supply", r"alone explains (\d+) % of the variation")),
    "isopleth solidus": lambda: "it is off by {} °C on average".format(*find(
        "isopleth_check", r"off by ([0-9.]+) °C on the solidus")),
    "isopleth split": lambda: "weaker: {} °C off".format(*find(
        "isopleth_check", r"solidus and ([0-9]+) °C on the split")),
    "tolerance": lambda: "at least a {} % chance of splitting only below 550 °C; at 2 at.% the lowest is {} %".format(
        *find("tolerance", r"keeps a (\d+) % or better .*? lowest is \S+, at (\d+) %")),
    "tightest V": lambda: "{} has room for only about {} at.% more".format(*find(
        "tolerance", r"tightest V margin is (\S+), (\d+) at")),
    "larger cells": lambda: "(means {} and {}), which passed".format(*find(
        "mlip_alloy_d", r"Mean D: R5-4 ([0-9.]+), R5-1 ([0-9.]+)\.")),
    "second batch check": lambda: "agreed with its predicted γ_usf to {} J/m² on average".format(*find(
        "mobo_robust", r"8 of 8 alloys: mean error ([0-9.]+) J/m²")),
    "usf check": lambda: "MACE gave an error of {} J/m², with {} within 2σ".format(*find(
        "mobo", r"Mean absolute error ([0-9.]+) J/m² \(rule.*?; (\d+ of \d+) within 2σ")),
    "usf vs strain": lambda: "strain (ρ = {}, {} alloys)".format(*(x.replace("-", "−") for x in reversed(find(
        "mobo", r"For the (\d+) W-Mo.*? with strain is (-[0-9.]+)")))),
    "strength on new alloys": lambda: "nine further W-Mo-Ta-Nb-V alloys the mean error is {} MPa".format(*find(
        "strength_new_data", r"Its mean error is (\d+) MPa")),
    "forest when hot": lambda: "when hot ({} vs {} MPa error at 1000 °C and up)".format(*find(
        "strength_new_data", r"lower average error \((\d+) vs (\d+) MPa\)")),
    "refit when hot": lambda: "usable when hot ({} MPa error)".format(*find(
        "strength_refit", r"is off by (\d+) MPa")),
    "VEC on 13 alloys": lambda: "Across {} measured alloys only valence electron concentration keeps a strong correlation (ρ = {})".format(
        *(x.replace("-", "−") for x in find("ductility", r"(\d+) W-Mo-Ta-Nb-V alloys now have .*? VEC (-[0-9.]+), against"))),
    "density error": lambda: "(median error {1} % on {0} measured alloys)".format(*find(
        "properties_results", r"vs (\d+) measured densities: median error ([0-9.]+) %")),
}


@pytest.mark.parametrize("name", CASES)
def test_readme_quotes_current_numbers(name):
    expected = CASES[name]()
    assert expected in README, f"README should say: {expected}"
