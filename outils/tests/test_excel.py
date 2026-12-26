"""Pistes de l'arbre Excel : dates, lieux, choix des parents, écriture (hors réseau)."""
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import arbre  # noqa: E402
from registre import base as B  # noqa: E402
from registre import excel as X  # noqa: E402


@pytest.mark.parametrize("texte,attendu", [
    ("19/06/1854", "19 JUN 1854"), ("en 1702", "1702"), ("vers 1720", "ABT 1720"), ("avant 1711", "BEF 1711"),
    ("après 1721", "AFT 1721"), ("22/01/1780?", "22 JAN 1780"), ("24/09/1778 (à 82 ans)", "24 SEP 1778"),
    ("--/--/1785", "1785"), ("--/06/1785", "JUN 1785"), ("entre 1709 et 1711", "BET 1709 AND 1711"),
    ("entre le 16/05/1751 et 1754", "BET 16 MAY 1751 AND 1754"), ("28/09/1951 (ou 1950?)", "28 SEP 1951"),
    ("15 ou 17/11/1915", None), ("31/02/1800", None), ("?", None), ("", None), (None, None)])
def test_dates(texte, attendu):
    assert X.date_gedcom(texte) == attendu


@pytest.mark.parametrize("texte,attendu", [
    ("Maranwez (Fr-08)", "Maranwez, Ardennes, France"), ("Gros Fays (Be)", "Gros Fays, Belgique"),
    ("La Chaux-de-Fonds (CH)", "La Chaux-de-Fonds, Suisse"), ("Gand (Be-Namur)", "Gand, Belgique"),
    ("Droitfontaine / Belleherbe (Fr-25)", "Droitfontaine, Belleherbe, Doubs, France"),
    ("Talloires (Fr-74) Lieu dit : Les Granges", "Les Granges, Talloires, Haute-Savoie, France"),
    ("Bourgignon", "Bourgignon"), ("?", None), (None, None)])
def test_lieux(texte, attendu):
    assert X.lieu_clair(texte) == attendu


def test_case_en_texte_libre():
    p = X.lire_personne("Henri LEFEBVRE (LEFEVRE) ° 29/01/1747 à Abancourt (Fr-59) † le 12/12/1803 à Haynecourt (Fr-59)(tonnelier)")
    assert (p["prenoms"], p["nom"]) == ("Henri", "LEFEBVRE")
    assert (p["naissance"], p["deces"]) == (("29 JAN 1747", "Abancourt, Nord, France"), ("12 DEC 1803", "Haynecourt, Nord, France"))
    p = X.lire_personne("Jean Baptiste BOURGEOIS 1678-1767")
    assert (p["nom"], p["naissance"][0], p["deces"][0]) == ("BOURGEOIS", "1678", "1767")


def case(nom, n="?", d="?"):
    return f"{nom}\n\n° {n}\nà Virginy (Fr-51)\n† {d}\nà ?"


def feuille(pere, mere, enfant, trait=True):
    """Père (1,1) — x (1,2) — mère (1,3) ; trait vertical à gauche de la colonne 2 ; enfant (6,2)."""
    d = {(1, 1): (pere, "LRTB", None), (6, 2): (enfant, "LRTB", "FFFFFF00")}
    if mere:
        d[(1, 2)] = ("x 24/01/1786 à Liart (Fr-08)", "B", None)
        d[(1, 3)] = (mere, "LRTB", None)
    if trait:
        for r in range(2, 6):
            d[(r, 2)] = (None, "L", None)
    return d


@pytest.fixture
def reg(tmp_path):
    (tmp_path / "registre").mkdir()
    r = B.Registre(tmp_path)
    for sosa, prenoms, nom, date in ((1, "Clément", "Dupin", "1880"), (2, "Paul", "Dupin", "10 JUN 1844")):
        arbre_modif = {"sosa": sosa, "personne": {"nom": nom, "prenoms": prenoms}, "evenement": "naissance", "date": date}
        arbre.appliquer(r, arbre_modif)
    return r


ENFANT = case("DUPIN Paul", "10/06/1844", "07/02/1893")


def test_cree_les_parents_en_rose_et_complete(reg):
    p = X.proposer(reg, {"DUPIN": feuille(case("DUPIN Joseph", "en 1816"), case("VIGNON Louise"), ENFANT)})
    assert sorted(p["nouvelles"]) == [4, 5]
    X.ecrire(reg, p)
    r = B.Registre(reg.racine)
    assert (r.fiche(4)["nom"], r.fiche(4)["naissance"]["date"], r.fiche(4)["naissance"]["statut"]) == ("Dupin", "1816", "arbre")
    assert r.fiche(5)["naissance"]["statut"] == "arbre"           # rose même sans date
    assert r.fiche(4)["mariage"]["date"] == "24 JAN 1786" and r.fiche(4)["mariage"]["conjoint"] == 5
    assert r.fiche(4)["naissance"]["sources"][0]["cote"] == "feuille DUPIN, case A1"
    assert r.fiche(2)["pere"] == 4
    assert (r.fiche(2)["deces"]["date"], r.fiche(2)["deces"]["statut"]) == ("7 FEB 1893", "arbre")
    assert r.fiche(2)["naissance"]["statut"] == "a_verifier"      # date existante intacte


def test_relancer_n_ajoute_rien(reg):
    f = {"DUPIN": feuille(case("DUPIN Joseph", "en 1816"), case("VIGNON Louise"), ENFANT)}
    X.ecrire(reg, X.proposer(reg, f))
    p = X.proposer(B.Registre(reg.racine), f)
    assert p["nouvelles"] == {} and p["modifs"] == []


def test_mere_seule_n_est_jamais_pere(reg):
    p = X.proposer(reg, {"DUPIN": feuille(case("DUPIN Marie"), None, ENFANT)})
    assert sorted(p["nouvelles"]) == [5]


@pytest.mark.parametrize("pere,trait", [(case("MARTIN Joseph"), True), (case("DUPIN Joseph", "1840"), True), (case("DUPIN Joseph"), False)])
def test_lien_douteux_refuse(reg, pere, trait):
    assert X.proposer(reg, {"DUPIN": feuille(pere, case("VIGNON Louise"), ENFANT, trait)})["nouvelles"] == {}


def test_branche_coupee_ignoree(reg):
    reg.elagage["sans_excel"] = {"2": "x"}
    p = X.proposer(reg, {"DUPIN": feuille(case("DUPIN Joseph"), case("VIGNON Louise"), ENFANT)})
    assert p["nouvelles"] == {} and p["modifs"] == []


def test_acte_vu_intact_et_ecart_en_note(reg):
    f = {"DUPIN": feuille(case("DUPIN Joseph"), case("VIGNON Louise"), case("DUPIN Paul", "11/06/1844", "07/02/1893"))}
    X.ecrire(reg, X.proposer(reg, f))
    r = B.Registre(reg.racine)
    assert r.fiche(2)["naissance"]["date"] == "10 JUN 1844"
    assert any("Piste Excel" in n and "11 JUN 1844" in n for n in r.fiche(2)["notes"])


def test_implexe_pas_de_doublon(reg):
    arbre.appliquer(reg, {"sosa": 3, "personne": {"nom": "Dupin", "prenoms": "Joseph"}, "evenement": "naissance", "date": "3 MAR 1816"})
    p = X.proposer(reg, {"DUPIN": feuille(case("DUPIN Joseph", "03/03/1816"), case("VIGNON Louise"), ENFANT)})
    assert 4 not in p["nouvelles"] and any("sosa 3" in d for d in p["doutes"])


def test_epoux_aux_dates_identiques_signales(reg):
    d = ("06/09/1811", "16/04/1859")
    p = X.proposer(reg, {"DUPIN": feuille(case("DUPIN Joseph", *d), case("VIGNON Louise", *d), ENFANT)})
    assert any("identiques" in m.get("note", "") for m in p["modifs"] if m["sosa"] == 5)


def test_frere_homonyme_mort_bebe_ecarte(reg):
    """Même nom, né un an avant, mort enfant : ce n'est pas l'ancêtre."""
    p = X.proposer(reg, {"DUPIN": feuille(case("DUPIN Joseph"), case("VIGNON Louise"), case("DUPIN Paul", "13/08/1843", "02/05/1844"))})
    assert p["nouvelles"] == {} and p["modifs"] == []


def test_homonyme_ne_a_une_autre_date_ecarte(reg):
    p = X.proposer(reg, {"DUPIN": feuille(case("DUPIN Joseph"), case("VIGNON Louise"), case("DUPIN Paul", "13/08/1843", "1900"))})
    assert p["nouvelles"] == {} and p["modifs"] == []


def test_pere_mort_trop_tard_refuse(reg):
    f = {"DUPIN": feuille(case("DUPIN Joseph", "?", "01/10/1914"), case("VIGNON Louise"), ENFANT)}
    assert X.proposer(reg, f)["nouvelles"] == {}


def test_une_case_pour_un_seul_sosa(reg):
    arbre.appliquer(reg, {"sosa": 3, "personne": {"nom": "Dupin", "prenoms": "Paul"}, "evenement": "naissance", "date": "1844"})
    p = X.proposer(reg, {"DUPIN": feuille(case("DUPIN Joseph"), case("VIGNON Louise"), ENFANT)})
    assert sorted(p["nouvelles"]) == [4, 5]
    assert not [m for m in p["modifs"] if m["sosa"] == 3] and any(d.startswith("sosa 3 ") for d in p["doutes"])


def test_lieu_sans_commentaire():
    assert X.lieu_clair("Haynecourt avec Marguerite DUBUISSON") == "Haynecourt"


def test_famille_parent_n_est_pas_un_commentaire():
    assert X.est_personne(case("PARENT Marie Agnès"))
    assert not X.est_personne("Parents : inconnus") and not X.est_personne("enfant(s) :\nMarie (1695-?)")


def test_texte_libre_avant_et_vers():
    p = X.lire_personne("VANDE VELDE Melchior (avant 1732 - 31/07/1800 Gavere)")
    assert (p["naissance"][0], p["deces"][0]) == ("BEF 1732", "31 JUL 1800")
    assert X.lire_personne("Jeanne CONSTANT ca 1723-1793")["naissance"][0] == "ABT 1723"
