import numpy as np
import pytest

from pipeline import mobo as M


def test_pareto_mask_larger_is_better():
    Y = np.array([[1, 1], [0.5, 0.5], [1, 0], [0, 1]])
    assert M.pareto_mask(Y).tolist() == [True, False, False, False]


def test_hypervolume_of_single_point_is_its_box():
    h = M.HV(np.array([[0.5, 0.5, 0.5, 0.5]]), n=200000, seed=1)
    assert h.value() == pytest.approx(0.0625, abs=0.003)


def test_ehvi_zero_for_dominated_and_positive_for_better():
    h = M.HV(np.array([[0.5, 0.5, 0.5, 0.5]]), n=20000, seed=1)
    assert h.ehvi(np.full((4, 4), 0.4)) == 0.0
    assert h.ehvi(np.full((4, 4), 0.6)) == pytest.approx(0.6 ** 4 - 0.0625, abs=0.01)


def test_usf_rom_reproduces_elements():
    X = np.eye(5)
    rom = M.usf_rom(X)
    assert rom.shape == (5,)
    assert rom[0] > rom[4]          # W above V


def test_density_of_tungsten():
    assert M.density(np.array([[1, 0, 0, 0, 0]]))[0] == pytest.approx(19.25, abs=0.1)


def test_check_section_scores_predictions(tmp_path):
    import pandas as pd
    rows = []
    for i, (pred, got) in enumerate([(1.2, 1.25), (1.0, 0.95), (1.4, 1.42)]):
        rows.append({"alloy": f"BO-{i + 1}", "W": 20, "Mo": 20, "Ta": 20, "Nb": 20, "V": 20,
                     "seed": 1, "usf110": got, "pred_usf_Jm2": pred, "usf_sd_Jm2": 0.05})
    f = tmp_path / "chk.csv"
    pd.DataFrame(rows).to_csv(f, index=False)
    txt = "\n".join(M.check_section(f))
    assert "| BO-2 |" in txt and "+0.05" in txt
    assert "3 of 3 within 2σ" in txt
    assert M.check_section(tmp_path / "missing.csv") == []


def test_batch_value_without_strength():
    import pandas as pd
    obs = pd.DataFrame({"solidus_C": [2500.0, 2600], "YS_1300C_MPa": [1.0, 1], "density_gcc": [12.0, 13], "usf_Jm2": [1.2, 1.3]})
    pool = np.column_stack([np.linspace(2400, 2800, 40), np.ones(40), np.linspace(14, 11, 40), np.linspace(1.6, 1.0, 40)])
    best = pd.DataFrame({"id": ["BO-1"], "pred_solidus_C": [2800], "density_gcc": [11.0], "pred_usf_Jm2": [1.0]})
    worst = pd.DataFrame({"id": ["BO-1"], "pred_solidus_C": [2400], "density_gcc": [14.0], "pred_usf_Jm2": [1.6]})
    good = M.without_strength({"prop": best, "obs": obs, "pool_Y": pool})
    assert good["batch"] > 0 and good["batch"] >= good["best_random"]
    assert M.without_strength({"prop": worst, "obs": obs, "pool_Y": pool})["alone"] == {"BO-1": 0.0}
