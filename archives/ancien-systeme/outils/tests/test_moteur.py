"""Moteur d'index : tests hors réseau (sources et Claude simulés)."""
import json

import pytest

import etat_lib as el
from conftest import personne
from moteur import claude_cli as cc
from moteur import index as ix
from moteur import moteur as mo
from moteur.noms import pays_de, score_prenoms, separer_nom_complet, sim_nom


# ------------------------------------------------------------------ noms

def test_noms():
    assert sim_nom("Lassaux", "Lassaut") >= 0.8
    assert sim_nom("Dupin", "Mercier") < 0.5
    assert score_prenoms("Olderico", "Olderico Guerrino") == 3
    assert score_prenoms("Marie", "Jean") == 0
    assert score_prenoms("Herminie Honorine", "Erminie") == 2
    assert separer_nom_complet("Hortentia De Groote") == ("De Groote", "Hortentia")
    assert separer_nom_complet("Frans Xavier De Groote", "De Groote") == ("De Groote", "Frans Xavier")
    assert separer_nom_complet("DUPIN, Paul Émile") == ("DUPIN", "Paul Émile")
    assert pays_de("Sacco, Rovereto") == "IT" and pays_de("Gentbrugge") == "BE" and pays_de("Reims, Marne, France") == "FR"


# ------------------------------------------------------------------ fixtures

def _etat(racine):
    personnes = {
        "P0001": personne("P0001", "Louis Fernand", "Dupin", "M", 16, statut="prouve", pere="P0002", mere="P0003",
                          naissance={"date": "29 MAR 1876", "lieu": "Reims, Marne, France", "preuves": []}),
        "P0002": personne("P0002", "Paul Émile", "Dupin", "M", 32, statut="prouve"),
        "P0003": personne("P0003", "Marie Adeline", "Lassaux", "F", 33, statut="prouve"),
    }
    el.sauver(racine, el.Etat(personnes=personnes, preuves={}, taches={}))


def _mariage(source="familysearch", pere_epoux="Jean Baptiste", date="12 NOV 1867"):
    return {"source": source, "type": "mariage", "date": date, "annee": 1867, "lieu": "Reims, Marne",
            "ref": "ark:/x", "url": "https://fs/x", "depot": "FamilySearch (index)",
            "personnes": [
                {"role": "epoux", "nom": "Dupin", "prenoms": "Paul Emile"},
                {"role": "epouse", "nom": "Lassaut", "prenoms": "Marie Adeline"},
                {"role": "pere_epoux", "nom": "Dupin", "prenoms": pere_epoux},
                {"role": "mere_epoux", "nom": "Collet", "prenoms": "Marie"},
                {"role": "pere_epouse", "nom": "Lassaux", "prenoms": "Nicolas"},
                {"role": "mere_epouse", "nom": "Gobin", "prenoms": "Reine"}]}


@pytest.fixture
def sans_reseau(monkeypatch):
    monkeypatch.setattr(ix, "SOURCES_SCRIPT", [])
    monkeypatch.setattr(mo, "SOURCES_SCRIPT", [])
    monkeypatch.setattr(mo, "ajouter_indice_piste", lambda pr: None)


def _opts(**kw):
    o = {"personnes": 10, "budget": 2.0, "chrome": True, "arbitrage": True, "sans": set(), "seulement": None,
         "reprendre_pauses": False, "a_blanc": False}
    o.update(kw)
    return o


# ------------------------------------------------------------------ profil et score

def test_profil_fenetre_et_conjoint(racine_tmp):
    _etat(racine_tmp)
    pr = mo.profil(el.charger(racine_tmp), "P0002")
    assert (pr["annee_min"], pr["annee_max"]) == (1816, 1860)
    assert pr["conjoint"]["pid"] == "P0003" and pr["pays"] == ["FR"]


def test_score_mariage_avec_conjoint(racine_tmp):
    _etat(racine_tmp)
    pr = mo.profil(el.charger(racine_tmp), "P0002")
    s, detail = mo.score(_mariage(), pr)
    assert s >= mo.SEUIL and "conjoint" in detail


def test_score_rejette_autre_prenom(racine_tmp):
    _etat(racine_tmp)
    pr = mo.profil(el.charger(racine_tmp), "P0002")
    a = _mariage()
    a["personnes"][0]["prenoms"] = "Jacques"
    assert mo.score(a, pr)[0] < 0


# ------------------------------------------------------------------ passe complète

def test_un_mariage_relie_quatre_parents(racine_tmp, sans_reseau, monkeypatch):
    _etat(racine_tmp)
    monkeypatch.setattr(cc, "eclaireur", lambda pr, journal, **kw: (
        {"statut": "ok", "actes": [_mariage()]} if pr["pid"] == "P0002" else {"statut": "rien", "actes": []},
        {"cout_usd": 0.1, "erreur": None}))
    r = mo.passe(racine_tmp, _opts(seulement=["P0002"]))
    e = el.charger(racine_tmp)
    paul, marie = e.personnes["P0002"], e.personnes["P0003"]
    assert e.personnes[paul["pere"]]["prenoms"] == "Jean Baptiste"
    assert e.personnes[marie["pere"]]["prenoms"] == "Nicolas"
    assert e.personnes[marie["mere"]]["nom"] == "Gobin"
    assert e.personnes[paul["pere"]]["sosa"] == 64 and e.personnes[marie["mere"]]["sosa"] == 67
    assert len(r["nouvelles"]) == 4 and len(e.preuves) == 1
    pr = next(iter(e.preuves.values()))
    assert pr["niveau"] == "B" and pr["confiance"] == "moyenne"
    rech = json.loads((racine_tmp / "etat" / "recherches.json").read_text())
    assert rech["P0002"]["statut"] == "trouve" and rech["P0003"]["statut"] == "trouve"
    assert (racine_tmp / "rapports" / "recherche.md").exists()
    assert (racine_tmp / "arbre" / "arbre_verifie.ged").read_text().count("QUAY 2") >= 1


def test_deux_actes_concordants_donnent_forte(racine_tmp, sans_reseau, monkeypatch):
    _etat(racine_tmp)
    naissance = {"source": "geneanet", "type": "naissance", "date": "3 MAY 1840", "annee": 1840, "lieu": "Reims",
                 "url": "g", "personnes": [{"role": "enfant", "nom": "Dupin", "prenoms": "Paul Emile"},
                                           {"role": "pere", "nom": "Dupin", "prenoms": "Jean Baptiste"},
                                           {"role": "mere", "nom": "Collet", "prenoms": "Marie"}]}
    monkeypatch.setattr(cc, "eclaireur", lambda pr, journal, **kw: (
        {"statut": "ok", "actes": [_mariage(), naissance]}, {"cout_usd": 0.1, "erreur": None}))
    mo.passe(racine_tmp, _opts(seulement=["P0002"]))
    e = el.charger(racine_tmp)
    assert {p["confiance"] for p in e.preuves.values()} == {"forte"}
    assert len(e.personnes["P0002"]["filiation_preuves"]) == 2


def test_homonymes_arbitres_ou_pause(racine_tmp, sans_reseau, monkeypatch):
    _etat(racine_tmp)
    a1, a2 = _mariage(pere_epoux="Jean Baptiste"), _mariage(pere_epoux="Nicolas", date="1 JAN 1868")
    for a in (a1, a2):  # sans conjoint ni lieu : rien ne les départage
        a["personnes"][1]["prenoms"] = "Rose"
        a["lieu"] = "Paris"
    monkeypatch.setattr(cc, "eclaireur", lambda pr, journal, **kw: (
        {"statut": "ok", "actes": [a1, a2]}, {"cout_usd": 0.1, "erreur": None}))
    monkeypatch.setattr(cc, "arbitrer", lambda pr, cands, journal: (None, "indécidable", {"cout_usd": 0.01}))
    mo.passe(racine_tmp, _opts(seulement=["P0002"]))
    e = el.charger(racine_tmp)
    assert e.personnes["P0002"]["pere"] is None
    rech = json.loads((racine_tmp / "etat" / "recherches.json").read_text())
    assert rech["P0002"]["statut"] == "pause_homonymes"


def test_rien_trouve_pause_sans_index(racine_tmp, sans_reseau, monkeypatch):
    _etat(racine_tmp)
    monkeypatch.setattr(cc, "eclaireur", lambda pr, journal, **kw: (
        {"statut": "rien", "actes": []}, {"cout_usd": 0.1, "erreur": None}))
    r = mo.passe(racine_tmp, _opts())
    rech = json.loads((racine_tmp / "etat" / "recherches.json").read_text())
    assert rech["P0002"]["statut"] == "pause_sans_index" and len(r["pauses"]) == 2
    # une seconde passe ne les reprend pas (pas de requête inutile)
    r2 = mo.passe(racine_tmp, _opts())
    assert r2["traitees"] == 0


def test_sans_chrome_attente(racine_tmp, sans_reseau):
    _etat(racine_tmp)
    mo.passe(racine_tmp, _opts(chrome=False))
    rech = json.loads((racine_tmp / "etat" / "recherches.json").read_text())
    assert rech["P0002"]["statut"] == "attente_chrome"


def test_panne_source_a_reessayer(racine_tmp, monkeypatch):
    _etat(racine_tmp)
    monkeypatch.setattr(mo, "ajouter_indice_piste", lambda pr: None)

    def panne(p):
        raise ix.SourceIndisponible("HTTP 503")
    monkeypatch.setattr(mo, "SOURCES_SCRIPT", [("matchid", lambda p: True, panne)])
    r = mo.passe(racine_tmp, _opts(chrome=False))
    rech = json.loads((racine_tmp / "etat" / "recherches.json").read_text())
    assert rech["P0002"]["statut"] == "a_reessayer" and "matchid" in r["pannes"]


def test_conflit_parent_existant(racine_tmp, sans_reseau, monkeypatch):
    _etat(racine_tmp)
    e = el.charger(racine_tmp)
    e.personnes["P0004"] = personne("P0004", "Pierre", "Dupin", "M", 64, statut="prouve")
    e.personnes["P0002"]["pere"] = "P0004"
    el.sauver(racine_tmp, e)
    monkeypatch.setattr(cc, "eclaireur", lambda pr, journal, **kw: (
        {"statut": "ok", "actes": [_mariage()]}, {"cout_usd": 0.1, "erreur": None}))
    r = mo.passe(racine_tmp, _opts(seulement=["P0002"]))
    assert r["conflits"] and el.charger(racine_tmp).personnes["P0002"]["pere"] == "P0004"


def test_deces_matchid_homonymes_ecartes(racine_tmp, sans_reseau, monkeypatch):
    _etat(racine_tmp)
    d = lambda an: {"source": "matchid", "type": "deces", "date": "1980", "annee": 1980, "lieu": "Lyon",
                    "personnes": [{"role": "defunt", "nom": "Dupin", "prenoms": "Paul Emile"}],
                    "naissance_sujet": {"date": f"01/01/{an}", "lieu": "Lyon"}}
    tri = mo.choisir([d(1840), d(1845)], mo.profil(el.charger(racine_tmp), "P0002"))
    assert tri["retenus"] == []


def test_commande_claude_minimale(monkeypatch):
    monkeypatch.setattr(cc, "binaire", lambda: "claude")
    cmd = cc.commande("x", {"type": "object"}, "sys", "haiku", 2)
    assert "--system-prompt" in cmd and "--strict-mcp-config" in cmd and cmd[cmd.index("--tools") + 1] == ""
    chrome = cc.commande("x", {"type": "object"}, "sys", "sonnet", 16, chrome=True)
    assert "--chrome" in chrome and "mcp__claude-in-chrome__get_page_text" in chrome[chrome.index("--allowedTools") + 1]
