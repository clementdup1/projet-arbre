"""Pistes de niveau C : ce que disent les deux arbres de data/ sur une personne. JAMAIS une preuve.

Usage : python3 outils/pistes.py NOM PRENOMS [ANNEE]
"""
from __future__ import annotations

import argparse
import re
import sys
import unicodedata
from functools import lru_cache
from pathlib import Path
from urllib.parse import parse_qs, urlparse

DATA = Path(__file__).resolve().parents[1] / "data"
FICHIERS = ("1bb463_4631577p61j24bb2bkhf46_A.ged", "Arbre_Genealogique_Laurent_DUPIN.ged")
RESSOURCES = "ressources_numeriques.txt"
PREFIXE = "PISTE (niveau C, non prouvé)"
URL_RE = re.compile(r"https?://[^\s\"'<>]+")


def normaliser(texte: str | None) -> str:
    if not texte:
        return ""
    t = unicodedata.normalize("NFKD", texte)
    t = "".join(c for c in t if not unicodedata.combining(c)).lower()
    return " ".join(re.sub(r"[^a-z0-9]+", " ", t).split())


def annee(date: str | None) -> int | None:
    m = re.search(r"\b(\d{4})\b", date or "")
    return int(m.group(1)) if m else None


def lire_gedcom(chemin: Path) -> dict:
    """{id: {nom, prenoms, sexe, naissance:(date,lieu), deces:(date,lieu), pere_id, mere_id, notes_urls}}"""
    lignes = Path(chemin).read_text(encoding="utf-8-sig", errors="replace").splitlines()
    personnes: dict[str, dict] = {}
    familles: dict[str, dict] = {}
    famc: dict[str, str] = {}
    courant, type_rec, ev = None, None, None
    for brut in lignes:
        parts = brut.strip().split(" ", 2)
        if len(parts) < 2 or not parts[0].isdigit():
            continue
        niv = int(parts[0])
        if niv == 0:
            ev = None
            if len(parts) == 3 and parts[2] in ("INDI", "FAM"):
                courant, type_rec = parts[1].strip("@"), parts[2]
                if type_rec == "INDI":
                    personnes[courant] = {"nom": "", "prenoms": "", "sexe": None, "naissance": (None, None),
                                          "deces": (None, None), "pere_id": None, "mere_id": None,
                                          "notes_urls": []}
                else:
                    familles[courant] = {"HUSB": None, "WIFE": None}
            else:
                courant, type_rec = None, None
            continue
        if courant is None:
            continue
        tag = parts[1]
        val = parts[2] if len(parts) == 3 else ""
        if type_rec == "FAM":
            if niv == 1 and tag in ("HUSB", "WIFE"):
                familles[courant][tag] = val.strip("@")
            continue
        p = personnes[courant]
        p["notes_urls"] += [u for u in URL_RE.findall(val) if u not in p["notes_urls"]]
        if niv == 1:
            ev = tag
            if tag == "NAME" and not p["nom"] and not p["prenoms"]:
                m = re.match(r"([^/]*)/([^/]*)/?", val)
                if m:
                    p["prenoms"], p["nom"] = m.group(1).strip(), m.group(2).strip()
                else:
                    p["prenoms"] = val.strip()
            elif tag == "SEX":
                p["sexe"] = val.strip() or None
            elif tag == "FAMC" and courant not in famc:
                famc[courant] = val.strip("@")
        elif niv == 2 and ev in ("BIRT", "DEAT") and tag in ("DATE", "PLAC"):
            cle = "naissance" if ev == "BIRT" else "deces"
            date, lieu = p[cle]
            p[cle] = (val, lieu) if tag == "DATE" else (date, val)
    for pid, fid in famc.items():
        f = familles.get(fid)
        if f:
            personnes[pid]["pere_id"], personnes[pid]["mere_id"] = f["HUSB"], f["WIFE"]
    return personnes


@lru_cache(maxsize=None)
def _arbre(nom_fichier: str) -> dict:
    return lire_gedcom(DATA / nom_fichier)


@lru_cache(maxsize=None)
def _index_ressources() -> dict:
    """(nom normalisé, prénoms normalisés) -> [urls] d'après les paramètres n= et p= des liens Geneanet."""
    index: dict[tuple, list] = {}
    chemin = DATA / RESSOURCES
    if not chemin.exists():
        return index
    for ligne in chemin.read_text(encoding="utf-8", errors="replace").splitlines():
        ligne = ligne.strip()
        if not ligne.startswith("http"):
            continue
        q = parse_qs(urlparse(ligne).query)
        if "n" in q and "p" in q:
            index.setdefault((normaliser(q["n"][0]), normaliser(q["p"][0])), []).append(ligne)
    return index


def _prenoms_ok(demande: str, candidat: str) -> bool:
    d, c = normaliser(demande).split(), normaliser(candidat).split()
    return bool(d) and set(d) <= set(c)


def urls_ressources(nom: str, prenoms: str) -> list[str]:
    n = normaliser(nom)
    return [u for (nn, pp), urls in _index_ressources().items() if nn == n and _prenoms_ok(pp, prenoms)
            for u in urls]


def _resume(arbre: dict, pid: str | None) -> dict | None:
    if not pid or pid not in arbre:
        return None
    p = arbre[pid]
    return {"id": pid, "nom": p["nom"], "prenoms": p["prenoms"], "naissance": p["naissance"], "deces": p["deces"]}


def chercher(nom: str, prenoms: str, annee_naissance: int | None = None) -> list[dict]:
    resultats = []
    for fichier in FICHIERS:
        if not (DATA / fichier).exists():
            continue
        arbre = _arbre(fichier)
        for pid, p in arbre.items():
            if normaliser(p["nom"]) != normaliser(nom) or not _prenoms_ok(prenoms, p["prenoms"]):
                continue
            a = annee(p["naissance"][0])
            if annee_naissance and a and abs(a - annee_naissance) > 2:
                continue
            pere, mere = arbre.get(p["pere_id"] or ""), arbre.get(p["mere_id"] or "")
            urls = list(p["notes_urls"])
            if fichier.startswith("Arbre_"):
                urls += [u for u in urls_ressources(p["nom"], p["prenoms"]) if u not in urls]
            resultats.append({
                "fichier": fichier, "id": pid, "nom": p["nom"], "prenoms": p["prenoms"],
                "naissance": p["naissance"], "deces": p["deces"],
                "pere": _resume(arbre, p["pere_id"]), "mere": _resume(arbre, p["mere_id"]),
                "grands_parents": [g for g in (
                    _resume(arbre, pere and pere["pere_id"]), _resume(arbre, pere and pere["mere_id"]),
                    _resume(arbre, mere and mere["pere_id"]), _resume(arbre, mere and mere["mere_id"])) if g],
                "urls": urls,
            })
    return resultats


def _fmt(p: dict | None) -> str:
    if not p:
        return "?"
    (dn, ln), (dd, ld) = p["naissance"], p["deces"]
    s = f"{p['prenoms']} {p['nom']}"
    if dn or ln:
        s += f" ° {dn or '?'} {ln or ''}".rstrip()
    if dd or ld:
        s += f" † {dd or '?'} {ld or ''}".rstrip()
    return s


def lignes_piste(resultats: list[dict], maximum: int = 30) -> list[str]:
    out = []
    for r in resultats:
        out.append(f"{PREFIXE} [{r['fichier'][:12]} {r['id']}] {_fmt(r)}")
        out.append(f"{PREFIXE}   père : {_fmt(r['pere'])} | mère : {_fmt(r['mere'])}")
        if r["grands_parents"]:
            out.append(f"{PREFIXE}   grands-parents : " + " ; ".join(_fmt(g) for g in r["grands_parents"]))
        for u in r["urls"][:3]:
            out.append(f"{PREFIXE}   url : {u}")
        if len(r["urls"]) > 3:
            out.append(f"{PREFIXE}   (+{len(r['urls']) - 3} autres url)")
    if not out:
        out.append(f"{PREFIXE} aucune personne correspondante dans data/")
    return out[:maximum]


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("nom")
    ap.add_argument("prenoms")
    ap.add_argument("annee", nargs="?", type=int)
    args = ap.parse_args(argv)
    print("\n".join(lignes_piste(chercher(args.nom, args.prenoms, args.annee))))
    return 0


if __name__ == "__main__":
    sys.exit(main())
