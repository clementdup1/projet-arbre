"""Coffre Obsidian : arbre en canevas, liens des notes et arêtes cohérents."""
import json

import vers_obsidian as vo


def _personnes():
    return {
        "P0001": {"id": "P0001", "nom": "Dupin", "prenoms": "Clément", "sosa": 1, "statut": "prouve",
                  "pere": "P0002", "mere": "P0003", "naissance": {"date": "2003", "lieu": "Montbéliard"},
                  "filiation_preuves": ["PR0001"]},
        "P0002": {"id": "P0002", "nom": "Dupin", "prenoms": "Laurent", "sosa": 2, "statut": "acquis",
                  "pere": None, "mere": None},
        "P0003": {"id": "P0003", "nom": "Roch", "prenoms": "Isabelle", "sosa": 3, "statut": "prouve",
                  "pere": None, "mere": None},
        "P0009": {"id": "P0009", "nom": "Hors", "prenoms": "Arbre", "statut": "acquis"},
    }


def _preuves():
    return {"PR0001": {"type_acte": "naissance", "date": "1837", "lieu": "Charquemont", "niveau": "A",
                       "confiance": "forte", "url": "https://exemple.invalide/x", "extrait": "texte"}}


def test_disposition_centre_clement_et_range_par_generation():
    pos = vo._disposition(_personnes())
    assert pos["P0001"][0] == 0
    assert pos["P0002"][0] == vo.PAS_X and pos["P0003"][0] == vo.PAS_X
    assert pos["P0002"][1] < pos["P0003"][1]          # le père est au-dessus de la mère
    assert pos["P0009"][0] == 0 and pos["P0009"][1] > max(y for _, y in pos.values() if y != pos["P0009"][1])


def test_canevas_arêtes_enfant_vers_parent_et_couleurs():
    c = vo.canevas(_personnes())
    ids = {n["id"] for n in c["nodes"]}
    aretes = {(e["fromNode"], e["toNode"]) for e in c["edges"]}
    assert aretes == {("P0001", "P0002"), ("P0001", "P0003")}
    assert all(e["fromNode"] in ids and e["toNode"] in ids for e in c["edges"])
    couleurs = {n["id"]: n.get("color") for n in c["nodes"] if n["type"] == "file"}
    assert couleurs["P0001"] == vo.COULEUR["prouve"] and couleurs["P0002"] == vo.COULEUR["acquis"]


def test_generer_ecrit_notes_liens_et_ouverture_sur_arbre(tmp_path):
    dossier = vo.generer(_personnes(), _preuves(), tmp_path / "obsidian")
    note = (dossier / "personnes" / "P0001 Clément Dupin.md").read_text(encoding="utf-8")
    assert '[[P0002 Laurent Dupin]]' in note and "[[PR0001]]" in note
    assert (dossier / "preuves" / "PR0001.md").exists()
    ws = json.loads((dossier / ".obsidian" / "workspace.json").read_text(encoding="utf-8"))
    assert ws["lastOpenFiles"] == ["Arbre.canvas"]
    for n in json.loads((dossier / "Arbre.canvas").read_text(encoding="utf-8"))["nodes"]:
        if n["type"] == "file":
            assert (dossier / n["file"]).exists(), n["file"]


def test_generer_supprime_les_anciennes_notes(tmp_path):
    dossier = tmp_path / "obsidian"
    vo.generer(_personnes(), _preuves(), dossier)
    vo.generer({"P0001": _personnes()["P0001"]}, {}, dossier)
    assert [p.name for p in (dossier / "personnes").glob("*.md")] == ["P0001 Clément Dupin.md"]
    assert list((dossier / "preuves").glob("*.md")) == []
