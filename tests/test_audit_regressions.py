"""Regression tests for the bugs found in the December 2026 audit (reports/audit.md)."""
import numpy as np
import pandas as pd
import pytest

from pipeline import benchmark_search as BS
from pipeline import cli
from pipeline import hea_properties as HP
from pipeline import paths as P


@pytest.fixture(scope="module")
def mpea():
    return HP.load(HP.DATA)


def test_strength_training_rows_have_no_cross_paper_repeats(mpea):
    """A strength quoted again by a later compilation must count once."""
    s = HP.strength_rows(mpea)
    T, YS, doi = (HP.col(mpea, c) for c in ("Test temperature", "YS (MPa)", "doi"))
    key = s["comp"].map(lambda c: tuple(sorted((str(e), round(float(v), 3)) for e, v in c.items())))
    t = np.where(s[T] <= 30, 25.0, s[T])
    g = pd.DataFrame({"k": key, "t": t, "ys": s[YS], "doi": s[doi]}).groupby(["k", "t", "ys"])["doi"]
    assert (g.nunique(dropna=False) == 1).all()


def test_strength_rows_keep_primary_source_and_real_repeats(mpea):
    s = HP.strength_rows(mpea)
    doi, T, YS = (HP.col(mpea, c) for c in ("doi", "Test temperature", "YS (MPa)"))
    w = s[(s["system"] == "Mo-Nb-Ta-V-W") & (s[YS] == 1246)]
    assert list(w[doi]) == ["10.1016/j.intermet.2011.01.004"]      # Senkov et al., not the compilation
    # two different measurements of MoNbTaW at 25 C both stay
    m = s[(s["system"] == "Mo-Nb-Ta-W") & (s[T] <= 30)]
    assert {996.0, 1058.0} <= set(m[YS])


def test_benchmark_median_counts_failures_as_not_found():
    """11 of 20 found: the median must include the 9 failures, not skip them."""
    runs = pd.Series(list(range(10, 21)) + [np.nan] * 9)
    assert BS.median_runs(runs) == pytest.approx(19.5)
    assert np.isinf(BS.median_runs(pd.Series([8.0, np.nan, np.nan])))


def test_reports_cover_the_upstream_steps_in_dependency_order():
    order = cli.REPORT_ORDER
    for step in ("calphad-summary", "calphad-vs-ml", "properties"):
        assert order.index(step) < order.index("study-results")


def test_calphad_report_lists_every_scheil_run():
    from pipeline.calphad_summary import COMPOSITIONS
    txt = (P.REPORTS / "calphad_results.md").read_text().split("## Scheil")[1]
    for n, (_, comp) in COMPOSITIONS.items():
        if (P.CALPHAD / f"hea_{n}_scheil.csv").exists():
            assert f"| {n} | {comp} |" in txt


def test_batch_check_flags_the_picks_that_depend_on_t3():
    from pipeline import validation as V
    b = V.batch_check().set_index("id")
    assert list(b.index) == list(pd.read_csv(P.ROUNDS / "mobo_proposal.csv")["id"])
    assert b["p_as_recorded"].min() >= 0.88
    assert set(b.index[b["p_without"] < 0.9]) == {"BO-1", "BO-6"}


def test_creep_q_check_matches_the_research_note():
    """docs/research/run-2026-12-19: 385.9 kJ/mol, about 3-26 % above the measured range."""
    from pipeline.creep import q_check
    q, lo, hi = q_check()
    assert q == pytest.approx(385.9, abs=0.1)
    assert lo == pytest.approx(3.5, abs=0.2) and hi == pytest.approx(25.7, abs=0.2)


def test_dashboard_page_quotes_the_current_hypervolume_gain():
    import re
    gain = re.search(r"After the proposed batch.*\((\+[0-9.]+)\)", (P.REPORTS / "mobo.md").read_text()).group(1)
    rand = re.search(r"random feasible batch: (\+[0-9.]+)", (P.REPORTS / "mobo.md").read_text()).group(1)
    assert f"Hypervolume {gain} vs {rand} random" in (P.ROOT / "site" / "index.html").read_text()
