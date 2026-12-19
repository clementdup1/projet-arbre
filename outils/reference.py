"""Référence des actes de filiation d'une tâche, SANS la conclusion du chercheur (pour le vérificateur).

Usage : python3 outils/reference.py --racine RACINE T0001
Affiche la personne visée et, pour chaque acte de filiation : type, date, lieu, dépôt, cote, vue, URL, niveau.
N'affiche jamais les parents proposés ni l'extrait transcrit.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import etat_lib as el  # noqa: E402

CHAMPS = ("type_acte", "date", "lieu", "depot", "cote", "vue", "url", "niveau")


def reference(racine: Path, tache_id: str) -> dict:
    racine = Path(racine)
    res = el.lire_json(racine / "travail" / tache_id / "resultat.json")
    etat = el.charger(racine)
    p = etat.personnes[res["personne"]]
    par_ref = {pr["ref"]: pr for pr in res.get("preuves", [])}
    actes = [{c: par_ref[r].get(c, "") for c in CHAMPS} for r in res.get("filiation_preuves", []) if r in par_ref]
    return {"tache": tache_id, "personne_id": p["id"], "personne": f"{p['prenoms']} {p['nom']}",
            "naissance_connue": p.get("naissance"),
            "niveau_max": "A" if any(a["niveau"] == "A" for a in actes) else "B", "actes": actes}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--racine", type=Path, default=Path(__file__).resolve().parents[1])
    ap.add_argument("tache")
    args = ap.parse_args(argv)
    print(json.dumps(reference(args.racine, args.tache), ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
