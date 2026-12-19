import pytest

from sources import matchid


@pytest.mark.reseau
def test_pierre_fernand_dupin():
    res = matchid.chercher("Dupin", "Pierre", "29/01/1910", taille=3)
    assert res
    p = res[0]
    assert p["nom"] == "Dupin" and p["prenoms"].startswith("Pierre")
    assert p["naissance"]["date"] == "29/01/1910"
    assert p["deces"]["date"] == "14/09/1999"
    assert "Châlons" in p["deces"]["lieu"]
    assert p["deces"]["acte"] == "470"


def test_normaliser_hors_ligne():
    p = matchid.normaliser({"id": "x", "name": {"first": ["A", "B"], "last": "Z"}, "sex": "F",
                            "birth": {"date": "19120219"}, "death": {"date": "20040220"}})
    assert p["prenoms"] == "A B" and p["naissance"]["date"] == "19/02/1912"
