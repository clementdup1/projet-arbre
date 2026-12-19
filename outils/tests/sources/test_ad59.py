import pytest

from sources import ad59


@pytest.mark.reseau
def test_haynecourt_1880():
    res = ad59.registres("Haynecourt", "1880")
    nmd = [r for r in res if "NMD" in r["titre"]]
    assert nmd
    r = nmd[0]
    assert r["cote"] == "1 Mi EC 294 R 001"
    assert r["vues"] == 598
    assert "/ark:/33518/" in r["visionneuse"]
