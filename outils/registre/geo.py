"""Coordonnées des lieux pour la carte : geo.api.gouv.fr pour les communes françaises, Nominatim (OpenStreetMap)
pour le reste. Résultat gardé dans registre/lieux.json (champ « geo » = [lat, lon]) : chaque lieu n'est cherché
qu'une fois. Sans réseau, on n'insiste pas : la carte montre ce qui est déjà connu.
"""
from __future__ import annotations

import json
import time
import urllib.parse
import urllib.request

from registre import base as B

UA = "projet-arbre-genealogie/1.0 (usage personnel)"


def _get(url: str, delai: float = 6.0):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=delai) as r:
        return json.loads(r.read().decode("utf-8"))


def chercher(lieu: dict) -> list[float] | None:
    commune = lieu.get("commune") or ""
    if lieu.get("code_dep"):
        q = urllib.parse.urlencode({"nom": commune, "codeDepartement": lieu["code_dep"], "fields": "centre",
                                    "boost": "population", "limit": 1})
        res = _get(f"https://geo.api.gouv.fr/communes?{q}")
        if res and res[0].get("centre"):
            lon, lat = res[0]["centre"]["coordinates"]
            return [round(lat, 5), round(lon, 5)]
    # ancienne commune fusionnée, ou lieu étranger : OpenStreetMap
    texte = ", ".join(x for x in (commune, lieu.get("departement"), lieu.get("pays")) if x)
    time.sleep(1.1)  # règle d'usage de Nominatim : une requête par seconde
    res = _get("https://nominatim.openstreetmap.org/search?" + urllib.parse.urlencode({"q": texte, "format": "json", "limit": 1}))
    if res:
        return [round(float(res[0]["lat"]), 5), round(float(res[0]["lon"]), 5)]
    return None


def completer(reg: B.Registre, ids: set[str], maximum: int = 60) -> int:
    """Cherche les coordonnées manquantes des lieux `ids`. Renvoie le nombre trouvé. S'arrête au premier échec réseau."""
    trouves, essais = 0, 0
    for ident in sorted(ids):
        l = reg.lieux.get(ident)
        if not l or l.get("geo") or (l.get("geo_echec") == B.aujourdhui()) or not l.get("commune"):
            continue
        if essais >= maximum:
            break
        essais += 1
        try:
            g = chercher(l)
        except OSError:
            break  # pas de réseau : on réessaiera à la prochaine mise à jour
        except (ValueError, KeyError, IndexError):
            g = None
        if g:
            l["geo"] = g
            trouves += 1
        else:
            l["geo_echec"] = B.aujourdhui()
    if essais:
        reg.sauver_lieux()
    return trouves
