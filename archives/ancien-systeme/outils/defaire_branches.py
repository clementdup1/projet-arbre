#!/usr/bin/env python3
"""Défait les branches non françaises (De Groote, Filz, Bisoffi) bâties sur l'arbre MyHeritage/Excel.

Décision de Clément (2026-12-19) : pour les branches belge et italienne, on ne se base pas sur son arbre.
- supprime les personnes non « acquis » de ces branches, leurs tâches et leurs preuves ;
- laisse les personnes « acquis » nues (nom seulement : plus de dates, de parents ni de preuves) ;
- remet leur tâche en a_faire, sans pistes, motif recherche_independante_sans_arbre ;
- archive les dossiers travail/Txxxx supprimés dans travail/_defait/.
"""
import json, shutil, sys
from pathlib import Path

R = Path(__file__).resolve().parent.parent
BRANCHES = {"De Groote", "Filz", "Bisoffi"}
pf, tf, prf = (R / "etat" / n for n in ("personnes.json", "file_attente.json", "preuves.json"))
P, T, PR = (json.load(open(f)) for f in (pf, tf, prf))

suppr = {k for k, v in P.items() if v["branche"] in BRANCHES and v["statut"] != "acquis"}  # les acquis de génération 2 (grands-parents) restent intacts
gardees = {k for k, v in P.items() if v["branche"] in BRANCHES and v["statut"] == "acquis" and v["generation"] >= 3}
preuves_suppr = set()
for k in suppr | gardees:
    preuves_suppr.update(P[k].get("filiation_preuves", []))
    for champ in ("naissance", "bapteme", "deces"):
        if P[k].get(champ):
            preuves_suppr.update(P[k][champ].get("preuves", []))
for k in suppr:
    del P[k]
for k in gardees:
    v = P[k]
    v.update(naissance=None, bapteme=None, deces=None, metiers=[], pere=None, mere=None, filiation_preuves=[])
    v["notes"] = [n for n in v["notes"] if n.startswith("ACQUIS")]
    v["notes"] = [n.split(" (")[0] + ", 2026-12-19" for n in v["notes"]]
    v["notes"].append("Branche non française : données antérieures défaites (consigne de Clément 2026-12-19, ne pas se fonder sur son arbre).")
for k in list(PR):
    if k in preuves_suppr:
        del PR[k]
for tid, t in list(T.items()):
    if t["personne"] in suppr:
        del T[tid]
        d = R / "travail" / tid
        if d.exists():
            (R / "travail" / "_defait").mkdir(exist_ok=True)
            shutil.move(str(d), str(R / "travail" / "_defait" / tid))
    elif t["personne"] in gardees:
        t.update(statut="a_faire", pistes=[], motif="recherche_independante_sans_arbre", debloquer_par=None,
                 tentatives=0, conflits=0)
        t["notes"] = ["Consigne de Clément : ne te fonde pas sur MyHeritage/Excel ; recherche indépendante."]
        d = R / "travail" / tid
        if d.exists():
            (R / "travail" / "_defait").mkdir(exist_ok=True)
            shutil.move(str(d), str(R / "travail" / "_defait" / (tid + "_ancien")))
for f, o in ((pf, P), (tf, T), (prf, PR)):
    json.dump(o, open(f, "w"), ensure_ascii=False, indent=2)
print(f"personnes supprimées {len(suppr)}, gardées nues {sorted(gardees)}, preuves retirées {len(preuves_suppr)}")
