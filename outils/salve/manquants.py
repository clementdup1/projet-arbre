"""Actes encore à trouver, tous pays et toutes époques.

  python3 outils/salve/manquants.py                  vue d'ensemble : par génération et par département
  python3 outils/salve/manquants.py pistes [A B]     seulement ce qui a une date exacte ou une piste notée (le plus rentable)
  python3 outils/salve/manquants.py A B              tout ce qui manque entre deux numéros sosa

Complète `arbre.py manques`, qui classe par facilité et se limite aux archives françaises.
"""
import re
from collections import Counter

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from registre import base as B  # noqa: E402

TROUVE = ("verifie", "releve", "famille")


EVS = ("naissance", "mariage", "deces")
EXACTE = re.compile(r"\d{1,2} [A-Z]{3} \d{4}")


def trous(f: dict) -> list[str]:
    """Événements sans acte ni relevé. Le mariage est rangé chez le mari (sosa pair)."""
    return [ev for ev in EVS if not (ev == "mariage" and f["sosa"] % 2) and (f.get(ev) or {}).get("statut") not in TROUVE]


def pistes(fiches: dict[int, dict], debut: int, fin: int) -> list[str]:
    out = []
    for s in sorted(fiches):
        f = fiches[s]
        manque = trous(f)
        if not (debut <= s <= fin and manque):
            continue
        dates = [f"{ev} {f[ev]['date']} à {(f[ev].get('lieu_texte') or '?').split(',')[0]} [{f[ev]['statut']}]"
                 for ev in manque if EXACTE.search((f.get(ev) or {}).get("date") or "")]
        notes = [n[n.index("Piste"):][:260] for n in f.get("notes", []) if "Piste" in n and re.search(r"\d{4}", n[n.index("Piste"):])]
        if dates or notes:
            out.append(f"{s} {f.get('prenoms', '')[:18]} {f.get('nom', '')} (manque {', '.join(manque)}) | " + " ; ".join(dates + notes))
    return out


def ensemble(reg: B.Registre) -> list[str]:
    fiches = reg.fiches()
    gens, deps = {}, Counter()
    for s, f in fiches.items():
        g = gens.setdefault(f["generation"], [0, Counter()])
        g[0] += 1
        for ev in trous(f):
            g[1][ev] += 1
            # lieu de l'événement, sinon celui d'un autre événement de la personne ou du mariage de son enfant
            essais = [f, fiches.get(s // 2) or {}]
            l = next((reg.lieu((x.get(e) or {}).get("lieu")) for x in essais for e in (ev, *EVS) if (x.get(e) or {}).get("lieu")), None) or {}
            deps[l.get("departement") or l.get("pays") or "lieu inconnu"] += 1
    out = ["gén. personnes | naissances, mariages, décès manquants"]
    out += [f"{g:4} {n:9} | " + ", ".join(str(c[ev]) for ev in EVS) for g, (n, c) in sorted(gens.items())]
    return out + ["", "actes manquants par département probable : " + ", ".join(f"{d} {n}" for d, n in deps.most_common())]


def manquants(fiches: dict[int, dict], debut: int, fin: int) -> list[str]:
    out = []
    for s in sorted(fiches):
        if not debut <= s <= fin:
            continue
        f = fiches[s]
        m = [f"{ev} {(f.get(ev) or {}).get('date') or '?'} à {((f.get(ev) or {}).get('lieu_texte') or '?').split(',')[0]}" for ev in trous(f)]
        if m:
            out.append(f"{s} {f.get('prenoms', '')[:18]} {f.get('nom', '')} | " + " ; ".join(m))
    return out


if __name__ == "__main__":
    a = sys.argv[1:]
    mode = a.pop(0) if a and a[0] == "pistes" else None
    if len(a) not in (0, 2) or not all(x.isdigit() for x in a):
        sys.exit(__doc__)
    reg = B.Registre()
    borne = (int(a[0]), int(a[1])) if a else (1, max(reg.fiches()))
    print("\n".join(pistes(reg.fiches(), *borne) if mode else manquants(reg.fiches(), *borne) if a else ensemble(reg)))
