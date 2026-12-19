import json
import sys
from pathlib import Path

import pytest

OUTILS = Path(__file__).resolve().parents[1]
RACINE_PROJET = OUTILS.parent
sys.path.insert(0, str(OUTILS))


def pytest_configure(config):
    config.addinivalue_line("markers", "reseau: test qui interroge un site distant")


@pytest.fixture
def racine_tmp(tmp_path):
    """Racine de projet vide avec un dossier etat/ contenant trois fichiers vides."""
    (tmp_path / "etat").mkdir()
    for nom in ("personnes", "preuves", "file_attente"):
        (tmp_path / "etat" / f"{nom}.json").write_text("{}", encoding="utf-8")
    return tmp_path


def personne(id_, prenoms, nom, sexe, sosa, statut="acquis", branche="Dupin", **kw):
    p = {"id": id_, "nom": nom, "prenoms": prenoms, "sexe": sexe, "sosa": sosa,
         "generation": sosa.bit_length() - 1, "branche": branche, "statut": statut,
         "naissance": None, "bapteme": None, "deces": None, "metiers": [],
         "pere": None, "mere": None, "filiation_preuves": [], "notes": []}
    p.update(kw)
    return p


def preuve(id_, niveau, type_acte="naissance", extrait="extrait", **kw):
    pr = {"id": id_, "type_acte": type_acte, "date": "4 APR 1949", "lieu": "Châlons-sur-Marne",
          "depot": "AD Marne", "cote": "2 E 119/12", "vue": "34", "url": "https://archives.marne.fr/ark:/x",
          "extrait": extrait, "personnes_citees": [], "niveau": niveau,
          "confiance": "forte" if niveau == "A" else "moyenne", "tache": "T0001",
          "verification": {"verdict": "confirme", "notes": "", "date": "2026-12-19"},
          "consulte_le": "2026-12-19"}
    pr.update(kw)
    return pr


@pytest.fixture
def etat_minimal():
    """Clément et ses parents acquis, un grand-père prouvé (preuve A + B), une mère seule."""
    import etat_lib as el
    personnes = {
        "P0001": personne("P0001", "Clément", "Dupin", "M", 1, pere="P0002", mere="P0003"),
        "P0002": personne("P0002", "Laurent Pierre", "Dupin", "M", 2, pere="P0004",
                          filiation_preuves=["PR0001", "PR0002"]),
        "P0003": personne("P0003", "Marie-Cécile Juliette Emma", "De Groote", "F", 3,
                          branche="De Groote", mere="P0005", filiation_preuves=["PR0002"],
                          naissance={"date": "1950", "lieu": "Bourguignon-sous-Montbavin, Aisne, France",
                                     "preuves": ["PR0002"]}),
        "P0004": personne("P0004", "Pierre Fernand", "Dupin", "M", 4, statut="prouve",
                          metiers=["cheminot"]),
        "P0005": personne("P0005", "Albertine", "Trojer", "F", 7, statut="prouve", branche="De Groote"),
    }
    preuves = {"PR0001": preuve("PR0001", "A"), "PR0002": preuve("PR0002", "B", type_acte="mariage")}
    return el.Etat(personnes=personnes, preuves=preuves, taches={})
