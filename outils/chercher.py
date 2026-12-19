#!/usr/bin/env python3
"""Recherche généalogique automatique par les index (voir docs/specs/2026-12-19-refonte-index-design.md).

Usage courant :
  python3 outils/chercher.py                     une passe : 20 personnes, index par script seulement (gratuit)
  python3 outils/chercher.py --chrome            idem + FamilySearch/Geneanet via Claude in Chrome (payant en tokens)
  python3 outils/chercher.py --chrome --personnes 10 --budget 2
  python3 outils/chercher.py --a-blanc           montre qui serait cherché et où, sans rien interroger
  python3 outils/chercher.py --etat              où en est la file
  python3 outils/chercher.py --seulement P0029 P0030
  python3 outils/chercher.py --reprendre-pauses  repasse aussi les personnes en pause
  python3 outils/chercher.py --test-claude       vérifie l'appel minimal à Claude et affiche son coût
  python3 outils/chercher.py --couts             total des coûts Claude journalisés

Le moteur écrit etat/, travail/index/, rapports/recherche.md et arbre/arbre_verifie.ged.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RACINE / "outils"))

from moteur import claude_cli as cc  # noqa: E402
from moteur import moteur as mo  # noqa: E402


def etat_file(racine: Path) -> list[str]:
    d = mo.Depot(racine)
    stat: dict[str, list] = {}
    for pid in mo.a_chercher(d.etat.personnes):
        s = d.recherches.get(pid, {}).get("statut", "a_chercher")
        stat.setdefault(s, []).append(pid)
    gmax = max((p.get("generation") or 0) for p in d.etat.personnes.values())
    out = [f"{len(d.etat.personnes)} personnes, génération max {gmax} ; {len(mo.a_chercher(d.etat.personnes))} à qui il manque un parent :"]
    for s, l in sorted(stat.items()):
        out.append(f"  {s:18} {len(l):3}  {' '.join(l[:12])}{' …' if len(l) > 12 else ''}")
    return out


def couts(racine: Path) -> list[str]:
    f = racine / "etat" / "couts.jsonl"
    if not f.exists():
        return ["aucun appel à Claude journalisé"]
    lignes = [json.loads(x) for x in f.read_text(encoding="utf-8").splitlines() if x.strip()]
    total = sum(x["cout_usd"] for x in lignes)
    tok = sum(x["tokens_entree"] + x["tokens_sortie"] for x in lignes)
    par: dict[str, list] = {}
    for x in lignes:
        par.setdefault(x["etiquette"].split()[0] if x["etiquette"] else "?", []).append(x)
    out = [f"{len(lignes)} appels, {tok:,} tokens, {total:.2f} $ (estimation de Claude Code)".replace(",", " ")]
    for k, l in par.items():
        out.append(f"  {k:10} {len(l):4} appels, {sum(x['cout_usd'] for x in l):6.2f} $, "
                   f"moyenne {sum(x['tokens_entree'] + x['tokens_sortie'] for x in l) // len(l):,} tokens".replace(",", " "))
    return out


def test_claude(racine: Path) -> list[str]:
    schema = {"type": "object", "properties": {"ok": {"type": "boolean"}}, "required": ["ok"]}
    sortie, m = cc.appeler("Réponds ok = true.", schema, "Tu réponds en JSON.", modele="haiku", max_tours=2,
                           budget_usd=0.05, journal=racine / "etat" / "couts.jsonl", etiquette="test", delai=120)
    if m["erreur"]:
        return [f"ÉCHEC : {m['erreur']}"]
    return [f"OK ({sortie}) — {m['tokens_entree']} tokens en entrée, {m['tokens_sortie']} en sortie, "
            f"{m['cout_usd']} $, {m['duree_s']} s"]


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--personnes", type=int, default=20, help="nombre maximal de personnes traitées (défaut 20)")
    ap.add_argument("--budget", type=float, default=2.0, help="plafond de dépense Claude en $ pour la passe (défaut 2)")
    ap.add_argument("--chrome", action="store_true", help="autorise l'éclaireur FamilySearch/Geneanet via Chrome")
    ap.add_argument("--sans-arbitrage", action="store_true", help="pas d'appel à Claude pour départager des homonymes")
    ap.add_argument("--sans", nargs="*", default=[], help="sources à ignorer (matchid, nati, agatha)")
    ap.add_argument("--seulement", nargs="*", help="ne traiter que ces personnes (Pxxxx)")
    ap.add_argument("--reprendre-pauses", action="store_true")
    ap.add_argument("--a-blanc", action="store_true")
    ap.add_argument("--etat", action="store_true")
    ap.add_argument("--couts", action="store_true")
    ap.add_argument("--test-claude", action="store_true")
    ap.add_argument("--racine", type=Path, default=RACINE)
    a = ap.parse_args(argv)
    if a.etat:
        print("\n".join(etat_file(a.racine)))
        return 0
    if a.couts:
        print("\n".join(couts(a.racine)))
        return 0
    if a.test_claude:
        print("\n".join(test_claude(a.racine)))
        return 0
    opts = {"personnes": a.personnes, "budget": a.budget, "chrome": a.chrome, "arbitrage": not a.sans_arbitrage,
            "sans": set(a.sans), "seulement": a.seulement, "reprendre_pauses": a.reprendre_pauses, "a_blanc": a.a_blanc}
    print("\n".join(mo.resume_court(mo.passe(a.racine, opts))))
    return 0


if __name__ == "__main__":
    sys.exit(main())
