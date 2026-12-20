"""Noms, prénoms, années et lieux : normalisation et comparaisons tolérantes."""
from __future__ import annotations

import re
import unicodedata
from difflib import SequenceMatcher

PARTICULES = {"de", "del", "della", "di", "da", "van", "von", "der", "den", "le", "la", "du", "des", "ten", "ter", "vande", "vanden", "vander"}
MOTS_VIDES = {"de", "la", "le", "les", "du", "des", "sur", "sous", "en", "et", "canton", "france", "arrondissement",
              "departement", "province", "commune", "paroisse", "parrocchia", "di", "san", "santa", "saint", "sainte",
              "st", "ste", "s", "en", "grand", "est", "nord", "aisne", "marne", "doubs", "belgique", "italia", "italie"}


def norm(t: str | None) -> str:
    if not t:
        return ""
    t = unicodedata.normalize("NFKD", str(t))
    t = "".join(c for c in t if not unicodedata.combining(c)).lower()
    t = re.sub(r"\[\?\]|\(\?\)", " ", t)
    return " ".join(re.sub(r"[^a-z0-9]+", " ", t).split())


def annee(date) -> int | None:
    if isinstance(date, int):
        return date
    m = re.search(r"\b(1[0-9]{3}|20[0-9]{2})\b", str(date or ""))
    return int(m.group(1)) if m else None


def sim_nom(a: str | None, b: str | None) -> float:
    """Similarité de deux noms de famille (0 à 1), tolérante aux graphies (Lassaux/Lassaut, Trojer/Troier)."""
    a, b = norm(a).replace(" ", ""), norm(b).replace(" ", "")
    if not a or not b:
        return 0.0
    if a == b:
        return 1.0
    return SequenceMatcher(None, a, b).ratio()


def score_prenoms(a: str | None, b: str | None) -> int:
    """4 : prénoms identiques (au moins deux) ; 3 : même premier prénom et l'un inclus dans l'autre ; 2 : un prénom commun ; 0 : aucun ; -1 : inconnu."""
    ta, tb = norm(a).split(), norm(b).split()
    if not ta or not tb:
        return -1
    sa, sb = set(ta), set(tb)
    if sa == sb and len(sa) >= 2:
        return 4
    if (ta[0] == tb[0] or ta[0] in sb or tb[0] in sa) and (sa <= sb or sb <= sa):
        return 3
    if sa & sb:
        return 2
    # graphies voisines (Herminie / Erminie, Joseph / Josef)
    if any(SequenceMatcher(None, x, y).ratio() >= 0.85 for x in ta for y in tb):
        return 2
    return 0


def meme_personne_nommee(a: dict | None, b: dict | None) -> bool:
    """Deux mentions {nom, prenoms} désignent-elles probablement la même personne ?"""
    if not a or not b:
        return False
    return sim_nom(a.get("nom"), b.get("nom")) >= 0.8 and score_prenoms(a.get("prenoms"), b.get("prenoms")) >= 2


def separer_nom_complet(complet: str, nom_connu: str | None = None) -> tuple[str, str]:
    """« Hortentia De Groote » -> ("De Groote", "Hortentia"). « DUPIN, Paul » -> ("DUPIN", "Paul")."""
    complet = " ".join((complet or "").split())
    if "," in complet:
        nom, prenoms = complet.split(",", 1)
        return nom.strip(), prenoms.strip()
    mots = complet.split()
    if nom_connu:
        n = norm(nom_connu).split()
        if n and [norm(m) for m in mots[-len(n):]] == n:
            return " ".join(mots[-len(n):]), " ".join(mots[:-len(n)])
    if len(mots) <= 1:
        return complet, ""
    i = len(mots) - 1
    while i > 0 and norm(mots[i - 1]) in PARTICULES:
        i -= 1
    return " ".join(mots[i:]), " ".join(mots[:i])


def mots_lieu(lieu: str | None) -> set[str]:
    return {m for m in norm(lieu).split() if len(m) > 2 and m not in MOTS_VIDES and not m.isdigit()}


PAYS = {
    "IT": ("trent", "rovereto", "italie", "italia", "tirol", "tyrol", "serrada", "sacco", "trambileno", "vallarsa",
           "folgaria", "terragnolo", "lavarone"),
    "BE": ("belgique", "belgie", "belgium", "gent", "gand", "brux", "bruss", "gentbrugge", "zwalm", "anvers",
           "antwerp", "liege", "namur", "hainaut", "flandre", "vlaanderen", "dikkelvenne", "meilegem", "saint josse"),
    "CH": ("suisse", "schweiz", "berne", "bern", "neuchatel", "villeret", "sonvilier", "saint imier", "jura bernois"),
}


def pays_de(*lieux: str | None) -> str | None:
    for lieu in lieux:
        n = norm(lieu)
        if not n:
            continue
        for code, marques in PAYS.items():
            if any(m in n for m in marques):
                return code
        if "france" in n or re.search(r"\b(marne|aisne|doubs|nord|ardennes|pas de calais|jura)\b", n):
            return "FR"
    return None
