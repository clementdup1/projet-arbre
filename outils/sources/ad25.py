"""AD25 (Archives départementales du Doubs) : état civil et registres paroissiaux numérisés.

Usage :
  python3 outils/sources/ad25.py COMMUNE                 registres d'une commune (casse « Titre », ex. Charquemont)
  python3 outils/sources/ad25.py vues ARK                nombre de vues + uuid de quelques vues (ARK = 8c2b1fv0k6nj)
  python3 outils/sources/ad25.py image ARK VUE SORTIE.jpg [--max PX]
        télécharge la vue n° VUE (numéro « Média n / total » de la visionneuse, à partir de 1)
        et affiche l'URL de citation. --max réduit le plus grand côté (Pillow requis).

Images : sans Chrome. Il faut un cookie de session (GET préalable sur la page du registre)
et l'en-tête Referer = URL de la vue ; sinon 403. Lecture seule, une requête par seconde.
Écrire les images hors du dépôt (ex. /tmp) : elles ne sont pas conservées.
"""
import os
import sys
import time

import requests

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _mnesys as m  # noqa: E402

BASE = "https://archives.doubs.fr"
FORM_ETAT_CIVIL = "4d44dde5-4523-4384-a2da-c1169870f1b2"
NAAN = "25993"


def registres(commune):
    return m.chercher(BASE, FORM_ETAT_CIVIL, commune)


def _nom_ark(ark):
    """Accepte 8c2b1fv0k6nj, /ark:/25993/8c2b1fv0k6nj ou l'URL complète ; renvoie le nom court."""
    ark = ark.rstrip("/")
    if "/ark:/" in ark:
        ark = ark.split("/ark:/", 1)[1].split("/")[1]
    return ark


class Session:
    """Session HTTP avec cookie, pause entre requêtes et User-Agent générique."""

    def __init__(self, pause=1.0):
        self.s = requests.Session()
        self.s.headers["User-Agent"] = m.UA
        self.pause = pause
        self._dernier = 0.0
        self._cookie_pour = set()

    def get(self, url, **kw):
        attente = self.pause - (time.time() - self._dernier)
        if attente > 0:
            time.sleep(attente)
        r = self.s.get(url, timeout=60, **kw)
        self._dernier = time.time()
        return r

    def ouvre_registre(self, ark):
        """GET de la page du registre : pose le cookie de session."""
        if ark not in self._cookie_pour:
            self.get(f"{BASE}/ark:/{NAAN}/{ark}").raise_for_status()
            self._cookie_pour.add(ark)

    def uuids(self, ark):
        """Liste des uuid de média du registre : l'élément n-1 est la vue n de la visionneuse."""
        r = self.get(f"{BASE}/iiif/ark:/{NAAN}/{ark}/manifest.json")
        r.raise_for_status()
        return [it["id"].split("/ark:/%s/%s/" % (NAAN, ark))[1].split("/")[0] for it in r.json()["items"]]

    def api_visionneuse(self, ark, uuid):
        """Réponse JSON de /visualizer/api (compteurs, position de la vue, URL des médias voisins)."""
        r = self.get(f"{BASE}/visualizer/api", params={"naan": NAAN, "arkName": ark, "uuid": uuid})
        r.raise_for_status()
        return r.json()

    def image(self, ark, vue, sortie, max_px=None):
        """Télécharge la vue `vue` (1 = premier média) dans `sortie`. Renvoie l'URL de citation."""
        ark = _nom_ark(ark)
        ids = self.uuids(ark)
        if not 1 <= vue <= len(ids):
            raise ValueError(f"vue {vue} hors du registre ({len(ids)} vues)")
        uuid = ids[vue - 1]
        url_vue = f"{BASE}/ark:/{NAAN}/{ark}/{uuid}"
        self.ouvre_registre(ark)
        r = self.get(f"{BASE}/images/{uuid}.jpg", headers={"Referer": url_vue})
        r.raise_for_status()
        if "image" not in r.headers.get("content-type", ""):
            raise RuntimeError("réponse non image : " + r.headers.get("content-type", "?"))
        with open(sortie, "wb") as f:
            f.write(r.content)
        if max_px:
            from PIL import Image
            im = Image.open(sortie)
            im.thumbnail((max_px, max_px))
            im.save(sortie, quality=90)
        return url_vue


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a:
        sys.exit(__doc__)
    if a[0] == "vues" and len(a) == 2:
        ark = _nom_ark(a[1])
        ids = Session().uuids(ark)
        print(f"{len(ids)} vues ; vue 1 = {ids[0]} ; dernière = {ids[-1]}")
    elif a[0] == "image" and len(a) >= 4:
        mx = int(a[a.index("--max") + 1]) if "--max" in a else None
        print(Session().image(a[1], int(a[2]), a[3], mx))
    else:
        m.affiche(registres(a[0]))
