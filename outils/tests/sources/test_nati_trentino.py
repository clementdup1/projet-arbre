import pytest

from sources import nati_trentino as nt


def test_requete_et_aplatit_hors_reseau():
    q = nt.requete("O'Neil", 1890, 1892)
    assert "o\\'neil" in q and "1890-01-01" in q and "1892-12-31" in q
    fiche = {"metadata": {"remoteId": "nascita_1", "id": 1},
             "data": {"ita-IT": {"cognome": "Filz", "nome": "X", "sesso": ["M"], "data_nascita": "1892-06-14T00:00:00+01:00",
                                 "parrocchia": [{"name": {"ita-IT": "Sacco"}}], "comune": [], "id_access": "9"}}}
    f = nt.aplatit(fiche)
    assert f["data_nascita"] == "1892-06-14" and f["parrocchia"] == ["Sacco"] and f["remoteId"] == "nascita_1"


@pytest.mark.reseau
def test_olderico_filz_1892():
    res = nt.cerca("Filz", 1892, 1892, nome="Olderico")
    assert {f["data_nascita"] for f in res} == {"1892-06-14"}
    assert any("Sacco" in " ".join(f["parrocchia"]) and f["cognome_madre"] == "Trojer" for f in res)


@pytest.mark.reseau
def test_pagination():
    res = nt.cerca_brut(nt.requete("Filz"), massimo=100)
    assert len(res) == 100 and len({f["remoteId"] for f in res}) == 100
