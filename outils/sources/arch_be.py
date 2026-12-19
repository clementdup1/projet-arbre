#!/usr/bin/env python3
"""Archives de l'État en Belgique (AGATHA) : recherche de personnes (index), sans compte.

Usage :
  python3 outils/sources/arch_be.py NOM [PRENOM] [--lieu Gentbrugge] [--annee 1910] [--role 22] [--max 50]
  python3 outils/sources/arch_be.py --acte GEWVL_GEBWVL_00998762
  python3 outils/sources/arch_be.py --lieux Zwalm
  python3 outils/sources/arch_be.py --registres "Gentbrugge (Gent)" [--type 1]   (volumes numérisés ; 1 naissances, 2 mariages, 3 décès)

NOM/PRENOM acceptent les jokers * et ?. Les résultats sont des relevés (niveau B).
"""
import argparse
import json
import re
import sys
import time

import requests

BASE = "https://agatha.arch.be/en/"
UA = "Mozilla/5.0 (compatible; recherche-genealogie)"
PAUSE = 1.0


def session():
    s = requests.Session()
    s.headers["User-Agent"] = UA
    return s


def lieux(terme, s=None):
    """Noms de lieux exacts acceptés par le filtre `lieu` (autocomplétion)."""
    s = s or session()
    r = s.post(BASE + "search/analyses/ajax.php",
               data={"method": "getMunicipalities", "term": terme}, timeout=30)
    r.raise_for_status()
    return [x["label"] for x in r.json()]


def acte_url(act_id):
    return BASE + "data/acts/" + act_id


def rechercher(nom="", prenom="", lieu="", annee="", role="ALL", maximum=50, s=None):
    """Retourne (nb_total, liste de docs JSON). `lieu` = libellé exact (voir lieux())."""
    s = s or session()
    form = {"WHICH_TAB": "PERS", "NAME": nom, "FIRST_NAME": prenom}
    if lieu:
        form["ALL_PLACES"] = lieu
    if annee:
        form["exactYear"] = str(annee)
        form["CHOOSE_DATE_PERIODE"] = "0"  # 0 = année exacte, 1 = à partir de, 2 = avant, 3 = après
    if role and role != "ALL":
        form["ROLE"] = str(role)
    r = s.post(BASE + "search/analyses/results/", data=form, timeout=30)
    r.raise_for_status()
    docs, total, page = [], 0, 1
    while len(docs) < maximum:
        time.sleep(PAUSE)
        r = s.post(BASE + "search/analyses/ajax.php", timeout=30,
                   data={"method": "getResults", "pageNumber": page, "pageSize": 50})
        r.raise_for_status()
        resp = r.json().get("response", {})
        total = resp.get("numFound", 0)
        got = resp.get("docs", [])
        if not got:
            break
        docs += got
        if len(docs) >= total:
            break
        page += 1
    return total, docs[:maximum]


def resume(d):
    noms = d.get("FULL_NAME", [])
    roles = d.get("ACTROLE_CODE", [])
    return {
        "act_id": d["ACT_ID"], "projet": d.get("PROJECT_ID"),
        "type": d.get("EDITORIALFORM_ENG"), "lieu": d.get("ACTPLACE"),
        "date": d.get("ACTDATE_TEXT"), "numero": d.get("ACT_NUMBER"),
        "personnes": list(zip(noms, roles)), "url": acte_url(d["ACT_ID"]),
    }


def acte(act_id, s=None):
    """Texte de la fiche d'un acte (page HTML publique)."""
    s = s or session()
    r = s.get(acte_url(act_id), timeout=30)
    r.raise_for_status()
    h = re.sub(r"<script.*?</script>", "", r.text, flags=re.S)
    t = re.sub(r"<[^>]+>", "\n", h)
    t = re.sub(r"\n\s*\n+", "\n", t)
    i = t.find("Details of the record")
    return t[i:] if i >= 0 else t


def registres(commune, type_acte=1, s=None):
    """Volumes numérisés d'une commune (libellé exact avec entre parenthèses, ex. 'Gentbrugge (Gent)').

    Renvoie une liste de dicts : bookpart (id), debut, fin, description (« Birth certificates »,
    « Ten-year index of … »), table (True pour une table décennale), url. L'image exige la session de Clément.
    """
    s = s or session()
    ids = [x for x in _communes(commune, s)]
    if not ids:
        raise ValueError(f"commune introuvable : {commune}")
    nom, pid = ids[0]
    g = BASE + "search/genealogie/"
    time.sleep(PAUSE)
    s.post(g + "results/", timeout=30, data={
        "PLACE_CS": nom, "PLACEPOINT_ID_CS": pid, "CURRENT_NAME_CS": nom, "WHICH_TAB": "CS",
        "TYPEACTES_CS[]": str(type_acte), "TYPEINDEX_CS[]": "1"}).raise_for_status()
    sortie, page = [], 1
    while True:
        time.sleep(PAUSE)
        r = s.post(g + "ajax.php", timeout=30, data={"method": "getResults", "pageNumber": page, "pageSize": 50})
        r.raise_for_status()
        docs = r.json()["response"]["docs"]
        sortie += [{"bookpart": d["BOOKPART_ID"], "debut": d["START_YEAR"], "fin": d["END_YEAR"],
                    "description": d["DESCRIPTION"], "table": d.get("ISINDEX") == "1",
                    "url": g + d["BOOKPART_ID"]} for d in docs]
        if len(docs) < 50:
            return sortie
        page += 1


def _communes(terme, s):
    r = s.post(BASE + "search/genealogie/ajax.php", timeout=30,
               data={"method": "getMunicipalities", "term": terme, "type": "CS"})
    r.raise_for_status()
    return [(x["value"], x["PLACEPOINT_ID"]) for x in r.json()]


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("nom", nargs="?", default="")
    a.add_argument("prenom", nargs="?", default="")
    a.add_argument("--lieu", default="")
    a.add_argument("--annee", default="")
    a.add_argument("--role", default="ALL")
    a.add_argument("--max", type=int, default=50)
    a.add_argument("--acte")
    a.add_argument("--lieux")
    a.add_argument("--registres")
    a.add_argument("--type", type=int, default=1)
    x = a.parse_args()
    if x.registres:
        for v in registres(x.registres, x.type):
            print(f"{v['bookpart']} | {v['debut']}-{v['fin']} | {v['description']}{' [table]' if v['table'] else ''} | {v['url']}")
    elif x.lieux:
        print("\n".join(lieux(x.lieux)))
    elif x.acte:
        print(acte(x.acte))
    elif x.nom or x.prenom:
        total, docs = rechercher(x.nom, x.prenom, x.lieu, x.annee, x.role, x.max)
        print(f"{total} résultats", file=sys.stderr)
        for d in docs:
            print(json.dumps(resume(d), ensure_ascii=False))
    else:
        a.print_help()


if __name__ == "__main__":
    main()
