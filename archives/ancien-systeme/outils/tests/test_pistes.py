from conftest import RACINE_PROJET

import pistes

MYHERITAGE = RACINE_PROJET / "data" / "1bb463_4631577p61j24bb2bkhf46_A.ged"


def test_encodage():
    personnes = pistes.lire_gedcom(MYHERITAGE)
    assert len(personnes) >= 460
    p = next(iter(personnes.values()))
    assert {"nom", "prenoms", "sexe", "naissance", "deces", "pere_id", "mere_id", "notes_urls"} <= set(p)


def test_michel_dupin():
    res = pistes.chercher("Dupin", "Michel", 1949)
    mh = [r for r in res if r["fichier"].startswith("1bb463")]
    assert mh, res
    r = mh[0]
    assert r["pere"]["prenoms"] == "Pierre Fernand" and r["pere"]["nom"] == "Dupin"
    assert r["mere"]["prenoms"] == "Albertine Yvonne" and r["mere"]["nom"] == "Lefevre"


def test_accents():
    res = pistes.chercher("de groote", "marie cecile", 1950)
    assert any(r["prenoms"] == "Marie-Cécile Juliette Emma" for r in res)


def test_annee_hors_tolerance():
    assert not [r for r in pistes.chercher("Dupin", "Michel", 1940) if r["naissance"][0] and "1949" in r["naissance"][0]]


def test_urls_excel_par_nom():
    urls = pistes.urls_ressources("de groote", "silvester")
    assert any("p=silvester" in u for u in urls)


def test_cli(capsys):
    pistes.main(["Dupin", "Michel", "1949"])
    lignes = capsys.readouterr().out.splitlines()
    assert 0 < len(lignes) <= 30
    assert all(l.startswith("PISTE (niveau C, non prouvé)") for l in lignes)
