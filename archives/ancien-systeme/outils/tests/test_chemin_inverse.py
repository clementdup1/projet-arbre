"""Chemin inverse : rouvrir une tâche bloquée avec un motif, accepter la presse comme preuve."""
import subprocess
import sys

import etat_lib as el
import integrer as ig
from conftest import OUTILS
from test_integrer import ecrire, preuve_r, racine, resultat  # noqa: F401  (fixture racine)


def test_presse_acceptee_comme_preuve(racine):
    pr = preuve_r()
    pr.update(type_acte="presse", depot="Gallica, L'Union", cote="", url="https://gallica.bnf.fr/ark:/12148/x",
              extrait="Naissances : Michel, fils de M. et Mme Pierre Dupin")
    ecrire(racine, "T0001", resultat(preuves=[pr]))
    ig.integrer(racine, "T0001")
    assert el.charger(racine).taches["T0001"]["statut"] == "a_verifier"


def test_marquer_avec_motif_rouvre(racine):
    el.marquer(racine, "T0001", "bloque")
    e = el.charger(racine)
    e.taches["T0001"]["debloquer_par"] = "acte_papier"
    el.sauver(racine, e)
    el.marquer(racine, "T0001", "a_faire", motif="chemin_inverse")
    t = el.charger(racine).taches["T0001"]
    assert (t["statut"], t["motif"], t["debloquer_par"]) == ("a_faire", "chemin_inverse", None)


def test_marquer_sans_motif_garde_le_motif(racine):
    el.marquer(racine, "T0001", "a_faire", motif="chemin_inverse")
    el.marquer(racine, "T0001", "en_cours")
    assert el.charger(racine).taches["T0001"]["motif"] == "chemin_inverse"


def test_cli_marquer_motif(racine):
    r = subprocess.run([sys.executable, str(OUTILS / "etat.py"), "--racine", str(racine),
                        "marquer", "T0001", "a_faire", "--motif", "chemin_inverse"],
                       capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    assert el.charger(racine).taches["T0001"]["motif"] == "chemin_inverse"


def test_export_titre_presse():
    import export_gedcom as eg
    from conftest import preuve
    etat = el.Etat(personnes={}, preuves={"PR0001": preuve("PR0001", "A", type_acte="presse")}, taches={})
    assert "1 TITL Article de presse" in eg.exporter(etat)


def test_confirme_archive_le_dossier(racine):
    """Une tâche prouvée puis rouverte ne doit pas réappliquer l'ancienne vérification."""
    ecrire(racine, "T0001", resultat(), "confirme")
    ig.integrer(racine, "T0001")
    d = racine / "travail" / "T0001"
    assert not (d / "verification.json").exists()
    assert not (d / "resultat.json").exists()
    assert list(d.glob("essai-*/verification.json"))


def test_rouvrir_pour_la_mere(racine):
    ecrire(racine, "T0001", resultat(mere=False), "confirme")
    ig.integrer(racine, "T0001")
    pere_id = el.charger(racine).personnes["P0004"]["pere"]
    el.marquer(racine, "T0001", "en_cours", motif="mere_a_prouver")
    pere = {"nom": "Dupin", "prenoms": "Pierre Fernand", "sexe": "M", "naissance": None, "deces": None,
            "metiers": [], "existant": pere_id}
    ecrire(racine, "T0001", resultat(parents={"pere": pere, "mere": resultat()["parents"]["mere"]}), "confirme")
    ig.integrer(racine, "T0001")
    e = el.charger(racine)
    michel = e.personnes["P0004"]
    assert michel["pere"] == pere_id and michel["mere"]
    assert e.personnes[michel["mere"]]["sosa"] == 9
    assert sum(1 for p in e.personnes.values() if p["prenoms"] == "Pierre Fernand") == 1
    nouvelles = [t for t in e.taches.values() if t["personne"] == michel["mere"]]
    assert len(nouvelles) == 1 and e.taches["T0001"]["statut"] == "prouve"
