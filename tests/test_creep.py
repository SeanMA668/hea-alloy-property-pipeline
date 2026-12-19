import numpy as np
import pytest

from pipeline import creep as C

COMP = {"W": 20, "Mo": 20, "Ta": 20, "Nb": 20, "V": 20}


def test_activation_energy_is_17_RTm():
    assert C.activation_energy(3000) == pytest.approx(17 * 8.314462618 * 3000)


def test_higher_melting_point_creeps_slower_and_is_stronger():
    T = 1573.15
    assert C.log_rate(COMP, 3000, T) < C.log_rate(COMP, 2800, T)
    assert C.log_creep_strength(COMP, 3000, T) > C.log_creep_strength(COMP, 2800, T)


def test_rate_scales_as_sigma_to_the_n():
    T = 1573.15
    d = C.log_rate(COMP, 2900, T, sigma_MPa=200) - C.log_rate(COMP, 2900, T, sigma_MPa=100)
    assert d == pytest.approx(4 * np.log(2))


def test_table_reference_is_one():
    t = C.table().set_index("alloy")
    assert t.loc[C.REF, "strength_rel_1300C"] == pytest.approx(1.0)
    assert t.loc[C.REF, "rate_rel_1300C"] == pytest.approx(1.0)
    assert len(t) == 28
