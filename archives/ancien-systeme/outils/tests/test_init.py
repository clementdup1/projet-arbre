import pytest

import etat_lib as el
import init_etat


def test_init(tmp_path):
    init_etat.initialiser(tmp_path)
    e = el.charger(tmp_path)
    assert len(e.personnes) == 7
    assert all(p["statut"] == "acquis" for p in e.personnes.values())
    assert sorted(p["sosa"] for p in e.personnes.values()) == [1, 2, 3, 4, 5, 6, 7]
    par_sosa = {p["sosa"]: p for p in e.personnes.values()}
    assert par_sosa[1]["pere"] == par_sosa[2]["id"] and par_sosa[1]["mere"] == par_sosa[3]["id"]
    assert par_sosa[2]["pere"] == par_sosa[4]["id"] and par_sosa[2]["mere"] == par_sosa[5]["id"]
    assert par_sosa[3]["pere"] == par_sosa[6]["id"] and par_sosa[3]["mere"] == par_sosa[7]["id"]
    assert par_sosa[5]["prenoms"] == "Marie-Cécile Juliette Emma"
    assert par_sosa[4]["naissance"]["date"] == "4 APR 1949"
    assert [par_sosa[s]["branche"] for s in range(1, 8)] == \
        ["Dupin", "Dupin", "Roch", "Dupin", "De Groote", "Roch", "Filz"]
    assert len(e.taches) == 4
    assert sorted(e.personnes[t["personne"]]["sosa"] for t in e.taches.values()) == [4, 5, 6, 7]
    assert all(t["generation"] == 2 and t["statut"] == "a_faire" for t in e.taches.values())
    t4 = next(t for t in e.taches.values() if e.personnes[t["personne"]]["sosa"] == 4)
    assert any(pi["pere"] and pi["pere"]["prenoms"] == "Pierre Fernand" for pi in t4["pistes"])
    assert (tmp_path / "arbre" / "arbre_verifie.ged").exists()
    for d in ("travail", "rapports"):
        assert (tmp_path / d).is_dir()
    assert (tmp_path / "JOURNAL.md").read_text(encoding="utf-8").strip()


def test_refus_si_existe(racine_tmp):
    with pytest.raises(FileExistsError):
        init_etat.initialiser(racine_tmp)
