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
