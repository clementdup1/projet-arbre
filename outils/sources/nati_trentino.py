"""Nati in Trentino : base des naissances/baptêmes du diocèse de Trente (1815-1923), niveau B (relevé).

Usage :
  python3 outils/sources/nati_trentino.py COGNOME [--anno-da 1892] [--anno-a 1892]
        [--nome Olderico] [--padre Cesare] [--madre Trojer] [--parrocchia Sacco] [--json]
  Les filtres --nome/--padre/--madre/--parrocchia sont appliqués localement (sous-chaîne, sans casse
  ni accents) après récupération de tout le cognome sur la période.
  --q 'REQUETE' : requête opendata brute (remplace cognome + années).

Accès : POST https://www.natitrentino.mondotrentino.net/openpa/data/nascite (champs q, draw, start,
length <= 100), JSON ; sans compte, sans Chrome. Le User-Agent doit ressembler à un navigateur.
Pas d'URL stable par fiche (/read/<id> donne 404) : citer remoteId (ex. nascita_1345819), id_access
et les critères de recherche. Les champs numero_volume/pagina/atto sont le plus souvent vides.
"""
import argparse
import json
import sys
import time
import unicodedata

import requests

URL = "https://www.natitrentino.mondotrentino.net/openpa/data/nascite"
UA = "Mozilla/5.0 (X11; Linux x86_64) Gecko/20100101 Firefox/120.0"
PAGE = 50
_dernier = [0.0]


def _n(s):
    s = unicodedata.normalize("NFD", str(s or "")).encode("ascii", "ignore").decode().lower()
    return s.strip()


def _echappe(v):
    return str(v).replace("\\", "\\\\").replace('"', '\\"').replace("'", "\\'")


def requete(cognome, anno_da=1815, anno_a=1923):
    return ("raw[extra_lowercase_cognome_s] = ['\"%s\"'] and data_nascita range ['%s-01-01 00:00','%s-12-31 00:00']"
            % (_echappe(cognome.lower()), anno_da, anno_a))


def _post(q, start, length, pause=1.0, session=None):
    attente = pause - (time.time() - _dernier[0])
    if attente > 0:
        time.sleep(attente)
    s = session or requests
    r = s.post(URL, data={"q": q, "draw": 1, "start": start, "length": length},
               headers={"User-Agent": UA, "X-Requested-With": "XMLHttpRequest"}, timeout=60)
    _dernier[0] = time.time()
    r.raise_for_status()
    return r.json()


def aplatit(fiche):
    """Fiche brute -> dict plat (remoteId, id_access, nome, cognome, data_nascita, padre, madre, parrocchia...)."""
    d = fiche["data"]["ita-IT"]
    noms = lambda k: [x["name"]["ita-IT"] for x in (d.get(k) or []) if isinstance(x, dict)]
    return {
        "remoteId": fiche["metadata"]["remoteId"],
        "id": fiche["metadata"]["id"],
        "id_access": d.get("id_access"),
        "cognome": d.get("cognome"),
        "nome": d.get("nome"),
        "sesso": (d.get("sesso") or [None])[0],
        "data_nascita": (d.get("data_nascita") or "")[:10],
        "nome_padre": d.get("nome_padre"),
        "cognome_madre": d.get("cognome_madre"),
        "nome_madre": d.get("nome_madre"),
        "parrocchia": noms("parrocchia"),
        "comune": noms("comune"),
        "volume": d.get("numero_volume"),
        "pagina": d.get("numero_pagina"),
        "atto": d.get("numero_atto"),
        "annotazioni": d.get("annotazioni"),
        "localita": d.get("localita_di_nascita"),
    }


def cerca_brut(q, massimo=2000, pause=1.0):
    """Toutes les fiches (aplaties) d'une requête opendata, par pages de 50."""
    tout, start = [], 0
    with requests.Session() as s:
        while start < massimo:
            r = _post(q, start, PAGE, pause, s)
            data = r.get("data", [])
            tout += [aplatit(f) for f in data]
            start += PAGE
            if not data or start >= int(r.get("recordsTotal", 0)):
                break
    return tout


def cerca(cognome, anno_da=1815, anno_a=1923, nome=None, padre=None, madre=None, parrocchia=None, q=None):
    fiches = cerca_brut(q or requete(cognome, anno_da, anno_a))
    def ok(f):
        return ((not nome or _n(nome) in _n(f["nome"]))
                and (not padre or _n(padre) in _n(f["nome_padre"]))
                and (not madre or _n(madre) in _n(f["cognome_madre"]) + " " + _n(f["nome_madre"]))
                and (not parrocchia or _n(parrocchia) in _n(" ".join(f["parrocchia"] + f["comune"]))))
    return [f for f in fiches if ok(f)]


def affiche(fiches):
    for f in sorted(fiches, key=lambda x: x["data_nascita"]):
        print(f"{f['data_nascita']} | {f['cognome']} {f['nome']} ({f['sesso']}) | padre {f['nome_padre']} | "
              f"madre {f['nome_madre']} {f['cognome_madre']} | {'/'.join(f['parrocchia'])} ({'/'.join(f['comune'])}) "
              f"| {f['remoteId']} acc.{f['id_access']}")
    print(f"{len(fiches)} fiche(s)")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("cognome", nargs="?")
    ap.add_argument("--anno-da", type=int, default=1815)
    ap.add_argument("--anno-a", type=int, default=1923)
    ap.add_argument("--nome")
    ap.add_argument("--padre")
    ap.add_argument("--madre")
    ap.add_argument("--parrocchia")
    ap.add_argument("--q")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    if not a.cognome and not a.q:
        sys.exit(__doc__)
    res = cerca(a.cognome or "", a.anno_da, a.anno_a, a.nome, a.padre, a.madre, a.parrocchia, a.q)
    if a.json:
        json.dump(res, sys.stdout, ensure_ascii=False, indent=1)
    else:
        affiche(res)
