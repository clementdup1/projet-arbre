"""Version à partager de l'arbre : dossier site/, mis en ligne avec `npx wrangler deploy` (wrangler.jsonc).

Mêmes pages que arbre/, mais à partir d'une copie du registre sans données privées :
- personnes vivantes (ou présumées) : premier prénom et nom seulement ;
- ni notes de travail, ni transcriptions citant une année récente (elles nomment des proches peut-être vivants) ;
- ni commandes Claude Code, ni clef CARTO.
"""
from __future__ import annotations

import copy
import re
import shutil
from datetime import date
from pathlib import Path

from registre import base as B
from registre import vue

AGE_MAX = 100  # né il y a moins longtemps, sans décès connu : présumé vivant
EN_TETES = "/*\n  X-Robots-Tag: noindex, nofollow\n  X-Content-Type-Options: nosniff\n"


def _annees(texte) -> list[int]:
    return [int(a) for a in re.findall(r"\d{4}", texte or "")]


def vivant(f: dict) -> bool:
    """Dans le doute (naissance inconnue dans les générations proches), on considère la personne vivante."""
    d = f.get("deces") or {}
    if d.get("date") or d.get("lieu") or d.get("statut", "manquant") != "manquant":
        return False
    naissance = _annees((f.get("naissance") or {}).get("date"))
    return naissance[0] >= date.today().year - AGE_MAX if naissance else f["generation"] <= 3


def registre_public(reg: B.Registre) -> B.Registre:
    """Copie en mémoire du registre, sans données privées (rien n'est écrit dans registre/)."""
    fiches = reg.fiches()
    vivants = {s for s, f in fiches.items() if vivant(f)}
    limite = date.today().year - AGE_MAX
    out = {}
    for s, f in fiches.items():
        if s in vivants:
            out[s] = {"sosa": s, "generation": f["generation"], "nom": f.get("nom", ""), "sexe": f.get("sexe"),
                      "prenoms": " ".join((f.get("prenoms") or "").split()[:1]), "prive": True}
            continue
        f = out[s] = copy.deepcopy(f)
        f["notes"] = []
        if s > 1 and s ^ 1 in vivants:
            f["mariage"] = None  # le mariage concerne aussi le conjoint vivant
        for ev in B.EVENEMENTS:
            for src in (f.get(ev) or {}).get("sources", []):
                if any(a >= limite for a in _annees(src.get("transcription"))):
                    src["transcription"] = None
    public = copy.copy(reg)
    public._fiches = out
    return public


def ecrire(reg: B.Registre) -> Path:
    """Reconstruit site/ en entier."""
    site = reg.racine / "site"
    if site.exists():
        shutil.rmtree(site)
    public = registre_public(reg)
    vue.ecrire(public, site, public=True)
    vue.ecrire_carte(public, site, public=True)
    (site / "_headers").write_text(EN_TETES, encoding="utf-8")
    return site
