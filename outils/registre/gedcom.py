"""Lecture d'un GEDCOM MyHeritage en arbre de nœuds.

Les CONC/CONT sont recollés au niveau des octets : MyHeritage coupe parfois au milieu d'un caractère
accentué (« P\\xc3 » puis « \\xa8re »), ce qui casse un décodage ligne par ligne.
"""
from __future__ import annotations

import html
import re
from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class Noeud:
    tag: str
    valeur: str = ""
    xref: str | None = None
    enfants: list["Noeud"] = field(default_factory=list)

    def premier(self, tag: str) -> "Noeud | None":
        return next((e for e in self.enfants if e.tag == tag), None)

    def tous(self, tag: str) -> list["Noeud"]:
        return [e for e in self.enfants if e.tag == tag]

    def val(self, tag: str) -> str | None:
        n = self.premier(tag)
        return n.valeur.strip() if n and n.valeur.strip() else None


def lire(chemin: Path) -> dict[str, Noeud]:
    """{xref: nœud de niveau 0} pour les enregistrements INDI, FAM, SOUR…"""
    brut = Path(chemin).read_bytes()
    if brut.startswith(b"\xef\xbb\xbf"):
        brut = brut[3:]
    lignes: list[tuple[int, str | None, str, bytes]] = []
    for l in brut.splitlines():
        m = re.match(rb"^\s*(\d+)\s+(@[^@]+@\s+)?(\S+)\s?(.*)$", l)
        if not m:
            continue
        niv, xref, tag, val = int(m.group(1)), m.group(2), m.group(3).decode("ascii", "replace"), m.group(4)
        if tag == "CONC" and lignes:
            n, x, t, v = lignes[-1]
            lignes[-1] = (n, x, t, v + val)
            continue
        if tag == "CONT" and lignes:
            n, x, t, v = lignes[-1]
            lignes[-1] = (n, x, t, v + b"\n" + val)
            continue
        lignes.append((niv, xref.decode().strip().strip("@") if xref else None, tag, val))
    racines: dict[str, Noeud] = {}
    pile: list[Noeud] = []
    for niv, xref, tag, val in lignes:
        n = Noeud(tag, val.decode("utf-8", "replace"), xref)
        if niv == 0:
            pile = [n]
            if xref:
                racines[xref] = n
            continue
        while len(pile) > niv:
            pile.pop()
        if pile:
            pile[-1].enfants.append(n)
        pile.append(n)
    return racines


def texte_propre(t: str | None) -> str:
    """Texte de citation MyHeritage (HTML doublement échappé) → texte lisible sur une ligne."""
    if not t:
        return ""
    for _ in range(3):
        t = html.unescape(t)
    t = re.sub(r"<br\s*/?>", " | ", t, flags=re.I)
    t = re.sub(r"<[^>]+>", " ", t)
    return " ".join(t.split())
