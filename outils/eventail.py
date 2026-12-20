#!/usr/bin/env python3
"""Éventail interactif de l'arbre (terminal). Lancé par la commande `gedcom` sans argument.

Clic (ou flèches) : sélectionner · r : recentrer sur la personne · b : retour · 1-9 ou clic sur
une ligne de document : ouvrir le lien · q : quitter. Lit le registre (registre/personnes/). Gris : naissance non encore justifiée.
"""
import curses, json, math, subprocess, sys
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
TYPES = {  # type d'acte -> (lettre, couleur 256, libellé)
    "naissance": ("N", 46, "naissance"), "mariage": ("M", 207, "mariage"),
    "deces": ("D", 255, "décès"), "recensement": ("R", 226, "recensement"),
    "matricule": ("A", 51, "matricule"), "index": ("I", 214, "index"),
}
FONDS = [(17, 20), (52, 88), (22, 28), (58, 94), (53, 89), (23, 30), (94, 130), (60, 67)]  # deux teintes par branche
MARQUE = "●"


def charger():
    """Lit le registre (registre/personnes/*.json) et le présente comme l'ancien état (id S<sosa>)."""
    import sys as _s
    _s.path.insert(0, str(RACINE / "outils"))
    from registre import base as B
    fiches = B.Registre(RACINE).fiches()
    reg = B.Registre(RACINE)

    def branche(sosa):
        while sosa >= 16:
            sosa //= 2
        return fiches[sosa]["nom"] if sosa in fiches else "?"

    def ev(e):
        if not isinstance(e, dict) or "voir" in e:
            return None
        l = reg.lieu(e.get("lieu"))
        return {"date": e.get("date"), "lieu": l["commune"] if l else e.get("lieu_texte"), "sources": e.get("sources", [])}

    pers = {}
    for sosa, f in fiches.items():
        mar = f.get("mariage")
        if isinstance(mar, dict) and mar.get("voir"):
            mar = (fiches.get(mar["voir"]) or {}).get("mariage")
        docs = []
        for cle, e in (("naissance", f.get("naissance")), ("bapteme", f.get("bapteme")), ("mariage", mar),
                       ("deces", f.get("deces")), ("militaire", f.get("militaire"))):
            for src in (e or {}).get("sources", []) if isinstance(e, dict) else []:
                t = src.get("type_acte") or cle
                t = {"bapteme": "naissance", "militaire": "matricule"}.get(t, t)
                if src.get("niveau") == "B" and t not in ("matricule", "recensement"):
                    t = "index"
                docs.append({**src, "type_acte": t, "date": src.get("date") or (e or {}).get("date") or ""})
        for src in f.get("autres_sources", []):
            docs.append({**src, "type_acte": src.get("type_acte") or src.get("type") or "?"})
        prouve = (f.get("naissance") or {}).get("statut") in ("verifie", "releve")
        pers[f"S{sosa}"] = {
            "id": f"S{sosa}", "sosa": sosa, "nom": f.get("nom", ""), "prenoms": f.get("prenoms", ""),
            "statut": "prouve" if prouve else "acquis", "branche": branche(sosa),
            "pere": f"S{2 * sosa}" if 2 * sosa in fiches else None,
            "mere": f"S{2 * sosa + 1}" if 2 * sosa + 1 in fiches else None,
            "naissance": ev(f.get("naissance")), "deces": ev(f.get("deces")), "docs": docs,
        }
    return pers, {}


def docs_de(per, preuves):
    return per.get("docs", [])


def ouvrir(url):
    subprocess.Popen(["xdg-open", url], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


class App:
    def __init__(self, scr):
        self.scr, self.pers, self.preuves = scr, *charger()
        self.branches = sorted({v["branche"] for v in self.pers.values()})
        self.racine, self.pile, self.sel = "S1", [], "S1"
        self.paires, self.zones_docs = {}, []
        curses.curs_set(0); curses.start_color(); curses.use_default_colors()
        curses.mousemask(curses.ALL_MOUSE_EVENTS); curses.mouseinterval(0)
        self.pers_nom = lambda i: f'{self.pers[i]["prenoms"]} {self.pers[i]["nom"]}'

    def couleur(self, fg, bg):
        k = (fg, bg)
        if k not in self.paires:
            curses.init_pair(len(self.paires) + 1, fg, bg); self.paires[k] = len(self.paires) + 1
        return curses.color_pair(self.paires[k])

    def slots(self, gmax):
        """(génération, index) -> id de personne, depuis la racine."""
        m, niveau = {(0, 0): self.racine}, [self.racine]
        for g in range(1, gmax + 1):
            nxt = []
            for i, pid in enumerate(niveau):
                for j, cle in enumerate(("pere", "mere")):
                    q = self.pers[pid].get(cle) if pid else None
                    nxt.append(q if q in self.pers else None)
                    if nxt[-1]: m[(g, 2 * i + j)] = nxt[-1]
            niveau = nxt
        return m

    def fond(self, pid, g, i):
        if self.pers[pid]["statut"] != "prouve": return 236 + (g + i) % 2 * 3  # acquis (non prouvé) : gris
        return FONDS[self.branches.index(self.pers[pid]["branche"]) % len(FONDS)][(g + i) % 2]

    def dessiner(self):
        s = self.scr; s.erase()
        H, W = s.getmaxyx()
        bas = 11
        R = max(4, H - bas - 1)
        R = min(R, (W - 2) // 2)
        gmax = 6
        epaisseur = R / (gmax + 1)
        cx, cy = W // 2, R  # centre (colonne, ligne de base)
        m = self.slots(gmax)
        self.geo = (cx, cy, epaisseur, gmax, m)
        for row in range(0, cy + 1):
            for col in range(max(0, cx - 2 * R), min(W - 1, cx + 2 * R)):
                dx, dy = (col + .5 - cx) / 2, cy - (row + .5)
                if dy < 0: continue
                rho = math.hypot(dx, dy)
                if rho >= R: continue
                g = int(rho / epaisseur)
                f = (math.pi - math.atan2(dy, dx)) / math.pi
                i = min(int(f * 2 ** g), 2 ** g - 1)
                pid = m.get((g, i))
                if pid:
                    bg = self.fond(pid, g, i)
                    attr = self.couleur(250, bg) | (curses.A_REVERSE if pid == self.sel else 0)
                    ch = " "
                else:
                    attr, ch = self.couleur(238, 233), "·"
                try: s.addstr(row, col, ch, attr)
                except curses.error: pass
        # témoins lumineux : un point par type de document, le long de l'axe du secteur
        for (g, i), pid in m.items():
            types = []
            for d in docs_de(self.pers[pid], self.preuves):
                if d["type_acte"] in TYPES and d["type_acte"] not in types: types.append(d["type_acte"])
            if not types: continue
            th = (math.pi - (i + .5) / 2 ** g * math.pi)
            for k, t in enumerate(types):
                rho = (g + (k + .5) / len(types)) * epaisseur
                if g == 0: rho = epaisseur * (k + .5) / len(types) * .9
                col = int(round(cx + 2 * rho * math.cos(th))); row = int(cy - rho * math.sin(th))
                if not (0 <= row < H - 1 and 0 <= col < W - 1): continue
                bg = self.fond(pid, g, i)
                try: s.addstr(row, col, MARQUE, self.couleur(TYPES[t][1], bg) | curses.A_BOLD | (curses.A_REVERSE * 0))
                except curses.error: pass
        # légende
        for k, (t, (l, c, lib)) in enumerate(TYPES.items()):
            try:
                s.addstr(k, 1, MARQUE, self.couleur(c, -1) | curses.A_BOLD); s.addstr(k, 3, lib)
            except curses.error: pass
        for k, b in enumerate(self.branches):
            try: s.addstr(k, W - 14, f" {b[:12]:<12}", self.couleur(250, FONDS[k % len(FONDS)][0]))
            except curses.error: pass
        self.panneau(H - bas, W)
        s.refresh()

    def panneau(self, y0, W):
        s = self.scr; p = self.pers[self.sel]
        def ligne(y, txt, attr=0):
            try: s.addstr(y, 0, txt[:W - 1], attr)
            except curses.error: pass
        ligne(y0, "─" * (W - 1))
        ev = lambda e: " ".join(x for x in ((e or {}).get("date"), (e or {}).get("lieu")) if x)
        ligne(y0 + 1, f'{p["id"]}  {self.pers_nom(self.sel)}  (sosa {p["sosa"]}, {p["statut"]})', curses.A_BOLD)
        ligne(y0 + 2, f'° {ev(p["naissance"])}   † {ev(p["deces"])}')
        self.zones_docs = []
        docs = docs_de(p, self.preuves)
        if not docs: ligne(y0 + 3, "(aucun document)", curses.A_DIM)
        for n, d in enumerate(docs[:7]):
            y = y0 + 3 + n
            l, c, lib = TYPES.get(d["type_acte"], ("?", 250, d["type_acte"]))
            try: s.addstr(y, 0, f"{n + 1} "); s.addstr(y, 2, MARQUE, self.couleur(c, -1) | curses.A_BOLD)
            except curses.error: pass
            ligne_txt = f' {lib:<11} {d.get("date",""):<12} {d.get("depot","")}  {d.get("url") or "(pas de lien)"}'
            try: s.addstr(y, 3, ligne_txt[:W - 4])
            except curses.error: pass
            self.zones_docs.append((y, d.get("url")))
        if len(docs) > 7: ligne(y0 + 10, f"… {len(docs) - 7} autres", curses.A_DIM)

    def trouver(self, row, col):
        cx, cy, ep, gmax, m = self.geo
        dx, dy = (col + .5 - cx) / 2, cy - (row + .5)
        if dy < 0: return None
        rho = math.hypot(dx, dy); g = int(rho / ep)
        if g > gmax: return None
        f = (math.pi - math.atan2(dy, dx)) / math.pi
        return m.get((g, min(int(f * 2 ** g), 2 ** g - 1)))

    def voisin(self, touche):
        p = self.pers[self.sel]
        if touche == curses.KEY_UP: return p.get("pere") or p.get("mere")
        if touche == curses.KEY_LEFT: return p.get("pere")
        if touche == curses.KEY_RIGHT: return p.get("mere")
        if touche == curses.KEY_DOWN:  # revient vers l'enfant visible
            for pid in self.pers:
                if self.sel in (self.pers[pid].get("pere"), self.pers[pid].get("mere")) and pid in self.geo[4].values():
                    return pid
        return None

    def boucle(self):
        while True:
            self.dessiner()
            k = self.scr.getch()
            if k in (ord("q"), 27): return
            if k == curses.KEY_MOUSE:
                try: _, col, row, _, etat = curses.getmouse()
                except curses.error: continue
                if etat & (curses.BUTTON1_CLICKED | curses.BUTTON1_PRESSED):
                    for y, url in self.zones_docs:
                        if row == y and url: ouvrir(url); break
                    else:
                        pid = self.trouver(row, col)
                        if pid: self.sel = pid
            elif k in (ord("r"), ord("\n")) and self.sel != self.racine:
                self.pile.append(self.racine); self.racine = self.sel
            elif k in (ord("b"), curses.KEY_BACKSPACE, 127) and self.pile:
                self.racine = self.pile.pop(); self.sel = self.racine
            elif k in (curses.KEY_UP, curses.KEY_DOWN, curses.KEY_LEFT, curses.KEY_RIGHT):
                n = self.voisin(k)
                if n in self.pers: self.sel = n
            elif ord("1") <= k <= ord("9"):
                n = k - ord("1")
                if n < len(self.zones_docs) and self.zones_docs[n][1]: ouvrir(self.zones_docs[n][1])


def main():
    curses.wrapper(lambda scr: App(scr).boucle())


if __name__ == "__main__":
    main()
