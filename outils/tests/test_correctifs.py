"""Tests des constats de la revue finale (C1, I1-I8)."""
import json
import subprocess
import sys

import pytest

import etat_lib as el
import integrer as ig
from conftest import OUTILS, personne
from test_integrer import ecrire, octets_etat, racine, resultat, tache  # noqa: F401


# ---- C1 : verrou ----------------------------------------------------------------------------

def _deux_taches_confirmees(racine):
    ecrire(racine, "T0001", resultat(), "confirme")
    r2 = resultat(tid="T0002", pid="P0005")
    r2["parents"]["pere"]["nom"], r2["parents"]["pere"]["prenoms"] = "De Groote", "Julien Oscar"
    r2["parents"]["mere"]["nom"], r2["parents"]["mere"]["prenoms"] = "Delsaux", "Fernande"
    r2["faits_enfant"] = {}
    ecrire(racine, "T0002", r2, "confirme")


def test_integrations_concurrentes(racine):
    _deux_taches_confirmees(racine)
    procs = [subprocess.Popen([sys.executable, str(OUTILS / "integrer.py"), "--racine", str(racine), t],
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE) for t in ("T0001", "T0002")]
    for p in procs:
        p.wait()
    e = el.charger(racine)
    assert len(e.personnes) == 6
    assert len(set(e.personnes)) == 6 and len(e.taches) == 6
    assert e.taches["T0001"]["statut"] == e.taches["T0002"]["statut"] == "prouve"


def test_verrou_exclusif(racine_tmp):
    import fcntl
    with el.verrou(racine_tmp):
        f = open(racine_tmp / "etat" / ".verrou", "a")
        with pytest.raises(BlockingIOError):
            fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
        f.close()


# ---- I1 / I2 : types ------------------------------------------------------------------------

CASSES_TYPES = {
    "metiers_chaine": lambda r: r["parents"]["pere"].__setitem__("metiers", "cheminot"),
    "metiers_enfant_chaine": lambda r: r["faits_enfant"].__setitem__("metiers", "cheminot"),
    "essais_chaine": lambda r: r.__setitem__("essais", "AD51 rien"),
    "essais_null": lambda r: r.__setitem__("essais", None),
    "divergences_chaine": lambda r: r.__setitem__("divergences", "MyHeritage dit X"),
    "nom_null": lambda r: r["parents"]["pere"].__setitem__("nom", None),
    "prenoms_vide": lambda r: r["parents"]["mere"].__setitem__("prenoms", " "),
    "sexe_faux": lambda r: r["parents"]["pere"].__setitem__("sexe", "F"),
    "preuve_faible": lambda r: r["preuves"][0].__setitem__("confiance", "faible"),
    "pere_chaine": lambda r: r["parents"].__setitem__("pere", "inconnu"),
    "naissance_preuves_null": lambda r: r["parents"]["pere"]["naissance"].__setitem__("preuves", None),
    "preuves_entier": lambda r: r.__setitem__("preuves", [3]),
    "apprentissage_chaine": lambda r: r.__setitem__("apprentissages", ["AD51 tables vue 2"]),
    "apprentissage_source_null": lambda r: r.__setitem__("apprentissages", [{"source": None, "texte": "x"}]),
}


@pytest.mark.parametrize("nom", sorted(CASSES_TYPES))
def test_types_refuses(racine, nom):
    res = resultat()
    CASSES_TYPES[nom](res)
    ecrire(racine, "T0001", res, "confirme")
    avant = octets_etat(racine)
    with pytest.raises(ig.ErreurIntegration):
        ig.integrer(racine, "T0001")
    assert octets_etat(racine) == avant


def test_filiation_chaine_message_clair(racine):
    ecrire(racine, "T0001", resultat(filiation_preuves="r1"), "confirme")
    with pytest.raises(ig.ErreurIntegration, match="liste"):
        ig.integrer(racine, "T0001")


def test_bloque_essais_chaine_refuse(racine):
    res = {"tache": "T0001", "statut": "bloque", "personne": "P0004", "essais": "rien",
           "debloquer_par": "x", "apprentissages": [], "divergences": []}
    ecrire(racine, "T0001", res)
    with pytest.raises(ig.ErreurIntegration):
        ig.integrer(racine, "T0001")


def test_json_tronque_refus(racine):
    d = racine / "travail" / "T0001"
    d.mkdir(parents=True)
    (d / "resultat.json").write_text('{"tache": "T0001", "statut": "tro', encoding="utf-8")
    with pytest.raises(ig.ErreurIntegration):
        ig.integrer(racine, "T0001")


def test_effets_apres_sauvegarde_robustes(racine, monkeypatch):
    def boum(*a, **k):
        raise OSError("disque plein")
    monkeypatch.setattr(ig, "ajouter_apprentissages", boum)
    ecrire(racine, "T0001", resultat(apprentissages=[{"source": "ad51", "texte": "x"}]), "confirme")
    resume = ig.integrer(racine, "T0001")
    assert "avertissement" in resume.lower()
    assert (racine / "arbre" / "arbre_verifie.ged").exists()
    assert el.charger(racine).taches["T0001"]["statut"] == "prouve"


# ---- I3 : trouve + faible -------------------------------------------------------------------

def test_trouve_faible_bloque_sans_verification(racine):
    ecrire(racine, "T0001", resultat(confiance="faible"))
    ig.integrer(racine, "T0001")
    t = el.charger(racine).taches["T0001"]
    assert t["statut"] == "bloque" and t["motif"] == "confiance_faible"
    assert not (racine / "travail" / "T0001" / "resultat.json").exists()
    assert len(el.charger(racine).personnes) == 2


# ---- I4 : compteurs séparés, motif ----------------------------------------------------------

def test_reference_puis_infirme_donne_conflit(racine):
    ecrire(racine, "T0001", resultat(), "reference_a_corriger")
    ig.integrer(racine, "T0001")
    ecrire(racine, "T0001", resultat(), "infirme")
    ig.integrer(racine, "T0001")
    t = el.charger(racine).taches["T0001"]
    assert t["statut"] == "conflit" and t["motif"] == "recherche_independante"


def test_bloque_puis_infirme_donne_conflit(racine):
    e = el.charger(racine)
    e.taches["T0001"]["tentatives"] = 1  # un blocage antérieur, débloqué depuis
    el.sauver(racine, e)
    ecrire(racine, "T0001", resultat(), "infirme")
    ig.integrer(racine, "T0001")
    assert el.charger(racine).taches["T0001"]["statut"] == "conflit"


# ---- I5 : archivage complet -----------------------------------------------------------------

def test_archivage_deplace_tout(racine):
    ecrire(racine, "T0001", resultat(), "infirme")
    d = racine / "travail" / "T0001"
    (d / "notes.md").write_text("notes du chercheur")
    (d / "transcription_verif.md").write_text("lecture du vérificateur")
    ig.integrer(racine, "T0001")
    restants = sorted(p.name for p in d.iterdir())
    assert restants == ["essai-1"]
    assert (d / "essai-1" / "notes.md").exists() and (d / "essai-1" / "transcription_verif.md").exists()


# ---- I6 : l'acte gagne ----------------------------------------------------------------------

def test_acte_remplace_valeur_sans_preuve(racine):
    res = resultat()
    res["faits_enfant"]["naissance"] = {"date": "5 APR 1949", "lieu": "Châlons-sur-Marne, Marne, France",
                                        "preuves": ["r1"]}
    ecrire(racine, "T0001", res, "confirme")
    ig.integrer(racine, "T0001")
    n = el.charger(racine).personnes["P0004"]["naissance"]
    assert n["date"] == "5 APR 1949" and n["lieu"] == "Châlons-sur-Marne, Marne, France"
    assert n["preuves"] == ["PR0001"]
    assert any("4 APR 1949" in x for x in el.charger(racine).personnes["P0004"]["notes"])
    assert "4 APR 1949" in (racine / "rapports" / "divergences.md").read_text(encoding="utf-8")


def test_acte_precise_estimation(racine):
    ecrire(racine, "T0001", resultat(), "confirme")
    ig.integrer(racine, "T0001")
    e = el.charger(racine)
    pere_id = e.personnes["P0004"]["pere"]
    tid = next(t["id"] for t in e.taches.values() if t["personne"] == pere_id)
    e.taches[tid]["statut"] = "en_cours"
    el.sauver(racine, e)
    r = resultat(tid=tid, pid=pere_id)
    r["parents"]["pere"]["prenoms"], r["parents"]["mere"]["prenoms"] = "Jules", "Marie"
    r["faits_enfant"] = {"naissance": {"date": "12 MAR 1919", "lieu": "Reims, Marne, France", "preuves": ["r1"]}}
    ecrire(racine, tid, r, "confirme")
    ig.integrer(racine, tid)
    n = el.charger(racine).personnes[pere_id]["naissance"]
    assert n["date"] == "12 MAR 1919" and n["lieu"] == "Reims, Marne, France"
    assert len(n["preuves"]) == 2


def test_acte_contraire_a_une_preuve_garde_et_note(racine):
    e = el.charger(racine)
    e.preuves["PR0050"] = {"id": "PR0050", "niveau": "A"}
    e.personnes["P0004"]["naissance"] = {"date": "4 APR 1949", "lieu": "Châlons-sur-Marne", "preuves": ["PR0050"]}
    el.sauver(racine, e)
    res = resultat()
    res["faits_enfant"]["naissance"]["date"] = "9 APR 1950"
    ecrire(racine, "T0001", res, "confirme")
    ig.integrer(racine, "T0001")
    n = el.charger(racine).personnes["P0004"]["naissance"]
    assert n["date"] == "4 APR 1949" and n["preuves"] == ["PR0050"]


# ---- I7 : bloquer proprement ----------------------------------------------------------------

def test_bloquer_archive_et_rapporte(racine):
    d = racine / "travail" / "T0001"
    d.mkdir(parents=True)
    (d / "resultat.json").write_text("{pas du json")
    assert ig.main(["--racine", str(racine), "--bloquer", "T0001", "resultat_malforme"]) == 0
    t = el.charger(racine).taches["T0001"]
    assert t["statut"] == "bloque" and t["motif"] == "resultat_malforme" and t["debloquer_par"]
    assert not (d / "resultat.json").exists()
    assert "T0001" in (racine / "rapports" / "bloquees.md").read_text(encoding="utf-8")


# ---- I8 : implexe, cycles, doublons ---------------------------------------------------------

def test_existant_soi_meme_refuse(racine):
    res = resultat(pere=True, mere=False)
    res["parents"]["pere"]["existant"] = "P0004"
    ecrire(racine, "T0001", res, "confirme")
    with pytest.raises(ig.ErreurIntegration, match="cycle|descendant|elle-même|lui-même"):
        ig.integrer(racine, "T0001")


def test_existant_descendant_refuse(racine):
    e = el.charger(racine)
    e.personnes["P0001"] = personne("P0001", "Laurent", "Dupin", "M", 2, pere="P0004")
    el.sauver(racine, e)
    res = resultat(mere=False)
    res["parents"]["pere"]["existant"] = "P0001"
    ecrire(racine, "T0001", res, "confirme")
    with pytest.raises(ig.ErreurIntegration):
        ig.integrer(racine, "T0001")


def test_existant_mauvais_sexe_refuse(racine):
    res = resultat(pere=False)
    res["parents"]["mere"]["existant"] = "P0004"  # un homme comme mère
    ecrire(racine, "T0002", dict(res, tache="T0002", personne="P0005", faits_enfant={}), "confirme")
    with pytest.raises(ig.ErreurIntegration):
        ig.integrer(racine, "T0002")


def test_doublon_probable_refuse_puis_accepte(racine):
    e = el.charger(racine)
    e.personnes["P0099"] = personne("P0099", "Albertine Yvonne", "Lefèvre", "F", 9, statut="prouve",
                                    naissance={"date": "1920", "lieu": "Reims", "preuves": []})
    el.sauver(racine, e)
    ecrire(racine, "T0001", resultat(), "confirme")
    with pytest.raises(ig.ErreurIntegration, match="P0099"):
        ig.integrer(racine, "T0001")
    res = resultat()
    res["parents"]["mere"]["homonyme_ecarte"] = True
    ecrire(racine, "T0001", res, "confirme")
    ig.integrer(racine, "T0001")
    assert len(el.charger(racine).personnes) == 5


def test_cli_chercher_personne(racine, capsys):
    import etat as cli
    cli.main(["--racine", str(racine), "chercher", "de groote", "marie cecile"])
    assert "P0005" in capsys.readouterr().out
