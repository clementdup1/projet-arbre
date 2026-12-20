"""Amorçage de l'état : les 7 personnes acquises et 4 tâches (parents des grands-parents).

Usage : python3 outils/init_etat.py --racine RACINE   (refuse si etat/personnes.json existe)
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import etat_lib as el  # noqa: E402
import export_gedcom  # noqa: E402
import pistes  # noqa: E402

MYHERITAGE = pistes.FICHIERS[0]
NOTE_ACQUIS = "acquis — source : arbre MyHeritage de Clément, non prouvé"

# sosa, prénoms, nom, année de naissance, branche
ACQUIS = [
    (1, "Clément", "Dupin", 2003, "Dupin"),
    (2, "Laurent Pierre", "Dupin", 1971, "Dupin"),
    (3, "Isabelle Alice Amélie", "Roch", 1972, "Roch"),
    (4, "Michel", "Dupin", 1949, "Dupin"),
    (5, "Marie-Cécile Juliette Emma", "De Groote", 1950, "De Groote"),
    (6, "Michel Armand", "Roch", 1930, "Roch"),
    (7, "Claudine Pierrette", "Filz", 1936, "Filz"),
]


def _evenement(couple):
    date, lieu = couple
    return {"date": date, "lieu": lieu, "preuves": []} if (date or lieu) else None


def _trouver(arbre: dict, prenoms: str, nom: str, annee: int) -> dict:
    for p in arbre.values():
        if (pistes.normaliser(p["nom"]) == pistes.normaliser(nom)
                and pistes.normaliser(p["prenoms"]) == pistes.normaliser(prenoms)
                and pistes.annee(p["naissance"][0]) == annee):
            return p
    raise LookupError(f"{prenoms} {nom} ({annee}) introuvable dans {MYHERITAGE}")


def _piste_json(r: dict) -> dict:
    """Les tuples deviennent des listes pour rester lisibles en JSON."""
    import json
    return json.loads(json.dumps(r, ensure_ascii=False))


def initialiser(racine: Path) -> None:
    racine = Path(racine)
    if (racine / "etat" / "personnes.json").exists():
        raise FileExistsError(f"{racine / 'etat' / 'personnes.json'} existe déjà : amorçage refusé")
    arbre = pistes.lire_gedcom(pistes.DATA / MYHERITAGE)
    etat = el.Etat()
    id_par_sosa = {}
    for sosa, prenoms, nom, annee, branche in ACQUIS:
        src = _trouver(arbre, prenoms, nom, annee)
        pid = el.nouvel_id(etat.personnes, "P")
        id_par_sosa[sosa] = pid
        etat.personnes[pid] = {
            "id": pid, "nom": nom, "prenoms": prenoms, "sexe": src["sexe"], "sosa": sosa,
            "generation": el.sosa_vers_generation(sosa), "branche": branche, "statut": "acquis",
            "naissance": _evenement(src["naissance"]), "bapteme": None, "deces": _evenement(src["deces"]),
            "metiers": [], "pere": None, "mere": None, "filiation_preuves": [], "notes": [NOTE_ACQUIS],
        }
    for sosa, pid in id_par_sosa.items():
        etat.personnes[pid]["pere"] = id_par_sosa.get(2 * sosa)
        etat.personnes[pid]["mere"] = id_par_sosa.get(2 * sosa + 1)
    for sosa in (4, 5, 6, 7):
        p = etat.personnes[id_par_sosa[sosa]]
        tid = el.nouvel_id(etat.taches, "T")
        etat.taches[tid] = {
            "id": tid, "personne": p["id"], "generation": p["generation"], "branche": p["branche"],
            "statut": "a_faire", "tentatives": 0,
            "pistes": [_piste_json(r) for r in pistes.chercher(p["nom"], p["prenoms"].split()[0],
                                                               pistes.annee(p["naissance"]["date"]))],
            "notes": [], "debloquer_par": None, "motif": None,
            "cree_le": el.aujourdhui(), "maj_le": el.aujourdhui(),
        }
    for d in ("travail", "arbre", "rapports"):
        (racine / d).mkdir(parents=True, exist_ok=True)
    el.sauver(racine, etat)
    export_gedcom.ecrire(racine)
    journal = racine / "JOURNAL.md"
    entete = "" if journal.exists() else "# Journal des sessions\n\n"
    with journal.open("a", encoding="utf-8") as f:
        f.write(f"{entete}- {el.aujourdhui()} : amorçage — 7 personnes acquises (sosa 1 à 7), "
                f"4 tâches a_faire (parents des sosa 4 à 7).\n")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--racine", type=Path, default=Path(__file__).resolve().parents[1])
    args = ap.parse_args(argv)
    initialiser(args.racine)
    print("état initialisé")
    return 0


if __name__ == "__main__":
    sys.exit(main())
