"""Outils de /salve (hors réseau)."""
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from registre import base as B  # noqa: E402
from salve import appliquer, manquants, utilisation  # noqa: E402


@pytest.fixture
def racine(tmp_path):
    d = tmp_path / "registre"
    (d / "personnes").mkdir(parents=True)
    B.ecrire_json(d / "personnes" / "0001-dupin-clement.json", {
        "sosa": 1, "generation": 0, "nom": "Dupin", "prenoms": "Clément", "sexe": "M", "pere": None, "mere": None, "bapteme": None, "mariage": None,
        "naissance": B.evenement_vide(), "deces": B.evenement_vide(), "inhumation": None, "militaire": None, "metiers": [], "notes": []})
    return tmp_path


def etat(racine):
    return {f.name: f.read_text() for f in (racine / "registre").rglob("*.json")}


def test_essai_n_ecrit_rien(racine, tmp_path):
    lot = tmp_path / "b1.py"
    lot.write_text('''L=[P(2,"Dupin","Luc","M","père cité"),
A(2,"naissance","1 JAN 1970","Reims, Marne, France","AD Marne","2 E 1",3,"https://x/3","texte",metiers=["berger"])]''')
    avant, modifs = etat(racine), appliquer.lire(lot)
    assert modifs[1]["source"]["niveau"] == "A" and modifs[1]["metiers"] == ["berger"]
    assert appliquer.essayer(modifs, racine) is None and etat(racine) == avant


def test_lot_fautif_refuse_en_entier(racine):
    avant = etat(racine)
    erreur = appliquer.essayer([appliquer.N(1, "bien"), appliquer.N(64, "orphelin")], racine)
    assert "élément 2 (sosa 64)" in erreur and etat(racine) == avant


def test_manquants_mariage_chez_le_mari():
    f = {s: {"sosa": s, "nom": "X", "prenoms": "Y", "naissance": {"statut": "verifie"}, "deces": {"statut": "releve"}} for s in (4, 5)}
    f[4]["mariage"] = {"statut": "a_verifier", "date": "1970", "lieu_texte": "Reims, Marne"}
    assert manquants.manquants(f, 1, 9) == ["4 Y X | mariage 1970 à Reims"]


def test_pistes_datees_seulement():
    vide = {"statut": "manquant", "date": None}
    f = {4: {"sosa": 4, "nom": "X", "prenoms": "Y", "naissance": vide, "mariage": vide, "deces": {"statut": "a_verifier", "date": "3 MAY 1816", "lieu_texte": "Reims, Marne"}},
         5: {"sosa": 5, "nom": "Z", "prenoms": "W", "naissance": vide, "deces": vide, "notes": ["Vue. Piste Geneanet : morte le 1 APR 1728"]},
         6: {"sosa": 6, "nom": "Z", "prenoms": "W", "naissance": vide, "mariage": vide, "deces": vide, "notes": ["Piste à creuser, sans date"]}}
    r = manquants.pistes(f, 1, 9)
    assert len(r) == 2 and "deces 3 MAY 1816 à Reims" in r[0] and r[1].endswith("Piste Geneanet : morte le 1 APR 1728")


@pytest.mark.parametrize("pct,age,code", [(80, 60, 0), (81, 60, 1), (40, 3600, 2)])
def test_utilisation(tmp_path, pct, age, code):
    f = tmp_path / "usage.json"
    f.write_text(json.dumps({"lu": (10_000 - age) * 1000, "rateLimits": [{"kind": "seven_day", "percentUsed": pct}]}))
    assert utilisation.verdict(f, 81, 10_000)[0] == code


def test_utilisation_absente(tmp_path):
    assert utilisation.verdict(tmp_path / "rien.json", 81, 0)[0] == 2
