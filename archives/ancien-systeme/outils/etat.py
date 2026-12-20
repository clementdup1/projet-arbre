"""CLI de l'état : resume | prochaine-vague --n N | marquer Txxxx statut | reinitialiser-en-cours."""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import etat_lib as el  # noqa: E402

RACINE_DEFAUT = Path(__file__).resolve().parents[1]


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--racine", type=Path, default=RACINE_DEFAUT)
    sous = ap.add_subparsers(dest="cmd", required=True)
    sous.add_parser("resume")
    pv = sous.add_parser("prochaine-vague")
    pv.add_argument("--n", type=int, default=4)
    m = sous.add_parser("marquer")
    m.add_argument("tache")
    m.add_argument("statut", choices=el.STATUTS_TACHE)
    m.add_argument("--motif", help="pose le motif (ex. chemin_inverse) et efface debloquer_par")
    sous.add_parser("reinitialiser-en-cours")
    ch = sous.add_parser("chercher", help="chercher une personne déjà dans l'arbre (implexe)")
    ch.add_argument("nom")
    ch.add_argument("prenoms")
    ch.add_argument("annee", nargs="?", type=int)
    args = ap.parse_args(argv)

    if args.cmd == "resume":
        print("\n".join(el.resume(el.charger(args.racine))))
    elif args.cmd == "prochaine-vague":
        with el.verrou(args.racine):
            etat = el.charger(args.racine)
            ids = el.prochaine_vague(etat, args.n)
            for tid in ids:
                etat.taches[tid]["statut"] = "en_cours"
                etat.taches[tid]["maj_le"] = el.aujourdhui()
            if ids:
                el.sauver(args.racine, etat)
        print(" ".join(ids) if ids else "(aucune tâche a_faire)")
    elif args.cmd == "marquer":
        el.marquer(args.racine, args.tache, args.statut, motif=args.motif)
        print(f"{args.tache} -> {args.statut}" + (f" (motif {args.motif})" if args.motif else ""))
    elif args.cmd == "reinitialiser-en-cours":
        remis = el.reinitialiser_en_cours(args.racine)
        print("remises en a_faire : " + (" ".join(remis) if remis else "aucune"))
    elif args.cmd == "chercher":
        trouves = el.chercher_personnes(el.charger(args.racine), args.nom, args.prenoms, args.annee)
        for p in trouves[:20]:
            n = p.get("naissance") or {}
            print(f"{p['id']} {p['prenoms']} {p['nom']} (sexe {p.get('sexe')}, sosa {p.get('sosa')}) "
                  f"° {n.get('date') or '?'} {n.get('lieu') or ''}".rstrip())
        if not trouves:
            print("aucune personne correspondante dans l'arbre")
    return 0


if __name__ == "__main__":
    sys.exit(main())
