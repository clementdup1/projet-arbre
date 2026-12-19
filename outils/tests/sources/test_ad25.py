import pytest

from sources import ad25


@pytest.mark.reseau
def test_charquemont_naissances_1864():
    res = ad25.registres("Charquemont")
    n = [r for r in res if r["titre"] == "N 1833-1864"]
    assert n and n[0]["vues"] == 320
    assert "/ark:/25993/" in n[0]["visionneuse"]
