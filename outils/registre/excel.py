"""Pistes de l'arbre Excel de Laurent Dupin : arbre dessiné avec des bordures de cases, sans IA ni dépendance.

On part des ancêtres du registre reconnus dans une case (nom + date), on suit le trait jusqu'au couple de parents,
et on ne retient que les liens sûrs. Tout est ajouté en « arbre tiers » (niveau C, rose), jamais comme preuve.
Conception : docs/specs/2026-12-22-pistes-excel-design.md
"""
from __future__ import annotations

import re
import zipfile
from collections import Counter, defaultdict
from datetime import date
from difflib import SequenceMatcher
from pathlib import Path
from xml.etree import ElementTree as ET

from registre import base as B
from registre import lieux as L

DEPOT = "Arbre Excel de Laurent Dupin (03-2021)"
COULEURS = {"FFE2EFD9": "vert : vérification à effectuer", "FFFFFF00": "jaune : grosse incertitude",
            None: "sans couleur"}

# ------------------------------------------------------------------ lecture du classeur

_M = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
_R = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"


def _lettres(n: int) -> str:
    s = ""
    while n:
        n, r = divmod(n - 1, 26)
        s = chr(65 + r) + s
    return s


def _texte(e) -> str:
    return "".join(t.text or "" for r in [e, *e.findall(_M + "r")] for t in r.findall(_M + "t"))


def lire_classeur(chemin: Path) -> dict[str, dict]:
    """{feuille: {(ligne, colonne): (texte | None, bordures « LRTB », couleur de fond | None)}}"""
    with zipfile.ZipFile(chemin) as z:
        def xml(nom):
            return ET.fromstring(z.read(nom))
        chaines = [_texte(si) for si in xml("xl/sharedStrings.xml")]
        st = xml("xl/styles.xml")
        bords = ["".join(k for k, t in (("L", "left"), ("R", "right"), ("T", "top"), ("B", "bottom"))
                         if (x := b.find(_M + t)) is not None and x.get("style")) for b in st.find(_M + "borders")]
        fonds = []
        for f in st.find(_M + "fills"):
            p = f.find(_M + "patternFill")
            c = p.find(_M + "fgColor") if p is not None and p.get("patternType") == "solid" else None
            fonds.append(None if c is None else c.get("rgb") or f"theme {c.get('theme')}")
        styles = [(bords[int(x.get("borderId", 0))], fonds[int(x.get("fillId", 0))]) for x in st.find(_M + "cellXfs")]
        rels = {r.get("Id"): r.get("Target") for r in xml("xl/_rels/workbook.xml.rels")}
        out = {}
        for sh in xml("xl/workbook.xml").find(_M + "sheets"):
            cible = rels[sh.get(_R + "id")]
            d = {}
            for c in xml(cible.lstrip("/") if cible.startswith("/") else "xl/" + cible).iter(_M + "c"):
                m = re.fullmatch(r"([A-Z]+)(\d+)", c.get("r"))
                col = 0
                for ch in m[1]:
                    col = col * 26 + ord(ch) - 64
                v, i = c.find(_M + "v"), c.find(_M + "is")
                t = _texte(i) if i is not None else (v.text if v is not None else None)
                if c.get("t") == "s" and t is not None:
                    t = chaines[int(t)]
                t = t.replace("\xa0", " ") if t and t.strip() else None
                b, fond = styles[int(c.get("s", 0))]
                if t or b:
                    d[(int(m[2]), col)] = (t, b, fond)
            out[sh.get("name")] = d
        return out


# ------------------------------------------------------------------ texte des cases

MOIS = "JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC".split()
MARQUE = re.compile(r"^\s*(\d+|\d+\s*/\s*\d+|[\d, et]+\s*/\s*\d+|de \d+/\d+ à \d+/\d+)\s*$")
UNION = re.compile(r"^\s*(x|X|\)\()(\s|:|$|\.|\?)")
PAS_PERSONNE = re.compile(r"^\s*(\?+|Ø.*|infos? web.*|Source web|Oui|[AD]|N [-+]?\d+|[PpMm]ère \?|(\? )?Piste.*)\s*$")
PARTICULES = {"de", "du", "des", "la", "le", "van", "von", "den", "der", "ten", "ter", "te", "d", "di", "da", "del"}


def _date_simple(t: str) -> str | None:
    t = re.sub(r"^(en|le)\s+", "", t.strip(), flags=re.I).replace("--/", "")
    m = re.match(r"(?:(?:(\d{1,2})/)?(\d{1,2})/)?(\d{4})(?!\d)", t)
    if not m:
        return None
    j, mo, a = m.groups()
    if not mo:
        return a
    try:
        date(int(a), int(mo), int(j or 1))
    except ValueError:
        return None
    return " ".join(x for x in (str(int(j)) if j else None, MOIS[int(mo) - 1], a) if x)


def date_gedcom(t: str | None) -> str | None:
    t = re.sub(r"\s+", " ", (t or "").strip()).lstrip("? ")
    m = re.match(r"entre (?:le )?(.+?) et (.+)$", t, re.I)
    if m:
        a, b = _date_simple(m[1]), _date_simple(m[2])
        return f"BET {a} AND {b}" if a and b else None
    for motif, prefixe in ((r"(?:vers|ca|environ|~)\s*", "ABT "), (r"avant\s+", "BEF "), (r"apr[èe]s\s+", "AFT ")):
        m = re.match(motif, t, re.I)
        if m:
            d = _date_simple(t[m.end():])
            return prefixe + d if d else None
    return _date_simple(t)


def lieu_clair(t: str | None) -> str | None:
    """« Maranwez (Fr-08) » → « Maranwez, Ardennes, France »."""
    t = re.sub(r"\s+", " ", (t or "").strip())
    detail = None
    m = re.search(r"\s*Lieu[ -]dit\s*:?\s*(.+)$", t, re.I)
    if m:
        detail, t = m[1].strip(), t[:m.start()].strip()
    pays = None
    m = re.search(r"\((Fr-(\d\d)|Be|CH|Italie|Autriche)\b[^)]*\)?", t, re.I)
    if m:
        dep = L.DEPARTEMENTS.get(m[2] or "")
        pays = f"{dep}, France" if dep else {"be": "Belgique", "ch": "Suisse", "italie": "Italie", "autriche": "Autriche"}.get(m[1].lower())
        t = t[:m.start()]
    t = re.sub(r"\(.*|\savec\s.*", "", t).strip(" ?,")
    if not re.search(r"[A-Za-zÀ-ÿ]{2}", t):
        return None
    return ", ".join(x for x in (detail, re.sub(r"\s*/\s*", ", ", t), pays) if x)


def _maj(t: str) -> bool:
    x = re.sub(r"[^A-Za-zÀ-ÿ]", "", t)
    return bool(x) and x.upper() == x


def separer_nom(t: str) -> tuple[str, str]:
    """(prénoms, nom) ; le nom de famille est en majuscules, avant ou après les prénoms."""
    t = re.split(r"\s[†°]|,|\s\d{4}|\sné|\s/", t)[0]
    t = re.sub(r"\([^)]*\)?", " ", t)
    mots = [m for m in re.sub(r"^[HF]\s+", "", t.strip()).split() if m != "-"]
    if not mots:
        return "", ""
    nom = [_maj(m) for m in mots]
    for i in range(len(mots) - 2, -1, -1):
        nom[i] = nom[i] or (mots[i].lower() in PARTICULES and nom[i + 1])
    if nom[0]:
        i = next((k for k, x in enumerate(nom) if not x), len(mots))
        if "ou" in mots[i:i + 1]:  # « CUVELLIEZ ou CUVELIER Henry »
            j = next((k for k in range(i + 1, len(mots)) if not nom[k]), len(mots))
            return " ".join(mots[j:]), " ".join(mots[:i])
        return " ".join(mots[i:]), " ".join(mots[:i])
    j = len(mots)
    while j and nom[j - 1]:
        j -= 1
    return " ".join(mots[:j]), " ".join(mots[j:])


def est_personne(t: str | None) -> bool:
    t = (t or "").strip()
    if not t or PAS_PERSONNE.match(t) or MARQUE.match(t) or UNION.match(t):
        return False
    if t.startswith(("Ascendance", "HA", "voir", "Voir", "Cf", "http", "=")):
        return False
    ligne = t.split("\n")[0].strip()
    if re.match(r"[HF] |(?i:frères|sœurs|enfant|autre)|[Pp]arents?\b", ligne) or ligne.endswith(":"):
        return False
    if "\n" in t and "°" not in t and len(re.findall(r"\d{4}-\d{0,4}", t)) >= 2:
        return False  # deux personnes dans la case
    return bool(re.search(r"[A-Za-zÀ-ÿ]{2}", ligne))


def lire_personne(t: str) -> dict:
    lignes = [x.strip() for x in t.split("\n") if x.strip()]
    prenoms, nom = separer_nom(lignes[0])
    p = {"brut": lignes[0], "prenoms": prenoms, "nom": nom, "naissance": (None, None), "deces": (None, None), "metier": None}
    if any(x.startswith("°") for x in lignes[1:]):
        bruts, mode = {"naissance": ["", ""], "deces": ["", ""]}, None
        for x in lignes[1:]:
            if x[0] in "°†":
                mode = "naissance" if x[0] == "°" else "deces"
                bruts[mode][0] = re.sub(r"^\(s\)\s*", "", x[1:].strip())
            elif mode and re.match(r"[àa](\s|$)", x) and not bruts[mode][1]:
                bruts[mode][1] = x[1:].strip()
            elif mode and re.match(r"lieu[ -]dit", x, re.I):
                bruts[mode][1] += " " + x
            elif x.startswith("(") and mode is None and not p["metier"]:
                p["metier"] = x.strip("()? ") or None
        for k, (d, l) in bruts.items():
            p[k] = (date_gedcom(d), lieu_clair(l))
    else:
        plat = " ".join(lignes)
        for k, signe in (("naissance", "°"), ("deces", "†")):
            m = re.search(signe + r"\s*([^°†]*)", plat)
            if m:
                d, _, l = m[1].partition(" à ")
                p[k] = (date_gedcom(d.strip(" -")), lieu_clair(l))
        m = re.search(r"((?:(?:avant|vers|ca|après)\s+)?(?<!\d)\d{4})\s*-\s*((?:\d\d/\d\d/)?\d{4})?(?!\d)", lignes[0])
        if m and "°" not in plat and "†" not in plat:
            p["naissance"], p["deces"] = (date_gedcom(m[1]), None), (date_gedcom(m[2]), None)
    return p


def lire_union(t: str) -> tuple[str | None, str | None]:
    s = re.sub(r"^\s*(x|X)\s*[:.]?\s*", "", " ".join(t.split()))
    d, _, l = (" " + s).partition(" à ")
    return date_gedcom(d), lieu_clair(l)


# ------------------------------------------------------------------ géométrie d'une feuille

class Feuille:
    """Cases-personnes, couples et traits. Un « nœud » est un coin de case ; un trait relie des nœuds."""

    def __init__(self, d: dict):
        self.d = d
        self.personnes = {k: {**lire_personne(v), "couleur": fond} for k, (v, b, fond) in d.items()
                          if b == "LRTB" and est_personne(v)}
        P = self.personnes
        self.vert, horiz = set(), set()  # bord gauche de (l, c) ; bord bas de (l, c)
        for (l, c), (v, b, _) in d.items():
            if (l, c) in P or (v and b == "LRTB" and not UNION.match(v) and not MARQUE.match(v)):
                continue
            if "L" in b:
                self.vert.add((l, c))
            if "R" in b and (l, c + 1) not in P:
                self.vert.add((l, c + 1))
            if "B" in b:
                horiz.add((l, c))
            if "T" in b and (l - 1, c) not in P:
                horiz.add((l - 1, c))
        self._p = {}
        for l, c in self.vert:
            self._p[self._r((l - 1, c - 1))] = self._r((l, c - 1))
        for l, c in horiz:
            self._p[self._r((l, c - 1))] = self._r((l, c))
        self.couples = self._couples()
        self.par_trait = defaultdict(list)
        for g in self.couples:
            l, (a, b) = g["ligne"], g["etendue"]
            for t in {self._r((l, c - 1)) for c in range(a, b + 2)
                      if (l + 1, c) in self.vert and not (c == b + 1 and (l, c) in P)}:
                self.par_trait[t].append(g)

    def _r(self, x):
        self._p.setdefault(x, x)
        while self._p[x] != x:
            self._p[x] = self._p[self._p[x]]
            x = self._p[x]
        return x

    def _voisin(self, l, c, pas):
        cc = c + pas
        while abs(cc - c) < 500:
            if (l, cc) in self.personnes:
                return (l, cc)
            v, b, _ = self.d.get((l, cc), (None, "", None))
            if "B" not in b or (b == "LRTB" and v):
                return (l - 1, cc) if (l - 1, cc) in self.personnes else None
            cc += pas
        return None

    def _couples(self):
        out, vus = [], {}
        for (l, c), (v, _, _) in sorted(self.d.items()):
            if v and UNION.match(v) and not MARQUE.match(v):
                g, d = self._voisin(l, c, -1), self._voisin(l, c, 1)
                if (g or d) and (g, d) not in vus:
                    vus[(g, d)] = 1
                    out.append({"ligne": l, "etendue": ((g or (l, c))[1], (d or (l, c))[1]),
                                "membres": [x for x in (g, d) if x],
                                "union": None if v.strip().startswith(")(") else lire_union(v)})
        maries = {m for g in out for m in g["membres"]}
        return out + [{"ligne": k[0], "etendue": (k[1], k[1]), "membres": [k], "union": None}
                      for k in self.personnes if k not in maries]

    def couples_au_dessus(self, pos) -> list[dict]:
        l, c = pos
        if (l - 1, c) in self.vert:
            t = self._r((l - 1, c - 1))
        elif (l - 1, c + 1) in self.vert and (l, c + 1) not in self.personnes:
            t = self._r((l - 1, c))
        else:
            return []
        return [g for g in self.par_trait.get(t, []) if 0 < l - g["ligne"] <= 7 and pos not in g["membres"]]


# ------------------------------------------------------------------ rapprochement avec le registre

def _annee(d: str | None) -> int | None:
    m = re.search(r"\d{4}", d or "")
    return int(m.group()) if m else None


def _proche(a: str, b: str) -> float:
    a, b = L.norm(a).replace(" ", ""), L.norm(b).replace(" ", "")
    return SequenceMatcher(None, a, b).ratio() if a and b else 0.0


def meme_nom(p: dict, f: dict) -> bool:
    return _proche(p["nom"], f.get("nom") or "") >= 0.75 and any(
        SequenceMatcher(None, x, y).ratio() >= 0.85
        for x in L.norm(p["prenoms"]).split() for y in L.norm(f.get("prenoms")).split())


def concordance(p: dict, f: dict) -> int | None:
    """Points de concordance des dates ; None si une date contredit la fiche (plus de 2 ans)."""
    n = 0
    for ev in ("naissance", "deces"):
        a, b = p[ev][0], (f.get(ev) or {}).get("date")
        if _annee(a) and _annee(b):
            if abs(_annee(a) - _annee(b)) > 2:
                return None
            n += 3 if a == b and len(a.split()) == 3 else 1
    return n


def _jour(d: str | None) -> date | None:
    m = re.fullmatch(r"(\d{1,2}) (\w{3}) (\d{4})", d or "")
    return date(int(m[3]), MOIS.index(m[2]) + 1, int(m[1])) if m else None


def ancre(p: dict, f: dict, enfant: dict | None) -> int:
    """Points si la case est sûrement cette fiche, sinon 0 (homonyme, frère mort jeune…)."""
    n = concordance(p, f) or 0
    if not n or not meme_nom(p, f):
        return 0
    ne, mort = _annee(p["naissance"][0]), _annee(p["deces"][0])
    ne_enfant = _annee(((enfant or {}).get("naissance") or {}).get("date"))
    if mort and ((ne and mort - ne < 14) or (ne_enfant and mort < ne_enfant - 1)):
        return 0
    if n < 3:  # pas de jour identique : refuser deux dates complètes éloignées (frère du même prénom)
        for ev in ("naissance", "deces"):
            a, b = _jour(p[ev][0]), _jour((f.get(ev) or {}).get("date"))
            if a and b and abs((a - b).days) > 31:
                return 0
    return n


def _sexes(fiches: dict) -> dict[str, str]:
    c = defaultdict(Counter)
    for s, f in fiches.items():
        mots = L.norm(f.get("prenoms")).split()
        if mots and s > 1:
            c[mots[0]]["F" if s % 2 else "M"] += 1
    base = {**dict.fromkeys("jean pierre joseph louis francois jacques nicolas charles antoine paul henri".split(), "M"),
            **dict.fromkeys("marie jeanne anne catherine marguerite louise francoise cecile".split(), "F")}
    return {**{k: v.most_common(1)[0][0] for k, v in c.items() if len(v) == 1}, **base}


def parents(fe: Feuille, pos, sexes: dict) -> tuple[tuple | None, str]:
    """((père | None, mère | None, couple), "ok") ou (None, raison)."""
    enfant = fe.personnes[pos]
    ne = _annee(enfant["naissance"][0])
    groupes = fe.couples_au_dessus(pos)
    if not groupes:
        return None, ""

    def sexe(m):
        mots = L.norm(fe.personnes[m]["prenoms"]).split()
        return sexes.get(mots[0]) if mots else None

    def plausible(m, age_max):
        p = fe.personnes[m]
        n, d = _annee(p["naissance"][0]), _annee(p["deces"][0])
        return not (ne and n and not 14 <= ne - n <= age_max) and not (ne and d and not -1 <= d - ne <= 65)

    bons = {}
    for g in groupes:
        for m in g["membres"]:
            if _proche(fe.personnes[m]["nom"], enfant["nom"]) < 0.75:
                continue
            autres = [x for x in g["membres"] if x != m]
            if len(g["membres"]) == 1:
                if sexe(m) is None:
                    continue
                pere, mere = (m, None) if sexe(m) == "M" else (None, m)
            elif sexe(m) == "F" or sexe(autres[0]) == "M":
                continue
            else:
                pere, mere = m, autres[0]
            if (pere is None or plausible(pere, 70)) and (mere is None or plausible(mere, 52)):
                bons[(pere, mere)] = g
    if len(bons) != 1:
        return None, "plusieurs couples possibles" if bons else "aucun parent du même nom et d'âge plausible"
    (pere, mere), g = next(iter(bons.items()))
    return (pere, mere, g), "ok"


def _source(feuille: str, pos, couleur) -> dict:
    return {"type": "arbre", "niveau": "C", "depot": DEPOT, "cote": f"feuille {feuille}, case {_lettres(pos[1])}{pos[0]}",
            "note": f"validation de Laurent : {COULEURS.get(couleur, 'autre couleur')}"}


def _casse(nom: str) -> str:
    return re.sub(r"[A-Za-zÀ-ÿ]+", lambda m: m[0].capitalize(), nom)


def proposer(reg: B.Registre, classeur: dict[str, dict]) -> dict:
    """Ne modifie rien. {nouvelles: {sosa: libellé}, modifs: [format REGLES.md], doutes: [texte]}"""
    fiches = reg.fiches()
    feuilles = {n: Feuille(d) for n, d in classeur.items()}
    sexes = _sexes(fiches)
    coupes = {int(k) for k in reg.elagage.get("sans_excel", {})}  # réglage propre à l'Excel, indépendant de MyHeritage

    def exclu(s):
        return s in coupes or B.au_dessus(s, coupes)

    ancres: dict[int, list] = {}
    points: dict[int, int] = {}
    for s, f in sorted(fiches.items()):
        if exclu(s):
            continue
        c = [(n, k, pos) for k, fe in feuilles.items() for pos, p in fe.personnes.items()
             if (n := ancre(p, f, fiches.get(s // 2)))]
        if c:
            c.sort(key=lambda x: -x[0])
            points[s], ancres[s] = c[0][0], [(k, pos) for _, k, pos in c]

    nouvelles, doutes, unions = {}, [], {}
    par_case = defaultdict(list)
    for s, cases in ancres.items():
        par_case[cases[0]].append(s)
    for (k, pos), ss in par_case.items():  # une case ne peut désigner qu'un seul ancêtre
        for s in sorted(ss, key=lambda x: -points[x])[1:]:
            doutes.append(f"sosa {s} {fiches[s]['prenoms']} {fiches[s]['nom']} : sa case Excel ({k}, {_lettres(pos[1])}{pos[0]}) correspond mieux à un autre sosa ({', '.join(str(x) for x in ss if x != s)})")
            del ancres[s]
    file = sorted(ancres)
    for s in file:  # la file s'allonge pendant le parcours
        if exclu(2 * s):
            continue
        trouve, raisons = None, []
        for k, pos in ancres[s]:
            trouve, r = parents(feuilles[k], pos, sexes)
            if trouve:
                break
            raisons += [r] if r else []
        if not trouve:
            if raisons and 2 * s not in fiches and 2 * s + 1 not in fiches:
                doutes.append(f"sosa {s} {feuilles[k].personnes[pos]['brut']} ({k}, {_lettres(pos[1])}{pos[0]}) : {raisons[0]}")
            continue
        pere, mere, g = trouve
        reconnus = 0
        for t, m in ((2 * s, pere), (2 * s + 1, mere)):
            if not m:
                continue
            p, ex = feuilles[k].personnes[m], fiches.get(t)
            ou = f"({k}, {_lettres(m[1])}{m[0]})"
            if ex and (ex.get("nom") or ex.get("prenoms")):
                if t in ancres or (meme_nom(p, ex) and concordance(p, ex) is not None):
                    reconnus += 1
                    if t not in ancres:
                        ancres[t] = [(k, m)]
                        file.append(t)
                else:
                    def dates(x, y):
                        return f"° {x or '?'} † {y or '?'}"
                    doutes.append(f"sosa {t} : fiche « {ex.get('prenoms')} {ex.get('nom')} » {dates(*((ex.get(e) or {}).get('date') for e in ('naissance', 'deces')))}"
                                  f" ; Excel « {p['brut']} » {dates(p['naissance'][0], p['deces'][0])} {ou}")
                continue
            if ex or not (p["nom"] and p["prenoms"]):
                doutes.append(f"sosa {t} : Excel propose « {p['brut']} » {ou}, à trancher")
                continue
            double = next((x for x, f in fiches.items() if meme_nom(p, f) and (concordance(p, f) or 0) >= 3), None) \
                or next((x for x, v in nouvelles.items() if v == (k, m)), None)
            if double:
                doutes.append(f"sosa {t} : même personne que le sosa {double} ? « {p['brut']} » {ou}, pas de doublon créé")
                continue
            nouvelles[t] = (k, m)
            ancres[t] = [(k, m)]
            file.append(t)
            reconnus += 1
        if reconnus == 2:
            unions[2 * s] = (k, g, mere)

    modifs = []
    for s in sorted(ancres):
        k, pos = ancres[s][0]
        p, f, neuf = feuilles[k].personnes[pos], fiches.get(s), s in nouvelles
        src = _source(k, pos, p["couleur"])
        if neuf:
            modifs.append({"sosa": s, "personne": {"nom": _casse(p["nom"]), "prenoms": p["prenoms"], "sexe": "F" if s % 2 else "M"},
                           "note": f"Fiche créée d'après l'arbre Excel de Laurent Dupin, à vérifier par les actes. Case : « {p['brut']} »"})
            if p["metier"]:
                modifs[-1]["metiers"] = [p["metier"]]
        for ev in ("naissance", "deces"):
            m = _completer(s, f, ev, p[ev], src, rose=neuf and ev == "naissance")
            modifs += [m] if m else []
    for s, (k, g, mere) in sorted(unions.items()):
        d, l = g["union"] or (None, None)
        m = _completer(s, fiches.get(s), "mariage", (d, l), _source(k, mere, feuilles[k].personnes[mere]["couleur"]))
        if m:
            modifs.append(m)
        elif s in nouvelles or s + 1 in nouvelles:
            modifs.append({"sosa": s, "evenement": "mariage"})  # relie seulement les époux
        h, w = (feuilles[k].personnes[x] for x in (next(x for x in g["membres"] if x != mere), mere))
        if s + 1 in nouvelles and all(h[e][0] and h[e][0] == w[e][0] for e in ("naissance", "deces")):
            modifs.append({"sosa": s + 1, "note": "Attention : dans l'Excel, dates identiques à celles du mari, copier-coller probable"})
    return {"nouvelles": {s: f"{feuilles[k].personnes[pos]['brut']}" for s, (k, pos) in sorted(nouvelles.items())},
            "modifs": modifs, "doutes": doutes}


def _completer(sosa: int, f: dict | None, ev: str, valeur: tuple, src: dict, rose: bool = False) -> dict | None:
    """Remplit un événement manquant ; note l'écart d'un événement non vérifié ; ne touche pas au reste."""
    d, l = valeur
    e = (f or {}).get(ev) or {}
    statut = e.get("statut", "manquant")
    if statut == "manquant":
        if not (d or l or rose):
            return None
        return {"sosa": sosa, "evenement": ev, **({"date": d} if d else {}), **({"lieu": l} if l else {}), "source": src}
    if statut != "a_verifier" or not ((d and d != e.get("date")) or (l and not e.get("lieu_texte"))):
        return None
    note = f"Piste Excel ({src['cote']}), {ev} : {d or 'date ?'}, {l or 'lieu ?'}"
    return None if any(n.startswith(note) for n in f["notes"]) else {"sosa": sosa, "note": note}


def ecrire(reg: B.Registre, propositions: dict) -> int:
    from arbre import appliquer
    for m in propositions["modifs"]:
        appliquer(reg, m)
    return len(propositions["modifs"])
