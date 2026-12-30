"""Croisements de branches, déplacements de la carte et pages web (hors réseau)."""
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from registre import base as B  # noqa: E402
from registre import blocages as K  # noqa: E402
from registre import croisements as C  # noqa: E402
from registre import mouvements as M  # noqa: E402
from registre import vue  # noqa: E402


def fiche(sosa, nom, prenoms, **evs):
    f = {"sosa": sosa, "generation": B.generation(sosa), "nom": nom, "prenoms": prenoms, "sexe": "F" if sosa % 2 and sosa > 1 else "M", "notes": []}
    for ev in ("naissance", "mariage", "deces"):
        date, lieu, statut = evs.get(ev, (None, None, "manquant"))
        f[ev] = {"date": date, "lieu": lieu, "statut": statut, "sources": []}
    return f


@pytest.fixture
def reg(tmp_path):
    """Les parents de Clément (2 et 3) sont cousins germains : 8 x 9 = 12 x 13."""
    d = tmp_path / "registre"
    (d / "personnes").mkdir(parents=True)
    L = [fiche(1, "Dupin", "Clément", naissance=("2000", "a", "famille")), fiche(2, "Dupin", "Luc"), fiche(3, "Roch", "Anne", naissance=("1972", "b", "verifie")),
         fiche(4, "Dupin", "Jean", naissance=("1940", "b", "verifie")), fiche(5, "X", "Rose"), fiche(6, "Dupin", "Paul"), fiche(7, "Y", "Lise"),
         fiche(8, "Dupin", "Marc", naissance=("1900", "c", "a_verifier"), mariage=("1930", "b", "verifie")), fiche(9, "Blin", "Marie"),
         fiche(12, "Dupin", "Marc"), fiche(13, "Blin", "Marie")]
    for f in L:
        B.ecrire_json(d / "personnes" / f"{f['sosa']:04d}.json", f)
    B.ecrire_json(d / "lieux.json", {i: {"id": i, "commune": i.upper(), "pays": "France", "variantes": [], "geo": [48 + k, 3]} for k, i in enumerate("abc")})
    return B.Registre(tmp_path)


def test_possible_puis_prouve(reg):
    r = C.analyser(reg)
    assert r["possibles"] == [(8, 12), (9, 13)] and r["cas"][0]["statut"] == "possible" and r["distincts"] == 11
    C.declarer(reg, 12, 8)
    C.declarer(reg, 9, 13)
    r = C.analyser(reg)
    cas, = r["cas"]
    lien, = cas["liens"]
    assert (cas["enfant"], cas["taux"], cas["statut"]) == (1, 0.0625, "prouve")
    assert lien["parente"] == "cousins germains" and lien["communs"] == [8, 9] and (lien["pere"], lien["mere"]) == ([4, 2], [6, 3])
    assert r["distincts"] == 9 and r["doubles"] == {12: 8, 13: 9} and r["possibles"] == []


def test_demi_et_retrait(reg):
    C.declarer(reg, 8, 12, "probable", "même homme, deux épouses")
    cas = C.analyser(reg)["cas"][0]
    assert cas["liens"][0]["parente"] == "demi-cousins germains" and cas["taux"] == 0
    C.declarer(reg, 8, 12, retirer=True)
    assert C.declares(reg) == []


def test_declaration_refusee(reg):
    for a, b in ((8, 13), (8, 8), (8, 99)):
        with pytest.raises(ValueError):
            C.declarer(reg, a, b)


def test_ascendants_suivent():
    idem = C.memes([(8, 12)], [8, 12, 16, 17, 24, 25, 48])
    assert idem[24] == 16 and idem[25] == 17 and idem[48] == 32


@pytest.mark.parametrize("n,attendu", [((1, 1), "frère et sœur"), ((3, 3), "cousins issus de germains"), ((5, 5), "cousins au 5e degré"), ((7, 6), "cousins du 6e au 7e degré")])
def test_parente(n, attendu):
    assert C.parente(*n) == attendu


def test_mouvements_tout_converge(reg):
    d = M.donnees(reg)
    assert M.composantes(d) == 1
    assert d["base"] == {1: "a", 3: "b", 4: "b", 8: "b"}  # un acte vu l'emporte sur une naissance non prouvée
    saut, = [l for l in d["liens"] if l["p"] == 4]
    assert (saut["e"], saut["de"], saut["vers"], saut["saut"], saut["ok"]) == (1, "b", "a", 1, False)  # 2 n'a aucun lieu
    vie, = [l for l in d["liens"] if l.get("vie")]
    assert (vie["p"], vie["de"], vie["vers"], vie["ok"]) == (8, "c", "b", False)
    assert d["gens"][2]["ne"] and d["gens"][2]["n"] == 1970  # 30 ans avant son enfant


def test_pages_autonomes(reg, monkeypatch, tmp_path):
    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.delenv("MAP_API_KEY", raising=False)
    for page in (vue.ecrire(reg), vue.ecrire_carte(reg)):
        html = page.read_text()
        assert not any(x in html for x in ("/*DONNEES*/", "/*CROISEMENTS*/", "/*BLOCAGES*/", "/*COMMUN*/", "__VERSION__", "__DATE__"))
        assert (page.parent / "version.js").read_text().split('"')[1] in html  # même version : pas de rechargement en boucle


def test_site_sans_donnees_privees(reg, monkeypatch):
    from registre import site
    monkeypatch.setenv("MAP_API_KEY", "clef-secrete")
    K.declarer(reg, 9, "naissance", "lacune", "note-de-blocage")
    f = reg.fiches()
    f[1].update(prenoms="Clément Second", notes=["note-privee"], naissance={**f[1]["naissance"], "date": "17 APR 2003"})
    f[2]["mariage"] = {"date": "5 MAY 1999", "lieu": "a", "statut": "famille", "sources": []}
    f[3]["deces"] = {"date": "2 FEB 2020", "lieu": "b", "statut": "famille", "sources": []}
    f[8]["notes"] = ["note-de-travail"]
    f[9]["naissance"]["date"] = "1905"  # sans date, elle serait présumée vivante et leur mariage masqué
    f[8]["mariage"]["sources"] = [{"niveau": "A", "transcription": "enfant née en 1936"}, {"niveau": "A", "transcription": "acte de 1880"}]
    d = site.ecrire(reg)
    assert {p.name for p in d.iterdir()} == {"index.html", "carte.html", "lib", "_headers"}
    pages = {n: (d / n).read_text() for n in ("index.html", "carte.html")}
    for html in pages.values():
        assert not any(x in html for x in ("17 APR 2003", "5 MAY 1999", "Second", "note-", "née en 1936", "clef-secrete", "arbre.html", "/*PUBLIC*/"))
    assert "2 FEB 2020" in pages["index.html"] and "acte de 1880" in pages["index.html"]
    assert f[1]["notes"] == ["note-privee"]  # le registre n'est pas touché


def test_blocage_acte_zone_proposition(reg):
    f = reg.fiches()
    f[8]["mariage"]["statut"] = "manquant"
    K.declarer(reg, 9, "mariage", "introuvable", "tables lues")  # rangé chez le mari
    reg.lieux["c"]["code_dep"] = "62"
    K.declarer_zone(reg, "62", "site", "en maintenance", url="https://x.fr")
    B.ecrire_json(reg.dossier / "propositions" / "x.json", {"sosa": 8, "evenement": "deces", "date": "1960", "source": {"niveau": "A"}})
    a = K.analyser(reg)
    assert a[8]["mariage"]["raison"] == "introuvable" and a[8]["deces"]["raison"] == "doute"
    assert a[8]["naissance"] == {"raison": "site", "detail": "en maintenance", "url": "https://x.fr", "le": B.aujourdhui(), "zone": "62"}
    f[8]["mariage"]["statut"] = f[8]["naissance"]["statut"] = "verifie"  # trouvés : plus bloqués
    assert set(K.analyser(reg)[8]) == {"deces"}
    K.retirer(reg, "62")
    assert K.lire(reg) == {"zones": {}, "actes": {}}


def test_zone_sauf_annees_couvertes(reg):
    for l in reg.lieux.values():
        l["pays"] = "Italie"
    K.declarer_zone(reg, "Italie", "hors_ligne", "index seulement")
    d = K.lire(reg)
    d["zones"]["Italie"]["sauf"] = {"naissance": [1890, 1923]}
    B.ecrire_json(reg.dossier / "blocages.json", d)
    assert set(K.analyser(reg)[8]) == {"deces"}  # né en 1900 : couvert par l'index


def test_blocage_refuse(reg):
    for args in ((99, "deces", "site", "x"), (3, "naissance", "site", "x"), (9, "naissance", "autre", "x"), (9, "naissance", "lacune", " "), (9, "naissance", "site", "sans adresse"), (9, "deces", "site", "x")):
        with pytest.raises(ValueError):
            K.declarer(reg, *args)


def test_blocage_par_maj(reg):
    import arbre
    m = {"sosa": 9, "evenement": "naissance", "blocage": {"raison": "lacune", "detail": "1920-1930 perdu", "toi": True}}
    arbre.appliquer(reg, m)
    assert K.lire(reg)["actes"]["9 naissance"]["toi"]
    with pytest.raises(arbre.ErreurModif):
        arbre.appliquer(reg, {**m, "blocage": {"raison": "?", "detail": "x"}})
