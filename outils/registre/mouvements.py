"""Où vivaient les ancêtres et par où la famille est passée : données de la carte animée (arbre/carte.html).

Chaque personne est placée au mieux de ce qu'on sait (acte vu ou relevé d'abord, sinon source familiale ou piste non prouvée),
et reliée au lieu de son enfant ; ses propres déplacements (naissance, mariage, décès) sont tracés aussi. Si une personne n'a aucun lieu, le trait passe à la génération suivante : la carte
converge donc toujours vers Clément. Tout ce qui n'est pas prouvé par un acte est marqué comme tel.
"""
from __future__ import annotations

import re

from registre import base as B
from registre import croisements as C
from registre import lieux as L

EVS = ("naissance", "mariage", "deces")
PROUVE = ("verifie", "releve")
ORDRE = {"verifie": 0, "releve": 0, "famille": 1, "arbre": 2, "a_verifier": 2}


def annee(d) -> int | None:
    m = re.search(r"\d{4}", d or "")
    return int(m.group()) if m else None


def _evenement(fiches, sosa, ev):
    e = (fiches.get(sosa) or {}).get(ev)
    if ev == "mariage" and isinstance(e, dict) and e.get("voir"):
        e = (fiches.get(e["voir"]) or {}).get("mariage")
    elif ev == "mariage" and not e and sosa > 1 and sosa % 2:
        e = (fiches.get(sosa - 1) or {}).get("mariage")
    return e if isinstance(e, dict) else None


def lieux_carte(reg: B.Registre) -> set[str]:
    """Lieux à placer sur la carte, prouvés ou non."""
    f = reg.fiches()
    return {e["lieu"] for s in f for ev in EVS if (e := _evenement(f, s, ev)) and e.get("lieu")}


def donnees(reg: B.Registre) -> dict:
    fiches = reg.fiches()
    dec = [(d["a"], d["b"]) for d in C.declares(reg) if d["statut"] == "prouve" and d["a"] in fiches and d["b"] in fiches]
    idem = C.memes(dec, fiches)

    # années de vie, estimées quand il le faut (mariage à 25 ans, 30 ans par génération, mort à 65 ans)
    vie = {}
    for s in sorted(fiches):
        n, m, d = (annee((_evenement(fiches, s, ev) or {}).get("date")) for ev in EVS)
        n_est = n is None
        if n is None:
            enfant = vie.get(s // 2)
            n = m - 25 if m else (enfant["n"] - 30 if enfant else (d - 65 if d else 2000))
            if d and n > d:
                n = d - 65
        d_est = d is None
        if d is None:
            d = None if n > 1920 else max(n + 65, m or 0)
        vie[s] = {"n": n, "ne": n_est, "d": d, "de": d_est}

    gens, base = {}, {}
    for s, f in sorted(fiches.items()):
        if idem.get(s, s) != s:
            continue  # même personne qu'un sosa plus petit : comptée une fois
        evs = []
        for ev in EVS:
            e = _evenement(fiches, s, ev)
            l = reg.lieu((e or {}).get("lieu"))
            if not l or not l.get("geo"):
                continue
            evs.append({"ev": ev, "lieu": l["id"], "date": e.get("date"), "statut": e["statut"], "ok": e["statut"] in PROUVE,
                        "an": annee(e.get("date")) or {"naissance": vie[s]["n"], "mariage": vie[s]["n"] + 25}.get(ev) or vie[s]["d"]})
        if evs:
            # une piste non prouvée ne sert que si aucun acte ne place la personne
            choix = min(evs, key=lambda e: (ORDRE.get(e["statut"], 3), EVS.index(e["ev"])))
            base[s] = {"lieu": choix["lieu"], "ok": choix["ok"]}
        gens[s] = {"nom": f"{f.get('prenoms', '')} {f.get('nom', '')}".strip(), "court": f.get("nom") or "?",
                   "gen": f["generation"], "br": s >> max(0, s.bit_length() - 4) if s > 7 else 0, "evs": evs, **vie[s]}

    liens, vus = [], set()
    for s in sorted(fiches):
        p = idem.get(s, s)
        if s == 1 or p not in base:
            continue
        c, saut = s // 2, 0
        while c > 1 and idem.get(c, c) not in base:
            c, saut = c // 2, saut + 1
        e = idem.get(c, c)
        if e not in base or (p, e) in vus:
            continue
        vus.add((p, e))
        t1 = gens[e]["n"]
        liens.append({"p": p, "e": e, "de": base[p]["lieu"], "vers": base[e]["lieu"], "t0": max(t1 - 40, min(gens[p]["n"], t1 - 8)), "t1": t1,
                      "ok": base[p]["ok"] and base[e]["ok"] and not saut, "saut": saut})

    # déplacements au cours d'une vie : naissance → mariage → décès
    for s, g in gens.items():
        evs = sorted(g["evs"], key=lambda e: e["an"])
        for a, b in zip(evs, evs[1:]):
            if a["lieu"] != b["lieu"]:
                liens.append({"p": s, "e": s, "de": a["lieu"], "vers": b["lieu"], "t0": min(a["an"], b["an"] - 5), "t1": b["an"],
                              "ok": a["ok"] and b["ok"], "saut": 0, "vie": [a["ev"], b["ev"]]})

    utiles = {e["lieu"] for g in gens.values() for e in g["evs"]}
    lieux = {i: {"nom": L.libelle(reg.lieu(i)), "geo": reg.lieu(i)["geo"]} for i in sorted(utiles)}
    manquants = sorted(L.libelle(reg.lieu(i)) for i in lieux_carte(reg) if not (reg.lieu(i) or {}).get("geo"))
    branches = {s: (fiches.get(s) or {}).get("nom") or "?" for s in range(4, 16) if s in fiches}
    return {"gens": gens, "liens": liens, "lieux": lieux, "manquants": manquants, "branches": branches,
            "base": {s: b["lieu"] for s, b in base.items()}}


def composantes(d: dict) -> int:
    """Nombre de groupes de lieux non reliés entre eux (1 = tout converge)."""
    chef = {i: i for i in d["lieux"]}

    def t(x):
        while chef[x] != x:
            x = chef[x]
        return x
    for l in d["liens"]:
        chef[t(l["de"])] = t(l["vers"])
    return len({t(i) for i in chef})
