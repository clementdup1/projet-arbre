"""Lien accepté par Clément sans preuve : parents créés « acquis », tâches ouvertes pour eux."""
import subprocess
import sys

import pytest

import etat_lib as el
import integrer as ig
from conftest import OUTILS
from test_integrer import racine  # noqa: F401  (fixture)


def test_acquerir_cree_parents_acquis(racine):
    ig.acquerir(racine, "T0001", pere=("Pierre Fernand", "Dupin"), mere=("Albertine Yvonne", "Lefèvre"),
                note="lien connu de la famille")
    e = el.charger(racine)
    michel = e.personnes["P0004"]
    pere, mere = e.personnes[michel["pere"]], e.personnes[michel["mere"]]
    assert (pere["prenoms"], pere["sosa"], pere["sexe"], pere["statut"]) == ("Pierre Fernand", 8, "M", "acquis")
    assert (mere["nom"], mere["sosa"], mere["sexe"], mere["statut"]) == ("Lefèvre", 9, "F", "acquis")
    assert any("ACQUIS" in n and "famille" in n for n in pere["notes"])
    assert e.taches["T0001"]["statut"] == "prouve" and e.taches["T0001"]["motif"] == "lien_acquis"
    assert sorted(t["personne"] for t in e.taches.values() if t["statut"] == "a_faire" and t["id"] != "T0002") \
        == sorted([pere["id"], mere["id"]])
    assert "NOTE ACQUIS" in (racine / "arbre" / "arbre_verifie.ged").read_text(encoding="utf-8")


def test_acquerir_refuse_si_deja_prouvee(racine):
    ig.acquerir(racine, "T0001", pere=("Pierre Fernand", "Dupin"), mere=None, note="x")
    with pytest.raises(ig.ErreurIntegration):
        ig.acquerir(racine, "T0001", pere=("Pierre Fernand", "Dupin"), mere=None, note="x")


def test_cli_acquerir(racine):
    r = subprocess.run([sys.executable, str(OUTILS / "integrer.py"), "--racine", str(racine), "--acquerir", "T0001",
                        "--pere", "Pierre Fernand/Dupin", "--mere", "Albertine Yvonne/Lefèvre", "--note", "famille"],
                       capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    assert "acquis" in r.stdout
    assert el.charger(racine).personnes["P0004"]["mere"]
