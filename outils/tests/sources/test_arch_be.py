import pytest

from sources import arch_be

pytestmark = pytest.mark.reseau


def test_lieux():
    assert "Dikkelvenne" in arch_be.lieux("Dikkelvenne")


def test_recherche_personne_et_acte():
    total, docs = arch_be.rechercher("Van Huffel", "Philomena*", maximum=10)
    assert total >= 1
    ids = [d["ACT_ID"] for d in docs]
    assert "HUVLB_HUBRU_00570646_0" in ids
    texte = arch_be.acte("HUVLB_HUBRU_00570646_0")
    assert "Hortentia De Groote" in texte and "Frans Xavier De Groote" in texte


def test_filtre_lieu_annee():
    total, docs = arch_be.rechercher("De Groote", lieu="Dikkelvenne", maximum=5)
    assert total > 0
    assert all(d["ACTPLACE"] == "Dikkelvenne" for d in docs)


def test_registres_gentbrugge():
    v = arch_be.registres("Gentbrugge (Gent)", 1)
    assert any(r["bookpart"] == "60201" and r["debut"] == "1900" for r in v)
    assert any(r["table"] for r in v)
