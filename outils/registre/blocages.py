"""Où et pourquoi la recherche est bloquée : registre/blocages.json, écrit par `arbre.py blocage`.

  zones   blocage général d'un site, par département ou pays : vaut pour tous les actes manquants de la zone
  actes   blocage d'un acte précis ("105 naissance")

Pour un acte manquant, la raison retenue est, dans l'ordre : celle notée pour l'acte, une proposition en attente
(registre/propositions/), puis celle de la zone. Un acte trouvé n'est plus bloqué : rien à effacer à la main.
"""
from __future__ import annotations

import re

from registre import base as B

RAISONS = {
    "site": "Site inaccessible",
    "hors_ligne": "Pas en ligne",
    "lacune": "Registre perdu ou incomplet",
    "illisible": "Illisible",
    "reserve": "Trop récent ou accès réservé",
    "doute": "Acte trouvé, à trancher",
    "introuvable": "Cherché, pas trouvé",
}
EVS = ("naissance", "mariage", "deces")
TROUVE = ("verifie", "releve", "famille")


def lire(reg: B.Registre) -> dict:
    return {"zones": {}, "actes": {}, **(B.lire_json(reg.dossier / "blocages.json") or {})}


def _statut(f: dict, ev: str) -> str:
    return (f.get(ev) or {}).get("statut", "manquant")


def manquants(f: dict) -> list[str]:
    """Événements sans acte ni relevé. Le mariage est rangé chez le mari (sosa pair) ; le décès d'un vivant ne manque pas."""
    from registre.site import vivant
    return [ev for ev in EVS if not (ev == "mariage" and f["sosa"] % 2) and _statut(f, ev) not in TROUVE and not (ev == "deces" and vivant(f))]


def declarer(reg: B.Registre, sosa: int, ev: str, raison: str, detail: str, action: str = "", toi: bool = False, url: str = "") -> str:
    if ev == "mariage" and sosa > 1 and sosa % 2:
        sosa -= 1
    f = reg.fiche(sosa)
    if not f:
        raise ValueError(f"aucune fiche pour le sosa {sosa}")
    if ev not in EVS:
        raise ValueError(f"événement attendu : {', '.join(EVS)}")
    if ev not in manquants(f):
        raise ValueError(f"sosa {sosa} : {ev} pas un acte manquant (déjà trouvé, ou personne présumée vivante)")
    _verifier(raison, detail, url)
    d = lire(reg)
    d["actes"][f"{sosa} {ev}"] = _entree(raison, detail, action, toi, url)
    _ecrire(reg, d)
    return f"{sosa} {ev} : {RAISONS[raison]}"


def declarer_zone(reg: B.Registre, zone: str, raison: str, detail: str, action: str = "", toi: bool = False, url: str = "") -> str:
    if zone not in {x for l in reg.lieux.values() for x in (l.get("code_dep"), l.get("pays")) if x and x != "France"}:
        raise ValueError(f"zone inconnue : {zone} (code de département ou pays d'un lieu du registre)")
    _verifier(raison, detail, url)
    d = lire(reg)
    # `sauf` (années couvertes malgré tout par un index) se règle à la main dans le fichier : on le garde
    d["zones"][zone] = {**_entree(raison, detail, action, toi, url), **{k: v for k, v in d["zones"].get(zone, {}).items() if k == "sauf"}}
    _ecrire(reg, d)
    return f"zone {zone} : {RAISONS[raison]}"


def retirer(reg: B.Registre, clef: str) -> str:
    """`clef` : une zone (« 62 ») ou un acte (« 105 naissance »)."""
    d = lire(reg)
    if not (d["zones"].pop(clef, None) or d["actes"].pop(clef, None)):
        raise ValueError(f"aucun blocage noté : {clef}")
    _ecrire(reg, d)
    return f"débloqué : {clef}"


def _verifier(raison: str, detail: str, url: str) -> None:
    if raison not in RAISONS:
        raise ValueError(f"raison attendue : {', '.join(RAISONS)}")
    if not (detail or "").strip():
        raise ValueError("donner un détail (ce qui a été vérifié)")
    if raison == "site" and not url.startswith("https://"):
        raise ValueError("site bloqué : donner l'adresse exacte de la page où l'on voit le blocage (--url https://…)")


def _entree(raison, detail, action, toi, url="") -> dict:
    return {"raison": raison, "detail": detail.strip(), **({"action": action.strip()} if action else {}),
            **({"toi": True} if toi else {}), **({"url": url} if url else {}), "le": B.aujourdhui()}


def _ecrire(reg: B.Registre, d: dict) -> None:
    def rang(clef):
        s, _, ev = clef.partition(" ")
        return int(s), EVS.index(ev)
    fiches = reg.fiches()
    d["actes"] = {k: d["actes"][k] for k in sorted(d["actes"], key=rang)
                  if rang(k)[0] in fiches and k.split()[1] in manquants(fiches[rang(k)[0]])}  # les actes trouvés s'effacent
    B.ecrire_json(reg.dossier / "blocages.json", d)


# ====================================================================== lecture

def _annee(e) -> int | None:
    m = re.search(r"\d{4}", (e or {}).get("date") or "")
    return int(m.group()) if m else None


def _naissance(fiches: dict, s: int) -> int | None:
    """Année de naissance, estimée à 30 ans avant celle de l'enfant si elle est inconnue."""
    recul = 0
    while s >= 1:
        an = _annee((fiches.get(s) or {}).get("naissance"))
        if an:
            return an - recul
        s, recul = s // 2, recul + 30
    return None


def _lieu(reg: B.Registre, fiches: dict, s: int, ev: str) -> tuple[dict, bool]:
    """(lieu de l'acte, sûr ?) ; sans lieu connu : celui d'un autre événement de la personne, sinon de son enfant."""
    l = reg.lieu((fiches[s].get(ev) or {}).get("lieu"))
    if l:
        return l, True
    for f in (fiches[s], fiches.get(s // 2) or {}):
        for e in EVS:
            l = reg.lieu((f.get(e) or {}).get("lieu"))
            if l:
                return l, False
    return {}, False


def _propositions(reg: B.Registre) -> dict[str, dict]:
    out = {}
    for p in sorted((reg.dossier / "propositions").glob("*.json")):
        d = B.lire_json(p)
        for m in d if isinstance(d, list) else [d]:
            if m.get("evenement") in EVS and m.get("source"):
                out.setdefault(f"{m['sosa']} {m['evenement']}", {
                    "raison": "doute", "detail": f"Acte possible : {m.get('date') or 'date ?'}, {(m.get('lieu') or 'lieu ?').split(',')[0]}."
                    + (f" {m['note']}" if m.get("note") else ""),
                    "action": f"Dire si c'est la bonne personne (registre/propositions/{p.name})", "toi": True})
    return out


def analyser(reg: B.Registre) -> dict[int, dict[str, dict]]:
    """{sosa: {événement: {raison, detail, action?, toi?, le?, zone?, probable?}}} pour les actes manquants bloqués."""
    fiches, d, props = reg.fiches(), lire(reg), _propositions(reg)
    out: dict[int, dict] = {}
    for s, f in fiches.items():
        for ev in manquants(f):
            b = d["actes"].get(f"{s} {ev}") or props.get(f"{s} {ev}")
            if not b and s > 1:
                l, sur = _lieu(reg, fiches, s, ev)
                zone = next((z for z in (l.get("code_dep"), l.get("pays")) if z in d["zones"]), None)
                if zone:
                    z = d["zones"][zone]
                    couvert = z.get("sauf", {}).get(ev)
                    an = _annee(f.get(ev)) or (_naissance(fiches, s) if ev == "naissance" else None)
                    if not (couvert and an and couvert[0] <= an <= couvert[1]):
                        b = {k: v for k, v in z.items() if k != "sauf"} | {"zone": zone} | ({} if sur else {"probable": True})
            if b:
                out.setdefault(s, {})[ev] = b
    return out


def donnees(reg: B.Registre) -> dict:
    """Pour la vue Blocages. Un acte bloqué par une zone y renvoie, au lieu de répéter son détail."""
    zones = {z: {**{k: v for k, v in b.items() if k != "sauf"}, "nom": (reg.archives.get(z) or {}).get("nom", z) if z.isdigit() else z}
             for z, b in lire(reg)["zones"].items()}
    return {"raisons": RAISONS, "zones": zones,
            "manque": {s: m for s, f in reg.fiches().items() if (m := manquants(f))},
            "actes": {s: {ev: {k: b[k] for k in ("zone", "probable") if k in b} if "zone" in b else b for ev, b in evs.items()}
                      for s, evs in analyser(reg).items()}}


def resume(reg: B.Registre) -> list[str]:
    a = analyser(reg)
    total = sum(len(manquants(f)) for f in reg.fiches().values())
    compte = {r: 0 for r in RAISONS}
    for evs in a.values():
        for b in evs.values():
            compte[b["raison"]] += 1
    n = sum(compte.values())
    out = [f"{total} actes manquants : {n} bloqués, {total - n} pas encore cherchés ou en cours"]
    out += [f"  {RAISONS[r]:30} {k}" for r, k in compte.items() if k]
    out += [f"  zone {z} : {RAISONS[b['raison']]}, {b['detail']} ({b['le']})" for z, b in lire(reg)["zones"].items()]
    return out
