"""Recherche dans les sites d'archives à plateforme « search/form » (AD59, AD25…).

Lecture seule, sans compte. Les images elles-mêmes passent par une visionneuse
JavaScript (Chrome) : ce module ne fait que trouver les registres et leurs ark.
"""
import html
import re
import time
import urllib.parse

import requests

UA = "Mozilla/5.0 (X11; Linux x86_64) recherche-genealogique-lecture-seule"
_dernier = [0.0]


def _get(url, params=None, pause=1.0):
    attente = pause - (time.time() - _dernier[0])
    if attente > 0:
        time.sleep(attente)
    r = requests.get(url, params=params, headers={"User-Agent": UA}, timeout=30)
    _dernier[0] = time.time()
    r.raise_for_status()
    return r.text


def _nettoie(s):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", s))).strip()


def analyse_resultats(page_html, base):
    """Extrait les registres d'une page de résultats (mode liste)."""
    sortie = []
    for bloc in page_html.split('<li class="element-list">')[1:]:
        m_ark = re.search(r'href="(?:https://[^/"]+)?(/ark:/[^"/]+/[^"/]+)(/[0-9a-f-]{36})?"', bloc)
        m_media = re.search(r'href="(/ark:/[^"]+/[0-9a-f-]{36})"', bloc)
        m_titre = re.search(r"<h2>(.*?)</h2>", bloc, re.S)
        m_date = re.search(r"<h3>Date</h3>\s*<p[^>]*>(.*?)</p>", bloc, re.S)
        m_cote = re.search(r"<h3>Cote</h3>\s*<p[^>]*>(.*?)</p>", bloc, re.S)
        m_ctx = re.search(r'<ul class="context.*?</ul>', bloc, re.S)
        m_nb = re.search(r"(\d+)\s*medias?", bloc)
        if not m_ark:
            continue
        ark = m_ark.group(1)
        sortie.append({
            "titre": _nettoie(m_titre.group(1)) if m_titre else "",
            "date": _nettoie(m_date.group(1)) if m_date else "",
            "cote": _nettoie(m_cote.group(1)) if m_cote else "",
            "contexte": [_nettoie(x) for x in re.findall(r"<li>(.*?)</li>", m_ctx.group(0), re.S)] if m_ctx else [],
            "ark": base + ark,
            "visionneuse": base + m_media.group(1) if m_media else None,
            "vues": int(m_nb.group(1)) if m_nb else None,
        })
    return sortie


def chercher(base, form, commune, annee=None, filtres=None, pages=3):
    """Registres d'une commune (valeur exacte du champ, ex. 'HAYNECOURT' ou 'Charquemont')."""
    params = {"formUuid": form, "sort": "date_asc", "mode": "list",
              "0-controlledAccessGeographicName[]": commune}
    if annee:
        params["2-date"] = annee
    params.update(filtres or {})
    tout = []
    for p in range(1, pages + 1):
        params["page"] = p
        res = analyse_resultats(_get(base + "/search/results", params), base)
        tout += res
        if len(res) < 20:
            break
    return tout


def affiche(res):
    for r in res:
        print(f"{r['titre']} | {r['date']} | {r['cote'] or '-'} | {r['vues']} vues\n  {r['visionneuse'] or r['ark']}")
