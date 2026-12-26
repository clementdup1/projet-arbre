"""Registres du Doubs sans Chrome : télécharge des vues, en fait des planches lisibles, et zoome dessus.

  python3 outils/salve/planches_ad25.py [cols=2] [w=1000] ARK:v1,v2[:g|d|t][:haut-bas] …
        planches ; g = page gauche, d = droite, t = tout ; haut-bas en % de la hauteur
  python3 outils/salve/planches_ad25.py zoom NOM ARK:VUE:x0-x1:y0-y1 …
        agrandit des zones (en % de la double page) dans .salve/images/NOM.jpg

Affiche le chemin de chaque image, à ouvrir avec Read. Une requête par seconde. Un seul lancement à la fois : deux en
même temps font couper la connexion par le site, donc un verrou fait attendre le second.
"""
import fcntl
import json
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import requests
from PIL import Image, ImageDraw, ImageFont

sys.path[:0] = [str(Path(__file__).resolve().parents[1]), str(Path(__file__).resolve().parents[1] / "sources")]

import ad25  # noqa: E402
from salve import dossier  # noqa: E402

IMAGES = dossier("images")


class Site:
    def __init__(self):
        self.s = requests.Session()
        self.s.headers["User-Agent"] = ad25.m.UA
        self.depart, self.liste, self.dernier = threading.Lock(), threading.Lock(), 0.0

    def get(self, url, **k):
        for essai in (1, 2):
            with self.depart:
                time.sleep(max(0, self.dernier + 1 - time.time()))
                self.dernier = time.time()
            r = self.s.get(url, timeout=50, **k)
            if r.status_code < 500 or essai == 2:
                break
            time.sleep(6)
        r.raise_for_status()
        return r

    def vues(self, ark) -> list[str]:
        """uuid de chaque vue ; un registre en plusieurs lots (manifeste « Collection ») est mis bout à bout."""
        with self.liste:
            f = IMAGES / f"vues_{ark}.json"
            if not f.exists():
                p = f"/ark:/{ad25.NAAN}/{ark}/"
                j = self.get(f"{ad25.BASE}/iiif{p}manifest.json").json()
                its = j["items"]
                if j.get("type") == "Collection":
                    its = [c for g in its for c in self.get(g["id"]).json()["items"]]
                ids = [i["id"].split(p)[1].split("/") for i in its]
                f.write_text(json.dumps([next((x for x in q if len(x) == 36), q[0]) for q in ids]))
            return json.loads(f.read_text())

    def image(self, ark, v):
        f = IMAGES / f"{ark}_{v}.jpg"
        if f.exists():
            return
        u = self.vues(ark)[v - 1]
        ref = f"{ad25.BASE}/ark:/{ad25.NAAN}/{ark}/{u}"
        r = self.get(f"{ad25.BASE}/images/{u}.jpg", headers={"Referer": ref})
        if "image" not in r.headers.get("content-type", ""):
            raise RuntimeError("la réponse n'est pas une image")
        f.with_name(f.name + ".url").write_text(ref)
        f.write_bytes(r.content)


def planche(ark, vues, page, hb, cols, w) -> str:
    h, b = (float(x) / 100 for x in hb.split("-"))
    x0, x1 = {"g": (0, .52), "d": (.48, 1), "t": (0, 1)}[page]
    tuiles = []
    for v in vues:
        f = IMAGES / f"{ark}_{v}.jpg"
        if not f.exists():
            continue
        im = Image.open(f).convert("RGB")
        im = im.crop((int(im.width * x0), int(im.height * h), int(im.width * x1), int(im.height * b)))
        im = im.resize((w, int(im.height * w / im.width)))
        d = ImageDraw.Draw(im)
        d.rectangle((0, 0, 70, 24), fill="red")
        d.text((4, 2), str(v), fill="white", font=ImageFont.load_default(20))
        tuiles.append(im)
    if not tuiles:
        return f"{ark} : aucune image"
    c = min(cols, len(tuiles))
    haut = max(i.height for i in tuiles)
    m = Image.new("RGB", (w * c, haut * -(-len(tuiles) // c)))
    for i, im in enumerate(tuiles):
        m.paste(im, ((i % c) * w, (i // c) * haut))
    o = IMAGES / f"p_{ark}_{vues[0]}_{vues[-1]}_{page}{hb}.jpg"
    m.save(o, quality=80)
    return f"{o} {m.size}"


def zoom(nom, zones, w=1200) -> str:
    tuiles = []
    for z in zones:
        ark, v, x, y = z.split(":")
        im = Image.open(IMAGES / f"{ark}_{v}.jpg").convert("RGB")
        (x0, x1), (y0, y1) = ([float(i) / 100 for i in k.split("-")] for k in (x, y))
        im = im.crop((int(x0 * im.width), int(y0 * im.height), int(x1 * im.width), int(y1 * im.height)))
        tuiles.append(im.resize((w, int(im.height * w / im.width))))
    m, y = Image.new("RGB", (w, sum(i.height + 12 for i in tuiles)), "red"), 0
    for i in tuiles:
        m.paste(i, (0, y))
        y += i.height + 12
    o = IMAGES / f"{nom}.jpg"
    m.save(o, quality=80)
    return f"{o} {m.size}"


def demande(a: str) -> tuple:
    q = a.split(":")
    page = next((x for x in q[2:] if x in ("g", "d", "t")), "t")
    return q[0], [int(x) for x in q[1].split(",")], page, next((x for x in q[2:] if "-" in x), "0-100")


def main(argv):
    if not argv or argv[0] in ("-h", "--help"):
        sys.exit(__doc__)
    if argv[0] == "zoom":
        print(zoom(argv[1], argv[2:]))
        return
    opts = dict(a.split("=") for a in argv if "=" in a)
    jobs = [demande(a) for a in argv if "=" not in a]
    with open(IMAGES / ".verrou", "w") as verrou:
        fcntl.flock(verrou, fcntl.LOCK_EX)
        site = Site()
        absentes = [(j[0], v) for j in jobs for v in j[1] if not (IMAGES / f"{j[0]}_{v}.jpg").exists()]
        if absentes:
            site.get(f"{ad25.BASE}/ark:/{ad25.NAAN}/{absentes[0][0]}")  # pose le cookie de session
        with ThreadPoolExecutor(2) as ex:
            suivi = [(j, [(v, ex.submit(site.image, j[0], v)) for v in j[1]]) for j in jobs]
            for (ark, vues, page, hb), fs in suivi:
                for v, f in fs:
                    try:
                        f.result()
                    except Exception as e:  # noqa: BLE001 : une vue ratée n'arrête pas les autres
                        print("ÉCHEC", ark, v, str(e)[:120], flush=True)
                print(planche(ark, vues, page, hb, int(opts.get("cols", 2)), int(opts.get("w", 1000))), flush=True)


if __name__ == "__main__":
    main(sys.argv[1:])
