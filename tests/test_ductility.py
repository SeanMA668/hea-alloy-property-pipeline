import pytest

from pipeline import ductility as D

EQUI5 = {e: 20 for e in D.ELEMENTS}


def test_tungsten_moduli_match_known_values():
    # Polycrystalline W: B ~ 310 GPa, G ~ 160 GPa (W is nearly isotropic, A ~ 1).
    m = D.elastic({"W": 100})
    assert m["B_GPa"] == pytest.approx(310.8, abs=0.5)
    assert m["G_GPa"] == pytest.approx(160.0, abs=2.0)
    assert m["zener_A"] == pytest.approx(1.0, abs=0.02)


def test_hill_between_voigt_and_reuss_for_anisotropic_nb():
    c11, c12, c44 = D.ELASTIC["Nb"]
    g_v = (c11 - c12 + 3 * c44) / 5
    g = D.elastic({"Nb": 100})["G_GPa"]
    assert g < g_v


def test_vec_equiatomic_and_parse():
    assert D.vec(EQUI5) == pytest.approx(5.4)
    assert D._parse_formula("Hf0.5 Nb1 Ti1.5") == {"Hf": 0.5, "Nb": 1.0, "Ti": 1.5}


def test_validation_alloys_have_measured_strain():
    v = D.validation_alloys().set_index("alloy")["fracture_strain_pct"]
    assert v.to_dict() == {"WMoTaNbV": 2.0, "MoNbTaW": 2.0, "NbTaVW": 12.0, "MoNbTaV": 21.0}


def test_nb_is_strongest_lever_and_w_weakest():
    d = D.element_derivatives(EQUI5).set_index("element")
    assert d["d_cauchy"].idxmax() == "Nb"
    assert d["d_cauchy"].idxmin() == "W"


def test_pugh_calls_tungsten_ductile():
    # Documented failure of the Pugh cut-off for BCC refractory metals.
    assert D.metrics({"W": 100})["pugh_ductile"]
