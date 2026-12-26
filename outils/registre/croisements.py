"""Croisements de branches (implexe) : ancêtres présents à plusieurs numéros sosa, et couples apparentés qui en résultent.

registre/croisements.json : [{"a": 306, "b": 310, "statut": "prouve" | "probable", "raison": "…"}]
Seules les paires les plus proches de Clément sont à déclarer : leurs propres ascendants suivent tout seuls.
Une ressemblance de noms non déclarée (même époux, même épouse) est seulement signalée comme « possible ».
"""
from __future__ import annotations

from collections import defaultdict

from registre import base as B
from registre import lieux as L

STATUTS = ("prouve", "probable", "possible")


def declares(reg: B.Registre) -> list[dict]:
    return B.lire_json(reg.dossier / "croisements.json", [])


def declarer(reg: B.Registre, a: int, b: int, statut: str = "prouve", raison: str = "", retirer: bool = False) -> str:
    a, b = sorted((int(a), int(b)))
    fa, fb = reg.fiche(a), reg.fiche(b)
    if a == b or not fa or not fb:
        raise ValueError(f"il faut deux fiches existantes et différentes : {a}, {b}")
    if fa.get("sexe") != fb.get("sexe"):
        raise ValueError(f"{a} et {b} ne sont pas du même sexe")
    if statut not in ("prouve", "probable"):
        raise ValueError("statut : prouve ou probable")
    liste = [x for x in declares(reg) if (x["a"], x["b"]) != (a, b)]
    if not retirer:
        liste.append({"a": a, "b": b, "statut": statut, "raison": raison})
    B.ecrire_json(reg.dossier / "croisements.json", sorted(liste, key=lambda x: (x["a"], x["b"])))
    return f"{a} = {b} : " + ("retiré" if retirer else statut)


def possibles(fiches: dict[int, dict]) -> list[tuple[int, int]]:
    """Couples portant les mêmes noms à deux endroits de l'arbre (à vérifier, jamais une preuve)."""
    def clef(f):
        return L.norm(f.get("nom") or ""), L.norm((f.get("prenoms") or "").split(" ")[0])
    g = defaultdict(list)
    for s, f in sorted(fiches.items()):
        e = fiches.get(s + 1)
        if s > 1 and s % 2 == 0 and e and all(clef(f)) and all(clef(e)):
            g[clef(f) + clef(e)].append(s)
    return [(v[0] + k, x + k) for v in g.values() for x in v[1:] for k in (0, 1)]


def memes(paires, sosas) -> dict[int, int]:
    """sosa → plus petit sosa de la même personne, ascendants compris (père de l'un = père de l'autre)."""
    chef: dict[int, int] = {}

    def trouver(x):
        while chef.get(x, x) != x:
            x = chef[x]
        return x

    maxi = max(sosas, default=1)
    pile = list(paires)
    while pile:
        a, b = pile.pop()
        ra, rb = trouver(a), trouver(b)
        if ra != rb:
            chef[max(ra, rb)] = min(ra, rb)
        for k in (0, 1):
            pa, pb = 2 * a + k, 2 * b + k
            if min(pa, pb) <= maxi and trouver(pa) != trouver(pb):
                pile.append((pa, pb))
    return {s: trouver(s) for s in set(sosas) | set(chef)}


def _parents(fiches, idem) -> dict[int, list[int]]:
    """Personne → ses parents, en réunissant ce que disent ses différentes fiches. Valeurs : sosa du père, de la mère."""
    out: dict[int, dict[int, int]] = defaultdict(dict)
    for s in sorted(fiches):
        if s > 1:
            out[idem.get(s // 2, s // 2)].setdefault(s % 2, idem.get(s, s))
    return {p: [v[k] for k in sorted(v)] for p, v in out.items()}


def _chemins(depart, parents) -> dict[int, list[tuple]]:
    """Ancêtre → tous les chemins (ancêtre, …, depart)."""
    out = defaultdict(list)
    pile = [(depart,)]
    while pile:
        c = pile.pop()
        out[c[0]].append(c)
        pile += [(p, *c) for p in parents.get(c[0], []) if p not in c]
    return out


def parente(n1: int, n2: int, couple: bool = True) -> str:
    """Lien entre deux époux qui descendent, en n1 et n2 générations, du même couple (ou d'un seul ancêtre commun)."""
    a, b = sorted((n1, n2))
    demi = "" if couple else "demi-"
    if a == 0:
        return "ascendant et descendant"
    if (a, b) == (1, 1):
        return demi + "frère et sœur"
    if a == 1:
        return "oncle et nièce (ou tante et neveu)" if b == 2 else f"parents au 1er et {b}e degré"
    if (a, b) == (2, 2):
        return demi + "cousins germains"
    if (a, b) == (3, 3):
        return demi + "cousins issus de germains"
    return demi + (f"cousins au {a}e degré" if a == b else f"cousins du {a}e au {b}e degré")


def _liens(fiches, paires) -> dict[int, list[dict]]:
    """Personne → liens de parenté entre son père et sa mère."""
    idem = memes(paires, fiches)
    parents = _parents(fiches, idem)
    out = {}
    for enfant, pm in parents.items():
        if len(pm) < 2:
            continue
        cp, cm = _chemins(pm[0], parents), _chemins(pm[1], parents)
        groupes = defaultdict(list)
        for x in cp.keys() & cm.keys():
            for p in cp[x]:
                for m in cm[x]:
                    if not set(p[1:]) & set(m[1:]):  # chemins qui ne se rejoignent qu'à cet ancêtre (règle de Wright)
                        groupes[p[1:], m[1:]].append(x)
        if groupes:
            out[enfant] = [{"communs": sorted(xs), "pere": list(p), "mere": list(m), "parente": parente(len(p), len(m), len(xs) > 1),
                            "part": sum(0.5 ** (len(p) + len(m) + 1) for _ in xs)}
                           for (p, m), xs in sorted(groupes.items(), key=lambda g: (len(g[0][0]) + len(g[0][1]), g[0]))]
    return out


def analyser(reg: B.Registre) -> dict:
    """Tout ce que montre la vue « Croisements »."""
    fiches = reg.fiches()
    dec = [d for d in declares(reg) if d["a"] in fiches and d["b"] in fiches]
    prouves = [(d["a"], d["b"]) for d in dec if d["statut"] == "prouve"]
    probables = prouves + [(d["a"], d["b"]) for d in dec if d["statut"] != "prouve"]
    connus = memes(probables, fiches)
    poss = [(a, b) for a, b in possibles(fiches) if connus.get(a, a) != connus.get(b, b)]
    idem = memes(prouves, fiches)

    vus, cas = set(), defaultdict(list)
    for statut, paires in zip(STATUTS, (prouves, probables, probables + poss)):
        for enfant, liens in _liens(fiches, paires).items():
            for l in liens:
                clef = (enfant, tuple(l["pere"]), tuple(l["mere"]))
                if clef not in vus:
                    vus.add(clef)
                    cas[enfant].append({**l, "statut": statut})
    liste = [{"enfant": e, "liens": ls, "taux": sum(l["part"] for l in ls if l["statut"] == "prouve"),
              "statut": min((l["statut"] for l in ls), key=STATUTS.index)} for e, ls in cas.items()]
    liste.sort(key=lambda c: (STATUTS.index(c["statut"]), -max(l["part"] for l in c["liens"]), c["enfant"]))

    gens = defaultdict(lambda: [0, set()])
    for s in fiches:
        gens[B.generation(s)][0] += 1
        gens[B.generation(s)][1].add(idem.get(s, s))
    doubles = {s: c for s, c in idem.items() if s != c and s in fiches}
    return {"cas": liste, "doubles": doubles, "possibles": poss,
            "distincts": len({idem.get(s, s) for s in fiches}), "fiches": len(fiches),
            "generations": {g: [n, len(ens)] for g, (n, ens) in sorted(gens.items())}}
