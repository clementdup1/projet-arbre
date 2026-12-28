"""Registre : lieux, import GEDCOM, modifications, manques (hors réseau)."""
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import arbre  # noqa: E402
from registre import base as B  # noqa: E402
from registre import gedcom as G  # noqa: E402
from registre import importer as I  # noqa: E402
from registre import lieux as L  # noqa: E402

GED = """0 HEAD
1 CHAR UTF-8
0 @I1@ INDI
1 NAME Clément /Dupin/
1 SEX M
1 FAMC @F1@
0 @I2@ INDI
1 NAME Paul Émile /Dupin/
1 SEX M
1 BIRT
2 DATE 10 JUN 1844
2 PLAC Virginy, Marne, Grand Est, France
1 FAMS @F1@
1 FAMC @F2@
1 SOUR @S1@
2 DATA
3 TEXT Paul Emile DUPIN&amp;lt;br&amp;gt;P<<A>>
4 CONC <<B>>re : Joseph
2 PAGE https://www.myheritage.fr/research/x
0 @I3@ INDI
1 NAME Marie /Lassaux/
1 SEX F
1 BIRT
2 DATE 1846
2 PLAC Frances, 08, France
1 FAMS @F1@
0 @I4@ INDI
1 NAME Joseph /Dupin/
1 SEX M
1 FAMS @F2@
0 @I9@ INDI
1 NAME Frère /Dupin/
1 SEX M
1 FAMC @F1@
0 @F1@ FAM
1 HUSB @I2@
1 WIFE @I3@
1 CHIL @I1@
1 CHIL @I9@
1 MARR
2 DATE 15 SEP 1867
2 PLAC Reims, Marne, France
0 @F2@ FAM
1 HUSB @I4@
1 CHIL @I2@
0 @S1@ SOUR
1 TITL France, Baptêmes et naissances
0 TRLR
"""


@pytest.fixture
def reg(tmp_path):
    (tmp_path / "registre").mkdir()
    (tmp_path / "registre" / "archives.json").write_text(json.dumps({"51": {"nom": "AD Marne", "url": "https://archives.marne.fr"}}))
    ged = tmp_path / "t.ged"
    ged.write_bytes(GED.encode("utf-8").replace(b"<<A>>", b"\xc3").replace(b"<<B>>", b"\xa8"))
    r = B.Registre(tmp_path)
    I.importer(ged, "Clément Dupin", r)
    return B.Registre(tmp_path)


def test_lieux():
    a = L.analyser("Chamesol, 25114,  Doubs, Franche-Comté, France")
    assert L.identifiant(a) == "chamesol-25"
    assert L.identifiant(L.analyser("Chamesol Doubs, Fr")) == "chamesol-25"
    assert L.identifiant(L.analyser("Montbaron, Goumois, Doubs, France")) == "goumois-25"
    assert L.identifiant(L.analyser("Chalon sur marne")) == "chalons-en-champagne-51"
    assert L.identifiant(L.analyser("Versailles (78)")) == "versailles-78"
    assert L.identifiant(L.analyser("Saint-Jorioz, Haute-Savoie, France")) == "saint-jorioz-74"
    assert L.identifiant(L.analyser("San Giovanni Battista, Sacco, Rovereto, Trento, Italy")) == "rovereto-it"
    lieux, corr, _ = L.construire(["Beuvardes, Aisne, France", "Beuvardes, Aisne, Hauts-de-France, France", "Beuvardes"])
    assert set(corr.values()) == {"beuvardes-02"} and len(lieux["beuvardes-02"]["variantes"]) == 3


def test_gedcom_conc_coupe_un_accent(tmp_path):
    f = tmp_path / "x.ged"
    f.write_bytes(b"0 @I1@ INDI\n1 NOTE P\xc3\n2 CONC \xa8re\n")
    assert G.lire(f)["I1"].val("NOTE") == "Père"


def test_import_ascendants_seulement(reg):
    f = reg.fiches()
    assert sorted(f) == [1, 2, 3, 4]  # le frère (I9) n'est pas importé
    assert f[2]["naissance"]["lieu"] == "virginy-51" and f[2]["naissance"]["statut"] == "a_verifier"
    assert f[2]["mariage"]["date"] == "15 SEP 1867" and f[2]["mariage"]["conjoint"] == 3
    assert f[3]["mariage"] == {"voir": 2}
    assert f[1]["pere"] == 2 and f[2]["pere"] == 4 and f[2]["mere"] is None
    assert "Père : Joseph" in f[2]["indices"][0]["texte"]
    assert f[3]["naissance"]["lieu"] == "frances-08"


def test_maj_source_et_nouvel_ancetre(reg):
    cr = arbre.appliquer(reg, {"sosa": 2, "evenement": "naissance", "date": "11 JUN 1844",
                               "source": {"type": "acte", "niveau": "A", "depot": "AD Marne", "cote": "2 E 723/3", "vue": "45",
                                          "url": "https://archives.marne.fr/ark:/x"}})
    f = B.Registre(reg.racine).fiche(2)
    assert f["naissance"]["statut"] == "verifie" and f["naissance"]["date"] == "11 JUN 1844"
    assert any("10 JUN 1844" in n for n in f["notes"]) and cr
    arbre.appliquer(reg, {"sosa": 5, "personne": {"nom": "Vignon", "prenoms": "Louise Célestine"},
                          "evenement": "naissance", "date": "ABT 1818", "lieu": "Virginy, Marne, France"})
    r2 = B.Registre(reg.racine)
    assert r2.fiche(5)["sexe"] == "F" and r2.fiche(2)["mere"] == 5 and r2.fiche(5)["naissance"]["lieu"] == "virginy-51"


def test_maj_mariage_cote_femme_range_chez_le_mari(reg):
    arbre.appliquer(reg, {"sosa": 3, "evenement": "mariage", "date": "30 SEP 1867", "lieu": "Reims, Marne, France",
                          "source": {"type": "releve", "niveau": "B", "cote": "FamilySearch", "url": "https://fs/x"}})
    r = B.Registre(reg.racine)
    assert r.fiche(2)["mariage"]["date"] == "30 SEP 1867" and r.fiche(2)["mariage"]["statut"] == "releve"
    assert r.fiche(3)["mariage"] == {"voir": 2}


def test_maj_refus(reg):
    with pytest.raises(arbre.ErreurModif):
        arbre.appliquer(reg, {"sosa": 2, "evenement": "naissance", "source": {"type": "acte", "niveau": "D", "url": "x"}})
    with pytest.raises(arbre.ErreurModif):
        arbre.appliquer(reg, {"sosa": 40, "personne": {"nom": "X", "prenoms": "Y"}})  # enfant 20 absent


def test_detacher_acte_homonyme(reg):
    src = {"type": "releve", "niveau": "B", "cote": "X 1"}
    arbre.appliquer(reg, {"sosa": 2, "evenement": "deces", "date": "31 JUL 1900", "source": src})
    with pytest.raises(arbre.ErreurModif):
        arbre.appliquer(reg, {"sosa": 2, "evenement": "deces", "detacher": True})
    arbre.appliquer(reg, {"sosa": 2, "evenement": "deces", "detacher": True, "note": "homonyme"})
    f = reg.fiche(2)
    assert f["deces"]["date"] is None and f["deces"]["statut"] == "manquant"
    assert f["autres_sources"][-1]["cote"] == "X 1" and any("31 JUL 1900" in n for n in f["notes"])


def test_mention_ne_verifie_pas_un_autre_evenement(reg):
    arbre.appliquer(reg, {"sosa": 2, "evenement": "deces", "date": "1893",
                          "source": {"type": "acte", "type_acte": "mariage", "niveau": "A", "url": "https://x"}})
    assert B.Registre(reg.racine).fiche(2)["deces"]["statut"] == "a_verifier"


def test_manques_et_gedcom(reg):
    out = arbre.manques(reg, None, None, None, 10)
    assert any("Paul Émile Dupin" in l and "naissance" in l and "AD Marne" in l for l in out)
    assert any(l.split()[0] == "4" for l in out[1:])  # Joseph : naissance manquante
    ged = arbre.exporter_gedcom(reg).read_text()
    assert "0 @F1@ FAM" in ged and "1 _SOSA 4" in ged and "Virginy, Marne, France" in ged


def test_reimport_garde_le_verifie(reg, tmp_path):
    arbre.appliquer(reg, {"sosa": 2, "evenement": "naissance", "date": "11 JUN 1844",
                          "source": {"type": "acte", "niveau": "A", "url": "https://archives.marne.fr/ark:/x"}})
    I.importer(tmp_path / "t.ged", "Clément Dupin", B.Registre(reg.racine))
    f = B.Registre(reg.racine).fiche(2)
    assert f["naissance"]["date"] == "11 JUN 1844" and f["naissance"]["statut"] == "verifie"


def test_elaguer_et_reimport(reg, tmp_path):
    out = arbre.elaguer(reg, 2, "branche fausse", "naissance")
    r = B.Registre(reg.racine)
    assert 4 not in r.fiches() and r.fiche(2)["pere"] is None
    assert r.fiche(2)["naissance"]["date"] is None and any("10 JUN 1844" in n for n in r.fiche(2)["notes"])
    assert list((reg.racine / "archives" / "elagage").glob("*/0004-*.json"))
    I.importer(tmp_path / "t.ged", "Clément Dupin", B.Registre(reg.racine))
    r = B.Registre(reg.racine)
    assert 4 not in r.fiches() and r.fiche(2)["naissance"]["date"] is None
    arbre.appliquer(r, {"sosa": 4, "personne": {"nom": "Dupin", "prenoms": "Isidore"}})
    assert B.Registre(reg.racine).fiche(2)["pere"] == 4


def test_renommage_sans_suppression(reg):
    arbre.appliquer(reg, {"sosa": 3, "personne": {"nom": "Lassaut"}})
    noms = [p.name for p in (reg.racine / "registre" / "personnes").glob("0003-*.json")]
    assert noms == ["0003-lassaut-marie.json"]


def test_vue_html(reg):
    from registre import vue
    chemin = vue.ecrire(reg)
    html = chemin.read_text()
    assert "Paul Émile" in html and '"a_faire"' in html and "/*DONNEES*/" not in html
    d = vue.donnees(reg)
    assert "naissance" in d[4]["a_faire"] and "mariage" not in d[3]["a_faire"]


def test_carte_prouve_et_non_prouve(reg, monkeypatch):
    from registre import geo, mouvements, vue
    arbre.appliquer(reg, {"sosa": 2, "evenement": "naissance",
                          "source": {"type": "acte", "niveau": "A", "url": "https://archives.marne.fr/ark:/x"}})
    r = B.Registre(reg.racine)
    lieux = mouvements.lieux_carte(r)
    assert "virginy-51" in lieux
    monkeypatch.setattr(geo, "chercher", lambda l: [49.1, 4.8])
    assert geo.completer(r, lieux) == len(lieux)
    d = mouvements.donnees(B.Registre(reg.racine))
    prouves = [(s, e["lieu"]) for s, g in d["gens"].items() for e in g["evs"] if e["ok"]]
    assert prouves == [(2, "virginy-51")] and d["lieux"]["virginy-51"]["geo"] == [49.1, 4.8]
    assert vue.ecrire_carte(B.Registre(reg.racine)).exists()


def test_carte_clef_fond(reg, monkeypatch, tmp_path):
    from registre import vue
    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.delenv("MAP_API_KEY", raising=False)
    html = vue.ecrire_carte(B.Registre(reg.racine)).read_text()
    assert 'const CLEF="";' in html and "/*CLEF*/" not in html
    (tmp_path / ".bashrc").write_text('alias x=y\nexport MAP_API_KEY="cb1_bashrc"\n')
    assert vue.clef_carte() == "cb1_bashrc"
    monkeypatch.setenv("MAP_API_KEY", "cb1_env")
    html = vue.ecrire_carte(B.Registre(reg.racine)).read_text()
    assert 'const CLEF="cb1_env";' in html and "basemaps.cartocdn.com/rastertiles/voyager/" in html


def test_geo_sans_reseau(reg, monkeypatch):
    from registre import geo
    arbre.appliquer(reg, {"sosa": 2, "evenement": "naissance",
                          "source": {"type": "acte", "niveau": "A", "url": "https://x"}})
    def coupe(l):
        raise OSError("pas de réseau")
    monkeypatch.setattr(geo, "chercher", coupe)
    r = B.Registre(reg.racine)
    assert geo.completer(r, {"virginy-51"}) == 0 and "geo_echec" not in r.lieux["virginy-51"]


def test_statut_arbre_tiers_niveau_c():
    from registre import base as B
    ev = {"date": "14 JUN 1892", "lieu_texte": "Rovereto", "sources": [{"niveau": "C", "type": "arbre", "type_acte": "naissance"}]}
    assert B.statut_de(ev, "naissance") == "arbre"
    ev["sources"].append({"niveau": "B", "type": "releve", "type_acte": "naissance"})
    assert B.statut_de(ev, "naissance") == "releve"
    ev["sources"].append({"niveau": "A", "type": "acte", "type_acte": "naissance"})
    assert B.statut_de(ev, "naissance") == "verifie"
