#!/usr/bin/env python3
"""MatchID (deces.matchid.io) : fichier INSEE des décès depuis 1970. Niveau B (relevé).

Usage :
  python3 outils/sources/matchid.py NOM PRENOM [JJ/MM/AAAA] [--taille N]
  python3 outils/sources/matchid.py Dupin Pierre 29/01/1910
Sans date de naissance, la recherche est large (beaucoup d'homonymes).
"""
import argparse
import json
import sys
import time

import requests

API = "https://deces.matchid.io/deces/api/v1/search"
UA = "Mozilla/5.0 (compatible; recherche-genealogie-personnelle)"


def chercher(nom, prenom=None, naissance=None, taille=5, pause=1.0):
    """Retourne la liste des personnes (dict normalisés). naissance = 'JJ/MM/AAAA' ou 'AAAA'."""
    params = {"lastName": nom, "size": taille}
    if prenom:
        params["firstName"] = prenom
    if naissance:
        params["birthDate"] = naissance
    time.sleep(pause)
    r = requests.get(API, params=params, headers={"User-Agent": UA}, timeout=30)
    r.raise_for_status()
    return [normaliser(p) for p in r.json()["response"]["persons"]]


def _lieu(loc):
    if not loc:
        return None
    ville = loc.get("city")
    if isinstance(ville, list):
        ville = " / ".join(ville)
    return f"{ville or '?'} ({loc.get('departmentCode', '?')})"


def _date(d):
    return f"{d[6:8]}/{d[4:6]}/{d[0:4]}" if d and len(d) == 8 else d


def normaliser(p):
    n, d = p.get("birth", {}), p.get("death", {})
    return {
        "id": p.get("id"),
        "nom": p["name"]["last"],
        "prenoms": " ".join(p["name"]["first"]),
        "sexe": p.get("sex"),
        "naissance": {"date": _date(n.get("date")), "lieu": _lieu(n.get("location"))},
        "deces": {"date": _date(d.get("date")), "lieu": _lieu(d.get("location")),
                  "acte": d.get("certificateId"), "age": d.get("age")},
        "fichier_insee": p.get("source"),
        "url": f"https://deces.matchid.io/id/{p.get('id')}",
        "niveau": "B",
    }


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("nom")
    ap.add_argument("prenom", nargs="?")
    ap.add_argument("naissance", nargs="?")
    ap.add_argument("--taille", type=int, default=5)
    a = ap.parse_args(argv)
    for p in chercher(a.nom, a.prenom, a.naissance, a.taille):
        print(json.dumps(p, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
