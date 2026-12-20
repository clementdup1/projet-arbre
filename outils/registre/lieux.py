"""Normalisation des lieux : « Chamesol, 25114, Doubs, Franche-Comté, France » et « Chamesol, Doubs,
Bourgogne-Franche-Comté, France » deviennent le même lieu « chamesol-25 » (Chamesol, Doubs).

Les cas que le programme ne sait pas trancher (pas de département, rapprochement approximatif) sont
signalés ; on les corrige dans registre/lieux_alias.json (variante → identifiant de lieu).
"""
from __future__ import annotations

import re
import unicodedata
from collections import Counter
from difflib import SequenceMatcher

DEPARTEMENTS = {
    "01": "Ain", "02": "Aisne", "03": "Allier", "04": "Alpes-de-Haute-Provence", "05": "Hautes-Alpes",
    "06": "Alpes-Maritimes", "07": "Ardèche", "08": "Ardennes", "09": "Ariège", "10": "Aube", "11": "Aude",
    "12": "Aveyron", "13": "Bouches-du-Rhône", "14": "Calvados", "15": "Cantal", "16": "Charente",
    "17": "Charente-Maritime", "18": "Cher", "19": "Corrèze", "21": "Côte-d'Or", "22": "Côtes-d'Armor",
    "23": "Creuse", "24": "Dordogne", "25": "Doubs", "26": "Drôme", "27": "Eure", "28": "Eure-et-Loir",
    "29": "Finistère", "2A": "Corse-du-Sud", "2B": "Haute-Corse", "30": "Gard", "31": "Haute-Garonne",
    "32": "Gers", "33": "Gironde", "34": "Hérault", "35": "Ille-et-Vilaine", "36": "Indre",
    "37": "Indre-et-Loire", "38": "Isère", "39": "Jura", "40": "Landes", "41": "Loir-et-Cher", "42": "Loire",
    "43": "Haute-Loire", "44": "Loire-Atlantique", "45": "Loiret", "46": "Lot", "47": "Lot-et-Garonne",
    "48": "Lozère", "49": "Maine-et-Loire", "50": "Manche", "51": "Marne", "52": "Haute-Marne",
    "53": "Mayenne", "54": "Meurthe-et-Moselle", "55": "Meuse", "56": "Morbihan", "57": "Moselle",
    "58": "Nièvre", "59": "Nord", "60": "Oise", "61": "Orne", "62": "Pas-de-Calais", "63": "Puy-de-Dôme",
    "64": "Pyrénées-Atlantiques", "65": "Hautes-Pyrénées", "66": "Pyrénées-Orientales", "67": "Bas-Rhin",
    "68": "Haut-Rhin", "69": "Rhône", "70": "Haute-Saône", "71": "Saône-et-Loire", "72": "Sarthe",
    "73": "Savoie", "74": "Haute-Savoie", "75": "Paris", "76": "Seine-Maritime", "77": "Seine-et-Marne",
    "78": "Yvelines", "79": "Deux-Sèvres", "80": "Somme", "81": "Tarn", "82": "Tarn-et-Garonne", "83": "Var",
    "84": "Vaucluse", "85": "Vendée", "86": "Vienne", "87": "Haute-Vienne", "88": "Vosges", "89": "Yonne",
    "90": "Territoire de Belfort", "91": "Essonne", "92": "Hauts-de-Seine", "93": "Seine-Saint-Denis",
    "94": "Val-de-Marne", "95": "Val-d'Oise",
}
ANCIENS_DEPARTEMENTS = {"seine et oise": "78", "seine inferieure": "76", "basses alpes": "04", "cotes du nord": "22",
                        "loire inferieure": "44", "charente inferieure": "17", "seine": "75"}
REGIONS = {"grand est", "hauts de france", "champagne ardenne", "champagne", "franche comte", "bourgogne franche comte",
           "picardie", "nord pas de calais", "lorraine", "alsace", "ile de france", "bourgogne", "auvergne rhone alpes",
           "rhone alpes", "normandie", "bretagne", "occitanie", "nouvelle aquitaine", "centre val de loire",
           "pays de la loire", "provence alpes cote d azur", "trentino alto adige", "trentin haut adige", "trentin", "trentino", "tyrol",
           "vlaanderen", "oost vlaanderen", "flandre orientale", "east flanders", "new york"}
PAYS = {"france": "France", "fr": "France", "italy": "Italie", "italia": "Italie", "italie": "Italie", "belgique": "Belgique",
        "belgium": "Belgique", "belgie": "Belgique", "suisse": "Suisse", "switzerland": "Suisse", "schweiz": "Suisse",
        "united states": "États-Unis", "usa": "États-Unis", "etats unis": "États-Unis", "allemagne": "Allemagne",
        "germany": "Allemagne", "autriche": "Autriche", "austria": "Autriche"}
CODES_PAYS = {"France": "fr", "Italie": "it", "Belgique": "be", "Suisse": "ch", "États-Unis": "us",
              "Allemagne": "de", "Autriche": "at"}
PROVINCES = {"trento", "trient", "bolzano", "niagara", "verona", "vicenza", "oost vlaanderen", "gent arrondissement"}
# communes renommées : variante normalisée → nom actuel
RENOMMEES = {"chalons sur marne": "Châlons-en-Champagne", "chalon sur marne": "Châlons-en-Champagne",
             "reims la brulee": "Reims-la-Brûlée"}


def norm(t: str | None) -> str:
    t = unicodedata.normalize("NFKD", t or "")
    t = "".join(c for c in t if not unicodedata.combining(c)).lower().replace("œ", "oe")
    return " ".join(re.sub(r"[^a-z0-9]+", " ", t).split())


def slug(t: str) -> str:
    return norm(t).replace(" ", "-")


_DEP_PAR_NOM = {norm(v): k for k, v in DEPARTEMENTS.items()} | ANCIENS_DEPARTEMENTS


def analyser(texte: str) -> dict:
    """Décompose un libellé de lieu. Renvoie {commune, detail, dep, pays, sur} (sur = certitude)."""
    t = re.sub(r"\(\?\)|\[\?\]", " ", texte or "")
    dep, pays, codes = None, None, []
    m = re.search(r"\((\d{2}|2A|2B)\)", t)
    if m and m.group(1) in DEPARTEMENTS:
        dep = m.group(1)
        t = t.replace(m.group(0), " ")
    t = re.sub(r"\s+-\s+", ",", t)
    parties = []
    for p in (x.strip() for x in t.split(",") if x.strip()):
        n = norm(p)
        # « Chamesol Doubs » : nom de département collé à la commune
        mots = p.split()
        coll = None if n in RENOMMEES else next((k for k in (3, 2, 1) if len(mots) > k and norm(" ".join(mots[-k:])) in _DEP_PAR_NOM), None)
        if coll:
            parties += [" ".join(mots[:-coll]), " ".join(mots[-coll:])]
        else:
            parties.append(p)
    restes = []
    for p in parties:
        n = norm(p)
        if re.fullmatch(r"\d{5}", n):
            codes.append(n)
            continue
        if re.fullmatch(r"\d{2}", n) and n in DEPARTEMENTS and restes:
            dep = dep or n
            continue
        if n in PAYS:
            pays = PAYS[n]
            continue
        if n in _DEP_PAR_NOM and dep is None and restes:
            dep = _DEP_PAR_NOM[n]
            continue
        if n in REGIONS or n.startswith("region ") or n.startswith("canton de") and dep:
            continue
        restes.append(p)
    if not dep and codes:
        c = codes[0][:2]
        if c in DEPARTEMENTS:
            dep = c
    if dep and pays and pays != "France" and not codes:
        dep = None  # « Jura, Suisse » : canton, pas le département
    if dep and not pays:
        pays = "France"
    if not restes:
        return {"commune": None, "detail": None, "dep": dep, "pays": pays, "sur": False}
    if dep:
        # la commune est la dernière partie avant le département ; ce qui précède est un hameau ou une paroisse
        commune, detail = restes[-1], ", ".join(restes[:-1]) or None
    elif pays and pays != "France":
        # « San Giovanni Battista, Sacco, Rovereto, Trento » : on retire province/comté, la commune est la dernière
        utiles = [p for p in restes if norm(p) not in PROVINCES and not norm(p).startswith("canton")] or restes
        commune, detail = utiles[-1], ", ".join(utiles[:-1]) or None
    else:
        commune, detail = restes[0], ", ".join(restes[1:]) or None
    renommee = RENOMMEES.get(norm(commune))
    if renommee:
        detail = commune if not detail else f"{commune}, {detail}"
        commune = renommee
        dep = dep or "51"
        pays = pays or "France"
    return {"commune": commune, "detail": detail, "dep": dep, "pays": pays, "sur": bool(dep or (pays and pays != "France"))}


def identifiant(a: dict) -> str:
    if a["dep"]:
        return f"{slug(a['commune'])}-{a['dep'].lower()}"
    if a["pays"]:
        return f"{slug(a['commune'])}-{CODES_PAYS.get(a['pays'], slug(a['pays']))}"
    return f"{slug(a['commune'])}-xx"


def construire(textes: list[str], alias: dict | None = None) -> tuple[dict, dict, list[str]]:
    """Regroupe les libellés. Renvoie (lieux {id: fiche}, correspondance {libellé: id}, remarques)."""
    alias = alias or {}
    analyses = {t: analyser(t) for t in set(textes) if t and t.strip()}
    sur = {t: a for t, a in analyses.items() if a["sur"] and a["commune"]}
    remarques, corr, groupes = [], {}, {}
    for t, a in sur.items():
        corr[t] = identifiant(a)
    connus = {}
    for t, a in sur.items():
        connus.setdefault(norm(a["commune"]), corr[t])
    for t, a in analyses.items():
        if t in corr:
            continue
        if t in alias:
            corr[t] = alias[t]
            continue
        if not a["commune"]:
            remarques.append(f"lieu illisible : « {t} »")
            continue
        n = norm(a["commune"])
        proche = max(connus, key=lambda k: SequenceMatcher(None, n, k).ratio(), default=None)
        if proche and SequenceMatcher(None, n, proche).ratio() >= 0.88:
            corr[t] = connus[proche]
            if proche != n:
                remarques.append(f"rapproché : « {t} » → {connus[proche]} (à vérifier)")
        else:
            corr[t] = identifiant(a)
            remarques.append(f"sans département : « {t} » → {corr[t]} (ajouter un alias si besoin)")
    for t, ident in alias.items():
        corr[t] = ident
    for t, ident in corr.items():
        groupes.setdefault(ident, []).append(t)
    lieux = {}
    for ident, variantes in sorted(groupes.items()):
        a_s = [analyses.get(v) or analyser(v) for v in variantes]
        a_ok = [a for a in a_s if a["commune"]]
        noms = Counter(a["commune"] for a in a_ok)
        # nom affiché : le plus fréquent, à égalité celui qui porte des accents ou des majuscules
        nom = max(noms, key=lambda c: (noms[c], c != norm(c), c[:1].isupper())) if noms else ident
        dep = next((a["dep"] for a in a_ok if a["dep"]), None)
        pays = next((a["pays"] for a in a_ok if a["pays"]), None) or ("France" if dep else None)
        lieux[ident] = {"id": ident, "commune": nom, "departement": DEPARTEMENTS.get(dep) if dep else None,
                        "code_dep": dep, "pays": pays, "variantes": sorted(variantes),
                        "details": sorted({a["detail"] for a in a_ok if a["detail"]})}
    return lieux, corr, remarques


def libelle(lieu: dict | None) -> str:
    if not lieu:
        return "?"
    if lieu.get("departement"):
        return f"{lieu['commune']} ({lieu['departement']})"
    return f"{lieu['commune']} ({lieu['pays']})" if lieu.get("pays") else lieu["commune"]
