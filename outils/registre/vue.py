"""Pages de l'arbre, régénérées après chaque modification du registre. Modèles HTML : outils/registre/pages/.

arbre/arbre.html   éventail, arbre entier, croisements de branches et blocages de la recherche ; fiche de la personne choisie et commande
                   à lancer pour chaque acte manquant (/chercher <sosa> <événement>), à copier dans Claude Code
arbre/carte.html   carte animée des déplacements (registre/mouvements.py)
arbre/version.js   version du registre : les pages ouvertes se rechargent seulement quand elle change

La version à partager (site/, registre/site.py) utilise les mêmes modèles, avec public=True.
"""
from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path

from registre import base as B
from registre import blocages as K
from registre import croisements as C
from registre import lieux as L
from registre import mouvements as M

EVS = ("naissance", "mariage", "deces", "militaire")


def _annee(d):
    m = re.search(r"\d{4}", d or "")
    return int(m.group()) if m else None


def donnees(reg: B.Registre) -> dict:
    fiches = reg.fiches()
    out = {}
    for sosa, f in fiches.items():
        evs = {}
        for ev in EVS:
            e = f.get(ev)
            if ev == "mariage" and isinstance(e, dict) and e.get("voir"):
                e = (fiches.get(e["voir"]) or {}).get("mariage")
            if not isinstance(e, dict):
                if ev == "militaire":
                    continue
                e = B.evenement_vide()
            lieu = reg.lieu(e.get("lieu"))
            ok = B.TYPES_COMPATIBLES.get(ev, set())
            evs[ev] = {
                "date": e.get("date"), "lieu": L.libelle(lieu) if lieu else e.get("lieu_texte"),
                "statut": e.get("statut", "manquant"),
                "pays": (lieu or {}).get("pays"),
                "sources": [{"niveau": s.get("niveau"), "mention": (s.get("type_acte") or ev) not in ok,
                             "texte": ", ".join(str(x) for x in (s.get("type_acte") or s.get("type"), s.get("depot"), s.get("cote"),
                                                                  f"vue {s['vue']}" if s.get("vue") else None) if x),
                             "url": s.get("url"), "transcription": (s.get("transcription") or "")[:400]}
                            for s in e.get("sources", [])],
            }
        # actes à chercher : non justifiés, plausiblement en ligne
        a_faire = []
        an_n = _annee(evs["naissance"]["date"])
        for ev in ("naissance", "mariage", "deces", "militaire"):
            e = evs.get(ev)
            if ev == "mariage" and (sosa % 2 == 1 or sosa == 1):
                continue
            if ev == "militaire":
                if f.get("sexe") != "M" or not an_n or not 1847 <= an_n <= 1921:
                    continue
                if e is None:
                    e = {"statut": "manquant", "date": None}
            if e["statut"] in ("verifie", "releve"):
                continue
            if e.get("pays") not in (None, "France"):
                continue  # pour l'instant : archives françaises seulement
            an = _annee(e.get("date"))
            if an and an > 1925:
                continue
            if not an and an_n and an_n > 1900 and ev in ("mariage", "deces"):
                continue  # né après 1900 sans date connue : peut-être vivant, actes récents non en ligne
            a_faire.append(ev)
        out[sosa] = {"sosa": sosa, "nom": f.get("nom", ""), "prenoms": f.get("prenoms", ""), "sexe": f.get("sexe"), "prive": bool(f.get("prive")),
                     "gen": f["generation"], "evs": evs, "a_faire": a_faire, "metiers": f.get("metiers", []),
                     "notes": f.get("notes", [])[-6:], "conjoint": (sosa + 1 if sosa % 2 == 0 else sosa - 1) if sosa > 1 else None}
    return out


PAGES = Path(__file__).parent / "pages"


def _json(d) -> str:
    return json.dumps(d, ensure_ascii=False).replace("</", "<\\/")


def _version(reg: B.Registre) -> str:
    h = hashlib.sha1(json.dumps([reg.fiches(), reg.lieux, C.declares(reg), K.donnees(reg)], sort_keys=True, ensure_ascii=False).encode())
    for f in sorted(PAGES.iterdir()):
        h.update(f.read_bytes())
    return h.hexdigest()[:12]


def _page(reg: B.Registre, nom: str, remplacements: dict[str, str], dossier: Path | None = None, public: bool = False) -> Path:
    """<dossier>/<nom> (arbre/ par défaut), à partir du modèle outils/registre/pages/<nom>. En public, arbre.html devient index.html."""
    html = (PAGES / nom).read_text(encoding="utf-8")
    version = _version(reg)
    html = html.replace("/*COMMUN*/", (PAGES / "commun.css").read_text(encoding="utf-8"))
    for clef, valeur in {"__DATE__": B.aujourdhui(), "__VERSION__": version, "/*PUBLIC*/false": json.dumps(public), **remplacements}.items():
        html = html.replace(clef, valeur)
    if public:
        html = html.replace("arbre.html", "index.html")
        nom = nom.replace("arbre.html", "index.html")
    chemin = (dossier or reg.racine / "arbre") / nom
    chemin.parent.mkdir(parents=True, exist_ok=True)
    chemin.write_text(html, encoding="utf-8")
    if not public:
        (chemin.parent / "version.js").write_text(f'window.REGISTRE="{version}";\n', encoding="utf-8")
    return chemin


def ecrire(reg: B.Registre, dossier: Path | None = None, public: bool = False) -> Path:
    """Page de l'arbre : éventail, arbre entier, croisements, blocages (notes de travail : absents de la version publique)."""
    return _page(reg, "arbre.html", {"/*DONNEES*/null": _json(donnees(reg)), "/*CROISEMENTS*/null": _json(C.analyser(reg)),
                                     "/*BLOCAGES*/null": _json(None if public else K.donnees(reg))}, dossier, public)


# ====================================================================== carte animée

def clef_carte() -> str:
    """Clef CARTO basemaps : variable MAP_API_KEY, sinon sa ligne `export` dans ~/.bashrc
    (la carte est aussi régénérée depuis des shells qui n'ont pas lu le .bashrc)."""
    import os
    clef = os.environ.get("MAP_API_KEY", "").strip()
    if clef:
        return clef
    try:
        texte = (Path.home() / ".bashrc").read_text(errors="replace")
    except OSError:
        return ""
    m = re.findall(r"^\s*export\s+MAP_API_KEY=[\"']?([^\"'\s#]+)", texte, re.M)
    return m[-1] if m else ""


def ecrire_carte(reg: B.Registre, dossier: Path | None = None, public: bool = False) -> Path:
    import shutil
    lib = (dossier or reg.racine / "arbre") / "lib"
    lib.mkdir(parents=True, exist_ok=True)
    for f in ("leaflet.js", "leaflet.css", "fond-europe.js"):
        src = Path(__file__).parent / "assets" / f
        if not (lib / f).exists() or (lib / f).stat().st_size != src.stat().st_size:
            shutil.copyfile(src, lib / f)
    return _page(reg, "carte.html", {"/*DONNEES*/null": _json(M.donnees(reg)), "/*CLEF*/''": json.dumps("" if public else clef_carte())}, dossier, public)
