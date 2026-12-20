import re

import export_gedcom as eg


def blocs(texte):
    """Découpe le GEDCOM en enregistrements de niveau 0."""
    res, courant = [], []
    for ligne in texte.splitlines():
        if ligne.startswith("0 ") and courant:
            res.append(courant)
            courant = []
        courant.append(ligne)
    res.append(courant)
    return res


def test_entete_et_fin(etat_minimal):
    txt = eg.exporter(etat_minimal)
    assert txt.startswith("0 HEAD")
    assert "2 VERS 5.5.1" in txt and "1 CHAR UTF-8" in txt
    assert txt.rstrip().endswith("0 TRLR")


def test_refn_indi(etat_minimal):
    txt = eg.exporter(etat_minimal)
    for pid in etat_minimal.personnes:
        assert f"0 @{pid}@ INDI" in txt
        assert f"1 REFN {pid}" in txt
    assert "1 NOTE ACQUIS" in txt


def test_source_quay(etat_minimal):
    txt = eg.exporter(etat_minimal)
    fam_pere = next(b for b in blocs(txt) if b[0].endswith(" FAM") and "1 CHIL @P0002@" in b)
    corps = "\n".join(fam_pere)
    assert re.search(r"1 SOUR @PR0001@\n(2 (?!QUAY).*\n)*2 QUAY 3", corps)
    assert re.search(r"1 SOUR @PR0002@\n(2 (?!QUAY).*\n)*2 QUAY 2", corps)
    assert "2 PAGE 2 E 119/12, vue 34" in corps
    assert "1 REFN PR0001" in txt and "0 @PR0002@ SOUR" in txt


def test_fam_mere_seule(etat_minimal):
    txt = eg.exporter(etat_minimal)
    fam = next(b for b in blocs(txt) if b[0].endswith(" FAM") and "1 CHIL @P0003@" in b)
    assert "1 WIFE @P0005@" in fam
    assert not any(l.startswith("1 HUSB") for l in fam)


def test_utf8_nom(etat_minimal):
    txt = eg.exporter(etat_minimal)
    assert "1 NAME Marie-Cécile Juliette Emma /De Groote/" in txt


def test_conc(etat_minimal):
    etat_minimal.preuves["PR0001"]["extrait"] = ("Le quatre avril mil neuf cent quarante-neuf " * 30)[:1000]
    txt = eg.exporter(etat_minimal)
    assert max(len(l) for l in txt.splitlines()) <= 255
    assert any(" CONC " in l for l in txt.splitlines())
    # le texte se reconstitue à l'identique
    rec = next(b for b in blocs(txt) if b[0] == "0 @PR0001@ SOUR")
    assert "Le quatre avril" in "".join(l.split(" ", 2)[2] for l in rec if " CONC " in l)


def test_relecture(etat_minimal):
    txt = eg.exporter(etat_minimal)
    definis = set(re.findall(r"^0 (@[^@]+@) ", txt, re.M))
    references = set(re.findall(r"^[1-9] \w+ (@[^@]+@)$", txt, re.M))
    assert references and references <= definis


def test_ecrire(racine_tmp, etat_minimal):
    import etat_lib as el
    el.sauver(racine_tmp, etat_minimal)
    chemin = eg.ecrire(racine_tmp)
    assert chemin == racine_tmp / "arbre" / "arbre_verifie.ged"
    assert "Marie-Cécile" in chemin.read_text(encoding="utf-8")
