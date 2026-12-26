"""Prosapia (relevés belges, sud de Gand) : pages statiques, sans Chrome ni compte. Voir registre/sites/prosapia.md.

Usage :
  python3 outils/sources/prosapia.py famille 164251            parents, conjoints, dates et liens des relevés
  python3 outils/sources/prosapia.py acte 'Ra_ftxt_Meilegem8/tj1902.htm#j6' …    transcription d'un relevé (niveau B)

Une requête par seconde ; pages gardées dans .salve/prosapia/ pour ne pas les redemander.
"""
import html
import re
import sys
import time
from pathlib import Path

import requests

sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parents[1])]

import _mnesys as m  # noqa: E402
from salve import dossier  # noqa: E402

BASE = "https://www.prosapia.be/"


def page(p: str) -> str | None:
    f = dossier("prosapia") / p.replace("/", "_")
    if not f.exists():
        r = requests.get(BASE + p, headers={"User-Agent": m.UA}, timeout=25)
        time.sleep(1)
        if r.status_code != 200:
            return None
        f.write_bytes(r.content)
    return f.read_bytes().decode("windows-1252", "replace")


def texte(h: str) -> str:
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", h))).strip()


def bloc(p: str, ancre: str) -> str | None:
    """Morceau de page entre une ancre et la suivante."""
    h = page(p) or ""
    a = re.search(r'<a name="?%s"?[ >]' % re.escape(ancre), h, re.I)
    if not a:
        return None
    b = re.search(r'<a name="?', h[a.end():], re.I)
    return h[a.start():a.end() + (b.start() if b else 6000)]


def famille(n: int) -> dict:
    h = page(f"Ra_famview8/s{n // 20}.htm") or ""
    i = h.find(f'<a name="p{n}"')
    if i < 0:
        return {}
    f = re.search(r'<a name="p(?!%d\D|%d[vm])\d+"' % (n, n), h[i + 10:])
    b, d = h[i:i + 10 + (f.start() if f else 6000)], {}
    for k, nom in (("v", "père"), ("m", "mère")):
        x = re.search(rf'id="tp{n}{k}">(.*?)</a>', b)
        if x:
            q = re.search(r'dispFv\((\d+)\)">(.*)', x[1])
            d[nom] = (int(q[1]), html.unescape(q[2])) if q else texte(x[1])
    t = re.search(r'<table class="classb" border=1>(.*?)Stats', b, re.S)
    for s, c in re.findall(r"<tr><td>(°|\+)<td>(.*?)(?=<tr)", t[1], re.S) if t else []:
        d[{"°": "naissance", "+": "décès"}[s]] = (texte(c.replace("<td>", " ")), re.findall(r"dispImg\('([^']+)'", c))
    d["conjoints"] = [(int(a), html.unescape(nm), texte(x), re.findall(r"dispImg\('([^']+)'", x)) for a, nm, x in re.findall(
        r'<li><a class="classp" onclick="parent.frames\[0\].dispFv\((\d+)\)">([^<]*)</a>(?:(?!<li>|<ol).)*?<br>X\((.*?)\)\n?', b, re.S)]
    return d


if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) < 2 or a[0] not in ("famille", "acte"):
        sys.exit(__doc__)
    for x in a[1:]:
        if a[0] == "famille":
            print(x, "|", " ; ".join(f"{k} : {v}" for k, v in famille(int(x)).items()) or "introuvable")
        else:
            print(f"## {x}\n{texte(bloc(*x.split('#')) or 'introuvable')[:1500]}")
